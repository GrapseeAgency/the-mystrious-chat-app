# Native botanical appearance

Autumn remains the default (`glass`). Cherry Blossom (`sakura`), Silver Birch (`birch`), and Winter Snow (`winter`) are native app appearance choices, independent of the conversation wallpaper and tint. Offline-authored artwork is baked to original transparent stills and drawn by Compose and SwiftUI. They do not load external content, accept touches, or add animation. Existing settings and room data do not migrate.

## Botanical references

- [National Park Service: Cherry Blossom Types of Trees](https://www.nps.gov/subjects/cherryblossom/types-of-trees.htm) and [Tidal Basin Loop Trail](https://www.nps.gov/subjects/cherryblossom/tidal-basin-loop-trail.htm): the Yoshino composition uses a spreading branch habit, clustered pale blooms and no competing foliage at peak bloom.
- [Woodland Trust: Silver birch](https://www.woodlandtrust.org.uk/trees-woods-and-wildlife/british-trees/a-z-of-british-trees/silver-birch/): pale bark with dark fissures, lightly drooping twigs and pointed, toothed leaves.
- [USDA Forest Service: Sugar maple](https://research.fs.usda.gov/feis/species-reviews/acesac) and [Forest Products Laboratory species profile](https://www.fpl.fs.usda.gov/documnts/usda/amwood/246smple.pdf): five-lobed autumn leaf silhouettes and branching veins.

The illustration is newly drawn. No site photographs or models are redistributed. Maple, cherry, and birch are authored in [Three.js, exported as GLBs](https://threejs.org/docs/pages/GLTFExporter.html), and lit and baked offline. The same still for each theme is bundled in both native apps. No HTML, browser or live 3D is shipped.

Winter Snow is an original evergreen bough carrying irregular snow. Wood, needles, and fused snow ridges are modeled and lit in Blender; the apps receive the same alpha-masked 720 × 600 plate. No weather, location, or device sensor is used. Recreate it with `blender -b -t 4 --python-exit-code 1 --python scripts/native/art/winter-snow.py -- /tmp/winter.png` and `python scripts/native/art/pack-canopy.py /tmp/winter.png /tmp/winter-mobile.png`.

## Release boundary

All four choices have native picker, persistence, artwork and theme tokens. Device review remains separate from the source pass. Compare the main tabs, room and thread, composer, sheets, profile, settings, calls and media controls on both platforms; include dark and light system settings, large text, reduced motion and an existing per-room wallpaper. Treat system-owned UI and media shown in its own colors as intentional exceptions. This is a source implementation checkpoint, not an app-wide verification result.

### Reproducing the three stills

The petal model uses [Keele University's Somei-yoshino collection](https://www.keele.ac.uk/arboretum/nationalcollectionoffloweringcherries/collection/xyedoensissomei-yoshino/) for its observed size (up to about 30 mm) and the [U.S. National Arboretum](https://www.usna.usda.gov/visit/beyond-the-tidal-basin/prunus-yedoensis) for petal color, stamens and centers. No genetic data are used to infer dimensions.

From `scripts/native/art`, run `npm ci --ignore-scripts`. For each of `yoshino`, `maple`, and `birch`, substitute the species in:
```sh
node export-canopy.mjs yoshino /tmp/canopy.glb
blender -b -t 8 --python render-canopy.py -- /tmp/canopy.glb /tmp/canopy.png
python pack-canopy.py /tmp/canopy.png /tmp/canopy-mobile.png
```
Copy the resulting transparent PNG into the Android drawable and iOS asset set for the species. These authoring tools are separate from the app builds.


### Autumn direction

Use sugar maple's ochre, burnt orange, and occasional red rather than a uniform orange wash. The [National Park Service explains the variation](https://www.nps.gov/articles/the-rise-and-fall-of-foliage.htm), and the [Arnold Arboretum records lobe silhouettes and autumn timing](https://arboretum.harvard.edu/stories/marginalia/). Reserve the canopy for peripheral atmosphere; read text against an opaque base or a distinct elevated material. Preserve badges, status colors, and system focus cues. See [Apple's contrast and adaptive color guidance](https://developer.apple.com/design/human-interface-guidelines/color) and [Android's native color-role guidance](https://developer.android.com/codelabs/jetpack-compose-theming).


### Theme roles on authored surfaces

Autumn resolves warm ink, parchment foregrounds and ochre accents at the app theme boundary. Elevation is a set of material colors, not an additional copy of the artwork. Filled Android controls choose their label ink by relative luminance; this does not claim a complete contrast audit. In iOS, root tint comes from the persisted appearance, while the seasonal background and reusable material layers follow that same selection. Android onboarding follows the app's effective light/dark setting.

Sources: [W3C contrast guidance](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) and [Material 3 surface roles](https://developer.android.com/reference/kotlin/androidx/compose/material3/ColorScheme). Device appearance, accessibility and route coverage still need the final review.

### Autumn surface review

Track both reachable shells separately; matching the artwork in the picker is not a full-app pass. This list identifies the source owners, not a claim of successful device review.

| Surface | Android source owner | iOS source owner |
| --- | --- | --- |
| Launch, signed-out and locked | MainActivity, OnboardingScreen, AnuxeveProtectedOnboarding | RootView, OnboardingView, PulseAppLock |
| Inbox, filters, folders, archived and saved | MirrorRoot, MirrorHome, MirrorSubPages, MirrorProfileExtras | ChatsView, MirrorRootView, SavedLibraryView |
| Room, replies, forward, media, calls and live controls | MirrorRoom, MirrorRoomActions, MirrorRoomInfoPage, MirrorRoomLive, feature-calls overlays | ChatRoomView, ThreadView, ForwardSheet, MediaPickerSupport, Calls and VoiceRooms |
| Contacts, discovery and moderation | MirrorContacts, AnuxeveGlobalChatPanel, MirrorGroupManager | ContactsView, UserPageView, SafetySheetView, ReportPanelView |
| Profile, settings, outbox and appearance | MirrorProfile, MirrorProfileExtras, MirrorSettings, alternate feature-settings | ProfileView, ProfileEditView, SettingsView, BlockedListView, DraftsOutboxManagerView |
| Stories, sharing and Hub | MirrorExtras, ShareInSheet, MirrorHub and MirrorHubAppPage | StoryComposerView, StoryViewerView, ShareInSheet, HubView |

Final review follows the real app routes with the native default appearance, light and dark settings, large text, and an existing chat wallpaper. Include first launch and restart, selecting another preset and restoring Autumn while a draft is open, portrait/landscape, loading/empty/error cases, and native system bars. Do not reinterpret fixed moderation colors, unread markers, system consent prompts, user-selected colors or real photos/video as theme defects. The visual state of a view-once attachment must not be changed to make the theme more visible.


### Reachability and acceptance

The source review follows the actual app roots, rather than counting every unused
Compose implementation as a second shipping shell.

- **Android:** `MainActivity` mounts `MirrorRoot` for signed-in accounts. Its
  children are the home and Spotlight, contacts and discovery, Notifications and
  Spark requests, calls, profile and the settings/Hub routes. Chat room, media,
  share-in, app lock, incoming calls and the session-owned Voice/Stage/Space
  overlays are separately presented and can bypass tab chrome. The classic
  `ChatRoomScreen`, `CallsView`, and `SettingsRootScreen` are not mounted from
  the active root. Shared feature-module controls still count when a live
  route imports them.
- **iOS:** `RootView` has the standard tab shell and the Settings-enabled
  `MirrorRootView` audit shell. Both are reachable. Root owns the lock, invite,
  share-in, saved, stories, and call presentations regardless of the shell.
  Follow room-local sheets and viewers from **both** room implementations;
  inspecting the inbox alone does not establish room coverage.

| Reachable family | Source coverage to trace before signing off |
| --- | --- |
| Startup, identity, lock | Cold load, recovery, onboarding, account switch, lock and permission prompts |
| Dock, Home, Spotlight | Dock variants, unread and selection, recents, results, empty/failed searches, archive, folders |
| Contacts and Notifications | Discovery, directory, profile navigation, unread rows, Spark pending/failed/empty/paged states |
| Rooms and conversation tools | Header, jump, history, replies, threads, scheduled, reminders, roles, invites, menus, polls, games, boards, stickers, affordances on protected content |
| Composer and media | Idle, focus, pending/disabled/failed/retry, captions, recorded voice, attachment previews, story edit and publish, native share-in |
| Profile, privacy, settings | Visitor and owner, appearance/restore, per-room overrides, editor, audience, voice bio, membership, destructive confirmation, offline settings |
| Calls and live rooms | Incoming, active, ended/error, voice and video, controls in their selected/disabled states, Voice/Stage/Space |
| Hub | Catalogue, app and category details, community, connectors, balance and recovery states |

A route passes the **source** gate when its base, app-owned controls and states
use the active native theme or have a documented exception. It is not enough
that a parent supplies the background. Keep wallpaper tint, user photos and
aura art, drawn ink, real media, call/presence/destructive semantics, and
system-owned consent or navigation UI independent. The shell uses the same
artwork registry as Appearance, with optional ambient effects kept subdued.
Do not mark the device gate passed from code review or a successful push.

### Nested settings review map

The shipping Settings entry points are Android `MirrorRoot → MirrorSettingsScreen`
and iOS `RootView → SettingsView`. The iOS Settings sheet also owns the
handoff to profile editing, blocked accounts, and drafts/outbox. These edges
matter even when the app uses the alternate iOS inbox shell.

| Destination family | Source ownership and remaining review |
| --- | --- |
| Account, privacy, support | Android Account and Privacy sections; iOS account/privacy cards, Security and Support panels, Blocked List. Check remote error and retry, semantic warning, and destructive confirmation separately from regular buttons. |
| Appearance and chat | Android Appearance and Chat sections and picker menus; iOS appearance/chat cards and per-room appearance in the chat feature. Check persisted Restore Autumn and ensure local wallpaper remains independent. |
| Notifications and accessibility | Android notifications/accessibility sections and time fields; iOS notifications/accessibility cards. Include authorization denied, overnight quiet hours, and app plus system motion settings. System prompts remain outside the palette. |
| Real-time, storage, and about | Android Real-time, Data and About sections; iOS realtime/data/about and the drafts/outbox sheet. Check live/down/unknown, in-flight probes, local storage unavailable, retry and empty states. |

Shared Android picker rows and iOS static and linked settings rows now expose
their current values in the active palette; larger text places the current
value below the label where needed. This source work does not certify every
child view, system interaction, or device size.

The active Android Appearance dialogs (app theme and navigation) now use a
native modal for focus, Back and outside dismissal, with seasonal rows and
checked choices announced to accessibility services. Inline Android choices
stack where space is tight. iOS app-owned color, bubble, density, chat-filter
and availability choices use seasonal selection surfaces, multiline labels
and accessibility selection traits. System time pickers and destructive
confirmations remain OS-owned. Support forms and linked settings screens
still require their own source review.

The Android and iOS support forms now theme app-owned text entry, primary
actions, and loading states. Failed list/thread reads keep the visible draft
and retry the same destination; successful refreshes of the same ticket do
not discard an unconfirmed request. Destructive close stays visually distinct.

Privacy and local recovery source: Android Availability now uses a single
accessible selection per option; its blocked-account list and the iOS linked
sheet distinguish loading, unconfirmed reads, and a confirmed empty list.
The iOS drafts/outbox sheet separates a local recovery read failure from an
empty recovery list. These surfaces retain their existing ownership checks
and keep destructive actions distinct from regular controls.

Notifications source: the quiet-hours controls use theme-aware containers
and native time selection, with a stacked layout at larger text sizes.
Android now observes token state and checks the OS notification switch when
returning from system settings, without claiming token readiness guarantees
delivery. iOS exposes the system Settings handoff for a denied authorization.
The platform clock and authorization UIs are intentional OS-owned exceptions.

Accessibility source: Android watches the live system animation preference
and exposes it separately from the account toggle. Message reveal effects on
both apps respect either switch without removing the ability to read or gather
letters. The iOS Appearance grids reflow at accessibility sizes instead of
shrinking seasonal names. These source changes do not substitute for device
checks of contrast, Dynamic Type, or system handoffs.

Entry source: Android startup storage and account restoration show labeled
states on the active palette, with a static progress affordance under
Reduce Motion. iOS styles both account restoration and the onboarding
service check; the saved-credential error remains visible on the sign-in
handoff. System credential and biometric prompts still use native OS UI.

### Four scene compositions

The secondary stills are not generated at runtime. Autumn pairs the maple canopy
with ribbed, ochre and russet samaras near the lower margin. Yoshino blossoms sit
above a small opposite-edge study of notched petals on water. Silver Birch exposes
a narrow slice of paper bark, its lenticels and curl at the left edge, instead
of mirroring the other trees. Winter places the original snow-loaded bough over
a continuous low drift with a pressed lee edge. No art is painted on top of user
photos, caption text or controls. Native Increase Contrast / the in-app contrast
setting removes both the decorative plates and atmospheric tint; nonseasonal
themes, navigation, and the room's own chosen wallpaper are not changed.

Both native registries use the shorter viewport edge for specimen scale, never
stretch the plates, and crop at the margins. The compact Appearance previews use
the same placements and resource bytes as actual backdrops. Existing authored
night-only iOS shells keep their original ground rather than white type on a
light background. These are source/asset properties, not a device review.

Reproduce the original secondary studies offline:
```sh
for season in autumn sakura birch winter; do
  blender -b -t 4 --python scripts/native/art/season-edge-studies.py -- "$season" "/tmp/$season.png"
  python scripts/native/art/pack-canopy.py "/tmp/$season.png" "/tmp/$season-mobile.png"
done
```

The Android scene registry, assets and painter are shared by both native shells
in `:ui`. The alternate Chats, Saved, Settings and room surfaces no longer paint
over the chosen scene with a fixed Ember backdrop or represent it solely with
an accent dot. The custom room wallpaper layer remains above the app ground.
