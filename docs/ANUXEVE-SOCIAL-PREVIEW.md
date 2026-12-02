# Anuxeve social preview

Source of truth: [Anuxeve Notion plan](https://app.notion.com/p/24dfce27eb318098bf24ca3b1723539f). Spark terminology is provisional (Flare is still an alternative in the source).

This is an isolated test feature, **not a production rollout**. Existing Pulse name-only credential reclaim is insecure for real accounts. Do not enable this preview on a public production deployment. No precise location, age, identity document or third-party music data is collected.

Apply `prisma/patches/20261202_anuxeve_connections.sql` to a backed-up SQLite test database, then set `ANUXEVE_SOCIAL_PREVIEW=1` on the web/API service. A missing table/trigger causes HTTP 503 instead of silently accepting unsafe writes. The schema intentionally uses the same additive raw-SQL approach as other existing Pulse server patches; do not run destructive Prisma db push on this database. The connection table and block triggers must travel together in any migration.

REST: `GET /api/anuxeve/connections?ownerId=...` lists 50 rows, with `after` cursor; `GET/POST /api/anuxeve/connections/{peerId}?ownerId=...` reads or changes the actor's pair; POST requires action and current revision. Actions are spark, accept, decline, cancel, remove. The recipient alone can accept; a reverse request is not consent. Block either direction revokes the relationship in the same database transaction. Reconnection after unblock requires a new request. A stale request returns 409; refresh before resubmitting. All requests require the matching existing account credential.

`GET /api/anuxeve/tree?ownerId=...` returns only the owner's aggregate, based on nonexpired messages from the last seven days, active stories and current unblocked accepted connections. The growth visualization uses bounded counts; no public activity disclosure. The web profile and peer profile sheet are wired to these routes; Android mirror and iOS profile/peer surfaces now consume the same validated receipts, with account-scoped cancellation. There are no fake verification or paid entitlements.

Disable the flag for rollback; leave the additive data intact. Secure registration/login, password recovery, verified email, age policy, abuse throttles, notification delivery, production Postgres migration and device validation are outstanding prerequisites.

The tree now uses the oak, willow or pine style persisted during protected signup; legacy social-only accounts render oak. All three clients render distinct branch silhouettes and foliage. No credential fields besides the owner’s chosen style are read for the tree. Later paid-tier style editing, visitor-facing trees, and premium scene entitlements remain unimplemented.
