package main

import (
	"context"
	"database/sql"
	"errors"
	"strings"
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
