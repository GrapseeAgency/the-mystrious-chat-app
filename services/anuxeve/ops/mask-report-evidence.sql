\set ON_ERROR_STOP on

-- Explicit single-case evidence inspection, only on the trusted DB console.
WITH candidate AS MATERIALIZED (
    SELECT reason, evidence, reported_id, room_id, message_id, reported_at
    FROM native_mask_reports
    WHERE md5(json_build_array(reporter_id,message_id)::text)=:'case_handle'
      AND reported_at=:'review_version'::timestamptz
)
SELECT reason, evidence, reported_id, room_id, message_id, reported_at AS review_version
FROM candidate
WHERE (SELECT count(*) FROM candidate)=1;
