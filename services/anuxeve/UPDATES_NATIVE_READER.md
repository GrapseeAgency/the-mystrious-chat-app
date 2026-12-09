# Native Updates reader, sandbox implementation

The Updates destination in the Android mirror shell and both SwiftUI shells uses Go's authenticated Updates service. Stories, account chat, the approved dock, feature flags and production configuration are unchanged. No fallback/demo posts are seeded.

## Contract

- For You keeps its exact snapshot and ordinal cursor. Following uses the descending sequence cursor. Cross-account pages, replayed cursors and mismatched anchor responses are rejected. The existing server eligibility checks run on every page, nearby window, reply list and media read.
- Optional, session-local reading-position controls store only an opaque post ID, lane and, when needed, ranked snapshot ID. They do not send an impression, save or Nod; a missing anchor clears that position rather than resurfacing cached content.
- Following freshness binds its visible count to the current viewer and the exact head. New posts wait behind an explicit control rather than jumping the scroll. Older and ranked pages, signed audience changes and permitted media are never replaced based on a stale prefetch.
- The primary Postmark references determine the native hierarchy: centered A and spark, small authors, understated folded Nod, original media proportions, followed replies after actions and numbered photo positions. Safe horizontal gutters vary by width: 18/20 points for text; 12/16 for media. Existing shell navigation remains separate.
- Nod, saved status and negative feedback reflect **confirmed server state**. Native clients request the optional bound action receipt with `?receipt=1`; existing clients still receive HTTP 204. Neither UI publishes private Nod or save counts.
- Latest replies are bound to the viewer and discussion root. The action picker routes a simple repost or a quote to the correct original, and a reply uses a parent ID. A wrapper never becomes a reference chain. Report requires an explicit reason, confirms the exact reporter and post after commit, and can safely be retried. Hide and Not Interested are reversible with Undo. Mute is scoped to Updates; the separate, confirmed Block affects the whole account. Undo re-reads current eligibility rather than restoring cached captions. Native clients reject contradictory original/tombstone fields, undisclosed repost sources and unsupported media before rendering.
- Text publishing defaults to Connections, requires an explicit audience, and retries uncertain submissions with the **same** key and payload within the open composer. No publication is enqueued behind the user's back.
- Reader interests load from the actual catalog. Private photo and video-poster bytes are fetched through bounded authenticated requests, matched to the expected media ID/type, decoded at display size and never saved by the reader. Multiple attachments use a position and previous/next controls; original aspect ratio is retained. Account, foreground and privacy transitions are boundaries, not shortcuts around server access checks.

## Evidence and boundaries

The JavaScript HTTP journey uses only disposable loopback accounts/DB. It checks `viewerId` on feed pages, optional private action receipts, the media header, viewer+root on reply lists, and visible versus private new posts while a Following reader waits, alongside existing publication, audience withdrawal, pagination, blocking and cleanup scenarios. Use the existing `tools/run_updates_feed_journey.sh` runner; its synthetic checks do not establish human ranking preference or production capacity. A source parse is not a mobile build or device run.

The reader is an implementation baseline, **not an approved final design or a release**. Full on-device playback, attachment composing/upload, durable draft and ambiguous-send recovery after closing the composer, self-management actions and native device/accessibility acceptance are distinct remaining work. Existing optional discovery models and production/staging activation remain off.
