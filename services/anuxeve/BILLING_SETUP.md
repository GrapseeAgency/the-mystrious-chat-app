# Native store memberships

Android uses Google Play Billing and iOS uses StoreKit. A payment result is not a membership grant. The API accepts an opaque store reference (Play purchase token or Apple original transaction ID), re-reads the production provider, checks the paid plan and account binding, and writes the same grants used by existing premium features. The Play reference is encrypted for refresh; Android never acknowledges locally. The gateway records the bound purchase before acknowledging with Play and re-reads it afterward before granting. iOS finishes a transaction only after the gateway confirms eligibility. Legacy remains invitation-only.

The reconciler rechecks active store records and bounds benefit authority if verification stalls. It does not grant from client receipts or from notification payloads. Provider notification ingestion and isolated App Store review are implemented below and require operator configuration.

## Operator inputs

- Explicitly apply the reviewed schema to the intended deployment before enabling purchases. The app is not enabled by source changes alone.
- Create the exact approved Pro and Elite subscriptions in the respective store consoles. For Play, give plans that must be switchable in this app distinct product IDs and provide each corresponding base-plan ID. For Apple, use a single subscription group for these products. Prices, terms and durations come from the stores; the app does not invent them or advertise locally configured prices.
- Mount a billing-only 32-byte key as a Base64 text file and keep it stable across instances. It is used for authenticated reference storage, one-way identifiers and app-account binding; an unplanned rotation breaks restoration. Do not reuse the authentication or messaging secrets.
- For Google Play, mount a service-account JSON file allowed to read and acknowledge subscriptions for the configured production package. For Apple, mount the App Store Connect In-App Purchase private key and Apple's official App Store signing roots in PEM format. Use the exact App Store issuer identifier, key identifier, numeric App Apple ID, bundle ID and configured product IDs.
- Set `ANUXEVE_NATIVE_BILLING_CONFIG_FILE` and `ANUXEVE_NATIVE_BILLING_KEY_FILE` to the mounted paths. `ANUXEVE_NATIVE_BILLING_ENABLED=1` enables configured store verification, restore, and reconciliation only after the schema check. Without it, the catalog is unavailable and no provider worker starts.
- New checkout and plan changes also need an explicit deployment approval bound to the exact approved policy release. Set `ANUXEVE_NATIVE_CHECKOUT_POLICY_VERSION` to the value reported by `membership-readiness` only after the operator approves checkout on that deployment. A missing, changed, or malformed value closes checkout without turning off existing purchase verification, restoration, or renewal checks. Review deployments read only `ANUXEVE_NATIVE_REVIEW_CHECKOUT_POLICY_VERSION`. Keep both unset until their respective rollouts are approved.

The JSON configuration has optional `play` and `apple` sections. Play accepts `packageName`, `serviceAccountFile` and `plans` (rows with the strings `Product`, `Plan`, and `Tier`). Apple accepts `bundle`, `appId`, `issuer`, `keyId`, `keyFile`, `rootFile` and `products` (map from product ID to tier). Accepted paid tiers are `pro` and `elite` only. Never put key material or store credentials in this document or in version control.

