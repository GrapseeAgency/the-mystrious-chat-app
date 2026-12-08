package main

// A bounded co-follow source, not a second permission system or a graph export.
// Only accounts that explicitly share their public follows can contribute; at
// least three different contributing accounts must support a candidate.
const updatesGraphSource = `
 graph_setting AS (
  SELECT coalesce((SELECT learn_from_activity FROM update_feed_preferences WHERE viewer_id=$1),true) AND $3::boolean AS enabled
 ), graph_anchors AS (
  SELECT f.author_id FROM graph_setting g JOIN update_follows f ON f.viewer_id=$1
  JOIN accounts a ON a.id=f.author_id AND NOT a.private_account
  WHERE g.enabled AND update_author_audience($1,a.id,'public')
   AND NOT EXISTS(SELECT 1 FROM update_mutes m WHERE m.viewer_id=$1 AND m.author_id=a.id) ORDER BY f.followed_at DESC,f.author_id LIMIT 12
 ), graph_supporters AS (
  SELECT DISTINCT picked.viewer_id FROM graph_anchors anchor CROSS JOIN LATERAL (
   SELECT edge.viewer_id FROM update_follows edge
   JOIN update_feed_preferences settings ON settings.viewer_id=edge.viewer_id AND settings.share_public_follow_graph
   JOIN accounts supporter ON supporter.id=edge.viewer_id AND NOT supporter.private_account
   WHERE edge.author_id=anchor.author_id AND edge.viewer_id<>$1
    AND update_author_audience($1,edge.viewer_id,'public')
    AND update_author_audience(edge.viewer_id,anchor.author_id,'public')
    AND NOT EXISTS(SELECT 1 FROM update_mutes m WHERE m.viewer_id=$1 AND m.author_id=edge.viewer_id)
   ORDER BY edge.followed_at DESC,edge.viewer_id LIMIT 28
  ) picked
 ), graph_neighbors AS (
  SELECT s.viewer_id,neighbor.author_id FROM graph_supporters s CROSS JOIN LATERAL (
   SELECT edge.author_id FROM update_follows edge JOIN accounts a ON a.id=edge.author_id AND NOT a.private_account
   WHERE edge.viewer_id=s.viewer_id AND edge.author_id<>$1
    AND update_author_audience($1,edge.author_id,'public') AND update_author_audience(s.viewer_id,edge.author_id,'public')
    AND NOT EXISTS(SELECT 1 FROM update_follows f WHERE f.viewer_id=$1 AND f.author_id=edge.author_id)
    AND NOT EXISTS(SELECT 1 FROM update_mutes m WHERE m.viewer_id=$1 AND m.author_id=edge.author_id)
   ORDER BY edge.followed_at DESC,edge.author_id LIMIT 16
  ) neighbor
 ), graph_weights AS (
  SELECT author_id,count(*) AS supporters FROM graph_neighbors GROUP BY author_id HAVING count(*)>=3
 ), graph_authors AS (
  SELECT n.author_id,n.supporters::double precision/sqrt(4+reach.total) AS weight
  FROM graph_weights n CROSS JOIN LATERAL (
   SELECT count(*) AS total FROM (SELECT 1 FROM update_follows f
    JOIN update_feed_preferences x ON x.viewer_id=f.viewer_id AND x.share_public_follow_graph
    JOIN accounts a ON a.id=f.viewer_id AND NOT a.private_account
    WHERE f.author_id=n.author_id AND update_author_audience($1,f.viewer_id,'public')
     AND update_author_audience(f.viewer_id,n.author_id,'public') LIMIT 100) bounded
  ) reach
  ORDER BY weight DESC,n.author_id LIMIT 32
 ), graph_posts AS (
  SELECT q.id,q.seq,g.weight FROM graph_authors g CROSS JOIN LATERAL (
   SELECT p.id,p.seq FROM update_posts p WHERE p.author_id=g.author_id
    AND p.kind IN ('post','quote') AND p.audience='public'
    AND p.deleted_at IS NULL AND p.held_at IS NULL AND p.created_at>now()-interval '14 days'
    AND ` + updatesDiscoveryEligible + ` ORDER BY p.seq DESC LIMIT 3
  ) q ORDER BY g.weight DESC,q.seq DESC LIMIT 72
 ),`
