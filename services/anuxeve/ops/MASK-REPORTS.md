# Masked-message operations

The app can submit a report and receive a signed receipt. A report never changes a mask or discloses who owns it to either person. It does not by itself apply a penalty. This restricted queue is separate from named-account report history and is not served by an app or support API.

After the explicit schema migration, existing authorized moderation database operators can use the following in a restricted console. Reuse the operator's existing connection and audit policies: these scripts set no password, add no grants, and don't enable ordinary app/support accounts to read the queue.

1. Enter a trusted PostgreSQL console and include mask-report-queue.sql. It returns up to 25 cases with no reporter, real author, or message text. Copy the exact case handle and review version you intend to review.
2. Set psql variables case_handle and review_version to those exact values and include mask-report-evidence.sql. Only then does the console show the reviewed message and its real attribution. Do not share that output, attach it to a named account report, or use shared terminal logging.
3. Set outcome to no_action, escalated, or action_recorded, and include mask-report-disposition.sql. Keep external actions within the established moderation authority; recording a disposition does not perform a ban. A returned row confirms the decision and records the authenticated database login. No returned row means the case changed or that version was already decided; re-open the queue instead of treating it as success.

To include a checked-in script in psql, use the backslash-i meta-command with its file path. The variable literals in those scripts are bound by psql. No application names or evidence need to be copied into a command. Escalated cases stay visible in the queue until a final disposition is recorded. A changed report queued after review is a new version and must be inspected again. Decisions retain evidence and do not automatically lift the existing erasure hold or publish the author's identity. Handling release or expiration of holds remains with authorized moderation and the existing retention policies.
