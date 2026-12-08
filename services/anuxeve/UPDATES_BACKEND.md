# Updates API (backend only)

The API is separate from Stories and does not change the navigation or client UI. It is off by default. Set `ANUXEVE_UPDATES_ENABLED=true` only after the additive schema is present and the environment is approved for rollout. If the schema predicate or required tables are unavailable, the routes remain off and all unrelated APIs start normally.

Base path: `/api/v2/updates`. All endpoints require the current Anuxeve bearer session. Responses are private and not cacheable by intermediaries. A client must not keep Connections-only content for offline reading, because access may change while it is disconnected.

| Method and suffix | Contract |
| --- | --- |
| GET /feed?mode=following | Newest visible posts from followed authors plus the signed-in author. Pass back `nextBefore` as `before`. |
| GET /feed?mode=for-you | Start a fresh ranked snapshot by omitting the cursor. Continue with `snapshot` and `after=nextAfter`. Expired snapshots return 404; restart explicitly. |
| GET /feed?mode=saved | Private saved items; the same chronological cursor as Following. Visibility is checked again. |
| GET /topics | Available interest category IDs and labels. |
| GET, PUT /interests | Read or replace the current account's category IDs. PUT accepts `{"topics":["music"]}` and invalidates existing ranked snapshots. |
| GET, PUT /preferences | Set explicit language tags and whether activity affects recommendations. Accepts `{"languages":["en","bn"],"learnFromActivity":false,"resetLearning":true}`. Reset does not remove saved posts, Nods, or exact hides. |
| PUT /following/{peer}, /mutes/{peer} | Set the named relationship with `{"enabled":true}` or `false`. Follows do not grant Connections access. |
| GET, PUT /draft | An account's current draft. PUT takes `expectedRevision` and a draft, or null to discard. A stale writer receives 409. |
| POST /media | JPEG, PNG, or MP4 request body (10 MiB max), with `Content-Type` and `Idempotency-Key`. Stage and return a media ID. Unpublished uploads expire after one day. |
| GET /media/{id} | Owner preview for unpublished media; otherwise a fresh visibility decision on the attached post. Ranges are supported for video. Use `variant=poster` for the generated thumbnail. |
| POST /posts | `clientId`, explicit `audience` (public or connections), `kind` (post, reply, quote, repost), `body`, optional `media` items with `id` and `description`, optional category `topics` and `language` tag. `parentId` for a reply, `originalId` for quote/repost. A matching `draftRevision` clears the draft on commit. |
| GET, DELETE /posts/{id} | Read if visible; or author-only deletion. Deletion scrubs text and attached media and withdraws the post from projections. |
| PUT /posts/{id}/restrict | Author can narrow the audience to Connections. It never widens a post. |
| GET /posts/{id}/replies | Visible direct replies, newest first, with a chronological cursor. |
| PUT /posts/{id}/signals/{signal} | Set a private Nod, save, hide, or not-interested flag. Body is `{"enabled":true}` or `false`. No public Nod totals. |
| POST /posts/{id}/report | Submit a bounded report with `reason` and optional `details`; duplicate identical submissions are safe. Use the existing account-report and block APIs for actions against authors. |

## Ranking and visibility

For You blends followed authors, explicit and behavior-derived categories, and recent public posts. It ranks by freshness, topic match and follow affinity, reduces repetition by author, and never uses raw global engagement counts as a proxy for relevance. Signals age out of affinity calculation; suppressed posts and muted authors are checked at read time. Following does not use this ranking. A ranked snapshot stores IDs only. A later page independently checks the current audience and does not return a quote's protected original excerpt or a repost whose original is no longer visible.

A signed-in viewer can read the author's Connections posts only through an accepted connection; follows and engagement confer no permission. Public posts from private accounts are likewise limited to accepted connections. Two-way blocks apply both when reading a post and at its reference/attachment boundaries. The same policy filters a followed person's inline reply. The database source of truth for these decisions is shared with the existing Anuxeve account and connection tables.

