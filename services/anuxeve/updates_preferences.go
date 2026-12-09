package main

import (
	"encoding/json"
	"net/http"
	"sort"
	"strings"
)

// A reviewed preference change is compared against the exact consent state the
// viewer saw, including whether this account is presently eligible to share its public follows.
const updatesPreferenceReview = `SELECT jsonb_build_object(
 'viewerId',a.id,'revision',coalesce(p.rank_revision,0),'languages',coalesce(p.languages,ARRAY[]::text[]),'learnFromActivity',coalesce(p.learn_from_activity,true),
 'recordFeedImpressions',coalesce(p.record_feed_impressions,false) AND coalesce(p.learn_from_activity,true),
 'sharePublicFollowsForDiscovery',(NOT a.private_account) AND coalesce(p.share_public_follow_graph,false),
 'canSharePublicFollows',NOT a.private_account)
 FROM accounts a LEFT JOIN update_feed_preferences p ON p.viewer_id=a.id WHERE a.id=$1`

func (s *server) updatesPreferences(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	reviewed := r.URL.Query().Get("receipt") == "1"
	if r.Method == "GET" {
		if reviewed {
			return s.updatesResponse(w, r, owner, updatesPreferenceReview)
		}
		return s.updatesResponse(w, r, owner, `SELECT coalesce((SELECT jsonb_build_object(
  'languages',languages,'learnFromActivity',learn_from_activity,'recordFeedImpressions',record_feed_impressions,'sharePublicFollowsForDiscovery',share_public_follow_graph) FROM update_feed_preferences WHERE viewer_id=$1),
  '{"languages":[],"learnFromActivity":true,"recordFeedImpressions":false,"sharePublicFollowsForDiscovery":false}'::jsonb)`)
	}
	var in struct {
		Expected          json.RawMessage `json:"expected"`
		Languages         *[]string       `json:"languages"`
		LearnFromActivity *bool           `json:"learnFromActivity"`
		Reset             bool            `json:"resetLearning"`
		RecordImpressions *bool           `json:"recordFeedImpressions"`
		ShareGraph        *bool           `json:"sharePublicFollowsForDiscovery"`
	}
	if err = decode(w, r, &in); err != nil {
		return err
	}
	if in.Languages == nil || in.LearnFromActivity == nil || len(*in.Languages) > 8 {
		return fail(400, "Provide languages and activity preference.")
	}
	if reviewed && (len(in.Expected) == 0 || in.RecordImpressions == nil || in.ShareGraph == nil || (*in.RecordImpressions && !*in.LearnFromActivity)) {
		return fail(400, "Review all preference controls before saving.")
	}
	chosen := make([]string, 0, len(*in.Languages))
	seen := map[string]bool{}
	for _, tag := range *in.Languages {
		tag = strings.ToLower(strings.TrimSpace(tag))
		if !updatesLanguageRE.MatchString(tag) {
			return fail(400, "Use valid language tags.")
		}
		if !seen[tag] {
			seen[tag] = true
			chosen = append(chosen, tag)
		}
	}
	sort.Strings(chosen)
	ctx := r.Context()
	tx, err := s.db.BeginTx(ctx, nil)
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if err = lockAccounts(ctx, tx, owner); err != nil {
		return err
	}
	if err = validSession(ctx, tx, r, owner); err != nil {
		return err
	}
	if reviewed {
		var matches, public bool
		err = tx.QueryRowContext(ctx, "SELECT observed = $2::jsonb,(observed->>'canSharePublicFollows')::boolean FROM ("+updatesPreferenceReview+") AS reviewed(observed)", owner, string(in.Expected)).Scan(&matches, &public)
		if err != nil {
			return err
		}
		if !matches || (!public && *in.ShareGraph) {
			return fail(http.StatusConflict, "Feed preferences changed. Review the current settings.")
		}
	}
	changed, err := tx.ExecContext(ctx, `INSERT INTO update_feed_preferences(viewer_id,languages,learn_from_activity,learning_reset_at,rank_revision)
 VALUES($1,coalesce(string_to_array(nullif($2,''),','),ARRAY[]::text[]),$3,CASE WHEN $4 OR NOT $3 THEN clock_timestamp() ELSE '-infinity' END,1)
 ON CONFLICT(viewer_id) DO UPDATE SET languages=excluded.languages,learn_from_activity=excluded.learn_from_activity,
 rank_revision=update_feed_preferences.rank_revision+1,
 learning_reset_at=CASE WHEN $4 OR (update_feed_preferences.learn_from_activity AND NOT excluded.learn_from_activity)
  THEN clock_timestamp() ELSE update_feed_preferences.learning_reset_at END
 WHERE $4 OR update_feed_preferences.languages IS DISTINCT FROM excluded.languages
  OR update_feed_preferences.learn_from_activity IS DISTINCT FROM excluded.learn_from_activity`, owner, strings.Join(chosen, ","), *in.LearnFromActivity, in.Reset)
	if err != nil {
		return err
	}
	n, err := changed.RowsAffected()
	if err != nil {
		return err
	}
	if n > 0 {
		if _, err = tx.ExecContext(ctx, "DELETE FROM update_feed_pages WHERE viewer_id=$1", owner); err != nil {
			return err
		}
	}
	var recording, shareGraph, consentChanged bool
	if err = tx.QueryRowContext(ctx, `WITH desired AS MATERIALIZED (
 SELECT p.viewer_id,p.record_feed_impressions AS old_record,p.share_public_follow_graph AS old_share,
 (p.learn_from_activity AND coalesce($2::boolean,p.record_feed_impressions)) AS record,
 ((NOT a.private_account) AND coalesce($3::boolean,p.share_public_follow_graph)) AS share
 FROM update_feed_preferences p JOIN accounts a ON a.id=p.viewer_id WHERE p.viewer_id=$1
 ) UPDATE update_feed_preferences p SET record_feed_impressions=d.record,share_public_follow_graph=d.share,
 rank_revision=p.rank_revision+CASE WHEN d.old_record<>d.record OR d.old_share<>d.share THEN 1 ELSE 0 END
 FROM desired d WHERE p.viewer_id=d.viewer_id RETURNING d.record,d.share,(d.old_record<>d.record OR d.old_share<>d.share)`, owner, in.RecordImpressions, in.ShareGraph).Scan(&recording, &shareGraph, &consentChanged); err != nil {
		return err
	}
	if consentChanged && n == 0 {
		if _, err = tx.ExecContext(ctx, "DELETE FROM update_feed_pages WHERE viewer_id=$1", owner); err != nil {
			return err
		}
	}
	if !recording || in.Reset {
		if _, err = tx.ExecContext(ctx, "DELETE FROM update_feed_impressions WHERE viewer_id=$1", owner); err != nil {
			return err
		}
	}
	var proof json.RawMessage
	if reviewed {
		if err = tx.QueryRowContext(ctx, updatesPreferenceReview, owner).Scan(&proof); err != nil {
			return err
		}
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	if reviewed {
		respond(w, 200, map[string]any{"preferences": proof, "resetApplied": in.Reset})
		return nil
	}
	respond(w, 200, map[string]any{"languages": chosen, "learnFromActivity": *in.LearnFromActivity, "recordFeedImpressions": recording, "sharePublicFollowsForDiscovery": shareGraph})
	return nil
}
