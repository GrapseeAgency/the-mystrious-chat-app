\set ON_ERROR_STOP on

BEGIN;
WITH candidate AS MATERIALIZED (
    SELECT reporter_id, message_id, reported_at
    FROM native_mask_reports
    WHERE md5(json_build_array(reporter_id,message_id)::text)=:'case_handle'
      AND reported_at=:'review_version'::timestamptz
    FOR UPDATE
)
INSERT INTO native_mask_review_decisions(reporter_id,message_id,report_version,outcome)
SELECT reporter_id, message_id, reported_at, :'outcome'
FROM candidate c
WHERE (SELECT count(*) FROM candidate)=1 AND NOT EXISTS (
    SELECT FROM native_mask_review_decisions d
    WHERE d.reporter_id=c.reporter_id AND d.message_id=c.message_id
      AND d.report_version=c.reported_at AND d.outcome<>'escalated'
)
ON CONFLICT DO NOTHING
RETURNING report_version, outcome, reviewed_by, reviewed_at;
COMMIT;
