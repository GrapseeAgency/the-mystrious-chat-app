# Native iOS reference evidence

Use a **fresh iOS simulator** (the app's regular navigation and privacy code is
live). From `apps/ios` with Xcode 16 and XcodeGen installed:

```sh
xcodegen generate
xcodebuild -project Pulse.xcodeproj -scheme PulseReferenceEvidence \
  -configuration Debug -destination 'platform=iOS Simulator,name=iPhone 16' \
  -parallel-testing-enabled NO -resultBundlePath /tmp/pulse-reference.xcresult test
xcrun xcresulttool export attachments \
  --path /tmp/pulse-reference.xcresult --output-path /tmp/pulse-reference-attachments
```

For reference geometry, use iPhone 16 in portrait, Standard Display Zoom,
default text size, English (US), dark system appearance, light status text
and a clean status bar (system clock 9:41). Record actual
`xcodebuild -version` and `xcrun simctl list devices booted` with evidence.
Use a new result path or move the earlier bundle before repeating.

| Screenshot attachment | Normal route exercised |
| --- | --- |
| `reference-01-home` | Home: signed inbox, real Story rail and five dock routes |
| `reference-02-album` | Tap Weekend Crew; assert a member’s three-photo album is incoming, shows a +2 stack with three decoded thumbnails and names the real group participants in the room header |
| `reference-03-contact` | Return to Chats, open Maya’s separate direct thread, then tap her header and wait for her username and all four scoped gallery photos to decode |
| `reference-04-sticker` | Back to inbox, tap Nora; the real transparent sticker renderer sits alongside regular conversation text |

Each scene runs as its own test with a fresh simulator app process and an
empty in-memory fixture store. Only the synthetic owner’s saved room path
is shadowed at launch; user preferences are not removed. A failed scene
does not prevent the other scenes from running. Keep running the full scheme
rather than selecting the old combined test.

Each screenshot has a sibling `-geometry` JSON attachment with the observed
simulator viewport, visible control frames in logical points, and readiness
booleans. The screenshot is kept even if a later interaction fails. If a
readiness flag is false, the frame is diagnostic only, not a verified match
for that reference. The suite checks
the detached Profile control, side-by-side camera and mic, album width, and
centering of the DM contact identity.

The suite also opens the album, verifies an individual decoded photo, exercises
the text draft ↔ mic/send transition and composer feature menu, and routes to
all four non-chat tabs. It does not place calls or deliver messages. No server,
credentials, copied media, or user accounts are needed. The test creates
original deterministic JPEG inputs and passes them only to the launched
simulator process. The fixture intercepts the reserved `pulse-reference.invalid`
origin and answers the existing signed inbox, message, room and media
contracts; the actual app verifies the media receipts and merges into an
in-memory GRDB store. It does not replace any app views, use Artboard Preview,
or run in release/device builds. The four PNGs demonstrate the listed
screens/routes; they are not a device acceptance claim.
