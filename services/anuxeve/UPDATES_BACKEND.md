# Updates API (backend only)

The API is separate from Stories and does not change the navigation or client UI. It is off by default. Set `ANUXEVE_UPDATES_ENABLED=true` only after the additive schema is present and the environment is approved for rollout. If the schema predicate or required tables are unavailable, the routes remain off and all unrelated APIs start normally.

Base path: `/api/v2/updates`. All endpoints require the current Anuxeve bearer session. Responses are private and not cacheable by intermediaries. A client must not keep Connections-only content for offline reading, because access may change while it is disconnected.

| Method and suffix | Contract |
| --- | --- |
| GET /feed?mode=following | Newest visible posts from followed authors plus the signed-in author. Pass back `nextBefore` as `before`. |
| GET /feed/freshness?head=POST | Count newer, currently visible Following posts without moving the feed. `count` caps at 99 and `hasMore` indicates additional posts. Pass the first post of the last loaded Following page; omit `head` only after an empty feed. A missing or no-longer-eligible head returns 404. This does not change or rank a feed. |
| GET /feed?mode=for-you | Start a fresh ranked snapshot by omitting the cursor. Continue with `snapshot` and `after=nextAfter`. Expired snapshots return 404; restart explicitly. |
| GET /feed?mode=saved | Private saved items; the same chronological cursor as Following. Visibility is checked again. |
| GET /topics | Available interest category IDs and labels. |
| GET /authors/{author}/posts | Author's chronological `posts` (default), `replies`, or authored `media` via `kind`. Pass `nextBefore` back as `before` for the same author and kind. |
| GET, PUT /interests | Read or replace the current account's category IDs. PUT accepts `{"topics":["music"]}` and invalidates existing ranked snapshots. |
| GET, PUT /preferences | Set explicit language tags and whether activity affects recommendations. Accepts `{"languages":["en","bn"],"learnFromActivity":false,"resetLearning":true}`. Reset does not remove saved posts, Nods, or exact hides. |
| GET /following, /mutes | The signed-in account's own relationship settings. Pass `nextAfter` as `after`. Unavailable targets retain only the ID needed to undo the setting; withheld profile metadata is null. |
| PUT /following/{peer}, /mutes/{peer} | Set the named relationship with `{"enabled":true}` or `false`. Follows do not grant Connections access. Creating a mute requires a currently visible target; an existing mute is still retryable or removable after access changes. |
| GET, PUT /draft | GET returns the draft, revision, and `unavailableMediaIds` for its attachments that are no longer staged for this account. It does not change the draft or revision. PUT takes `expectedRevision` and a draft, or null to discard. A stale writer receives 409. |
| POST /media | JPEG, PNG, or MP4 request body (10 MiB max), with `Content-Type` and `Idempotency-Key`. Stage and return a media ID. An exact available retry returns the existing ID without decoding the upload again; it is still request-limited. New JPEG uploads apply the primary [Exif orientation](https://www.cipa.jp/std/documents/e/CIPA_DC-X008-Translation-2016-E.pdf#page=40) before re-encoding and strip the input metadata. Missing or invalid orientation leaves the decoded pixels unchanged. Unpublished uploads expire after one day. |
| GET /media/{id} | Owner preview for unpublished media; otherwise a fresh visibility decision on the attached post. Ranges are supported for video GETs. HEAD uses the same visibility rules and returns metadata without fetching attachment bytes ([HTTP semantics](https://www.rfc-editor.org/rfc/rfc9110.html#name-head)). Use `variant=poster` for the generated thumbnail. |
| POST /media/metadata | Read presentation metadata for one to 24 distinct attachment IDs in `{"mediaIds":[...]}`. Only currently readable IDs are returned, in request order; unavailable IDs are omitted. Each item reports MIME, byte length and poster availability. Image dimensions come from a bounded stored header; video dimensions describe the poster when available, not the encoded video. No binary payload, feed event, or draft change. |
| POST /posts | `clientId`, explicit `audience` (public or connections), `kind` (post, reply, quote, repost), `body`, optional `media` items with `id` and `description`, optional category `topics` and `language` tag. `parentId` for a reply, `originalId` for quote/repost. A matching `draftRevision` clears the draft on commit. |
| GET, DELETE /posts/{id} | Read if visible; or author-only deletion. Deletion scrubs text, attached media, language and topics, and withdraws the post from projections. References to the deleted post remain unavailable rather than being reassigned. |
| GET, PUT /posts/{id}/text | Current visible text and edit revision; author-only revisioned text replacement where enabled. |
| PUT /posts/{id}/restrict | Author can narrow the audience to Connections. It never widens a post. |
| GET /posts/{id}/replies | Visible direct replies, newest first, with a chronological cursor. |
| PUT /posts/{id}/signals/{signal} | Set a private Nod, save, hide, or not-interested flag. Body is `{"enabled":true}` or `false`. No public Nod totals. |
| POST /posts/{id}/report | Submit a bounded report with `reason` and optional `details`. Exact retries acknowledge the original report, even if the post is no longer visible. Use the existing account-report and block APIs for actions against authors. |
| GET /posts/{carrier}/followed-replies/{reply} | Pass `surface=following`, `surface=saved`, or `surface=for-you` plus its exact `snapshot`. Open the exact followed author’s eligible reply, including its full text and media references. A repost points into its original’s discussion; a quote has its own. Carrier, root, child and follow are rechecked together. Following rechecks its carrier relationship, Saved requires the retained save, and For You requires current membership in the same unexpired, permitted ranking snapshot. Newer comments cannot replace the selected one. No new measurement or feed page. |
| GET, PUT /posts/{root}/discussion/{reply}/saved | Private discussion library control. PUT accepts `{"enabled":true|false}`; both IDs must match the actual reply relation. Saving requires current discussion visibility, writes a private non-learning bookmark and no ranked outcome. Removal can clear the caller’s existing bookmark after access is lost, but returns no content. GET returns a current parent excerpt and that exact reply only if the caller still has it saved and both rows meet the ordinary discussion rules. |
| GET /posts/{id}/report | Read the caller's own receipt while retained. Only receipt status and timestamps are returned; `reviewed` does not imply a particular moderation action. |
| POST /reports/history | Read-only, no-store list of the signed-in reporter’s retained receipts, including reported replies. Send `{}` to start; for older results send `{"cursor":"<next>","afterPostId":"<last returned postId>"}` in the body. Up to 30 per page. Only the caller’s post references, submission/review times, and receipt states are returned; there is no content, reason, staff or outcome lookup. Each continuation binds the caller, cutoff, and last returned receipt for 15 minutes. It carries no global report sequence. Requires the owner/time index in schema source; an unapplied index yields 503, not an unindexed scan or empty history. Does not require author appeals, add records or change retention. |

## Author text changes (backend only)

The additive schema enables a private non-cacheable text and revision read
for viewers who can see the post. Enable author writes with
`ANUXEVE_UPDATES_EDITING_ENABLED=true`. A write takes
`{"expectedRevision":0,"body":"Corrected text"}` and rejects stale revisions.
Instead of or alongside `body`, authors can pass `mediaDescriptions` with up to eight distinct `id` and `description` entries belonging to the same post. An empty description explicitly clears it; omitted attachments retain their descriptions. The regular post read returns the updated descriptions. A description change advances the same revision and obeys the same moderation and visibility checks, with no file changes.
It cannot change audience, authorship, refs, attachment bytes, publish
timestamp, or the original publish retry key. A held or deleted post, a
straight repost, or an update with an unresolved report cannot be edited.
A no-op at the current revision does not produce a new revision. The
existing index trigger withdraws the old text from discovery and queues
fresh indexing under the same transaction. Previous text is not retained
by this feature. Revision reads remain available if author writes are
later disabled.

## Direct social activity (backend only)

`ANUXEVE_UPDATES_ACTIVITY_ENABLED=true` enables the private activity API and
new entries after the additive schema is present. Publishing a visible
reply, quote or repost stores at most one reference for the affected
post's author in the same transaction. It does not notify the author of
their own actions, expose Nods or saves, send push, or backfill old posts.

- `GET /activity?unread=true&before=CURSOR`: chronological activity addressed
  to the current account. Both query parameters are optional. Reuse
  `nextBefore` with the same filters. Entries contain IDs, kind, actor,
  timestamp, and read state, not post text or attachment bytes.
- `PUT /activity/{eventId}/read`: set that entry as read idempotently.
  Fetching a page does not mark it read or count as feed exposure.

- `GET /activity/unread`: returns `count` capped at 99 and `hasMore` when more than 99 eligible events are unread. Hidden or expired events do not affect the count.
- `PUT /activity/read`: provide `{"eventIds":[...]}` with one to 30 distinct IDs already shown to the client. Returns `readEventIds` for current visible events addressed to the caller. Unavailable IDs are omitted; retries keep the first read timestamp and never acknowledge later arrivals.

Each read and acknowledgement rechecks the referenced posts, account
privacy, current blocks, and hold/deletion state. No event is served after
30 days. Bounded cleanup runs while Updates maintenance is enabled even if
this feature is subsequently switched off. Account erasure also removes
received and authored activity in bounded batches, including references
to retained post tombstones. No interaction is visible to an account
that was not its recipient.

Account erasure also drains staged and published uploads owned by the account, including attachments left on older deleted placeholders. It removes originals and posters in bounded batches and does not treat locked attachment rows as erased. Other authors’ uploads are not selected. Post cleanup removes leftover assigned language and topics from older placeholders while preserving moderation records and references.

Account erasure also scans for remaining appeal statements on the account's own posts, including older deleted placeholders. The sweep is bounded, runs even when appeals are off, and does not close cases belonging to other authors or remove staff decision records.

### Optional case attachment review

This operator-host capability is not part of the normal schema migration or app API. Apply `optional/updates_moderation_media.sql` only after operational approval, after the base schema in the `public` schema is current, using a trusted deployment owner. First provision the NOLOGIN role `anuxeve_updates_media_reviewer`; grant membership only to individually authenticated operator accounts, never the app or pooled/shared reviewer logins. Reviewers need only execute permission on the guarded function, not table grants, ownership, or elevated roles. The audit table is readable only by deployment owners or separately authorized auditors.

- `updates-moderation list-media report|appeal POST CASE_VERSION` lists direct attachments for an exact pending report or active pending appeal. Use the report's `version` from inspection or the appeal's `holdVersion`. It returns no file bytes.
- `updates-moderation export-media report|appeal POST CASE_VERSION MEDIA original|poster OUTPUT "reason"` writes one attachment to a new mode-0600 file in a private reviewer directory. Nothing is overwritten or streamed to standard output. Use a short case reason without personal details. Poster succeeds only when present.
- The database records the authenticated login, case, attachment, variant and reason before a separate transaction can disclose bytes. The same login may redeem the exact authorization for at most one minute, with current case and erasure checks each time. An authorization cannot be redeemed inside the transaction that issued it; redemption checks [PostgreSQL transaction status](https://www.postgresql.org/docs/16/functions-info.html). Removing the attachment cascades to its authorization records. Exported local copies must follow approved moderator retention and deletion rules; don't forward them.
- This does not alter normal audience, hold, block, or deletion behavior. No reviewer roles or tool access are activated by the application.

## Ranking and visibility

For You blends followed authors, explicit and behavior-derived categories, and recent public posts. It ranks by freshness, topic match and follow affinity, reduces repetition by author, and never uses raw global engagement counts as a proxy for relevance. Signals age out of affinity calculation; suppressed posts and muted authors are checked at read time. Following does not use this ranking. A ranked snapshot stores IDs only. A later page independently checks the current audience and does not return a quote's protected original excerpt or a repost whose original is no longer visible.

Following and Saved can resume around a post with `GET /feed?mode=following&anchor=POST` (or `mode=saved`). Do not combine an anchor with a page cursor. The result contains the eligible anchor, up to 10 eligible newer items and up to 19 older items in normal chronological order. `anchorIndex` is zero-based; use `nextBefore` to continue older. A missing or now-ineligible anchor returns the same 404, and clients can then request their previous chronological cursor or explicitly refresh the feed. The backend never makes a previously visible anchor visible again merely to restore scroll position.

For You can resume within an existing ranked snapshot with `GET /feed?mode=for-you&snapshot=SNAPSHOT&anchor=POST`. Do not send `before` or `after` with an anchor. The same valid snapshot returns the anchor, up to 10 preceding visible items and up to 19 following visible items in the original ranked order. `anchorIndex` is zero-based; use `nextAfter` to continue. A missing or ineligible anchor, expired snapshot, or previous preference revision returns the same 404. The request does not rerank, extend snapshot lifetime, or issue impression slots. The client should recover its previous cursor or explicitly refresh if the anchor is unavailable.

Visible authors in Updates carry the current display name, canonical avatar reference when present, and fallback color. The avatar reference uses the existing authenticated profile-media path, not an Updates copy. Missing avatar references are null. The same author summary is returned by a visible direct author timeline even when it contains no posts. Unavailable posts, original references and accounts do not disclose an author summary.

A feed item can include at most one visible direct reply by a followed author. Its preview carries a bounded text snippet, an explicit truncation marker and its own attachment count, so a photo-only reply is not mistaken for an empty reply. It never embeds reply media IDs or bytes. Muted authors and hidden replies are still excluded, and opening the reply requires a fresh ordinary post read.

Direct author timelines are chronological and reuse the post, ancestor,
reference, and media visibility rules. Unavailable authors have the same
404 for missing, blocked, deleted, and private accounts without accepted
access. A timeline includes only the viewer's own following/mute state for
that author. Exact hides apply; mute does not prevent intentional browsing.
The media view shows only attachments posted by that author, not reposted
media. This request does not record feed impressions or change recommendations.

A signed-in viewer can read the author's Connections posts only through an accepted connection; follows and engagement confer no permission. Public posts from private accounts are likewise limited to accepted connections. Two-way blocks apply both when reading a post and at its reference/attachment boundaries. The same policy filters a followed person's inline reply. The database source of truth for these decisions is shared with the existing Anuxeve account and connection tables.

Public references behind this architecture: [X For You source](https://github.com/xai-org/x-algorithm) and [LinkedIn Feed engineering](https://www.linkedin.com/blog/engineering/feed/engineering-the-next-generation-of-linkedins-feed). This implementation is Anuxeve-specific deterministic ranking, not a reproduction of their models.

## Release gaps

Report intake and author appeals use durable queues but do not substitute for staffing or proactive screening. MP4 uploads require ffmpeg/ffprobe (included in the container), are limited to 45 seconds, and are normalized into a bounded H.264 MP4 with a generated authenticated poster. Adaptive streaming renditions are not part of this initial media tier. Client integration and production rollout are separate. Keep the flag off until the operational and review paths are ready.

Updates retention runs separately from account, message, and call maintenance. Slow or unavailable cleanup for one table does not stop other retention steps. The worker uses bounded batches and separate deadlines and logs only the step name on failure. Feed snapshot expiration remains on its dedicated sweep. These workers run only when the Updates backend is enabled; this does not enable any optional feature or establish a deletion deadline.

## Schema status

On an approved operator host and role, `updates-schema-status` runs only catalog checks and emits readiness booleans. The base result uses the same required columns, functions, and normal-write trigger check as service startup. An optional false result means its prerequisites could not be confirmed. This command does not read account or post rows, start workers, enable flags, check individual reviewer grants, or establish launch readiness.

## Operator review

On an authorized operator host (not over an app HTTP request), use the backend binary with its approved database role:

- `updates-moderation pending [cursor]`: up to 50 posts with open reports, oldest pending report first. A deleted post is explicitly marked; a moderator may review its reports but cannot hold or restore that post. Pass back `next` as a single quoted argument. Old post-ID cursors retain their previous sort order until that scan ends. This is a live queue; start at the beginning to pick up intervening changes.
- `updates-moderation inspect POST`: see the reported text and up to 50 pending reports, oldest first, with their reasons and versions. Recent reviewed reports are shown separately for context and are never included in the decision. If `hasMorePending` is true, inspect again after deciding the current batch.
- `updates-moderation decide POST DECISION_VERSION hold|restore|dismiss OPERATOR "reason"`: pass the exact `decisionVersion` from inspection. Report changes, text edits, or intervening decisions invalidate the inspected version. Holding a post withdraws it and its media, replies, and reference previews on the next read. Hold and dismiss close only the exact inspected pending batch; the result reports how many were closed. Restore changes the hold without closing pending reports. It never restores deleted posts and still checks current audience. An accepted appeal likewise releases only the hold.

Restrict this command to reviewed operators with the minimum database permissions and private logs. This command provides human review actions; automated safety screening and operator staffing are separate rollout dependencies.

### Author appeals (optional; Android and iOS owner flows available in source)

Opt in with `ANUXEVE_UPDATES_APPEALS_ENABLED=true` after the additive schema,
operator staffing and private review access are ready. An older database
leaves the appeal routes unavailable without disabling Updates.

- `GET /moderation?before=CURSOR`: current holds on the requesting author's
  posts only. Use the opaque `nextBefore` value from the response.
- Native `GET /moderation?receipt=1&scope=active|submitted&cursor=…` returns the owner, list scope, requested cursor and at most 30 content-free cases. Submitted includes prior applications on nondeleted updates; signed continuations bind scope and viewer for 15 minutes. Native exact reads/writes add `?receipt=1` and verify the owner, post and canonical hold together. No staff activation is implied.
- `GET /posts/{post}/appeal/{holdVersion}`: status of that specific case, even
  after restoration. Author only. No reported content, reporter details,
  staff identity, private report text, or internal review reasons are exposed.
- `PUT /posts/{post}/appeal/{holdVersion}` with `{"statement":"…"}`: file one
  appeal per current hold. Identical retries return the same case, including
  its latest status; a different statement for the case returns 409.
  There is no appeal for a deleted post or a case that is not the current hold.

The existing operator-only `updates-moderation` entry point adds
`pending-appeals [after-hold-version]`, `inspect-appeal HOLD_VERSION`, and
`decide-appeal HOLD_VERSION REPORT_VERSION accept|deny OPERATOR "reason"`.
Review the inspected statement and current report version. Decisions serialize
against post changes and reject a superseded hold or changed reports. Accept
releases only the moderation hold, not audience, blocking, or parent/repost
checks, and records the restoration in the review audit. Deny leaves the hold
in place. A pending appeal must be resolved explicitly rather than restored
via the ordinary operator action. Fallback database-side closure handles an
external hold release. Post or account deletion removes the appeal statement.
No push, UI, automatic moderation, or deployment is enabled by this change.

## Recommendation engine v2

For You is assembled from independent viewer-followed, topic, emerging-author, recent-public, lexical, and optional semantic sources. Sources filter ineligible items before spending their budgets; topics get individual limits before cross-topic deduplication. All sources blend by stable post ID. The final slate collapses straight reposts of an already selected original and long exact normalized copies; it penalizes author/topic repetition and reserves up to two competitive fresh-creator opportunities per 30 positions. Following remains chronological. Access changes filter already-issued pages without changing the position of surviving posts; loading a new snapshot refills from current eligible sources.

The public discovery corpus contains only text and author media descriptions from eligible public posts. Narrowing audience, holding/deleting the post, or making the author private withdraws its index entry transactionally. Every candidate must still pass the caller's current visibility policy. The bounded repair worker fills missing public documents, including older posts published before this schema. Lexical retrieval uses category aliases in Bangla and English and works without a model. Captionless media remains discoverable via the non-text sources.

For optional multilingual discovery, provision an approved pinned 384-dimensional multilingual E5-small safetensors checkpoint in an offline local directory. Run `embedder/server.py` with `ANUXEVE_EMBED_MODEL_PATH` and a revision-specific `ANUXEVE_UPDATES_EMBED_MODEL`. In the backend set the same revision and `ANUXEVE_UPDATES_EMBED_URL=http://127.0.0.1:8171/embed`. Keep both on the same trusted network namespace; the helper listens only on loopback, does not log text, and cannot fetch model files. Use an isolated process with no outbound network or production DB credentials. See the [model card](https://huggingface.co/intfloat/multilingual-e5-small).

Embedding inference is outside the feed request. Results are written only if the same document still exists and still has the same text. Semantic selection reads a bounded eligible recent pool, uses explicit categories and enabled recent positive actions, and falls back to the other sources if the scorer is unavailable or times out. No remote vendor gets feed text. This is a bounded cosine baseline; a large corpus will need an indexed nearest-neighbor implementation selected on measured recall/latency.

## Independent ranking surfaces and measurement

- `GET /search?q=phrase`: public-only query relevance, then recency for ties; use `cursor=next` with the same phrase. Private and blocked content is never included. This endpoint uses the public lexical index, not the For You interest score.
- `POST /trends/review`: native report of rising public categories and their actual recent tagged originals. Use a fresh UUID `requestId`, optional explicit `language` (primary-language match, blank for all), optional `topic`, and either `cursor` for the next 30 posts or `openId` for a fresh exact read. The 15-minute continuation binds viewer, request, language, topic, and original cutoff, never access. Every read rechecks the five distinct-author threshold, audience and eligibility; if the topic drops out of the current list or a selected post no longer qualifies, the detail is unavailable. Results use the same up-to-3,000 recent public originals and six-hour vs prior-day scoring as the legacy GET. No author totals, new analytics, search records, location or preference edits. Uses the existing shared discovery concurrency, deadline and rate limits.
- `GET /trends?language=bn`: category-level rising activity, weighted by distinct eligible public authors in the last six hours relative to the preceding day. Require at least five authors; no raw counts, location inference, or private content. This does not claim open-web or arbitrary breaking-news topic detection.
- `GET /posts/{id}/replies?order=relevant`: eligible root-author replies and replies by followed authors first, chronology within each bucket. Pass `cursor=next`. Default `order=latest` stays chronological. This is a relevance baseline, not a trained reply model.
- In `PUT /preferences`, `recordFeedImpressions` is a separate opt-in (default false). Turning off learning also turns off recording. Opt-out and reset remove stored measurement history; account erasure also purges it. Data expires after 30 days.
- For You responses include signed `impressionClaims` only when this control is enabled. A client may submit `{snapshot, claims}` at `POST /feed/impressions` after the claimed items actually enter the viewport. Issuing a page is not a view. Receipts are account- and snapshot-bound, position-checked, deduplicated, and rejected or ignored after expiry or withdrawn access; a receipt is not proof of a human view. Explicit outcomes attach to the most recent eligible observation for that post within 30 minutes. Unseen items are not automatic negatives.
- Evaluate with `python tools/evaluate_updates_rank.py INPUT.jsonl --holdout-start ISO_UTC`. One pairing per request: `request_id`, `timestamp`, `language` (bn/en/mixed/other), `tenure` (new/established), `judgments` (post ID to human relevance rating 0–4), `authors` (post to canonical author ID), `forbidden` (IDs in privacy fixtures), and `baseline`/`candidate` objects with ordered `candidates`, `ranking`, and optional `server_ms`. Unjudged items get no credit; use the judgment-coverage metric to detect bias before comparing. The tool reports paired-set recall, top-10 relevance/coverage, author diversity, empty slots, forbidden exposures, and p95 for both systems and every available cohort. It refuses empty or pre-cutoff data and exits nonzero on any forbidden candidate or ranking exposure. It does not certify a promotion or generate fake labels.

### Small learned ranker and explicit promotion

- On a dedicated loopback PostgreSQL clone whose database name ends in `_rank_eval`, with `ANUXEVE_UPDATES_EVAL=isolated`, `updates-rank-capture EVALUATION_ACCOUNT_ID` produces ordered candidate IDs, chosen slate, canonical author IDs, bounded derived features, and elapsed time. It never emits post text or calls inference. Set `ANUXEVE_UPDATES_EVAL_SEMANTIC_MODEL` to compare using vectors already present in that clone. Use frozen, authorized evaluation content only, never customer production records.
- `python tools/train_updates_rank.py TRAINING.jsonl ARTIFACT.json --holdout-start ISO_UTC` fits separate helpful/unwanted heads. Input fields: `request_id`, `post_id`, `timestamp`, `featureVersion`, `features`, `source` (human judgment or opted-in impression), `actually_seen` if using impressions, and explicit Boolean labels `beneficial` and `unwanted`. Never label an unexposed candidate as unwanted. Require independent time-split judgments and sufficient positives and negatives; the command refuses undersized or post-cutoff training data. It writes a candidate artifact, not a release decision.
- The feature order in `updates-features-v1` is freshness, followed-source, semantic-source, lexical-source, language match, normalized topic affinity, and emerging-author candidate. Choose comparative holdout examples with adequate judging coverage rather than imputing all unknown posts as negatives.
- `ANUXEVE_UPDATES_RANK_MODEL` and `ANUXEVE_UPDATES_RANK_SHA256` activate a **separately approved** artifact. Missing files, bad digests, incompatible features, or malformed coefficients fall back to the deterministic engine. Rank revision travels with the snapshot. The model cannot change access or remove diversity rules. Approve only after cohort and latency review; the code ships no model trained on invented data.
- Notifications are not ranked by this engine. Graph clustering, a larger learned sequence model, and automatic video transcription are intentionally deferred. Materialize options only when there are data and evaluation wins to justify them.

### Recommendation-only spam screening

A bounded public-content check temporarily removes exact normalized, link-bearing campaigns from discovery when repeated across distinct author IDs in a short window. It applies before discovery-source limits and is rechecked on persisted For You pages and their measurement claims. It does not remove the post, automatically penalize an account, interfere with Following, or replace operator review. It is intentionally conservative and does not claim to detect every form of abuse.

## Retrieval and ranking v3

- **Source blending:** post candidates keep their relative order within each source. Weighted reciprocal-rank fusion rewards corroboration without letting a source dominate simply because it returned more items. For You remains separate from chronological Following.
- **Co-follow discovery:** enable the source with `ANUXEVE_UPDATES_GRAPH_ENABLED=true`. `sharePublicFollowsForDiscovery` is a separate preference, off by default. An account must be public to contribute and must explicitly re-enable it after going private. Only eligible public co-follow paths from at least three distinct contributors can propose an author. The source reads current consent and blocks every request, does not expose the supporting accounts or edges, dampens heavy hubs, and only retrieves eligible public posts. Already-issued pages can still contain the eligible public posts they had selected. This is bounded co-follow discovery, not Twitter's trained SimClusters. See [the published SimClusters paper](https://doi.org/10.1145/3394486.3403370).
- **Optional indexed semantics:** an authorized database operator may provision pgvector 0.8+ and apply `optional/updates_pgvector.sql` outside the normal schema transaction; then use `ANUXEVE_UPDATES_ANN_ENABLED=true`. A validated cosine index is required. No extension is installed by the Go service. Model version, public eligibility and viewer visibility are checked during retrieval, and again at delivery; ANN timeout or sparse results use the bounded exact semantic path. The index uses the same document rows, so privacy withdrawals remove its entries too. Recovery from an interrupted concurrent index creation may require an operator to rebuild the invalid index. See [pgvector's filtered ANN guidance](https://github.com/pgvector/pgvector#filtering).
- **Slate diversity and availability:** a small exact-vector comparison on the first two pages softly penalizes near-identical meaning among high-ranking public candidates; it never removes an item for similarity alone. Existing author, topic, and original-post rules still apply. A candidate-query timeout gets one bounded retry on a narrower chronological/followed pool with the same visibility checks. SQL/schema errors are not treated as timeouts. The snapshot identifies a fallback separately for measurement.
- **Ranker release controls:** configuring an approved model file and hash alone leaves it unserved. Supply `ANUXEVE_UPDATES_MODEL_ROLLOUT_ID` and an explicit `ANUXEVE_UPDATES_MODEL_BASIS_POINTS` (0–10000). The account remains in a stable cohort for the same rollout ID and secret. Zero returns new snapshots to baseline. Existing snapshots keep their order until expiry unless live permit enforcement is configured. Evaluation capture can compare the model directly in an isolated database.
- **Language evaluation:** use a specific supported language tag or `mixed` per case. Reports retain per-language and per-tenure slices; do not equate support for an input tag with demonstrated quality in that language. Maintain the 36-language acceptance inventory with the product team rather than silently replacing it with an English/Bangla benchmark.

## Index recovery and request overload

Lexical publication remains independent of inference. Each public discovery document change atomically enqueues an ID (no copied text) for at-least-once processing. Workers claim short leases using PostgreSQL `FOR UPDATE SKIP LOCKED` and commit before making the local inference call. A crashed worker's lease expires. Failed jobs have capped, jittered backoff; retries are isolated from new batches. Settlement checks the unexpired lease, exact source text, and active model in the database. Deleting or protecting the document cascades to the queue, and no worker can re-create it. A bounded persistent cursor repairs backlog on model changes. Text/index repair and local model inference have separate worker loops. See [PostgreSQL queue locking](https://www.postgresql.org/docs/current/sql-select.html#SQL-FOR-UPDATE-SHARE) and [LinkedIn's nearline feed engineering](https://www.linkedin.com/blog/engineering/feed/engineering-the-next-generation-of-linkedins-feed).

To activate an approved embedding revision on an authorized database, the same revision configured in Go and the helper must be selected in `update_embedding_runtime` (single row, `singleton=true`, `model` set to the approved revision). Updating the model value resets that revision's backfill cursor. With no row, or with a version mismatch, lexical and non-semantic sources continue and embeddings are not served or processed. Coordinate binary rollout so old embedding workers are drained before changing the active revision. `updates-index-status` is an operator-only, read-only command that reports queued, ready, leased, retried, oldest-job age, indexed count, and active revision without post or user identifiers.

New For You snapshots admit at most three concurrent rankers per process, with at most one per viewer within the process. Overlapping refreshes do not queue or take extra ranker slots. This is not a cross-replica concurrency limit. Ranking and inference run without holding the account lock; a short write phase validates the session and preference revision before persisting. An overloaded request first tries a still-valid snapshot owned by the viewer with the current preference revision. It goes through the same access and abuse checks as any page; no shared cache or stale permission decision. Reuse has four separate slots held through final page projection, with 250 ms for snapshot lookup and 300 ms for projection. The projection checks the preference revision again. A timeout in any stage of fresh materialization can use this lane after releasing rank capacity; auth and preference-conflict errors are not retried. Optional vector diversity has a 120 ms PostgreSQL statement cap and falls back to non-vector diversity if that stage fails. Fallback candidate SQL has its own 300 ms cap even when the operator budget is already below the full ranking cap. Stricter operator limits remain in force. If even reuse is unavailable, the server returns 503 with Retry-After instead of queuing unbounded work. Already-issued cursors remain on their normal path. Expired rows are reclaimed by a bounded background janitor, not global cleanup on each page refresh. These patterns follow [Google SRE's overload guidance](https://sre.google/sre-book/addressing-cascading-failures/); limits are starting settings, not measured capacity.

### Lexical index recovery

Public post publication, caption changes, and moderation restores now enqueue a coalesced document refresh in the same transaction as the source change. Search indexing therefore does not run on the publish request. Following and the recent-post source can see eligible posts before lexical discovery catches up. Narrowing an audience, holding/deleting a post, changing indexed text, making the author private, and entering authorized account erasure withdraw affected index rows synchronously; queued jobs re-read present visibility and cannot resurrect a withdrawn document.

A bounded legacy keyset cursor and per-author rescan cursor replace repeated whole-corpus repair scans. Reopening a public account enqueues an author cursor rather than touching every post in the privacy request. Document work leases and retries are independent of embedding leases, and queue metrics expose document backlog age and author-rescan count. The search corpus is capped at a 90-day age with bounded background pruning. This follows the [transactional outbox contract](https://learn.microsoft.com/en-us/power-platform/architecture/reference-architectures/transactional-outbox-pattern) and keeps PostgreSQL authoritative for visibility.

Set `ANUXEVE_UPDATES_SERVING_METRICS=true` for one-minute aggregate operational logs. Fixed latency buckets cover For You, Following, Saved, semantic retrieval, ranking and snapshot persistence; counters distinguish new versus reused snapshots, ranking fallbacks, capacity/rate-limit responses, revision races, and errors. The logs contain no account/post IDs, search text, IPs or cursor tokens. Compare capacity, freshness and errors before increasing admission or model-rollout limits; these logs are not interest-learning data. The same opt-in logs carry a `rankFunnel` aggregate for newly persisted For You snapshots. It separates the rich and fallback paths and suppresses a path with fewer than 20 snapshots in the reporting interval. Each fixed retrieval source reports distinct eligible candidates within a snapshot, candidates found only by that source, and first-page selections attributed to it. Source contributions can overlap; never sum them as unique candidates. Short and empty slates and the summed distinct first-page author counts help separate poor inventory from slate concentration. Counts are from pre-delivery selection, not from page projection, actual views, or relevance judgments. Reused snapshots are not counted twice. No post, topic, or viewer identifiers are emitted. This traces retrieval and selection separately, following the published [X candidate pipeline](https://github.com/xai-org/x-algorithm), [Instagram Explore engineering](https://engineering.fb.com/2023/08/09/ml-applications/scaling-instagram-explore-recommendations-system/), and [Google's YouTube recommendations paper](https://research.google/pubs/deep-neural-networks-for-youtube-recommendations/).

## JavaScript feed journey

Run with Node.js 20+ (24 used in the sandbox), Go 1.23+, and local PostgreSQL 16+:

```sh
cd services/anuxeve
bash tools/run_updates_feed_journey.sh
```

The runner creates a fresh loopback-only cluster in a private temporary directory. The Go test bridge exposes only synthetic account/session setup on a random HTTP loopback port; JavaScript drives the real API for publishing, retries, both feed orders, anchor resume, permission changes, private interactions, drafts, media, edits, reports, and blocking. It deletes all demo posts through the API, and the Go test drops the randomly named database even if a scenario fails. The terminal runner checks that no journey database remains and removes its private cluster. No production data, credentials or app UI are used. Optional binary selectors for relocatable toolchains: `ANUXEVE_POSTGRES_BINDIR`, `ANUXEVE_POSTGRES_SHAREDIR`, `ANUXEVE_GO_BIN`. Timing samples reflect this isolated fixture only, not production latency or human-judged ranking quality. The same command also exercises an exact-artifact rollback: an invalid or removed permit, old snapshot paging and anchors, overload reuse, impression receipts, and fresh rules fallback. A second viewer’s feed stays independent of a first viewer’s preference reset.

## Disposable fault exercise

The Go PostgreSQL integration case intentionally requires a loopback-only disposable PostgreSQL cluster named `anuxeve-updates-fault-lab` (set `cluster_name` when starting it). Do not use a port-forward, shared instance, or production credentials. The fixture creates a randomly named temporary database, applies the authoritative schema twice, loads only synthetic posts and sessions, and drops only the database it created.

```sh
ANUXEVE_UPDATES_FAULT_LAB_DSN='postgres://lab@127.0.0.1:55981/postgres?sslmode=disable' \
ANUXEVE_UPDATES_FAULT_REAL_LEASE=1 \
go test -mod=readonly -count=1 -timeout=100s -run '^TestUpdatesPostgresFaultRecovery$' -v .
```

A real subprocess is killed after it acquires an embedding lease. With the real-lease flag it waits out the full lease; the fast path advances only the synthetic fixture's expiry. The case exercises a slow loopback inference endpoint, a locked rich-ranking table, and an audience change during inference. It then exercises 80 concurrent authenticated reads across the old snapshot, direct post, media, search, and overloaded refresh endpoints. The reported latency is a local fault-lab observation, not a production capacity claim.

## External ranking relevance probe

This is a rank-only proxy, not proof of personalized-feed relevance or a
promotion artifact. The [CQADupStack authors](https://github.com/D1Doris/CQADupStack)
document community duplicate judgments. The [BEIR dataset and its license](https://huggingface.co/datasets/BeIR/cqadupstack)
and [published qrels](https://huggingface.co/datasets/BeIR/cqadupstack-qrels)
provide the pinned domain files. Copy the checked-in
`tools/updates_cqa_probe_sources.json` into a private inputs directory as
`manifest.json` and fetch each listed URL to the corresponding filename. Keep
the attribution and do not publish the prepared corpus or any query/post
content through Anuxeve.

With Python 3.11+ and PyArrow in the local research environment:

```sh
python tools/prepare_updates_cqa_probe.py INPUTS PRIVATE_CASES.json
ANUXEVE_UPDATES_EXTERNAL_CASES="$(realpath PRIVATE_CASES.json)" bash tools/run_updates_feed_journey.sh
```

The preparer hashes the inputs and chooses fixed cases from the published
test split. Each isolated reader receives 32 difficult and 32 fixed
same-community distractors plus the known matches. The rules and one frozen
experimental keyword-weight model see the same output from the production SQL
and use the same page assembly. Freshness is held constant, and no real author
or viewer IDs are imported. Unjudged posts are not declared irrelevant. Since
known matches are deliberately included in the case inventory, visibility in
that pool is not an open-corpus recall measurement.

The Dec 9 sandbox run on base `b89009a08f65371e64a643be4c1c2b80d7ab5425`
used 36 cases (12 each from English, Gaming, and Programmers), 49 known
duplicates, and input SHA-256
`0184f680201dfc5568369d076fe0a73f7d26cc933b5cfcab86df12ff9b9f9736`.
Both arms surfaced a known duplicate in the first ten on 10/36 cases:
3/12 English, 4/12 Gaming, 3/12 Programmers. Mean reciprocal rank at ten
was 0.0947 for the rules and 0.0997 for the experimental ranker. The result
does not justify promotion. A representative, independently judged home-feed
holdout, real cohort coverage, and load evidence remain separate requirements.

### A separate query-specificity probe

For a disjoint set of query groups, prepare with `--skip-usable 12 --cases-per-domain 16`.
The first 12 usable groups in each domain remain reserved for the original
comparison; corpus documents can overlap between groups. Inputs and source
checksums stay pinned. This second probe only adds a diagnostic arm with
length-normalized BM25 over up to 16 words from the explicit query cue.
It does not read judgments, gather any live queries, alter candidate retrieval,
or change the deployed ranker.

On 48 later query groups, the rules put a known duplicate in the top ten
on 18/48, the earlier extra-keyword arm on 24/48, and the specificity arm
on 25/48. Mean reciprocal rank at ten was 0.1238, 0.1417, and 0.3927.
Against the rules, the specificity arm improved the rank of the first
known match on 23 groups and worsened it on seven. Top-ten hits on
Programmers fell from 9/16 under the rules to 8/16 under specificity.
The input SHA-256 was
`58090e7a907efe6a6e9f7f57e71a4e679ba62645cc54ab672274364c6b56efa1`.

The arms share a pool, but the specificity arm uses a richer explicit
cue than the live rules, which see the coarse topic and its capped aliases.
Known duplicates are put in the proxy inventory by construction. This is
evidence for improving specific-topic intent, not proof of open retrieval,
general home-feed relevance, or grounds for promotion.

### Equal-cue retrieval probe

Prepare a fresh 30-group slice with
`--skip-usable 28 --cases-per-domain 10 --retrieval-probe`.
Both arms use exactly the same interest cues, authorized inventory, and page
ranker. The alternative de-duplicates and bounds the aliases, looks deeper per
alias, and favors posts found by multiple distinct cues before applying the
existing lexical cap. It has no path to live serving. Each case has over
280 items: known duplicates, harder text distractors, and fixed random
same-domain distractors. The roots selected for this run do not occur in
either previous slice, but corpus posts can overlap.

On the fixed CQADupStack input SHA-256
`44109a635b96138cef6af26e00c15af079f36347c81e8a3c6d5bd45e19f5b380`,
the lexical source found 29 of 41 known matches versus 16 with the current
source. The merged candidate pool found 37 versus 32. With page scoring
unchanged, both versions had a known match in the top ten on 4 of
30 groups. Keep the retrieval variant in the lab: more relevant candidates
did not translate into more relevant first pages in this proxy. These results
do not establish open-corpus recall, personalized-feed quality, or latency at
production scale. The lab separately asserts exclusion of private, blocked,
held, and Connections-only posts.

### Same-cue scoring after retrieval

Prepare with `--skip-usable 38 --cases-per-domain 10 --retrieval-probe` to
reserve a fresh 30-query-group slice. Both retrieval strategies and cue
scorers receive exactly the same three explicit topic cues. Compare
production-style scoring and fixed BM25 cue scoring on each pool; scoring
never fetches or inserts additional candidates. This is an isolated
diagnostic and never changes served recommendations.

On input SHA-256
`e4ff4a82c45b6d7b19045bc9e84df2548d7d6732ae04dff2588a4df603767eb1`,
the top ten included at least one known match on 8/30 for current retrieval
and current scoring, 8/30 for alternate retrieval alone, 15/30 for
same-cue scoring on the current pool, and 16/30 when combined. Mean
reciprocal rank at ten was 0.1128, 0.1061, 0.3934, and 0.3798, respectively.
The combined arm improved the first known match on 13 cases and worsened
it on three versus the current rules, and moved one newly recovered known
target into the top ten. The equal-cue scorer on the existing pool is the
simpler candidate to study next: the larger pool added one hit but moved
some first matches down. The corpus is still a related-post proxy with
known positives seeded into the inventory; it does not prove general
home-feed quality and is not promotion evidence on its own.

## Optional live ranker permit

For an approved model rollout, `ANUXEVE_UPDATES_RANK_LIVE_PERMIT_FILE` names an operator-controlled local file, never in user-writable storage. It contains the exact rollout ID and full approved model SHA-256 on separate newline-terminated lines. Change it atomically on every replica. The service checks once a second; missing or incorrect content fails closed and approval expires after three seconds if checks stall. Removing it prevents new learned snapshots and withdraws learned pages from continuation, resume, reuse, and impression receipts. Readers can refresh into the rules feed; already-admitted requests may finish. Following and Saved are unaffected. No HTTP administration or direct configuration change occurs. Leaving the path unset preserves the previous behavior; the permit does not activate a rollout by itself.

## Optional shadow comparison

Shadow is off by default. It requires serving metrics, an exact-digest candidate artifact, zero live model rollout, and photo similarity off. Set `ANUXEVE_UPDATES_RANK_SHADOW_BASIS_POINTS` to 1–100 only in an approved environment. A fresh, persisted rules snapshot can be sampled; nothing about the candidate is exposed to the viewer or written to the feed. The comparison reuses the candidate set and vector hydration already in memory, does no additional reads, and has a 40 ms budget and one concurrent job per process without queuing. The only output is an aggregate first-ten comparison, with sparse windows suppressed. It measures disagreement and mix, not quality, traffic latency, or readiness to promote a model.

### Optional specific-topic shadow comparison

The simple cue scorer used by the isolated comparison can also run in
read-only shadow with `ANUXEVE_UPDATES_CUE_SHADOW_BASIS_POINTS` (1–100).
It is disabled by default, requires serving metrics, admits at most one
job per replica without queuing, and cannot coexist with the learned rank
shadow, a live learned rollout, or photo similarity. The work starts only
after a baseline snapshot commits and has a 90 ms total deadline.

The read rechecks the current session, preference revision, and the viewer's
measurement opt-in. It reads up to three enabled explicit topic cues and
at most 1,500 characters from each of up to 96 already retrieved, still
eligible public originals. Restricted posts and quotes are not hydrated.
The original ranking is not touched. Only aggregate top-ten comparison
counts are logged after the existing sparse-window threshold; no cue text,
post text or identifiers are logged. Agreement is not relevance evidence
and does not trigger promotion.

The disposable journey also exercises one complete shadow metrics window:
24 selected comparisons over real synthetic signed-in feed snapshots, with
three topic profiles and 48 public posts. This deliberately bypasses random
sample selection using a fixture key; it is not a measurement of live
admission rates. In the cloud lab all 24 completed without timeouts, 160 of
240 combined top-ten slots overlapped, no list was identical in order, and
both arms averaged six distinct authors. A forced occupied slot was dropped
without queuing. No extra feed pages or measurements were stored, the sparse
report was suppressed, and the cluster was removed. These are diagnostics,
not evidence of relevance or production latency.

## Offline blinded feed review

`tools/build_updates_blind_review.py make MATERIAL CAPTURES PRIVATE_OUTPUT`
builds a packet from approved licensed-public or fictional-review materials.
Each material JSONL row supplies a private request ID, one fixed review cohort,
a viewer intent, and approved post cards with attribution. The private capture
must use the exact same ordered candidate pool for both versions. The packet
randomizes case order and which arm is A or B, and shows neutral case and card
aliases, not source IDs or ranking versions. The reviewer folder has only the
packet and blank response; never send its sibling custodian folder. No
external sharing is automatic, and any source text must be approved for that
specific audience. Do not export live or private user data.

Store the emitted key SHA-256 separately before collecting responses.
`score PACKET KEY RESPONSES... --key-sha256 APPROVED_DIGEST` verifies both
digests, checks complete responses with distinct assigned reviewer codes, and
reports totals and case-level outcomes. A predesignated identical-order
control catches review inconsistency, but natural agreement between the two
rankers stays in the evaluation denominator as a neutral outcome. Distinct codes do
not prove different people or independent sampling. This tool cannot promote
a ranker and does not replace the existing holdout and safety gates.

For a sandbox plumbing exercise, set `ANUXEVE_UPDATES_CUE_REVIEW_LAB_DIR` to
a new private path when running the disposable journey. Its Go fixture writes
only three explicitly fictional cases with the actual rules and cue scoring
orders. The production worker still emits aggregate counts only and cannot
export a reviewer packet. The three-case packet and an explicitly synthetic
response passed in the cloud lab; no human opinions were solicited or
collected. Real relevance evidence still requires multiple independent
reviewers and an approved, representative set of feed cases.

To replay actual retrieval rather than supply rule scores by hand, set
`ANUXEVE_UPDATES_FEED_CASE_LAB_DIR` to a new private path before starting
`tools/run_updates_feed_journey.sh`. The test-only scenario runner publishes
authored fictional posts through the app routes in a fresh disposable
database per scenario. It covers cold start, following-heavy, explicit
topics, sparse-topic inventory, and mixed interests/languages. It compares the
replayed rule order with the authenticated first page, uses the exact same
eligible candidates for both scorers, and rejects blocked, held and
connections-only fixture posts from the comparison and export. It writes
private material and paired-capture files for the same blind packet builder.
These recurring fictional themes are correlated and do not stand in for user
judgments. The capture marks them fixture-only and preregistration rejects
any packet containing that marker. This path is never enabled on the live
server and makes no claim about production feed quality.

To exercise the current combined candidate rather than the historical cue
scorer, set `ANUXEVE_FEED_CASE_CUE_VARIANT=combined-guarded-v1` in that same
disposable run. Each scenario acknowledges two previously served cards
using signed HTTP receipts, fetches a new baseline page, and runs the
actual combined worker's read and scorer on its own PostgreSQL pool.
The fixture checks retrieval lanes, cold eligibility, privacy, language
and diversity guards, and verifies that the comparison itself writes no
extra pages or impressions. The five controls must retain identical order.
The first expanded run changed 9 of 40 measured orders. After adding the
bounded tail fallback, it changed 11 of 40, with two additional cases
in the mixed-interests cohort. All five controls remained identical.
This does not imply that the changed orders were preferred.

The historical cue-scorer run covered 40 scenarios and five identical-order controls.
The baseline matched all 45 authenticated first pages. Across the 40
measured scenarios the two scorers shared 544 eligible candidate occurrences
and differed in 15 first-page orderings (seven topic-led and eight
mixed-interest). Cold-start, following-heavy, and sparse cases were unchanged
in this fixture. The 45 blocked, 45 held, and 45 connections-only posts never
entered the shared candidate pools. No extra page or impression was stored,
the diagnostic packet was rejected for acceptance, and all lab databases
were removed. These are behavior checks, not preference votes.

For offline paired scoring from reviewed public-original material, run
`tools/run_updates_cue_review_replay.sh MANIFEST SHA256 PRIVATE_OUTPUT`.
Each JSONL row is a bounded scenario with `request_id`, `evaluation_unit`,
`cohort`, `intent`, `source_class`, `is_control`, `terms`, and `pool`.
The pool contains opaque `id` and `author`, unique positive `sequence`,
the upstream `rule_score`, `topics`, `emerging`, and approved `text` and
`attribution` for each public original. Up to three lexical cues and 300
candidate cards may be supplied. Lock the manifest hash and designate control
rows before replay, not after seeing which feeds agree. The test-only runner
uses the same production scoring and slate-selection functions in both arms,
caps cue hydration to what shadow uses, and sends the output through the
existing aliasing/packet builder. It needs no production API, DB or accounts.
This is a post-retrieval replay: manually constructed pools or scores are
synthetic methodology fixtures, not proof of live retrieval or actual feed
quality. Do not supply private posts or live viewer data. Keep the output in
private custody; only the reviewer subfolder is intended for reviewers.

The disposable replay completed 65 fictional scenarios (12 measured units
per cohort and five designated controls). The scorers changed the order in
48 scenarios; their 12 natural agreements stayed in the measured denominator.
The preregistration accepted all 60 units, and an intentionally wrong
manifest hash was rejected without creating a bundle. No responses were
solicited or scored, and these counts do not establish relevance.

For a larger decision-grade blind review, add `evaluation_unit` to the
approved material before building the packet. Use the same unit for repeat
requests from the same source cluster so they cannot inflate the sample.
Then use `tools/updates_blind_review_prereg.py plan PACKET KEY ROSTER OUTPUT
--key-sha256 APPROVED_DIGEST` before distributing anything. The private roster
is a JSON list of separately assigned pseudonymous reviewer codes. Save the
emitted plan checksum independently before reading any opinions. The plan
requires 60 distinct measured units, eight in each of the five case cohorts,
five predesignated identical-order controls, and three to nine assigned
reviewers. Rebuild any old packet before preregistration; legacy packets did
not distinguish natural agreement from a designated control.

After collecting the exact roster's complete responses,
`assess PACKET KEY PLAN RESPONSES... --plan-sha256 LOCKED_DIGEST` combines
repeated cases at the unit level (at most one direction per reviewer in a
unit) and applies the frozen rule. The candidate
must win at least 60% of units (including ties and neither choices in the
denominator), meet a one-sided paired sign threshold of 0.05, show no cohort
with more baseline than candidate wins, and stay under 20% inconsistent
identical-order controls. This rule is conservative, not proof that sources
or reviewers were truly independent, and not a staged-traffic or safety
gate. A passing result only allows manual review of the evidence; it never
enables a release. Synthetic rule tests are not completed editorial reviews.

## Unicode topic cues (optional shadow only)

The legacy cohort still uses ASCII cue words. The separate
`cue-unicode-v3` arm preserves that score and adds bounded evidence from
non-ASCII aliases of a viewer's enabled explicit topics. It compares
case-folded, canonically normalized full words and phrases; multi-character
CJK aliases can match literally inside unspaced text. It does not translate
aliases, insert missing locale aliases, or segment all unspaced scripts.
At most 12 explicit aliases are read in topic-interleaved order, with at
most three distinct matching aliases contributing 1.25 points each. It
reads only the same 96 previously retrieved candidates and the same bounded
eligible public-original text. The same session, preference revision, and
measurement opt-in checks apply. Only the aggregate shadow counters and a
static version label are emitted.

To select it for an authorized shadow exercise, use
`ANUXEVE_UPDATES_CUE_SHADOW_VARIANT=cue-unicode-v3` alongside the existing
positive shadow basis. The variant alone does not enable sampling and cannot
select a served ranker. Unknown variants disable cue shadow; leaving it
unset keeps existing v1 behavior. Production flags have not been changed.
Pinned offline replay accepts this candidate version plus an ordered
`unicode_terms` list within the same 12-alias limit.

The disposable UTF-8 database verified the exact rank change on five
constructed fixtures (Spanish, Arabic, Russian, Japanese and Bengali).
In each, the legacy cue reader returned no term, the Unicode arm matched the
eligible expected post, and a blocked lookalike never entered hydration.
All five shadow comparisons completed; opt-out blocked further reads and
the shadow stored zero snapshots and impressions. These checks establish
mechanics and access behavior, not multilingual relevance or 36-language
coverage. Independent feed judgments remain required.

## Cold-start comparison (shadow only)

Select `cold-start-slate-v1` with the existing optional cue shadow
variant and positive sample basis. It does not become a served ranker.
The comparison only admits current sessions with measurement opt-in,
no followed authors, explicit topics, or saved feed signals. It rechecks
every existing top-ten item as an eligible public original in one query;
there is no body hydration, expanded visibility, or inferred profile.

The candidate preserves the first two positions and only attempts two
local swaps, moving a post by at most two positions when that improves
classified-topic coverage in the first five. It will not cross a
language-match for a nonmatch, promote across a large base score gap,
or add adjacent same-author repetitions. The output is a permutation
of the already retrieved page. Only aggregate topic counts are emitted.
Pinned replay accepts this version for `new-reader` cases with no cue
terms and an optional `language_match` field per candidate.

In the disposable real-route fixture the same seven eligible posts went
from two to three topics in the first five, without changing the served
page. Following, explicit topics, saved activity, audience restrictions,
invalid sessions, stale preference revisions and opt-out caused the gate to reject. This measures one
constructed diversity case, not what people would prefer.

## Repeat exposure on refresh (shadow only)

Select `repeat-exposure-v1` with the existing cue shadow variant and a
positive sample basis. This does not change serving or create impressions.
The comparison starts from the same eligible candidate pool and prioritizes
the existing first-page items within a read cap of 96. One bounded read
checks the current session, preferences and both measurement/personalization
opt-ins. It rechecks public-original eligibility and uses only this
viewer's acknowledged impressions from earlier snapshots within 48 hours
and after their last reset. It ignores saves and Nods, deduplicates
snapshots, and reads no bodies or raw client claims.

The scorer subtracts at most 2.25 points, weighting exposures in the
last 18 hours more than older ones. Existing duplicate and author controls
still assemble the page. If the new page does not reduce recent repeats,
is shorter, or loses language coverage (first five or first ten) or
distinct authors, the comparison retains the original order. The only
new telemetry is the aggregate count of penalized posts in each top ten.

The disposable signed-receipt fixture reduced the first-ten repeat count
from three to one over the same 12 eligible candidates, with no extra
snapshots or impressions. Receipt retries, another viewer, the current
snapshot, old impressions, saved posts, access withdrawal, and opt-out
could not wrongly influence the comparison. This is controlled behavior
evidence, not independent feed preference or production latency evidence.

## Combined For You candidate (shadow only)

The optional `combined-guarded-v1` variant evaluates Unicode/topic
matching, repeat exposure and cold-start diversity together. It starts
from the same ranked eligible pool. The cold-start gate, exposure read,
and any necessary public text hydration share one read-only PostgreSQL
snapshot and the existing 90 ms shadow deadline. Cold-start comparisons
do not hydrate text. All existing session, consent, audience, and reset
checks apply. This variant is unselected by default and does not serve
or persist candidate pages.

All candidates the combined worker can reorder are rechecked in that
transaction, not only the posts that supply text or impression signals.
The worker can score at most 96 verified candidates. It excludes posts
that violate current snapshot eligibility (including mute, hide,
visibility and recommendation rules) and skips the comparison if any
already-served baseline item is no longer eligible in that database
snapshot. This preserves the original control instead of quietly
substituting a different baseline. The served route is unchanged.

When selected, combined shadow uses a separate pool with one connection
per replica, not a checkout from the serving pool. Budget one extra DB
connection per enabled replica. A missing or shared comparison pool
disables the path; there is no fallback to foreground connections.
Every comparison still uses a read-only transaction with the same
90 ms deadline and one in-flight job, with no queue. No extra pool is
opened at startup unless the combined shadow is explicitly selected.

For readers with explicit cues, the candidate blends topical evidence
and the bounded repeat penalty before assembling a slate. It cannot
worsen matching-language coverage or repeat exposure in the first five
or ten, drop a represented preferred base language from either viewport,
reduce distinct original authors in either viewport, or concentrate
more posts from one original author or posting account in either view.
This includes reposts of different authors by the same account. A
single classified topic also cannot take more slots than the baseline's
most common topic at either depth. Unclassified posts do not count as one
topic. If a baseline viewport includes a candidate from the following
retrieval lane, the comparison keeps at least one such candidate in
that viewport. This protects visibility without imposing a fixed quota
that displaces discovery, and does not change the separate Following feed.
The language guard uses the actual
post language and explicit preferences, not guessed languages from text.
For cold-start comparisons it checks up to two bounded swaps, in
the existing first ten. If the first possible topic gain would lose a
preferred language or put a recently seen post in the first five, it
tries the other allowed swaps rather than abandoning the whole change.
The first two positions entering this diversity pass stay fixed; it
does not add posts, expand the pool, or make more database reads.
If the blended arm fails a guard, it tries the narrower exposure change.
If that cannot change the page safely, it can accept a cue-only order
that visibly improves cue coverage in the top five or ten without
losing coverage at either depth, and passes the same language, repeat,
and author guards. If the broader alternatives still leave the order
unchanged, a final local pass may move one competitively scored cue
match from position 6 or 7 into position 4 or 5. It keeps the same top-ten
inventory, preserves all earlier positions outside the swap, and applies
the same guards. Neither fallback fetches additional candidates or
recalculates cue scores. If the local pass finds no safe move, a final
discovery pass can replace at most one of the last three cards with a
competitive cue match already in the verified pool. It preserves the
first seven, rejects duplicate canonical posts/text, and applies all
existing feed guards. Otherwise it retains the baseline. Aggregate counts remain
separate by named comparison variant.

The pinned blind replay accepts `"candidate_version":"combined-guarded-v1"`
with the existing cue fields and `language_match`, plus optional capped
`exposure_units` (0–9) per approved fixture candidate. The latter
represents quarter-points in a non-live scenario; do not export actual
viewer impression histories. Reviewers see neither exposures nor ranker
labels. The `new-reader` cohort does not accept explicit cue terms. The offline candidate applies the
same maximum 96 eligible items as the runtime path. In licensed-public
combined replays and any source-bound combined replay, each
`language_match:true` post must include its preferred base language
(for example, `"preferred_language":"es"`). Every source-bound case
must include a boolean `following_source` on each candidate, rather
than infer follows from the cohort. Each case must also explicitly set
`"cold_start_eligible":true` or `false` from
its approved inputs using the runtime cold gate, not its reviewer cohort
label. A new account that has already chosen topics can belong to the
new-reader cohort and still use topic cues. A true cold case must have
at least five baseline posts and cannot carry cues. Unbound combined
replays remain diagnostic and cannot count toward manual acceptance.

In the signed-receipt sandbox, the combined arm introduced an eligible
Unicode cue match missed by the baseline and repeat-only arms, and
reduced repeats in the top ten from three to zero on the same 14
candidates. Cold-start, opt-out, audience withdrawal and no-extra-write
checks passed. This demonstrates how the stages interact in a controlled
case, not verified preference or production capacity.

### Serving isolation under database pressure

The disposable fault harness holds a real PostgreSQL lock on the
impression table while combined shadow and authenticated HTTP requests
run. The blocked job occupies the comparison connection and none of the
foreground pool. All 48 foreground requests (12 refreshes and 36 reads
of already-issued snapshots) preserved the baseline rank version, order,
and snapshot rules. One shadow job hit its deadline, 32 additional
attempts were dropped without queuing, and the next job succeeded after
lock release. The harness verified no extra pages or impressions and
removed the database. This is a controlled failure-mode check, not a
throughput claim or an approved staging window.

`rankCombinedOperations` reports coarse, unlabeled terminal outcome counts
at the normal one-minute telemetry interval when at least 20 attempts
terminate. It is independent from the ranking-quality summary, so a
failure-only interval does not disappear for lack of successful results.
It distinguishes saturation, deadlines, other errors, and no-input skips,
and publishes completed duration buckets with exact upper bounds
(including 75 ms). No-input combines unavailable signals and access/consent
rejections; it must not be counted as a successful no-change comparison.
These operator diagnostics do not contain matched controls or independent
safety checks and cannot substitute for staging observations.

For completed comparisons, `decisions` counts the final order once:
baseline, blended, exposure-only, cue-only, cold diversity, local cue,
or tail discovery. The
separate `guardRejections` counts the first failing guard for each
examined order, once per guard per comparison. A job can have multiple
rejected alternatives and still find a valid change, so these totals
are not preference, engagement, or failure rates. Counter labels are
fixed; the totals do not expose reader, post, or topic identities.

### Reproducible viewport audit

The isolated ranking audit covers 320 deterministic fictional feeds:
64 per reader profile with pools of 7 to 300 before the 96-candidate
comparison cap. It independently checks that the emitted first five
and first ten contain eligible, unique items and do not raise repeat
exposure, author/reposter concentration, or topic concentration, or
drop a preferred language. This is not a measure of human preference,
retrieval quality on live feeds, or staging capacity.

### Independently labeled relevance proxy

The external duplicate-question sandbox can compare the current combined
scorer with the rules on exactly the same SQL candidate pool and cues.
It reports paired wins/losses, top-ten target hits, and mean reciprocal
rank at ten. It uses the same bounded comparison inventory and text limit.
Run it only with the approved local benchmark file. Set
`ANUXEVE_UPDATES_EXTERNAL_CASES_SHA256` to its frozen digest for a
reproducible run. The harness rejects a different digest before scoring;
an unpinned custom file is only diagnostic. The historical 30-case
equal-cue manifest has SHA-256
`e4ff4a82c45b6d7b19045bc9e84df2548d7d6732ae04dff2588a4df603767eb1`.
This is a related-post relevance check; it has no independently judged
whole-feed usefulness, real follows, language preferences, or user
exposure history. Results do not authorize release.

On the pinned 30-case manifest, the combined scorer with the bounded
tail fallback found a known match in the top ten in 11 cases, up from
10 before the fallback and versus 8 for rules on the same pool. Mean
reciprocal rank was 0.212 versus 0.113 (5 paired rank wins, 1 loss,
24 ties). The simpler cue-specificity arm reached 15 top-ten hits
and 0.393 on this same narrow proxy. The combined candidate is not the
best arm on this benchmark. The end-to-end sandbox checks establish
mechanics and safeguards, not that people prefer the resulting feed.
Independent whole-feed judgments and staging verification remain
release requirements; a sandbox pass cannot supply either.

## Combined candidate: evidence gate for manual review

`tools/updates_combined_acceptance.py --binding-sha256 REVIEWED_SHA
BINDING BINARY STAGING PACKET KEY PLAN RESPONSES...` reads evidence and
prints an aggregate decision. It has no serving or permit-writing path.
A passing decision only means **eligible for manual review**, not release
approval, multilingual coverage, or authorization to enable production.

Before using it, an authorized independent reviewer must verify the
staging environment and build provenance, the source rights for the
feed cases, and the reviewer roster and independence. The private
`updates-combined-review-binding-v1` record binds the exact source
commit, candidate binary SHA-256, staging environment, baseline and
candidate, and independently reviewed staging report and preregistered
plan digests. Supply the binding SHA-256 from that review, not a
self-generated digest for unreviewed artifacts. Digests prove file
integrity; they do not prove where a report or an opinion came from.

The gate first checks that the blind captures used the exact source
commit in the staging/binary binding, not just identical version labels.
For a decision-grade combined replay, run the existing offline script
with `ANUXEVE_CUE_REPLAY_SOURCE_COMMIT` set to the independently reviewed
full commit SHA in a clean checkout. Keep the approved manifest and
output outside the checkout. The source stamp is recorded in the
custodian key, never in the reviewer packet. Missing or mixed stamps
cannot support a combined release decision. This is a consistency check,
not an attestation: the reviewer still verifies replay and build
provenance independently.

The coordinator shares only `reviewer/open-ballot.html` and each
reviewer's assigned code. The self-contained ballot works offline, shows
one pair at a time with no ranker names, and exports the exact ballot
format expected by the scorer. Reviewers can download a draft and
resume by importing it into the same packet. The page sends nothing,
does not require an account or terminal, and enables final export
only after every case is answered. Give reviewers the same instructions
and ask them to return only the completed JSON ballot independently.
Keep the custodian key and blind assignment separate.

For non-identical pairs, the bundle randomizes which side is which
while keeping A/B assignments balanced within each cohort and across
the entire packet (at most one apart). This prevents a consistent
preference for the first panel from favoring either ranker. Identical
orders remain neutral; only the predesignated controls are excluded.

The gate recomputes the blind result from the full frozen roster. It
also requires at least three recent, non-overlapping 20-minute
staging windows, at least 100 attempts per required cohort per window,
shadow p95 at or below 75 ms, no more than one percent unfinished,
and no more than 10 ms of additional baseline p95. Any forbidden
candidate, candidate write, served-order change, or failed disable,
existing-page or opt-out check blocks the result. Diagnostic packets
and reports marked sandbox cannot substitute for independent evidence.
The test fixtures exercise both paths; no real staging receipt or
human preference was collected by implementing this gate.

### Assemble the operations report from aggregate observations

Run `python3 tools/collect_updates_combined_staging.py --observations-sha256
CUSTODIAN_SHA OBSERVATIONS BINARY > STAGING` offline. It checks the
independently supplied export digest and actual binary, reconstructs
nearest-rank p95, reconciles every attempt, and emits the report consumed
by the manual gate. Exit 0 means the operations checks passed on an
export marked approved staging, 1 means blocked or sandbox-only, and 2
means malformed or mismatched inputs (no report). This command never
starts traffic, contacts staging, creates a permit, or changes a flag.

The `updates-combined-operations-observations-v1` JSON export carries the
same identity, windows, and cohort keys as the staging report. The
authorized observations custodian must retain the source observations
privately, approve the environment and exact artifact, and use one frozen
assignment and matched baseline-only control for the same window, load
profile, and cohort. Record arms at assignment, not after latency or
the outcome is known. Use only isolated, authorized accounts and approved
content. The aggregate JSON contains no per-request records, account or
post IDs, tokens, preference content, raw log lines, or network labels.

Each cohort cell contains:

- `selected`: count of comparison-arm assignments, before admission;
  `outcomes`: mutually exclusive counts for `completed`, `no_change`,
  `saturated`, `timed_out`, and `failed`. Keep a refused or missing
  expected result in `failed`; `no_change` is only an observed successful
  comparison that kept the baseline. Use an independently checked
  opt-in cohort; test the separate opt-out behavior in rollback probes.
- `shadow_us`, `control_us`, `sampled_us`: maps from positive integer
  microseconds (decimal JSON keys) to counts. The first records completed
  or confirmed no-change comparison time; the other two record all
  matched control and assigned sampled baseline requests, respectively.
  A completed request must not be dropped from the latency distribution.
  A failed control or sampled feed request counts as a served-order
  violation, never an apparent latency improvement.
- `safety`: the `forbidden_candidates`, `candidate_writes`, and
  `served_order_changes` checks, with `checked` and `violations` counts
  for each. A check must cover every assignment, including failed or
  saturated work. Missing observations are not inferred to be zero.
  The top-level `rollback` uses the same two counters for each standard
  rollback probe; an unobserved probe is not a pass.

Keep diagnostic exports labeled `disposable-sandbox`. Runtime summary logs
are not a staging export: they lack matching controls, per-cohort exact
latencies, and the independent safety observations. The collector checks
accounting, not provenance, actual traffic assignment, or reviewer
independence; these must still be verified by the operator and reviewer.

## Guarded cue scoring experiment (offline only)

`cue-guarded-v2` is an alternate scorer for the existing shared candidate
pool. It counts each of up to three explicit cue words at most once per
hydrated post, uses complete Unicode word boundaries for those exact
ASCII aliases, and caps lift at 1.25 per cue. Repetition cannot add weight.
The scoring layer does not change privacy, visibility, deduplication, or
author diversity, and it leaves candidates without approved text alone.
It is not a multilingual retrieval system or a general spam detector.

To try it in the real-route sandbox, set
`ANUXEVE_FEED_CASE_CUE_VARIANT=cue-guarded-v2` in the optional scenario
runner above. Pinned post-retrieval replay accepts
`"candidate_version":"cue-guarded-v2"` on each input scenario.
Unknown versions fail closed; existing replay continues to default to v1.
The candidate version is private to the review key, not displayed to the
reviewers. No production selection, shadow choice, or permit is changed.

On the previously frozen 30 equal-cue duplicate-question cases, rule
ranking found known matches in the top ten on 8 cases and each cue arm on
15. Guarded reciprocal rank@10 was 0.2988 versus 0.3934 for v1 (3 paired
improvements and 6 losses against v1, 21 ties), so do not replace v1 with
this variant. Both experiments used the same baseline candidate pool and
cue inputs. This historical proxy supplies approved benchmark documents
to both arms; it does not model shadow hydration coverage, production feed
preferences or independent user ratings.

In the actual-route 45-scenario sandbox all 135 restricted fixture posts
stayed out, cleanup passed, and the 40 measured baseline orders matched
the corresponding v1 run. The guarded arm ordered 15 of those pages
differently from the v1 candidate; that is not evidence of preference.

## Offline release evidence

The offline comparator accepts an optional `--holdout-end` (exclusive). With
`--promotion-policy policy.json`, it requires both holdout bounds and a stable,
pseudonymous `evaluation_unit` for all requests by the same evaluation viewer.
Do not derive that identifier from a raw email, phone number, or public handle.
Freeze policy before inspecting results. Its keys are `languages` (the explicit
required language inventory), `min_units`, `min_judgment_coverage`,
`min_latency_samples`, `min_privacy_fixture_units`, `max_p95_ms`, `max_p95_delta_ms`, `overall_ndcg_gain`,
and `allowed_drops` (each of `ndcg10`, `recall100`, `recall_pool`, `bpref`,
`judged_coverage10`, `unique_authors10`, and `slot_fill10`). Tolerances use the
metric's own units. The policy does not assume which 36 languages are approved.

The report requires overall, each tenure, each policy language, and each
language/tenure intersection. It averages paired quality differences within
evaluation units, then gives units equal weight. It applies conservative
multiple-comparison-adjusted normal bounds across required quality checks;
these are approximations and do not correct biased labels, selection on the
holdout, or dependence across units. Latency uses the same requests on both
sides. Pool recall separates candidate coverage from order; bpref provides a
second ranking measure for incomplete human judgments. Re-review input
representativeness before opening any canary. See [NIST on incomplete judgments](https://trec.nist.gov/pubs/trec20/appendices/measures.pdf)
and [Microsoft's experimentation guardrails](https://www.microsoft.com/en-us/research/articles/patterns-of-trustworthy-experimentation-during-experiment-stage/).

Exit 1 indicates forbidden candidates or selected posts on either side, 2
indicates invalid input, 3 indicates insufficient release evidence, and 0 with
the policy only means eligible for manual review. This tool never changes
server settings. It does not replace a real relevance corpus, runtime
guardrail evidence, or approval. Keep judgments and recapture data in an
authorized private environment; do not commit them to the repository.

Hybrid v4 ignores disabled topics during keyword retrieval, scoring, and
diversity. The rich SQL and vector diversity recheck the active embedding
revision in their own consistent read, closing the gap between separate
semantic retrieval and ranking reads. ANN never raises a stricter operator
budget. Repeating the same rank preferences preserves existing cursors;
changed languages, changed learning state, or explicit reset still invalidate
them. Existing access controls always apply.

Identical interest sets also preserve cursors. Impression receipts verify the
whole batch before writing, recheck the snapshot revision, and apply the
daily quota to eligible new receipts in one statement; duplicates do not
consume quota, and an over-budget batch writes nothing. Following, Saved,
search, trends, and ranked replies have bounded projection queries.
Search without any indexable positive term does not scan the discovery corpus.

### Capture the same retrieval pool for both rerankers

On a named disposable cluster (`cluster_name=anuxeve-updates-rank-lab`),
`updates-rank-capture --pair EVALUATION_ACCOUNT_ID` loads a digest-checked
candidate artifact. It reads one candidate pool and produces both final
slates, with a shared retrieval order. It exports opaque post/author IDs,
not account IDs, content, or derived features. Use only approved frozen
evaluation data with opaque case identifiers. The legacy single-arm capture
continues to support retrieval comparisons and feature export.

Wrap each paired capture as `{"request_id":"opaque-case","pair":{...}}`.
Put the separate human-judgment cases in JSONL with `request_id`,
`evaluation_unit`, `timestamp`, `language`, `tenure`, `judgments`, and
`forbidden`. To assess latency, add `latency_ms` with matched independently
measured `baseline` and `candidate` request latencies. Pair-capture time is
not serving latency and is never substituted for it.

Run `python tools/assemble_updates_rank_holdout.py JUDGMENTS.jsonl CAPTURES.jsonl HOLDOUT.jsonl`.
It rejects missing/duplicated cases, mixed model versions, mismatched
retrieval order, unsupported fields, and existing output files. It writes
a private output plus a receipt with the SHA-256 and model versions, not
the underlying IDs or labels. Use that output with the existing evaluator.
A paired reranker capture cannot establish improvement in candidate retrieval. V3 paired captures do include the fixed retrieval source masks from the shared pool. After assembly the evaluator reports, by cohort, judged relevant items missed in retrieval versus retrieved but outside either arm's top ten, and eligible, relevant, and exclusively relevant candidate totals by source. Attribution can overlap; the report includes counts, not post or viewer identities. V2 captures still work without this diagnostic. These are observations against the independently judged inventory, not a label-free quality signal or a replacement for separately comparing retrieval variants.

### Bind the artifacts reviewed

Paired capture v2 includes the candidate artifact's full SHA-256. Preserve the
assembler's JSON receipt privately (redirect its standard output to the
receipt file). For promotion assessment, additionally pass the exact reviewed
policy digest, holdout receipt, and candidate artifact:

```sh
python tools/evaluate_updates_rank.py HOLDOUT.jsonl \
  --holdout-start START_ISO_UTC --holdout-end END_ISO_UTC \
  --promotion-policy POLICY.json --policy-sha256 REVIEWED_SHA256 \
  --holdout-receipt RECEIPT.json --candidate-artifact MODEL.json
```

The evaluator hashes the holdout bytes as it reads them and refuses altered
holdout bytes, inconsistent capture versions, different model bytes, and
policy edits after review. A qualifying report includes the exact digests and
holdout interval. This is artifact identity, not proof of human judgment
provenance or authorization. Never commit any private holdout, archive,
or policy with sensitive notes. The tool still cannot activate a model.

Fresh and cursor-based For You projections have the same 850 ms read budget
as the secondary feed surfaces. Reused projections retain their 300 ms budget
and hold the reuse slot until delivery. A time-budget failure becomes a
retryable 503, not a missing cursor or an authentication error.

Search, trends, and ranked reply reads share a separate per-process discovery
lane: two concurrent operations, at most one per viewer. They shed work
without queuing, with a retryable 503, and never occupy the For You ranking
or reuse slots. The 850 ms budget includes the search/trend rate-limit lookup
as well as projection. Opt-in aggregate logs report admitted discovery
latency, shed requests, and timeouts independently. These are starting limits,
not measured multi-replica capacity. See [AWS Builders' Library on load shedding](https://aws.amazon.com/builders-library/using-load-shedding-to-avoid-overload/)
and [Google SRE on avoiding cascading failures](https://sre.google/sre-book/addressing-cascading-failures/).

The lexical worker now waits after each turn, adding a randomized offset.
A failed batch backs off from a four-second baseline to a 48-second cap
before jitter, then resets after a healthy turn. The author and legacy repair
cursors have separate deadlines. The operator status distinguishes ready,
leased, and retried lexical jobs; aggregate serving logs expose batch,
retry, and repair signals even when there is no feed traffic.

### Repeated public media (hybrid v5)

The rich For You ranker uses the already-stored upload SHA-256 to softly
demote repeated, byte-identical single attachments after first selection in
the same slate. It looks at no more than two attachment metadata rows per
candidate. It does not hash media at request time, log digests, compare
private or connections-only posts, score albums, or remove a post. Following,
Saved, search, and the narrow fallback are unchanged. The v4 and v5 paired
evidence formats both remain readable; model and baseline versions must match.

This does not recognize cropped or re-encoded files. [Meta PDQ](https://github.com/meta/ThreatExchange/tree/main/pdq)
and [vPDQ](https://github.com/meta/ThreatExchange/tree/main/vpdq) are reference
implementations for evaluating that next step on an independently judged
set before applying any perceptual threshold. Neither is a dependency.

### Optional near-duplicate photo ranking

Exact media reupload handling remains enabled in the rich For You ranker
(`hybrid-v5`). The first-party, dependency-free photo signal
(`hybrid-v8` and the matching learned revision) is off by default.
`ANUXEVE_UPDATES_PHOTO_SIMILARITY=true` requires the signature and privacy-epoch columns plus both trigger guards.
Missing schema leaves ordinary Updates and exact reupload handling available.
Evaluation capture refuses a requested v8 run if those guards are unavailable. V8 keeps the primary V7 area
pooled gradients and only uses a long-baseline backup when either valid
primary is missing. The backup requires contrast spread through all four
quadrants and tighter shape, color, and bit distance cutoffs. It never
overrides disagreement between two valid primary signatures, and it does
not read legacy v1 or v2 signatures.

When explicitly enabled, each new JPEG or PNG may carry a short internal
signature in its attachment row while pending. At publication the deferred
trigger clears it for restricted audiences, private authors, held posts,
replies, quotes, and multi-attachment posts. It is never exposed in API
responses or evidence exports and is removed with the attachment. This is
not a deletion of the attachment itself.
Eligible publication stamps the author's photo privacy epoch. Going private
increments that epoch and queues cleanup atomically without scanning the
author's posts. Going public again cannot re-enable an old signature.
Maintenance clears up to 128 revoked signatures for one queued account and
64 unstamped legacy signatures per pass. It skips writes already in progress
and retains unfinished queue entries. It runs even with the photo-ranking
flag off while Updates maintenance is enabled. Ranking ignores those
signatures immediately; physical metadata cleanup is eventual, not a
deadline guarantee. Pending uploads, current-epoch signatures, attachment
bytes, and exact digests stay untouched.
Exact byte deduplication remains independent. Serving only reads the
near-match signature from an eligible public original by a non-private
author with exactly one photo, fetching both rank keys in one bounded lookup,
not image bytes. A close
photo to an already selected representative gets a bounded penalty (1 point
for a backup match, 2 for a primary match); a
near-match never removes a post, widens its audience, or changes Following.
Existing uploads without a signature still get exact reupload handling.
No backfill, video similarity, or crop/rotation identification is included.

Keep the flag off until a rights-cleared comparison measures misses on
resized/re-encoded photos and false matches among unrelated lookalikes
(e.g., memes, screenshots, portraits, and low-detail images), along with
serving cost. It is a full-frame diversity heuristic, not Meta PDQ, a
moderation action, or an originality/ownership verdict.

#### Offline similarity review

From a trusted local workspace with rights-cleared study images, use:

```sh
ANUXEVE_UPDATES_EVAL=isolated ./anuxeve updates-photo-review STUDY_ASSETS < pairs.csv
```

The CSV is deliberately restricted to four unquoted fields with the exact
header `label,cohort,left,right`. Labels are `same` (visually the same
photo, different bytes) or `distinct`. Use one of `resize`,
`jpeg-reencode`, `format-change`, `crop`, `rotation`, `lookalike`,
`screenshot`, `low-detail`, `unrelated`, or `other` as the cohort.
Names are simple JPEG/PNG filenames under STUDY_ASSETS, with no
subdirectories or symlinks. Do not run on production media or identifiers.

The command exercises the same upload signature and matching logic without
a database or network. It rejects exact-byte and repeated/reversed pairs
even if aliases are renamed. Its aggregate report separates abstentions
from scored errors, includes misses and false matches by cohort and backup
match attribution, and gives
an ordered study digest for comparison. A missing denominator is null,
not zero. Repeated photos across different pairs can correlate the errors,
so report independent source coverage separately and do not interpret
the observed rates as population-level guarantees. This is not a latency
measurement or permission to enable the feature.

#### Independently labelled archival hard negatives

`tools/updates_photo_archive_sources.json` pins four Library of Congress
Wright Brothers photographs by catalog item, exact JPEG URL, byte digest,
credit, and rights advisory. Two explicitly labelled distinct-exposure
comparisons cover a same-glider lookalike and two flights against sparse
backgrounds. Only these catalog- and visually reviewed negatives are emitted,
along with five transformations per original. All four belong to one
archival source cluster. Keep them together in any split; this is
correlated diagnostic material, not a new representative holdout.

Save the pinned JPEGs as `SOURCES/<id>.source` before preparing the local
material. The preparer does not fetch images or execute the matcher.

```sh
python3 tools/prepare_updates_photo_pilot.py SOURCES NEW_ARCHIVE \
  --source-lock tools/updates_photo_archive_sources.json
cmp tools/updates_photo_archive_material.json NEW_ARCHIVE/material.json
```

The source manifest excludes the earlier USGS pilot and holdout by digest
and rejects repeated source URLs or byte hashes. Only use this frozen set
when the receipt matches. No matcher score, rollout decision, or production
media is part of this archive.

#### Contemporary public photo and screenshot comparisons

`tools/updates_photo_contemporary_sources.json` pins six public sources
across three clusters: separate NASA eclipse captures, separate NPS
photographs of the same lighthouse, and different GIMP dialogs with similar
chrome. Each distinct pair was checked against its source and visually
labelled without the matcher. The manifest records credit and usage terms;
no source images or generated derivatives are stored in the repository.

```sh
python3 tools/prepare_updates_photo_pilot.py SOURCES NEW_CONTEMPORARY \
  --source-lock tools/updates_photo_contemporary_sources.json
cmp tools/updates_photo_contemporary_material.json NEW_CONTEMPORARY/material.json
```

The 33 pairs include three labelled distinct comparisons and five
transformations of each original. Keep each cluster together when
splitting results. The two photographs or screenshots within a cluster
and their derivatives are correlated. This is a diagnostic extension,
not a representative estimate or release gate on its own.

#### Fictional screenshot and low-detail stress set

`tools/prepare_updates_photo_stress.py` produces 288 local images and 270
prelabelled pairs from 48 original fictional posts. Distinct pairs include
18 screenshots with shared layouts but different content, six minimal
compositions, and six cross-layout pairs. Each original contributes three
supported full-frame transformations and two diagnostics (crop and rotation).
The script needs no network, user media, or production credentials.

```sh
python3 tools/prepare_updates_photo_stress.py NEW_STRESS
cmp tools/updates_photo_stress_material.json NEW_STRESS/material.json
```

The checked-in receipt pins the labels, generated bytes, and encoder
versions. Require the receipt to match before using these as the frozen
fixtures. If reviewed, compare primary-only and with-backup for the same
inputs. Report false matches and abstentions for each distinct cohort
separately from recall. Template reuse correlates errors: this is diagnostic
stress material, not independently sampled data, rollout evidence, or a
substitute for unseen rights-cleared source photos.

#### Public-photo development pilot

`tools/updates_photo_pilot_sources.json` records eight rights-cleared
images, their credits, public source pages, exact asset URLs, and SHA-256
digests. Save each listed image to a trusted local directory as
`<id>.source`. With Pillow already available in the study workspace:

```sh
python3 tools/prepare_updates_photo_pilot.py PINNED_SOURCES NEW_PILOT
ANUXEVE_UPDATES_EVAL=isolated ./anuxeve updates-photo-review NEW_PILOT/photos < NEW_PILOT/pairs.csv
```

Only the first command prepares material. It records encoder versions,
removes metadata, and creates 40 controlled positive pairs plus 28 distinct
pairs. Five distinct pairs deliberately use the same subject family as
harder negatives. Crop and rotation are diagnostic, not supported
behavior. The saved material receipt is not a matcher result. Eight
originals with reused source photos are useful for engineering diagnosis,
not independent evidence of feed-wide false-match rates. This pilot must
not be reused as the release holdout after tuning on it.

The one authorised baseline run used `hybrid-v6` at
`16c81fa3725b26bb744c3f743e952c4b43b7a6cd`. It found
4/8 resize matches, 8/8 JPEG re-encodes, 8/8 format changes and 0/28
false matches (including 0/5 same-family lookalikes). Crops and rotations
both matched 0/8. Ordered study SHA-256:
`a698f4178ce7d92f86b130fee4f0bccd6a1a557046a58789411c9cb620fbb196`.
These are v6 results, not claims about v7 or production traffic. V7 is
a candidate change motivated by that failure and is still off by default.

#### Frozen public-photo comparison set

The 12 source photos in `tools/updates_photo_holdout_sources.json`
were selected and sealed without matcher results. None of their source
pages, URLs, or source digests is in the eight-photo development pilot.
The generator enforces that separation. The new material receipt pins
126 pairs: 60 controlled positives (12 per transform), 12 distinct
same-subject pairs, and 54 distinct cross-subject pairs.

```sh
python3 tools/prepare_updates_photo_pilot.py PINNED_FRESH_SOURCES NEW_HOLDOUT \
  --source-lock tools/updates_photo_holdout_sources.json
```

Save each referenced asset under its `<id>.source` name first, just as
for the pilot. Compare v6 at `16c81fa3725b26bb744c3f743e952c4b43b7a6cd`
against v7 with the same prepared photos and pair manifest. Require equal
`ordered_study_sha256` and 126 observations in both reports. Compare
resize recall and distinct same-subject false matches first, then
re-encoding and format changes; keep crop and rotation separate.
Do not select an arm based on observed aggregate recall that mixes
supported full-frame changes with those diagnostic categories.
This is a separate-source engineering holdout, not a release holdout:
the subjects are limited to desert, stream equipment, reefs, and snow;
there are no portraits, screenshots, memes, or representative uploads.
It cannot establish serving cost or confer authority to enable the flag.

On the 126-pair same-input comparison, v6→v7 caught 7/12→10/12
resizes, 10/12→10/12 JPEG re-encodes, and 11/12→10/12 format changes.
Both produced zero false matches, on 55→45 scored distinct pairs out of
66 (11→21 abstained). The ordered study SHA-256 was
`6b33105efb6b57412765166c70770483652ebd48cb83344b598c61853dbaf838`.
V8 is intended to address abstention and has not been evaluated here.
The observed v6/v7 results do not establish V8 accuracy or safe rollout.

### Measuring what the backup changes

The offline review's v3 report compares primary-only and primary-with-
backup decisions for the same pair and emits only aggregate counts.
The existing overall and per-cohort result fields describe the full
matcher; new paired fields show the control and count which previously
skipped pairs actually got a decision. Two signatures without a shared
comparison mode count as an abstention, not a correct rejection.
Any additional false match attributed to backup must be reported, even
if the new matcher scores more pairs. The study digest remains based on
the input photos and labels, independent of the report format.
