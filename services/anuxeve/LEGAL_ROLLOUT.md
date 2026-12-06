# Approved policy release

The Go gateway serves `/legal`, `/legal/terms` and `/legal/privacy` without
requiring an account. Android and iOS link to the same index from onboarding
and About. Optional documents use `/legal/community` and `/legal/subscriptions`.
The app does not claim that opening a document constitutes acceptance.

The default is no published policies. An authorized operator must first obtain
owner/legal approval for the exact text, approved effective date, and the
public HTTPS gateway address. During a separately authorized rollout, mount
the approved release file and set both `ANUXEVE_APPROVED_POLICY_FILE` and
`ANUXEVE_APPROVED_POLICY_SHA256`. The latter must come from the exact file
recorded at approval, including its whitespace and all metadata. Do not
derive a replacement approval digest from a file found on the running
server. An absent or mismatched pin leaves public legal routes and new
checkout closed. The file is not sourced from a repository draft or obtained
from a URL.

Run `policy-readiness` in the intended environment to check the pin, the
manifest and the document set without starting the service or publishing
anything. It reports whether approved public documents and checkout policy
documents are locally available. The full-set verdict also checks Community
Guidelines and Subscription Terms. A correctly pinned future-dated release
can pass the manifest checks, but reports `policy_release_effective_date_pending`
and exits nonzero. Public and checkout readiness stay false until the approved
UTC date. The command prints no bodies, future dates, or approval references.
The gateway only loads a release at startup, so staging a future package is
not automatic publication. A local pass is not a legal review, a checkout
approval, or a rollout decision.

For an authorized rollout, compare the currently effective fingerprint reported
by `policy-readiness` with a body-free `HEAD` request on the approved gateway.
Successful policy pages return `X-Anuxeve-Policy-Scope` (`release` or
`checkout`) and `X-Anuxeve-Policy-Version`, which can be compared with
`publicPolicyVersion` or `checkoutPolicyVersion` respectively. These are
public document fingerprints, not the private approval reference or manifest
pin. Unknown, stale, and unavailable documents return no version header.
This comparison confirms what a gateway serves, not user acceptance.

The release JSON has `state` (exactly `approved`), `revision` (unique release
identifier), `effectiveDate` (UTC date in YYYY-MM-DD), `approvalRef` (private
approval record identifier), and `documents`. Each entry in `documents` is
keyed by its route name and has `body` (plain UTF-8 text) and `sha256` (lowercase
SHA-256 of the exact decoded UTF-8 body). Both `terms` and `privacy` are
required. Only `community` and `subscriptions` are additionally accepted.
Upload only a completed reviewed release, not a template. Dates in the future,
incorrect digests, unknown fields, and nonapproved states fail closed.
Internal approval references are never served. A reference is the operator's
attestation, not independent verification of approval.

Keep release history and ownership evidence privately. All gateway instances
must receive the same release before store metadata uses the URLs. These paths
are not a substitute for consent, store disclosures or an approved legal review.
Do not activate paid checkout until the approved subscription terms and
corresponding store requirements are in place.

