# Anuxeve Go / PostgreSQL / Svelte migration

Source: [Anuxeve master specification](https://app.notion.com/p/24dfce27eb318098bf24ca3b1723539f).

The requested stack now exists as a separate implementation in `services/anuxeve` and `apps/anuxeve-web`. Existing Next.js/SQLite, Android and iOS deployments are not redirected. The new service is not yet API-compatible with the existing native apps. Do not substitute its address in current client builds or migrate live data.

Implemented in the isolated target: PostgreSQL schema, four-stage account flow (email adapter still required), password recovery, hashed expiring sessions, revocation, revisioned profile and discovery preferences, Spark consent and blocks, private text chats and two-party retirement, idempotent sending, explicit read acknowledgement, public Global Chat with moderation records, text stories with audience enforcement, original audio previews, bounded same-author Starlink, living tree, entitlement and profile expression controls, and Svelte/Sass navigation. UI uses polling, not realtime streaming.

## Deployment boundary

The separate compose file uses a fresh PostgreSQL volume and loopback-only web port. A trusted operator must supply a PostgreSQL connection string and the existing HTTPS OTP adapter credentials. Secrets must not be committed. Apply schema explicitly using the Go service's `migrate` argument before starting the API. The application refuses startup on an incomplete schema. No migration, build, dependency resolution or service startup has been performed.

## Outstanding cutover gates

- Full native wire compatibility and authenticated realtime transport, notifications, voice/video calls, group/community support, attachments and media ownership, video processing and upload policy.
- Existing SQLite data mapping, reconciliation, backups, rollback, credential migration, and external provider configuration. No automatic import or dual writes.
- Full subscription billing/review workflow, paid feature enforcement, moderation console and dedicated support, richer profile environments, external music and Google integrations, animation parity and remaining settings.
- Dependency lockfiles and verification after implementation. The present source is unbuilt and untested, not a claim of release readiness.

## Additional migration implementation

Go/PostgreSQL now has invitation-based private groups and premium communities (five active premium communities per creator), atomic direct-message media storage and a 100 MB Basic daily allowance, sender-selected message expiry, revisioned text editing/deletion, privacy-aware typing/read status, and corresponding Svelte flows. Basic edit/delete window is provisionally 15 minutes; premium is 24 hours. Attachment cap is 10 MiB, and the Svelte recent window is bounded at 200 messages. Neither is a final product limit. The native compatibility layer now includes authentication capability discovery, discovery settings, tree, upload quota, membership/collectibles and Global Chat UUID/cursor shape. It is partial, not mobile cutover readiness. Other native routes and realtime still require implementation. Media is currently PostgreSQL bytea, not external object storage; moderation tooling, malware scanning, storage operations, story media and calls remain unfinished. Existing V1 remains the active native contract. No builds, tests, dependency installs, migrations or deployment executed.


## Current expansion

The migration target now includes authenticated account-scoped SSE invalidation (database sampling and reconnect, not native socket replacement), photo/video stories with protected byte access, close-friend audiences, story receipts, browser WebRTC call signaling with relay-only TURN, native story/circle/Starlink adapters, and native direct-room creation/inbox/history/text sending, bounded signed sync cursors and exact-message read observations. Legacy native photo story upload uses private staging and the daily quota. Existing native clients still use V1. Native group creation, native attachment sending and video stories, native call transport, all remaining endpoint parity and real data migration are outstanding. Browser calls require a configured TURN service and secure origin. Video filters and stickers are viewer overlays, not transcoded exports. Exact read migration preserves old unread exclusions without inferring observation evidence; new visible reads record only the specified identity. No build, tests, dependency installation, CI or data migration initiated.

### Support workspace
The migration backend and legacy SQLite adapter use account-scoped support tickets and message threads, with server-derived Elite/Legacy priority and independently provisioned staff authorization. Membership never grants staff access. Apply the explicit schema/SQLite patch and provision vetted support operators separately before enabling the workflow. No support response-time promise or external helpdesk integration is implied. Queue pages are bounded to the latest 30 owner tickets or 30 open staff tickets; individual threads are bounded to 100 messages. Native and Svelte views consume the same authenticated receipt contract. No migration or deployment was executed.

### Native account and membership expansion
Both API stacks expose Elite/Legacy analytics to authenticated owners. Counts derive from retained live messages, explicit read observations permitted by current privacy settings, live story audience and receipt settings, and current accepted connections. Native account settings now have support threads; staff authorization is separate from membership. The Go target additionally supports native settings snapshots and ordered field writes, block/unblock/list and profile read/edit, owned image staging, status and exact-handle search. Go pin allowances are provisional policy choices: Basic/Pro five room pins and three message pins per room; Elite/Legacy thirty room pins and twenty message pins per room. The Notion specification requests increased limits but does not specify these counts. The isolated target is not a replacement for the deployed backend yet. Native attachment/group/call parity, full migration and integration credentials, billing, verified moderation and remaining premium UX still require work. No tests, builds, CI or migrations were executed.
