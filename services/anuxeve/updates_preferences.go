package main

import (
	"net/http"
	"sort"
	"strings"
)

func (s *server) updatesPreferences(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	if r.Method == "GET" {
		return s.updatesResponse(w, r, owner, `SELECT coalesce((SELECT jsonb_build_object(
  'languages',languages,'learnFromActivity',learn_from_activity,'recordFeedImpressions',record_feed_impressions,'sharePublicFollowsForDiscovery',share_public_follow_graph) FROM update_feed_preferences WHERE viewer_id=$1),
  '{"languages":[],"learnFromActivity":true,"recordFeedImpressions":false,"sharePublicFollowsForDiscovery":false}'::jsonb)`)
	}
	var in struct {
		Languages         *[]string `json:"languages"`
		LearnFromActivity *bool     `json:"learnFromActivity"`
		Reset             bool      `json:"resetLearning"`
		RecordImpressions *bool     `json:"recordFeedImpressions"`
		ShareGraph        *bool     `json:"sharePublicFollowsForDiscovery"`
	}
	if err = decode(w, r, &in); err != nil {
		return err
	}
	if in.Languages == nil || in.LearnFromActivity == nil || len(*in.Languages) > 8 {
		return fail(400, "Provide languages and activity preference.")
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
	var recording, shareGraph bool
	if err = tx.QueryRowContext(ctx, `UPDATE update_feed_preferences SET record_feed_impressions=
  CASE WHEN NOT learn_from_activity THEN false ELSE coalesce($2::boolean,record_feed_impressions) END,share_public_follow_graph=CASE WHEN EXISTS(SELECT 1 FROM accounts a WHERE a.id=$1 AND NOT a.private_account)
   THEN coalesce($3::boolean,share_public_follow_graph) ELSE false END
  WHERE viewer_id=$1 RETURNING record_feed_impressions,share_public_follow_graph`, owner, in.RecordImpressions, in.ShareGraph).Scan(&recording, &shareGraph); err != nil {
		return err
	}
	if !recording || in.Reset {
		if _, err = tx.ExecContext(ctx, "DELETE FROM update_feed_impressions WHERE viewer_id=$1", owner); err != nil {
			return err
		}
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	respond(w, 200, map[string]any{"languages": chosen, "learnFromActivity": *in.LearnFromActivity, "recordFeedImpressions": recording, "sharePublicFollowsForDiscovery": shareGraph})
	return nil
}
