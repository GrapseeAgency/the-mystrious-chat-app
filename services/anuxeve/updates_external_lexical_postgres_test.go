package main

import (
	"context"
	"database/sql"
	"errors"
	"net/http"
	"strings"
	"testing"
	"time"
)

// Research variant only. Keep the existing eligibility gates and downstream
// ranking while testing whether multiple bounded lexical cues recover better
// posts. Evidence from this harness cannot switch serving behavior.
const externalLegacyLexical = ` ), lexical AS (
  SELECT d.post_id AS id,max(d.seq) AS seq,'lexical' AS origin,count(*)::double precision AS strength
  FROM preferred i JOIN update_topic_aliases alias ON alias.topic=i.topic
   CROSS JOIN LATERAL (
    SELECT d.post_id,d.seq FROM update_discovery_docs d JOIN update_posts p ON p.id=d.post_id
     JOIN accounts a ON a.id=p.author_id AND NOT a.private_account
    WHERE d.terms @@ phraseto_tsquery('simple',alias.term) AND p.audience='public'
     AND d.published_at>now()-interval '30 days' AND ` + updatesDiscoveryEligible + `
    ORDER BY d.seq DESC LIMIT 9
   ) d
  GROUP BY d.post_id ORDER BY max(d.seq) DESC LIMIT 100
`

const externalMultiCueLexical = ` ), probe_terms AS MATERIALIZED (
  SELECT DISTINCT t.term FROM preferred i CROSS JOIN LATERAL (
   SELECT alias.term FROM update_topic_aliases alias WHERE alias.topic=i.topic ORDER BY alias.term LIMIT 3
  ) t ORDER BY t.term LIMIT 75
 ), lexical AS (
  SELECT d.post_id AS id,max(d.seq) AS seq,'lexical' AS origin,count(*)::double precision AS strength
  FROM probe_terms cue CROSS JOIN LATERAL (
    SELECT d.post_id,d.seq FROM update_discovery_docs d JOIN update_posts p ON p.id=d.post_id
     JOIN accounts a ON a.id=p.author_id AND NOT a.private_account
    WHERE d.terms @@ phraseto_tsquery('simple',cue.term) AND p.audience='public'
     AND d.published_at>now()-interval '30 days' AND ` + updatesDiscoveryEligible + `
    ORDER BY d.seq DESC,d.post_id LIMIT 24
  ) d GROUP BY d.post_id
  ORDER BY count(*) DESC,max(d.seq) DESC,d.post_id LIMIT 100
`

func loadExternalLexicalProbe(ctx context.Context, tx *sql.Tx) ([]updatesCandidate, error) {
	if strings.Count(updatesCandidateRows, externalLegacyLexical) != 1 {
		return nil, errors.New("the production lexical source changed; update the paired experiment explicitly")
	}
	query := strings.Replace(updatesCandidateRows, externalLegacyLexical, externalMultiCueLexical, 1)
	rows, err := tx.QueryContext(ctx, query, "external_0", "{}", false, "")
	if err != nil {
		return nil, err
	}
	return scanUpdatesCandidates(rows)
}

func externalLexicalTargets(rows []updatesCandidate, targets map[string]bool) int {
	const lexicalOrigin = 1 << 4
	n := 0
	for _, row := range rows {
		if row.originMask&lexicalOrigin != 0 && targets[row.id] {
			n++
		}
	}
	return n
}

func TestUpdatesExternalLexicalProbePrivacy(t *testing.T) {
	db, _ := openUpdatesFaultDB(t)
	mux := http.NewServeMux()
	s := &server{db: db, secret: []byte("external-privacy-probe-only"), updatesEnabled: true}
	s.registerUpdates(mux)
	viewer := faultAccount(t, db, "external_0")
	allowed := faultAccount(t, db, "probe_visible")
	priv := faultAccount(t, db, "probe_private")
	blocked := faultAccount(t, db, "probe_blocked")
	held := faultAccount(t, db, "probe_held")
	faultExec(t, db, "INSERT INTO update_topics(slug,label) VALUES('probe-privacy','Probe privacy')")
	faultExec(t, db, "INSERT INTO update_interests(viewer_id,topic) VALUES('external_0','probe-privacy')")
	faultExec(t, db, "INSERT INTO update_topic_aliases(topic,term) VALUES('probe-privacy','totallyuniquecue') ON CONFLICT DO NOTHING")
	ok := faultPublish(t, mux, allowed, "totallyuniquecue ordinary public")
	privatePost := faultPublish(t, mux, priv, "totallyuniquecue private account")
	blockedPost := faultPublish(t, mux, blocked, "totallyuniquecue blocked account")
	heldPost := faultPublish(t, mux, held, "totallyuniquecue held post")
	restricted := faultPublish(t, mux, allowed, "totallyuniquecue connections only")
	for _, post := range []string{ok, privatePost, blockedPost, heldPost, restricted} {
		faultExec(t, db, "INSERT INTO update_post_topics(post_id,topic) VALUES($1,'probe-privacy')", post)
		faultExec(t, db, "SELECT update_refresh_discovery($1)", post)
	}
	faultExec(t, db, "UPDATE accounts SET private_account=true WHERE id='probe_private'")
	faultExec(t, db, "INSERT INTO blocks(blocker,blocked) VALUES('probe_blocked','external_0')")
	faultExec(t, db, "UPDATE update_posts SET held_at=now() WHERE id=$1", heldPost)
	requireFaultHTTP(t, mux, "PUT", updatesPath+"/posts/"+restricted+"/restrict", allowed, "", 204)
	// The motivating account is real in the disposable fixture, not a bypass.
	requireFaultHTTP(t, mux, "GET", updatesPath+"/posts/"+ok, viewer, "", 200)
	ctx, cancel := context.WithTimeout(context.Background(), 5*time.Second)
	defer cancel()
	tx, err := db.BeginTx(ctx, &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead})
	if err != nil {
		t.Fatal(err)
	}
	defer tx.Rollback()
	rows, err := loadExternalLexicalProbe(ctx, tx)
	if err != nil {
		t.Fatal(err)
	}
	forbidden := map[string]bool{privatePost: true, blockedPost: true, heldPost: true, restricted: true}
	var visibleLexical bool
	for _, row := range rows {
		if forbidden[row.id] {
			t.Fatal("ineligible post entered the alternative pool")
		}
		if row.id == ok && row.originMask&(1<<4) != 0 {
			visibleLexical = true
		}
	}
	if !visibleLexical {
		t.Fatal("the eligible cue-matched post did not enter the lexical source")
	}
}
