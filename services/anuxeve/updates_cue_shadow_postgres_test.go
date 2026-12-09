package main

import (
	"context"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"
)

func TestUpdatesCueShadowPostgres(t *testing.T) {
	db, _ := openUpdatesFaultDB(t)
	mux := http.NewServeMux()
	s := &server{db: db, secret: []byte("cue-shadow-disposable-fixture"), updatesEnabled: true,
		updatesCueShadow: newUpdatesRankShadow("1")}
	s.registerUpdates(mux)
	viewer := faultAccount(t, db, "cue_viewer")
	public := faultAccount(t, db, "cue_public")
	private := faultAccount(t, db, "cue_private")
	faultExec(t, db, "INSERT INTO update_topics(slug,label) VALUES('cue-probe','Cue probe')")
	faultExec(t, db, "INSERT INTO update_topic_aliases(topic,term) VALUES('cue-probe','quartz'),('cue-probe','moon glow')")
	requireFaultHTTP(t, mux, "PUT", updatesPath+"/preferences", viewer,
		`{"languages":["en"],"learnFromActivity":true,"recordFeedImpressions":true}`, 200)
	requireFaultHTTP(t, mux, "PUT", updatesPath+"/interests", viewer, `{"topics":["cue-probe"]}`, 204)
	ok := faultPublish(t, mux, public, strings.Repeat("quartz ", 240))
	hidden := faultPublish(t, mux, private, "quartz from an inaccessible account")
	restricted := faultPublish(t, mux, public, "quartz for connections only")
	held := faultPublish(t, mux, public, "quartz held by a moderator")
	faultExec(t, db, "UPDATE accounts SET private_account=true WHERE id='cue_private'")
	requireFaultHTTP(t, mux, "PUT", updatesPath+"/posts/"+restricted+"/restrict", public, "", 204)
	faultExec(t, db, "UPDATE update_posts SET held_at=now() WHERE id=$1", held)
	ctx, stop := context.WithTimeout(context.Background(), 4*time.Second)
	defer stop()
	var epoch int64
	if err := db.QueryRowContext(ctx, updatesPreferenceRevision, "cue_viewer").Scan(&epoch); err != nil {
		t.Fatal(err)
	}
	hash := hashToken(viewer)
	ids := []string{ok, hidden, restricted, held}
	input, err := s.loadUpdatesCueInput(ctx, "cue_viewer", hash, epoch, ids)
	if err != nil || len(input.Terms) != 1 || input.Terms[0] != "quartz" ||
		len(input.Documents) != 1 || len(input.Documents[ok]) != 1500 {
		t.Fatalf("bounded and eligible cue data was not returned: terms=%d documents=%d error=%v", len(input.Terms), len(input.Documents), err)
	}

	oversized, err := s.loadUpdatesCueInput(ctx, "cue_viewer", hash, epoch, make([]string, updatesCueDocumentLimit+1))
	if err != nil || len(oversized.Documents) != 0 || len(oversized.Terms) != 0 {
		t.Fatal("request beyond the hydration budget was not rejected")
	}
	nonOwner, err := s.loadUpdatesCueInput(ctx, "cue_viewer", hashToken(public), epoch, ids)
	if err != nil || len(nonOwner.Documents) != 0 || len(nonOwner.Terms) != 0 {
		t.Fatal("another account's valid session granted cue input")
	}

	before := []updatesCandidate{{id: ok, author: "cue_public", canonical: ok, score: 1}}
	request := httptest.NewRequest(http.MethodGet, updatesPath+"/feed", nil)
	request.Header.Set("Authorization", "Bearer "+viewer)
	s.tryUpdatesCueShadow(request, "cue_viewer", epoch, "000000000000000000", updatesRichVersion(false), before, []string{ok})
	done := false
	for deadline := time.Now().Add(time.Second); time.Now().Before(deadline); {
		s.updatesCueShadow.mu.Lock()
		done = s.updatesCueShadow.stats.Completed == 1
		s.updatesCueShadow.mu.Unlock()
		if done {
			break
		}
		time.Sleep(10 * time.Millisecond)
	}
	if !done || before[0].score != 1 {
		t.Fatal("shadow did not complete independently of the serving rows")
	}
	faultCount(t, db, 0, "SELECT count(*) FROM update_feed_pages")
	faultCount(t, db, 0, "SELECT count(*) FROM update_feed_impressions")
	for _, args := range []struct {
		hash  string
		epoch int64
	}{{hash, epoch - 1}, {"invalid", epoch}} {
		stale, e := s.loadUpdatesCueInput(ctx, "cue_viewer", args.hash, args.epoch, ids)
		if e != nil || len(stale.Documents) != 0 || len(stale.Terms) != 0 {
			t.Fatal("stale preference revision or invalid session was allowed")
		}
	}
	requireFaultHTTP(t, mux, "PUT", updatesPath+"/preferences", viewer,
		`{"languages":["en"],"learnFromActivity":true,"recordFeedImpressions":false}`, 200)
	disabled, err := s.loadUpdatesCueInput(ctx, "cue_viewer", hash, epoch, ids)
	if err != nil || len(disabled.Documents) != 0 || len(disabled.Terms) != 0 {
		t.Fatal("measurement opt-out still allowed a cue read")
	}
}
