package main

import (
	"context"
	"crypto/subtle"
	"database/sql"
	"encoding/json"
	"net/http"
	"strconv"
)

type updateImpressionClaim struct {
	PostID   string `json:"postId"`
	Position int    `json:"position"`
	Proof    string `json:"proof,omitempty"`
}

func (s *server) updatesImpressionProof(owner, snapshot, version string, c updateImpressionClaim) string {
	return s.digest("updates-observed-v1", owner, snapshot, version, c.PostID, strconv.Itoa(c.Position))
}
func (s *server) signUpdatesFeed(owner string, raw json.RawMessage) (json.RawMessage, error) {
	var envelope map[string]json.RawMessage
	if err := json.Unmarshal(raw, &envelope); err != nil {
		return nil, err
	}
	if envelope["measureSlots"] == nil {
		return raw, nil
	}
	var claims []updateImpressionClaim
	if err := json.Unmarshal(envelope["measureSlots"], &claims); err != nil {
		return nil, err
	}
	delete(envelope, "measureSlots")
	if len(claims) > 0 {
		var id, version string
		if err := json.Unmarshal(envelope["snapshot"], &id); err != nil {
			return nil, err
		}
		if err := json.Unmarshal(envelope["rankVersion"], &version); err != nil {
			return nil, err
		}
		for i := range claims {
			claims[i].Proof = s.updatesImpressionProof(owner, id, version, claims[i])
		}
		encoded, err := json.Marshal(claims)
		if err != nil {
			return nil, err
		}
		envelope["impressionClaims"] = encoded
	}
	return json.Marshal(envelope)
}

func (s *server) updatesObserveFeed(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	var in struct {
		Snapshot string                  `json:"snapshot"`
		Claims   []updateImpressionClaim `json:"claims"`
	}
	if err = decode(w, r, &in); err != nil {
		return err
	}
	if !nativeCursorID.MatchString(in.Snapshot) || len(in.Claims) == 0 || len(in.Claims) > 30 {
		return fail(400, "Invalid impression batch.")
	}
	seen := map[int]bool{}
	for _, c := range in.Claims {
		if !nativeCursorID.MatchString(c.PostID) || c.Position < 1 || c.Position > 300 || len(c.Proof) > 128 || seen[c.Position] {
			return fail(400, "Invalid impression claim.")
		}
		seen[c.Position] = true
	}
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
	var version string
	var enabled bool
	err = tx.QueryRowContext(ctx, `SELECT EXISTS(SELECT 1 FROM update_feed_preferences
  WHERE viewer_id=$1 AND learn_from_activity AND record_feed_impressions)`, owner).Scan(&enabled)
	if err != nil {
		return err
	}
	// No consent means no event and no retained payload.
	if !enabled {
		w.WriteHeader(http.StatusNoContent)
		return nil
	}
	err = tx.QueryRowContext(ctx, `SELECT rank_version FROM update_feed_pages WHERE viewer_id=$1 AND id=$2 AND expires_at>now() AND ($3::text IS NULL OR rank_version NOT LIKE 'learned-%' OR rank_version=$3)`, owner, in.Snapshot, s.updatesPermittedVersion(owner)).Scan(&version)
	if err == sql.ErrNoRows {
		w.WriteHeader(http.StatusNoContent)
		return nil
	}
	if err != nil {
		return err
	}
	// Verify every proof before storing anything. Do not send proofs to PostgreSQL.
	for i, c := range in.Claims {
		if subtle.ConstantTimeCompare([]byte(c.Proof), []byte(s.updatesImpressionProof(owner, in.Snapshot, version, c))) != 1 {
			return fail(400, "Invalid impression proof.")
		}
		in.Claims[i].Proof = ""
	}
	claims, err := json.Marshal(in.Claims)
	if err != nil {
		return err
	}
	var capped bool
	err = tx.QueryRowContext(ctx, `WITH submitted AS (
  SELECT "postId" AS post_id, position FROM jsonb_to_recordset($3::jsonb) AS c("postId" text,position int)
 ), eligible AS MATERIALIZED (
  SELECT p.id AS post_id,s.id AS snapshot_id,c.position,s.rank_version
  FROM update_feed_pages s CROSS JOIN submitted c JOIN update_posts p ON p.id=c.post_id
  WHERE s.viewer_id=$1 AND s.id=$2 AND s.expires_at>now() AND p.id=s.ids[c.position]
   AND s.preference_revision=coalesce((SELECT rank_revision FROM update_feed_preferences WHERE viewer_id=$1),0)
   AND NOT EXISTS(SELECT 1 FROM update_feed_impressions prior WHERE prior.viewer_id=$1 AND prior.snapshot_id=s.id AND prior.position=c.position)
   AND `+updatesSnapshotEligible+`
 ), quota AS (
  SELECT (SELECT count(*) FROM eligible)>greatest(0,3000-(SELECT count(*) FROM update_feed_impressions
   WHERE viewer_id=$1 AND shown_at>now()-interval '1 day')) AS blocked
 ), inserted AS (
  INSERT INTO update_feed_impressions(viewer_id,post_id,snapshot_id,position,rank_version)
  SELECT $1,post_id,snapshot_id,position,rank_version FROM eligible WHERE NOT (SELECT blocked FROM quota)
  ON CONFLICT DO NOTHING RETURNING 1
 ) SELECT blocked FROM quota`, owner, in.Snapshot, string(claims)).Scan(&capped)
	if err != nil {
		return err
	}
	if capped {
		return fail(429, "Impression allowance exceeded.")
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	w.WriteHeader(http.StatusNoContent)
	return nil
}

func observeUpdatesOutcome(ctx context.Context, tx *sql.Tx, owner, post, action string) error {
	_, err := tx.ExecContext(ctx, `INSERT INTO update_feed_outcomes(viewer_id,snapshot_id,position,action)
  SELECT i.viewer_id,i.snapshot_id,i.position,$3 FROM update_feed_impressions i
  JOIN update_feed_preferences f ON f.viewer_id=i.viewer_id AND f.learn_from_activity AND f.record_feed_impressions
  WHERE i.viewer_id=$1 AND i.post_id=$2 AND i.shown_at>now()-interval '30 minutes'
   AND i.shown_at>f.learning_reset_at
  ORDER BY i.shown_at DESC,i.snapshot_id DESC,i.position DESC LIMIT 1 ON CONFLICT DO NOTHING`, owner, post, action)
	return err
}