References: [Apple App Review Guidelines](https://developer.apple.com/app-store/review/guidelines/),
[Apple subscription disclosures](https://developer.apple.com/app-store/subscriptions/),
and [Google Play User Data policy](https://support.google.com/googleplay/android-developer/answer/10144311).

New native checkout and plan changes require a current approved release that
contains Terms of Use, Privacy Policy and Subscription Terms, plus a
separate operator checkout approval for that exact policy fingerprint.
Replacing any of the three documents or changing the release date/revision
closes new checkout until that fingerprint is approved for the deployment.
Immediately
before opening the store sheet, the native app re-reads the signed checkout
catalog and compares the policy fingerprint, account binding and offers with
what it displayed. The fingerprint covers the three exact document digests
and release date/revision. It is not a claim that the customer accepted a policy.

If subscription text is missing, updated apps can still load a restore-only
catalog and submit existing store purchases for verification. This gate does
not stop provider reconciliation, renewals or claims. An older app asking the
ordinary catalog receives no offers when the gate is closed, so it may need a
native update to access restore. Rollout of approved legal text and store
checkout remains separately controlled by the operator.

## Account-deletion request intake

Android and iOS expose the request and its signed status under Account
Security. Submission asks for the current password and explicit confirmation
and is bound to the original authenticated gateway. The server checks the
password, session, and password version before accepting a receipt. There is
one pending receipt per owner, across devices and retries. Reopening settings
checks status without resending. The response contains the owner's request
metadata only, not the password or session secret.

`ANUXEVE_ACCOUNT_DELETION_INTAKE` defaults to off. Keep it off until the
processing workflow and support ownership are approved. Reading an existing
receipt stays available when new intake is disabled. The intake table has no
purge worker or store subscription cancellation. A receipt is
not evidence of erasure. Do not list this flow as a live deletion capability
or include it as an approved privacy statement while those gaps remain.

Before rollout, agree on shared-message and group ownership treatment;
statutory holds, billing records and backups; blob and derived-data erasure;
session, signing, and notification revocation; and completion communication.
Use only the approved instructions for the operational flow.


### Request access outside the app

The same Go gateway serves a lightweight form at `/legal/account-deletion`.
The form is disabled unless intake is enabled and
`ANUXEVE_ACCOUNT_DELETION_PUBLIC_ORIGIN` exactly matches the canonical HTTPS
origin (lowercase host, no trailing slash, path, query or fragment). Preserve
the public Host header at the terminating reverse proxy. Route only on the
approved origin and use HTTPS end to end or a trusted private proxy hop.
Never log request bodies, credentials, cookies, or form tokens.

This route issues no account sign-in session, sends no email and performs no
erasure. It uses a short-lived, host-bound secure cookie plus the exact form
token and origin to verify that the account owner confirmed on the site. It
applies the same per-email attempt budget as sign-in and a separate aggregate
limit. Unknown email and wrong password produce the same denial. The password
and email association are checked again under lock before accepting the
same private owner-scoped receipt used by Android and iOS.

Link this HTTPS page in store metadata only after authorized deployment, a
working erasure process, and an approved recovery or support route for users
who no longer know their sign-in password. The page itself cannot finish
erasure, cancel store billing, or erase copies someone already received.

### Account content processing (not enabled)

For the approved product behavior, the account's profile photo and authored
message payloads should be erased; other people's messages must be preserved.
There is a private, bounded processing primitive for the avatar and eligible
direct and group messages. A pending receipt cannot invoke it: the matching
request must enter authorized processing, with sessions already revoked
and deferred sends cancelled. No HTTP endpoint, service worker, operator
command, or configuration switch starts this processing.

The avatar path and personal image bytes are retired together, preserving a
different cover and shared group photos. Eligible message rows keep only the
existing deleted-message marker and structural identity; message media,
poll text, rich payload, one-use media grants and queued alerts are removed.
Mask linkage is preserved so an existing anonymous marker cannot expose the
author. Ordinary deletion still retires the thread. An account erasure can
instead redact its root in place only with the same processing receipt and
a separate, request-specific preservation review. The worker locks the room
and exact authored row, requires the author's own replies to have been
scrubbed first, and leaves the other authors' rows and payloads intact.
No intake route writes that review. The database independently rejects
unreviewed or malformed marker transitions. Do not mark this stage complete
if deferred messages remain.

The native thread page and bounded history window now support a read-only
`retainedThread=1` request. A marked root must already be scrubbed, be
unexpired, and have at least one surviving reply by another author. A
live, unscrubbed reply by the root author prevents use of this contract.
The parent is represented as a deleted-message marker with
`retainedThread: true`; ordinary deletion, older clients and all existing
write and attachment permissions are unchanged. Retained-thread page
cursors cannot be reused as ordinary thread cursors. Android and iOS
discover surviving replies through signed counts and open a fresh, uncached
view without composer actions. Ordinary photos have a separate opt-in
read and digest receipt for the exact other-author reply, room, and erased
root. Both apps use the protected connection and renew permission before
displaying, without an offline fallback. Generic uploads, root media,
view-once media, and other attachment lanes are unchanged. Plain text and
CSV have an in-app preview and voice has foreground-only playback using the
same scoped bytes and renewable access checks. Neither exports a file or
falls back to cached bytes. Private PDF previews read at most 4 MiB and
100 pages, rasterize one page at a time, and renew the exact room/reply
receipt before displaying it. Android 9 and later use an isolated renderer
with an unlinked input descriptor and fixed-size raster IPC. iOS draws pages
from memory with Core Graphics. Neither opens links, exports a document, or
keeps a reusable file. Archive and generic binary previews remain closed.
Do not approve retention for live use until the remaining attachment types
have matching access contracts and the authorization, lifecycle, and rollout
conditions are satisfied. No account or room is removed by this primitive.

The private isolation primitive requires separate processing review. It
revokes sessions, cancels queued sends, clears pending password resets,
and marks processing in a single account-locked transaction. Sign-in,
password reset and scheduled delivery check the phase; PostgreSQL also
rejects new live sessions, pending schedules and authored message inserts
in that phase. A request by itself does not restrict sign-in or sending.

Full erasure still needs the authorized coordinator that invokes this
primitive, fencing for remaining in-flight/background mutations, coverage
for public and community messages and moderation records, derivative copies
and backups, and an approved retention and completion process.


### Read-only residual inventory

The private `account-erasure-inventory` service command runs only the
inventory, not the server or any deletion worker. Use a dedicated
least-privilege database connection through
`ANUXEVE_ERASURE_AUDIT_DATABASE_URL`. Supply one JSON object on standard input
with exactly `ownerId` and `operationId` from the reviewed request; do not put
them or database credentials on the command line. The command matches an
existing processing review before reading any categories. It exits nonzero
if the scope or consistent read-only snapshot could not be confirmed.

The output only names categories observed and still present, and whether
structural retained-thread markers exist. It prints no record identifiers,
contents or counts. Billing, support and moderation observations are review
items, not authorization to delete records. An empty presence list does
not certify erasure, backups, retention, the absence of third-party copies
or the absence of later writes.


### Public posts and Stories (not enabled)

This bounded, internal phase requires a separate publication-cleanup review
on the exact, already isolated processing request. It hides and strips
unreported posts while preserving their send identities. A post referenced
by a report is hidden from the public feed but not stripped or dropped.
The report path and moderation records are not rewritten. An account-level
report whose supporting media is not known also defers Stories and upload
scrubbing in this phase; it does not extend their ordinary expiry.

Eligible Stories use the existing expiry boundary, neutralize captions and
style metadata, and remove only the owned Story's media and its owned draft
bytes. Other authors' Stories, room messages, and report evidence are not
removed. New public posts, Stories and draft uploads are blocked while
processing. Held records and any remaining data still require disposition;
nothing invokes this phase from intake or from a running worker.

### Profile media and visibility (not enabled)

The profile phase requires a separate cleanup review of the exact isolated
request. It turns off discovery, boosts, visible activity, and active
profile media publication. When no account-level moderation review remains,
it removes the owner's avatar, cover, About text, voice bio, soundtrack,
track link, and their exact profile receipts. Image and profile-receipt
deletions are bounded batches. Shared group photos, identity rows,
membership and billing evidence, and other people's content are unchanged.

A moderation hold still withdraws discovery and activity, but preserves
profile content and its receipts, including the older avatar-only path.
PostgreSQL rejects profile media and discovery changes that could republish
an isolated account. Nothing activates this phase from intake or a worker.

### Resumable coordination (not enabled)

The private coordinator advances one bounded step for one reviewed request
at a time. After isolation it rotates eligible chat, public-content,
profile, and private-workspace batches, respecting their separate reviews.
It records whether each phase drained, made progress, or left data that
needs review. One database lease binds the checkpoint to the exact
operation and phase. If a worker disappears before recording a result, a
future authorized call can reassess the same idempotent phase after expiry.
A stale or mismatched lease cannot report progress.

A blocked phase does not stop other independently reviewed work, but
revisiting it requires an explicit call after the blocker changes.
Reaching the local phase boundary means **retention review needed**, not
deletion complete. This coordinator does not remove the account identity,
dispose of retained evidence or backups, or issue a completion receipt.
There is no public route, operator command, or scheduled job invoking it.


### Private workspace data (not enabled)

The separate workspace phase requires approval for the already isolated
request. It clears only the owner's composer drafts, saved-message
references, personal reminders and Hub tasks, and their owner-scoped
operation receipts. Batches are capped per category and preserve the
referenced chat messages, room, shared work, and other users' saves or
reminders. A moderation hold defers cleanup. The server checks for remaining
rows in every category before recording that the phase drained.

PostgreSQL blocks new writes to these categories once approved processing
has begun, while allowing existing reminders to be safely cancelled. This
does not erase old copies on offline devices or in backups, and it does
not mark the deletion request complete.

### Device copies of protected room attachments

New temporary document and voice downloads on Android and iOS use an
app-private directory bound to the exact account, gateway and credential.
On confirmed credential retirement, the app blocks further copies in that
scope, detaches the directory from its live name and removes it. Local
sign-out also retires its temporary copies. Lost connectivity alone is
not confirmation of retirement. Neither the drafts database nor copies
explicitly shared outside the app are part of this cleanup. Old files
created before scope binding are not attributed to an account by guessing.

Public document links from the index carry a non-secret fingerprint of the
visible release. The membership links on Android and iOS carry the separate
checkout policy fingerprint from the reviewed catalog and expose only the
three checkout documents. A missing or changed release at the receiving
gateway does not silently substitute new text for either scoped URL.
Unscoped links for onboarding, About and store metadata still show the
latest available approved release. Roll out gateway support before scoped
membership links are used across a mixed server fleet.