Official references: [Google Play subscription lifecycle](https://developer.android.com/google/play/billing/lifecycle/subscriptions), [Play purchase verification](https://developer.android.com/google/play/billing/security), [App Store subscription statuses](https://developer.apple.com/documentation/AppStoreServerAPI/Get-All-Subscription-Statuses), [Apple signing trust material](https://www.apple.com/certificateauthority/).

## Provider notices and reconciliation

Apple App Store Server Notifications V2 may be enabled with `apple.notifications: true`; the HTTPS destination is `/api/anuxeve/billing/notifications/apple`. Only recognized production notices for this bundle and app ID can wake an existing bound purchase. The notification and nested transaction signatures are checked against the operator-provided Apple roots. No paid state is applied from the notice itself.

For Play, configure an authenticated Cloud Pub/Sub push subscription for the Play Real-time Developer Notifications topic. Set `play.eventIdentity` to its exact HTTPS `audience`, the push service account's `serviceAccountEmail` and immutable numeric `serviceAccountSubject`, and its full `subscription` resource name. The destination is `/api/anuxeve/billing/notifications/play`. Configure Pub/Sub to supply the identity token and restrict who can publish to that topic. Authorization checks Google signatures and the configured identity, audience, topic subscription and package. Voided subscription events can also trigger rechecking. A notice cannot create a new account binding.

Both routes are disabled unless explicitly configured. They deduplicate known purchase events and only queue a fresh authenticated provider read, with a durable lease and polling fallback. Late notices arriving while a read is underway remain pending. No webhook grant, refund, or provider credential is returned to the caller. See [Apple notification delivery](https://developer.apple.com/documentation/appstoreservernotifications/responding-to-app-store-server-notifications), [Play notification fields](https://developer.android.com/google/play/billing/rtdn-reference), and [Pub/Sub push authentication](https://docs.cloud.google.com/pubsub/docs/authenticate-push-subscriptions).

## Isolated Apple sandbox review

Production is the default and never falls back to the sandbox URL. Review is Apple-only: use a separate database, HTTPS gateway, app accounts, operator secrets, and config with Apple notifications off and without a Play section. Set `ANUXEVE_NATIVE_BILLING_MODE=review` only in that deployment. The gateway denies activation unless the independently provisioned review database has a singleton `native_store_installation` row marked `review`. The schema itself does not add the marker; only the database operator may designate an isolated review database. A production configuration refuses to load against a database marked review.

On iOS, the app checks the signed StoreKit app environment before it opens a purchase or restores, then verifies the environment again on the signed transaction. The server checks the live Apple Sandbox response against the review bundle, reviewed product and separate opaque account binding. Review records expire after at most one hour and are stored separately from production grants, without persisting store reference secrets. Only requests passing through the gated review router and the review database marker see those benefits. Production routes, billing workers and provider notices never read or project sandbox entitlements. Review renewal is an explicit StoreKit restore, not an unattended production reconciliation.

### Dedicated membership support

Apply the authorized schema first, and finish upgrading every API instance
that can read support tickets before assigning this permission. Do not roll
back support API instances to versions without the lane access check while
these threads exist; removing the intake option does not remove stored threads.
Designate approved, already-enrolled support accounts with the separate `support_staff.membership_support` permission.
The native intake option is absent unless at least one such account is enabled
and the requester has an active Elite or Legacy tier. General support remains
independent. Do not assign accounts on the basis of a membership or badge.

The existing authenticated staff interface can continue to use its regular
queue. The support API also exposes the dedicated open queue via
`GET /api/anuxeve/support?staff=1&lane=membership`; reading or acting on these
tickets in staff mode requires the same separate assignment. Keep an assigned
responder during handoffs. Unassigning the last responder stops new dedicated
requests; existing owners retain their threads and can use general support if
needed. The lane does not promise a response time or developer access.

### Legacy Lounge provisioning

The Lounge is disabled unless the operator provisions and selects one dedicated
room. Upgrade every community API instance and apply the authorized schema
before provisioning. Do not roll back to a release without the Legacy access
check while the dedicated room exists.

Reserve a **new** community ID and create the community and its owner membership
in the same transaction. The room must have `legacy_only=true`, `premium=false`,
an approved display name, and an owner whose active invitation-based tier is
Legacy. Do not repurpose an existing community or copy old chat or invitations.
Set `ANUXEVE_LEGACY_LOUNGE_ID` to that exact ID only after the operator approves
rollout. The room is outside the regular premium-creation quota and directory.
Do not set that variable in the store-review environment.

Eligible members choose Join in native Communities. A voluntary leave permits
another join; curator removal creates a durable exclusion and cannot be
bypassed by a new join. Exclusion reversal is an authorized operator decision,
separate from membership grants. If the curator loses Legacy status, the Lounge
stays hidden until an approved Legacy curator is in place. No Lounge membership
confers platform-wide moderation powers.

### Legacy community team contact

This is a separate thread destination from both general support and Elite
membership support. After every support API instance is upgraded and the
authorized schema has been applied, only assign `support_staff.legacy_team_support`
to approved, already-enabled developers or community-team responders. Being a
Legacy member or staffing the membership queue does not grant staff access.
Do not roll back read-capable support instances to a release lacking the
Legacy team lane check while these threads exist.

Assigned staff can list open requests at
`GET /api/anuxeve/support?staff=1&lane=legacy-team` and use the normal scoped
thread operations. The destination is offered only to current Legacy members
while a responder is assigned. If either condition ends, members retain
read-only access to their previous threads and can use general support.
No email, staff identity disclosure, guaranteed response time, or platform
moderation permission is implied.

### Community review assignments

Legacy tier alone never gives a person access to community reports. After an
approved schema rollout, assign only trusted Legacy reviewers who are already
joined to the specific community, using `native_community_review_assignments`
with their exact current `member_joined_at` and approval recorded by the
operator. Removal, rejoining, tier expiry, blocks or withdrawal of the active
assignment cut off review access. A reviewer cannot recommend a decision about
their own message or their own report.

The native Reports tab shows room-scoped message evidence, the selected reason
categories and advisory recommendations, not reporter identities. Owners
decide whether to keep or remove content. Remove hides the message from normal
community chat and mentions; it cannot be undone through an older client.
Review metadata expires separately from chat history. Upgrade all community API
instances before authorizing moderation, and do not roll back code that no
longer honors the moderation visibility flag.

### Native early access and alpha previews

Community mentions is the first implemented candidate. With no explicit
`native_release_stages` row it follows its stable rollout; no existing room
feature is silently switched off. After authorized schema rollout, an
operator can explicitly stage the `community-mentions` candidate:
`early` admits current Pro, Elite and Legacy members; `alpha` admits Elite
and Legacy only. Both require signed opt-in inside Account → Feature previews.
Use `stable` for general availability or `off` to stop serving and recording
mentions without changing ordinary community chat or reports.

Stage revisions are advanced by the database on mode changes. Enrollment
belongs to the precise stage revision and does not carry over to a later
cohort. Lease expiry, tier loss, opt-out and operator stop withdraw preview
data from the native surfaces; the existing room and block rules still apply.
This does not enable notifications. Do not move an established stable feature
into a paid preview without a product decision and coordinated rollout.

### Invitation-only Legacy membership

Legacy is never offered as a paid SKU. After the approved schema rollout, the
operator may provision one pending `native_legacy_invitations` row for an
approved account, with a fresh cryptographic 32-character identifier, an
internal authorization reference, and a bounded expiry. Mark an expired
pending invitation revoked before replacing it. Do not provision invitations
or enable claims on the store-review service.

Only enable `ANUXEVE_LEGACY_INVITATIONS_ON=1` after the approved operator is
ready. Native Account settings only show the signed-in account's pending
invitation. Acceptance creates the lifetime invitation-backed grant in the
same transaction, once; it does not cancel a prior subscription. Declining
does not create a grant. To rescind an accepted Legacy grant, revoke the
matching invitation-backed grant as well as its invitation in one
authorized operator transaction; replay never reactivates it.

### Elite voice headroom

The native voice profile is disabled unless `ANUXEVE_ELITE_VOICE_PROFILE_ON=1`.
Before rollout, establish device evidence for the actual supported RTC
frameworks, microphone and handset routes, and receiver interoperability.
The voice policy never rewrites SDP or chooses another codec. It reads the
selected outgoing Opus stream and peer receive limits, then raises only the
eligible local encoder's ceiling (40–48 kbps) while measured link headroom,
the current signed membership lease, and the native adaptive packet API allow.
The existing bitrate is not lowered or overridden if another component has
already set a ceiling. Bluetooth/narrowband routes, low power, constrained or
metered paths, elevated round-trip time, larger meshes, uncertainty, and
unsupported SDKs retain the ordinary path. Leaving the eligible conditions
restores the original encoder settings; microphone, playback and consent are
unchanged throughout. This is not a promise of delivered bitrate or audio
fidelity. No provider or schema changes are needed for this runtime flag.


### Redacted membership preflight

Before enabling checkout, the operator can invoke the existing service with
the `membership-readiness` argument in the intended deployment environment.
Leave `ANUXEVE_NATIVE_BILLING_ENABLED` off. The command exits without starting
the service, opening store connections, enabling a flag, or writing to the
database. It uses a short read-only PostgreSQL transaction for schema and
environment-marker checks, then validates the configured local catalog and
credential mounts through the same parser used at startup. Output contains
named blockers, store/tier booleans, and the public-policy fingerprint (when
available), never account or product IDs, paths, tokens, or keys. A missing
or mismatched checkout approval is reported separately from provider
configuration. The command does not set the approval itself.

For production it expects Pro and Elite on both native storefronts. In isolated
review it expects Apple only. A successful local result is **not** permission
to launch: confirm approval and sale status for the exact store products,
approved customer disclosures, provider notice delivery, and device evidence.
Keep preview cohorts, Legacy operations, and voice options off until their
separate prerequisites are approved.

### Existing membership on another store

The production catalog withholds new purchase and plan-change offers when
the same Anuxeve account has an active, previously verified paid period from
the other store. This uses the store's period end, not the shorter in-app
benefit lease. Superseded purchase records do not block checkout.
Restore still uses the current store's catalog and verification; it cannot
move billing between providers. Apps re-read the catalog immediately
before opening the store payment sheet. They name the original store
without disclosing transaction identifiers.

This is a duplicate-purchase safeguard, not a cross-store transaction lock:
an as-yet-unverified purchase or an already opened payment sheet cannot be
seen or cancelled by the catalog. Existing paid purchases must still be
reconciled normally; never reject their verification because of an overlap.
The isolated Apple review catalog cannot read production subscription state.
