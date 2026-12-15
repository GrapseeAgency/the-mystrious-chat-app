\set ON_ERROR_STOP on

-- This reads a restricted operations queue. No author, reporter, or evidence
-- is returned in the list. The opaque handle is not an authentication token.
SELECT md5(json_build_array(r.reporter_id, r.message_id)::text) AS case_handle,
       r.reported_at AS review_version, r.reason, r.room_id,
       CASE WHEN EXISTS (
           SELECT FROM native_mask_review_decisions d
           WHERE d.reporter_id=r.reporter_id AND d.message_id=r.message_id
             AND d.report_version=r.reported_at AND d.outcome='escalated'
       ) THEN 'escalated' ELSE 'new' END AS stage
FROM native_mask_reports r
WHERE NOT EXISTS (
    SELECT FROM native_mask_review_decisions d
    WHERE d.reporter_id=r.reporter_id AND d.message_id=r.message_id
      AND d.report_version=r.reported_at AND d.outcome<>'escalated'
)
ORDER BY r.reported_at, r.message_id, r.reporter_id
LIMIT 25;