Public references behind this architecture: [X For You source](https://github.com/xai-org/x-algorithm) and [LinkedIn Feed engineering](https://www.linkedin.com/blog/engineering/feed/engineering-the-next-generation-of-linkedins-feed). This implementation is Anuxeve-specific deterministic ranking, not a reproduction of their models.

## Release gaps

Report intake writes to a durable queue but does not substitute for staffing, appeals, or proactive screening. MP4 uploads require ffmpeg/ffprobe (included in the container), are limited to 45 seconds, and are normalized into a bounded H.264 MP4 with a generated authenticated poster. Adaptive streaming renditions are not part of this initial media tier. Client integration and production rollout are separate. Keep the flag off until the operational and review paths are ready.

## Operator review

On an authorized operator host (not over an app HTTP request), use the backend binary with its approved database role:

- `updates-moderation pending [after-post-id]`: bounded queue of posts with open reports.
- `updates-moderation inspect POST`: see the reported text, reasons, and a revision to review.
- `updates-moderation decide POST REPORT_VERSION hold|restore|dismiss OPERATOR "reason"`: review under a lock and append an audit record. A report arriving after inspection invalidates the decision. Holding a post withdraws it and its media, replies, and reference previews on the next read. Restoring never restores deleted posts and still checks current audience.

Restrict this command to reviewed operators with the minimum database permissions and private logs. This command provides human review actions; automated safety screening, operator staffing, and appeals are separate rollout dependencies.

## Recommendation engine v2

For You is assembled from independent viewer-followed, topic, emerging-author, recent-public, lexical, and optional semantic sources. Sources filter ineligible items before spending their budgets; topics get individual limits before cross-topic deduplication. All sources blend by stable post ID. The final slate collapses straight reposts of an already selected original and long exact normalized copies; it penalizes author/topic repetition and reserves up to two competitive fresh-creator opportunities per 30 positions. Following remains chronological. Access changes filter already-issued pages without changing the position of surviving posts; loading a new snapshot refills from current eligible sources.

The public discovery corpus contains only text and author media descriptions from eligible public posts. Narrowing audience, holding/deleting the post, or making the author private withdraws its index entry transactionally. Every candidate must still pass the caller's current visibility policy. The bounded repair worker fills missing public documents, including older posts published before this schema. Lexical retrieval uses category aliases in Bangla and English and works without a model. Captionless media remains discoverable via the non-text sources.

For optional multilingual discovery, provision an approved pinned 384-dimensional multilingual E5-small safetensors checkpoint in an offline local directory. Run `embedder/server.py` with `ANUXEVE_EMBED_MODEL_PATH` and a revision-specific `ANUXEVE_UPDATES_EMBED_MODEL`. In the backend set the same revision and `ANUXEVE_UPDATES_EMBED_URL=http://127.0.0.1:8171/embed`. Keep both on the same trusted network namespace; the helper listens only on loopback, does not log text, and cannot fetch model files. Use an isolated process with no outbound network or production DB credentials. See the [model card](https://huggingface.co/intfloat/multilingual-e5-small).

Embedding inference is outside the feed request. Results are written only if the same document still exists and still has the same text. Semantic selection reads a bounded eligible recent pool, uses explicit categories and enabled recent positive actions, and falls back to the other sources if the scorer is unavailable or times out. No remote vendor gets feed text. This is a bounded cosine baseline; a large corpus will need an indexed nearest-neighbor implementation selected on measured recall/latency.

## Independent ranking surfaces and measurement

- `GET /search?q=phrase`: public-only query relevance, then recency for ties; use `cursor=next` with the same phrase. Private and blocked content is never included. This endpoint uses the public lexical index, not the For You interest score.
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
- **Ranker release controls:** configuring an approved model file and hash alone leaves it unserved. Supply `ANUXEVE_UPDATES_MODEL_ROLLOUT_ID` and an explicit `ANUXEVE_UPDATES_MODEL_BASIS_POINTS` (0–10000). The account remains in a stable cohort for the same rollout ID and secret. Zero returns new snapshots to baseline; existing snapshots keep their original order until expiry. Evaluation capture can compare the model directly in an isolated database.
- **Language evaluation:** use a specific supported language tag or `mixed` per case. Reports retain per-language and per-tenure slices; do not equate support for an input tag with demonstrated quality in that language. Maintain the 36-language acceptance inventory with the product team rather than silently replacing it with an English/Bangla benchmark.
