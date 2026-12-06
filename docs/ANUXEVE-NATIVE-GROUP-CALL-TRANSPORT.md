# Native group calls on the Go gateway

The Go/PostgreSQL transport is separate from the existing Socket.IO group calls. Android and iOS use this foreground transport only for the Go gateway, after confirmed authenticated rings access and usable TURN configuration. The existing Socket.IO path remains for legacy gateways. A separate short-lived push queue can notify devices in the background when APNs or FCM is configured.

## Version 1 contract

Authenticated routes are scoped to a native group ID:

- `GET /api/v2/native-group-calls/{room}/state` returns `ownerId`, `version`, and a privacy-filtered `state` with call ID, mode, start time, host and join-ordered members. An authorized empty state has an empty call ID and no members. Unauthorized or revoked membership is not reported as an empty state.
- `POST /api/v2/native-group-calls/{room}/signals` accepts `gcall:join`, `gcall:leave`, `gcall:offer`, `gcall:answer`, and `gcall:ice`. All writes use the client's current `joinAttemptId` and `kind`. An invite join supplies `expectedCallId` so an ended call cannot be silently replaced. A leave can cancel an in-flight join without a call ID. Other writes require a call ID, target account, and the `recipientVersion` from that account's current roster row.
- `GET /api/v2/native-group-calls/{room}/feed?callId=…&joinAttemptId=…&after=…` renews the exact device admission and returns authoritative state plus ordered, private peer signals. Start at zero for a new admission. Apply only a confirmed owner, attempt, room and call; when `hasMore` is true, drain another page immediately. A 410 ends this local admission. Treat a new `participantVersion` as a different media peer even if the account ID is unchanged.
- `POST /api/v2/native-group-calls/{room}/ring` verifies the host's current call and admission. It is idempotent and never extends the original ring deadline. `GET /api/v2/native-group-calls/rings` returns current foreground rings for the authenticated viewer. It rechecks mute, Do Not Disturb, room visibility and the host's active admission. The ring expires or disappears when the originating admission ends; clients must deduplicate by call identity and stop removed rings.


Every admission is session-bound, including the sender and recipient of each stored signal. Cancel receipts fence late requests, the active call has at most eight participants, and the room lock serializes signaling and membership reconciliation. A revoked session, removed member, blocked room or expired lease cannot keep receiving signals. Fresh writes require relay configuration; clients must likewise gate call readiness on the authenticated TURN configuration endpoint and use its relay settings.

The schema is an explicit rollout step. Source landing neither applies the schema nor proves device media connectivity, ringing, or background delivery.

The native adapters check the account, room, call, admission and peer admission versions before delivering signals. A replaced peer is disconnected before renegotiation; Go group calls use relay-only ICE rather than falling back to a public STUN server.

Background alerts carry the call identity and deadline, not caller metadata. Android uses the existing call notification surface; iOS uses a standard APNs alert and opens the room on tap, not a PushKit VoIP call while suspended. The client still has to obtain a current group-call receipt before joining. The server rechecks the host's current admission, the recipient's membership and device revision, Do Not Disturb, room mute and the device quiet window immediately before provider delivery.

Android deduplicates retries against the current session’s alert record and
any still-visible native notification that carries its deadline. A duplicate
does not ring again or extend a shorter verified deadline. A signed response that says the call has stopped
retracts the matching Android notification, not later calls in that room.
Both apps treat a signed response arriving after the original alert deadline as
unavailable even if the server still reports a live ring.
Both apps clear already-expired hints before foreground network reads and
retain shorter signed deadlines without posting a second alert. A subsequent
offline refresh cannot extend a deadline the running app already verified.

The native direct-call offer also records a short-lived device alert job in its own queue. Delivery rechecks that the call is still unanswered, both sessions are valid, the Spark remains accepted, the room is not blocked or muted, and quiet hours and presence permit a ring. Legacy calls never enqueue these Go-native alerts.

Expired ring jobs are removed in small, indexed batches independent of provider
configuration. Cleanup only locks the selected expired rows, skips work locked
by another gateway or worker, and keeps separate time budgets for direct and
group queues. It does not delete calls, devices, or their history.

## Local rollout check

The service's `call-readiness` command reports TURN configuration, call schema,
direct and group cleanup indexes, both call-ring queues, and the group call
history schema and admission trigger. It also includes the existing APNs/FCM
readiness checks. A partial schema no longer counts as locally ready.
It reports only Boolean states and stable blocker codes. It inspects schema
metadata in read-only transactions and does not connect to TURN, send alerts,
inspect account rows, or alter the database. A local pass is not proof of
provider permissions, relay reachability, device media, or rollout approval.

Use non-hierarchical [TURN URIs](https://www.rfc-editor.org/rfc/rfc7065.html#section-3.1):
a DNS name, IPv4 address, or bracketed IPv6 address, with an optional port
and a single supported transport parameter. Native clients accept UDP or TCP
with `turn:`, and TLS over TCP with `turns:`. The service rejects the entire
list if any entry is malformed rather than advertising unusable call settings.
