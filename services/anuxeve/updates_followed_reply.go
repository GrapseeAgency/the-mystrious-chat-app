package main

import "net/http"

// A repost does not own a second discussion. A quote has its own thread;
// its original's followed replies must not be attributed to the quote.
const updatesFollowedRootID = `CASE WHEN p.kind='repost' THEN (SELECT o.id FROM update_posts o WHERE o.id=p.original_id AND o.kind='post') WHEN p.kind IN ('post','quote') THEN p.id END`

// Only call this projection after the carrier passes normal feed eligibility.
// That already includes the original's visibility/mute/hide for a repost.
// All carrier kinds therefore need only one indexed newest-eligible-child read;
// do not rescan the parent and carrier separately on every hot feed row.
const updatesFollowedPreview = `(SELECT jsonb_build_object('id',preview.id,'rootId',preview.root_id,
 'body',left(preview.body,240),'hasMoreText',char_length(preview.body)>240,'authorId',preview.author_id,
 'name',preview.name,'avatar',preview.avatar,'color',preview.color,
 'mediaCount',(SELECT count(*) FROM update_media m WHERE m.post_id=preview.id))
 FROM LATERAL (SELECT ` + updatesFollowedRootID + ` AS id) root
 JOIN LATERAL (
  SELECT p.id,p.parent_id AS root_id,p.body,p.author_id,a.name,a.color,
     CASE WHEN a.avatar_path ~ '^/api/uploads/[A-Za-z0-9_-]{1,96}[.](jpg|png|webp)$' THEN a.avatar_path END AS avatar
  FROM update_posts p JOIN update_follows f ON f.viewer_id=$1 AND f.author_id=p.author_id
  JOIN accounts a ON a.id=p.author_id WHERE p.parent_id=root.id AND p.kind='reply' AND ` + updatesFeedEligible + `
  ORDER BY p.seq DESC LIMIT 1
 ) preview ON true)`

// One explicit read. Recompute the exact wrapper/root/child relationship and
// follower permission; never substitute a newer comment for the one tapped.
func (s *server) updatesFollowedReply(w http.ResponseWriter, r *http.Request) error {
	viewer, e := s.updatesActor(w, r)
	if e != nil {
		return e
	}
	carrier, child, surface := r.PathValue("post"), r.PathValue("reply"), r.URL.Query().Get("surface")
	if !nativeCursorID.MatchString(carrier) || !nativeCursorID.MatchString(child) || carrier == child {
		return fail(404, "Reply unavailable.")
	}
	snapshot := r.URL.Query().Get("snapshot")
	if !oneOf(surface, "for-you", "following", "saved") || (surface == "for-you" && !nativeCursorID.MatchString(snapshot)) || (surface != "for-you" && r.URL.Query().Has("snapshot")) {
		return fail(400, "Choose the original reading surface and its matching window.")
	}
	args := []any{carrier, child, surface, snapshot}
	eligible := updatesFollowingEligible
	switch surface {
	case "saved":
		eligible = updatesFeedEligible + ` AND EXISTS(SELECT 1 FROM update_signals b WHERE b.viewer_id=$1 AND b.post_id=p.id AND b.kind='save')`
	case "for-you":
		eligible = updatesSnapshotEligible + ` AND EXISTS(SELECT 1 FROM update_feed_pages sn WHERE sn.viewer_id=$1 AND sn.id=$5 AND sn.expires_at>now()
       AND p.id=ANY(sn.ids) AND sn.preference_revision=coalesce((SELECT rank_revision FROM update_feed_preferences WHERE viewer_id=$1),0)
       AND ($6::text IS NULL OR sn.rank_version NOT LIKE 'learned-%' OR sn.rank_version=$6))`
		args = append(args, s.updatesPermittedVersion(viewer))
	}
	return s.updatesTimedSurface(w, r, viewer, `WITH carrier AS MATERIALIZED(
   SELECT p.id,`+updatesFollowedRootID+` AS root_id FROM update_posts p WHERE p.id=$2 AND `+eligible+`
  ), root AS MATERIALIZED(
   SELECT p.id,`+updatesDiscussionHeader+` AS header FROM carrier c JOIN update_posts p ON p.id=c.root_id
   JOIN accounts a ON a.id=p.author_id WHERE p.kind IN ('post','quote') AND `+updatesFeedEligible+`
  )
  SELECT jsonb_build_object('viewerId',$1::text,'surface',$4::text,'snapshot',NULLIF($5::text,''),'carrierId',carrier.id,'rootId',root.id,
   'replyId',p.id,'authorId',p.author_id,'parent',root.header,'reply',`+updatesProjection+`)
  FROM carrier JOIN root ON root.id=carrier.root_id JOIN update_posts p ON p.parent_id=root.id
  JOIN accounts a ON a.id=p.author_id JOIN update_follows f ON f.viewer_id=$1 AND f.author_id=p.author_id
  WHERE p.id=$3 AND p.kind='reply' AND `+updatesFeedEligible, args...)
}
