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

### Native Go realtime transport (implementation pass)
Source: [Anuxeve Notion plan](https://app.notion.com/p/24dfce27eb318098bf24ca3b1723539f), messaging, status, privacy and settings sections. The existing legacy Socket.IO relay remains selected for non-Go gateways. The Go health service marker selects an authenticated, two-second foreground hint poll (not a socket or push substitute), with account-specific fingerprint, accepted-contact presence and room-scoped typing. Each reconnect/periodic refresh reuses canonical inbox, retirement and history reconciliation, preserving the durable outbox and account-generation fences. No live payload is treated as an authoritative message. Android observes active room flows; iOS refreshes its active room and existing notification/inbox machinery. Background delivery/push and native call signaling require separate integration. Bounded snapshots are not a guaranteed event journal; a periodic full refresh covers missed hints. No tests, builds, deployment or database migration were run.

### Native group conversation compatibility
Native groups use the existing native room/message history API and outbox receipt contracts, not the separate web community feed. A group is a room with no DM pair. Existing accepted Spark contacts may be directly added by an admin, matching the current native creation receipt contract; group names and creation IDs are durable. Add, promote, demote, remove and leave are transactional; last admin succession is deterministic. For this preview, membership revocation is permanent for the same group ID, so the existing account-only retirement sweep can safely purge local cached history/outbox without allowing resurrection. Group history is shared among current members; the backend conservatively denies the entire group when the viewer has a block relationship with any current or historical group member. This policy, rejoin and invitation UX, blocked-room local cache visibility, group media/call parity, and cross-stack community consolidation need further review. No production schema was applied.

### Native direct-call signaling bridge
The Go API now exposes /api/v2/native-calls/signals and /api/v2/native-calls/feed. It uses the existing direct_calls occupancy/expiry state and TURN configuration, binds caller and accepted callee to the authenticated device session, serializes offer/answer/ICE/terminal signals with the DM lock, and revalidates blocks, accepted Spark and room identity. A bounded signal journal is retained for ten minutes; the active snapshot allows devices to end calls when the participant's authorization or lease disappears. Svelte's original direct-call handlers remain separate and cannot mutate a native session's call. Group calls, native-to-Svelte signaling interoperability, TURN service provisioning and background incoming calls remain open. No validation, deployment or schema application was performed.

### Native direct-call clients

Android and iOS now select a separate authenticated direct-call readiness state for the Go target. Both fetch short-lived TURN configuration into memory, poll the participant signal journal, validate owner, sequence, event and scope, and deliver offer/answer/ICE/terminal events to the existing native WebRTC engines. An absent or failed configuration prevents call admission. Foreground polling stops on account switch or session failure; existing calls tear down on loss of signaling. The iOS send queue serializes admission and acknowledgement, and Android serializes HTTP signal sends. Group-call readiness remains tied to the legacy relay until native group-call signaling is implemented. Existing Socket.IO and deployment-manifest ICE behavior remain unchanged for the legacy backend. Source implementation only: real TURN provisioning, device-to-device media, background incoming call delivery, group-call signaling, call history parity and production cutover are open. No builds, tests, CI, deployments or migrations run in this pass.

### Call history and remaining acceptance gates

Go now derives terminal history from its authenticated direct-call journal instead of accepting client-created log rows. The existing native GET contract is available; accepted-to-ended duration is signaling duration, not verified media duration. Legacy pending log rows are retained rather than submitted to the Go target. Older Go call records do not have an answered timestamp; their historical completion cannot be reconstructed reliably without migration evidence. Native calls remain gated by TURN configuration and foreground signaling. The open full-plan list includes group-call signaling and push registration/notification delivery, production database/asset/auth migration and cutover, real OTP and TURN services, billing/entitlements, Spotify/Google integrations, complete group metadata/invitations/rejoin behavior, premium profile and story experiences, and device/runtime verification. The current implementation pass did not run builds, tests, CI, deployments or production migrations.

### Native history navigation

The Go gateway now implements the Android and iOS message-window contract for room-level history: anchor lookup, before/after paging, centered positions and the latest window. Timestamp/ID cursors can continue when the boundary row has been retired, recent data is read under one authorized snapshot, and expired or deleted messages cannot serve as jump targets. Nearby tombstones are redacted rather than revived. Native topic/thread history is still unsupported on this path. This is navigation over data already present in PostgreSQL; it does not import or validate any legacy SQLite history, redirect clients, or execute a production schema change.

### Legacy SQLite preflight (read only)

Run `python3 scripts/anuxeve/preflight_legacy.py /path/to/standalone-backup.sqlite` against a consistent, standalone SQLite backup. Do not point it at the running service’s database file. It records the snapshot digest, checks schema shape and integrity, counts relationships and unsupported record families, and identifies media references without a complete embedded payload. It never prints individual records, tokens or filenames, writes data, or connects to PostgreSQL. A successful exit means only that this inspection ran cleanly; it is not a migration or cutover verdict.

A repository snapshot may be historical. An operator must verify the authoritative source, securely retain its backup and any separate uploads, provide verified account ownership mapping, and reconcile missing or unsupported data. Legacy session hashes are not password or email verification evidence. Do not create replacement identities with invented credentials, contact consent, or birth dates. Keep the existing service and history available until an isolated rehearsal and rollback verification pass. Fresh environments may apply the Go schema without importing any example accounts, conversations, or messages.

### Native video story transport

The Go gateway advertises `nativeVideoStoriesVersion: 1` in health. Native clients that can play MP4 can opt in with `includeVideo=1` on the story feed. Existing clients still receive only text and photos. A signed-in client stages an MP4 (up to 10 MiB) at `POST /api/stories/video-upload`, using the same owned upload-key contract, then publishes via `POST /api/stories` with the receipt’s `videoPath` and its original publication identity. Photo publication continues to use `imagePath`. Video and photo stories share the same account audience, blocked-viewer checks, quota, receipts, and expiry policy. Playback range requests reauthorize at the existing story media endpoint. The native app picker, playback lifecycle, device acceptance, and production schema application are separate work.

### Match chat history to verified accounts

The optional `--account-map /secure/location/links.json` argument checks an
operator-prepared map against the SHA-256 from the **same standalone backup**.
The private JSON object has exactly three fields: `version` (integer `1`),
`snapshot_sha256` (the backup digest), and `accounts` (a list of objects, each
with exactly `legacy_id` and `go_account_id`). Go account IDs follow the current
signup format: 32 lowercase hexadecimal characters. The file is capped at
32 MiB. Never commit it or attach it to a chat.

Repeated source or target IDs fail closed. The report counts unlinked legacy
accounts, participant rows, message authors, blocked relationships and story
owners without printing identifiers or opening PostgreSQL. Unknown source IDs
also fail the coverage check. A complete map means coverage only: the operator
must independently verify that each destination exists and is controlled by the
same person. Usernames and email similarity are not proof. Exit 1 can mean
incomplete map coverage; malformed or snapshot-mismatched inputs exit 2. The
original inspection behavior is unchanged when no map is supplied.

No ownership is inferred, no rows are written, and the report never authorizes
an import or redirect. Reconcile media and unsupported record families and
approve an isolated rehearsal separately before considering a production cutover.

### Check missing persistent chat attachments against an offline backup

Supply both `--media-manifest /secure/location/media.json` and
`--media-directory /secure/location/uploads` on a POSIX operator machine.
Provide a flat, read-only backup separate from the live media tree. The private
manifest has exactly three keys: integer `version: 1`, `snapshot_sha256` for
the same SQLite snapshot, and `files`, a list of records containing the
original stored basename as `name`, byte count as `size_bytes` and lowercase
SHA-256 as `sha256`. Include only the files approved to fill missing embedded
payloads. The manifest is capped at 32 MiB and individual files at 128 MiB.

The report counts files whose size agrees with SQLite metadata and whose bytes
agree with the manifest. It flags missing, unmatched, changed or ambiguous
files without printing names, hashes, or records. Directory traversal, symlinks,
hardlinks, URLs, and nonregular files are not followed. Deleted, expiring,
view-once and anonymous messages are not candidates; a filename also referenced
by one of those messages is flagged and not opened. It does not inspect backup
files for stories, avatars, covers or group photos.

A matching digest ties the file to the supplied manifest, not to a proven
original or authorized room membership. This does not make attachments
available to anyone, restore expired data, import media, or authorize a
production cutover.

### Check the reviewed destination account map (read only)

After the SQLite coverage check and human ownership review, the Go service's
`history-target-preflight` command can inspect the corresponding destination
on a separately approved rehearsal connection. Give the command the same
private account-map bytes on standard input. Supply the independently
recorded backup digest as `ANUXEVE_HISTORY_SOURCE_SHA256` and exact reviewed
map-file digest as `ANUXEVE_HISTORY_OWNER_MAP_SHA256`. The tool refuses a
changed map, a mismatched snapshot, duplicate IDs, or unknown fields before
opening a database connection.

Set `ANUXEVE_HISTORY_TARGET_DATABASE_URL` to a dedicated least-privilege
PostgreSQL URL with an explicit role, host and database, and set
`ANUXEVE_HISTORY_TARGET_DATABASE` to the expected database name. No normal API
database setting, service reference, or URI query override is used. Verify
the host and database independently; a matching database name is not proof
of the server's identity. Use a verified TLS connection for a remote target.

The command checks the target schema and mapped IDs in one read-only
snapshot, returning only aggregate counts for missing accounts and pending
or started deletion requests. No legacy IDs, destination IDs, contents, or
credentials are printed. Exit 0 means the nominated accounts passed these
specific snapshot checks only; exit 1 means blockers or an unconfirmed read;
exit 2 means invalid or unreviewed map input. It cannot verify identity
ownership, original backup coverage, target record conflicts, or the
subsequent cutover. It never imports, writes, migrates, or starts the service.

### Reconcile ordinary direct-room pairs (read only)

The SQLite command can also emit a minimal review scope with
`--account-map … --write-direct-pair-plan …`. Choose a new filename in an
operator-owned private directory (permissions 0700). It does not overwrite
existing files. The scope is generated only after SQLite integrity, foreign
keys, and owner-map coverage pass. It contains canonical mapped pairs,
a source-block flag, and exact snapshot and owner-map digests. A malformed
two-party relationship or multiple source rooms for the same exact pair
stops scope creation. Groups, self rooms and application rooms are excluded;
the scope contains no legacy room IDs or message payloads.

Review the exact private pair file, then give its bytes on stdin to the
Go service command `history-pair-preflight`. In addition to the source,
owner-map and destination settings above, set
`ANUXEVE_HISTORY_PAIR_PLAN_SHA256` to the digest of the reviewed file.
In one read-only destination snapshot it counts account blockers, blocks
from either side, missing current acceptance, already-active rooms and
retirement history. Counts by reason can overlap. Nothing merges an
existing room, restores a retired room, or manufactures Spark consent.
A clean pair report does not cover message-level conflicts, other room
families, cutover approval, or verification of account ownership.

### Reconcile deterministic message IDs (read only)

For the narrow plain-text DM rehearsal, use the SQLite inspector with
`--account-map … --write-direct-message-plan … --source-namespace …`.
Choose one reviewed 32-character lowercase hexadecimal installation
namespace and keep it unchanged across backups of that installation. The
output goes only to a new file in the private directory. It contains
destination pairs, sender IDs, and deterministic room, message and
send-operation keys plus a per-room message position, not legacy IDs, timestamps
or message text. The
same legacy identity under the same namespace yields the same key on
every run; changing the namespace is not a conflict resolution strategy.

The source scope excludes blocked pairs and anything requiring a combined
migration policy: application rooms, groups, self rooms, ephemeral or
deleted content, attachments, edited or special messages, and messages
in reply/thread relationships. Ordinary direct messages not selected are
counted separately. This is not a complete chat-content import plan.

Version 2 records the order within the eligible messages of each room,
using the legacy `createdAt, id` sort. It rejects unsupported timestamp
representations and any ordering that runs backward when converted to
UTC. The report counts additional messages sharing a timestamp without
printing timestamps. The destination checker enforces unique, contiguous
positions per room. It still accepts version 1 for collision checks, but
reports that no order scope was validated. Neither version applies
destination timestamps or proves how the final import will handle ties.

Version 3 additionally carries the recipient's legacy unread disposition:
unread, before joining, explicitly observed, or previously excluded by legacy
rules. A cross-room observation, unrecognized source, or inconsistent join
boundary blocks this version of the plan. It never uses the broad
`lastReadAt` watermark to infer a specific observation. The destination
checker validates the disposition and checks the read schema, without reading
user observations. An eventual import may use non-sharing migrated exclusions
to preserve unread counts; this plan never grants a sender-visible receipt,
and it does not copy observation times or manual unread badges.

Give the reviewed plan bytes on stdin to `history-message-preflight`. Use
the same destination, backup and owner-map settings as above, and supply
`ANUXEVE_HISTORY_SOURCE_NAMESPACE` and the exact reviewed
`ANUXEVE_HISTORY_MESSAGE_PLAN_SHA256`. The command rechecks pair access
and looks for proposed room, message, and send-key collisions inside one
read-only target snapshot. Existing keys are conflicts, not proof that
a previous import was correct. It never merges, overwrites, or imports
anything. No keys, identities or contents are printed.

### Inspect embedded direct-chat photos (optional, read only)

Add `--include-embedded-direct-photos` to the private direct-message plan
command to nominate ordinary JPEG, PNG, and WebP messages alongside plain
text, keeping their shared room order. This excludes restricted messages,
reply and thread relationships, references shared with another message or
profile/story/group photo, missing or ambiguous upload rows, and files
without complete, size-bounded embedded bytes and matching format signatures.
Detached backup files are not eligible through this option.

Version 4 records only candidate type, size and byte fingerprint in the
private artifact. The destination check uses the existing deterministic
keys and inspects the photo schema without seeing source files or their
fingerprints. This does not verify upload ownership, safely decode every
image, create a photo access grant, or authorize an import.

### Recheck the reviewed message plan against its source

Run the SQLite inspector with the same standalone backup, `--account-map`,
`--source-namespace`, and photo option originally used. Use
`--verify-direct-message-plan PATH` instead of a write option, and pass
`--expected-message-plan-sha256` from the independent review. Keep the plan
in its private directory. The inspector checks the plan's digest and
compares it byte-for-byte with the plan recomputed from the backup and
mapping, including source order, unread classifications, and embedded photo
fingerprints when enabled. This mode writes no files, sends no data to
PostgreSQL and never grants import permission. A mismatch needs a new source
review; do not accept it by replacing the expected digest.

The source check also projects the destination timeline's actual sort key,
`(created_at, id COLLATE "C")`. Rows sharing an instant can sort differently
once their message IDs change. The report counts those conflicts and shows
whether a hypothetical forward-microsecond adjustment would fit before the
next distinct instant. It neither changes timestamps nor chooses an import
policy. Use `--require-exact-native-order` to fail the read-only check when
an unchanged-timestamp import would reorder messages. This does not modify
existing plan bytes or certify ordering against other destination history.

### Reconcile ordinary private group rosters (read only)

Use `--account-map … --source-namespace … --write-group-roster-plan …`
with the standalone SQLite backup. The private plan contains deterministic
group keys and mapped memberships with existing admin/member roles. It does
not contain legacy IDs, titles, invite links, messages, or media. Groups with
source blocks, invalid rosters, no admin, or self/app-room markers are
excluded. Exclusions are reported as aggregate counts.

Pass the reviewed bytes on stdin to `history-group-preflight`, with
`ANUXEVE_HISTORY_GROUP_PLAN_SHA256`, the same source and account-map digests
and namespace, and the explicit read-only destination settings above. It
counts missing/deleting accounts, current blocks within each roster, and
active or retired destination key conflicts in a single read-only snapshot.
It does not create memberships, prove consent or ownership, merge rooms,
restore groups, or migrate messages. A clean roster is only a prerequisite
for a separately reviewed group-content and access policy.

### Scope group text against current membership

Use `--write-group-message-plan …` in place of the roster-output option,
with the same backup, account map, and namespace. It derives the same
eligible groups and binds the message scope to the canonical roster digest.
Only ordinary text at or after every current member's join instant can be
nominated. Messages from former members, earlier history, attachments,
threads, restricted content, and unsupported shapes are withheld. Output
contains deterministic keys and positions, not message text, membership
timestamps, or read receipts.

This conservative boundary is not proof that a member actually saw a
message. The artifact is for source review, not the destination roster
command. Before importing, establish a policy that limits migrated content
to the reviewed audience even after membership changes, and reconcile
unread state, ordering conflicts, and destination message keys.

Before destination reconciliation, use the same source, ownership map and
namespace with `--verify-group-plans PRIVATE_ROSTER PRIVATE_TEXT_PLAN`,
`--expected-group-roster-sha256` and `--expected-group-message-sha256`.
This read-only mode checks both independently reviewed digests, regenerates
both plans from the unchanged backup, and requires exact byte matches and
the same audience binding. It writes no files and never contacts PostgreSQL.

For destination key reconciliation, generate the roster separately from the
same source and use `history-group-message-preflight PRIVATE_ROSTER_PATH`
with the group-message plan on stdin. Set both independently reviewed
`ANUXEVE_HISTORY_GROUP_PLAN_SHA256` and
`ANUXEVE_HISTORY_GROUP_MESSAGE_PLAN_SHA256`, plus the source, map, namespace
and explicit destination settings. Keep the roster in a private directory.
The command validates exact audience binding and per-room ordering, then
checks represented rosters and candidate message keys in one read-only
database snapshot. It separately counts collisions on an archived message
ID or occupied source position. Existing keys are conflicts, not successful
replays. A clean result also requires the audience and archive text guards.
No message body is read and no destination rows are written; this does not
establish an access policy for future group members.

The destination schema includes an unpopulated archive audience guard.
Sealing requires the reviewed group's full current, unblocked roster and
the exact join admission for each member. A sealed audience cannot expand.
Leaving, removal, replacement of a join admission, a current room block,
or room retirement denies access. The destination checker reports if
these schema guards are missing. A separate, empty text store and an unregistered read-only handler sit behind
this guard. The handler requires a current session and matching reviewed
admission, pages by preserved source order, and omits expired text and text
authored by an account in deletion processing. It does not send push, add
read receipts, or join live search/export. Retention expiry hides rows. An unregistered,
owner-scoped purge can remove expired rows in bounded batches under the same
account lock as report intake. The reviewed account-erasure flow also counts
and clears the owner's archive text and audience entries without touching
other authors' text. Moderation holds defer removal and prevent a drained
checkpoint. There is no automatic purge, importer, registered serving route,
or live retention rollout.

### Isolated archive rehearsal

`history-group-archive-rehearsal` takes no backup, roster, or real user
input. Use an empty, disposable local PostgreSQL database with the matching
schema already applied and a name beginning `anuxeve_archive_rehearsal_`.
Set `ANUXEVE_ARCHIVE_REHEARSAL_DATABASE_URL` and
`ANUXEVE_ARCHIVE_REHEARSAL_DATABASE` explicitly. The command rejects a
non-loopback address or a database with existing accounts, rooms, messages,
or archive scopes. It stages synthetic rows, checks original versus later
admissions, sealed audience/text protection, expiry, and separation from
live chat, then rolls back and verifies the fixture rows are absent.
PostgreSQL sequence counters can advance despite rollback; never use a
shared application database. This command neither imports history nor
opens an archive to clients.
