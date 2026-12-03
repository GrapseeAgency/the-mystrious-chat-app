# Native botanical appearance

Autumn remains the default (`glass`). Cherry Blossom (`sakura`) and Silver Birch (`birch`) are native app appearance choices, independent of the conversation wallpaper and tint. Three.js-authored artwork is baked to original transparent stills and drawn by Compose and SwiftUI. They do not load external content, accept touches, or add animation. Existing settings and room data do not migrate.

## Botanical references

- [National Park Service: Cherry Blossom Types of Trees](https://www.nps.gov/subjects/cherryblossom/types-of-trees.htm) and [Tidal Basin Loop Trail](https://www.nps.gov/subjects/cherryblossom/tidal-basin-loop-trail.htm): the Yoshino composition uses a spreading branch habit, clustered pale blooms and no competing foliage at peak bloom.
- [Woodland Trust: Silver birch](https://www.woodlandtrust.org.uk/trees-woods-and-wildlife/british-trees/a-z-of-british-trees/silver-birch/): pale bark with dark fissures, lightly drooping twigs and pointed, toothed leaves.
- [USDA Forest Service: Sugar maple](https://research.fs.usda.gov/feis/species-reviews/acesac) and [Forest Products Laboratory species profile](https://www.fpl.fs.usda.gov/documnts/usda/amwood/246smple.pdf): five-lobed autumn leaf silhouettes and branching veins.

The illustration is newly drawn. No site photographs or models are redistributed. Each canopy is authored in [Three.js, exported as a GLB](https://threejs.org/docs/pages/GLTFExporter.html), and lit and baked offline. The same still for each theme is bundled in both native apps. No HTML, browser or live 3D is shipped.

## Release boundary

Finish the full Autumn source pass first, then Cherry Blossom and Silver Birch. Add Winter Snow fourth; run device review after implementation rather than interrupting the source pass. Compare the main tabs, room and thread, composer, sheets, profile, settings, calls and media controls on both platforms; include dark and light system settings, large text, reduced motion and an existing per-room wallpaper. Treat system-owned UI and media shown in its own colors as intentional exceptions. This is a source implementation checkpoint, not an app-wide verification result.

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
