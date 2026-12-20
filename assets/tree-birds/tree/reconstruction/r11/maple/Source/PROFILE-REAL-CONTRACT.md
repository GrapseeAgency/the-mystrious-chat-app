# Anuxeve Profile Maple: verified source contract (read-only lane)

Pinned repository: GrapseeAgency/the-mystrious-chat-app, main snapshot
`c18a4c6a02b887535bb15e695cc252eaa9f68a58`. No app code or assets changed.

## What the visible native Profile actually draws

- Android `apps/android/app/src/main/java/app/pulse/android/mirror/MirrorProfile.kt` (blob
  `ce8d710c562a7bed28cf2048b5a4acce315cc960`), line 434 mounts the world panel and lines
  1244–1309 draw the living tree: Compose Canvas, 168dp tall with normalized 360x168 art.
  Input is style/stage/blossoms/birds/foliage. Exact style branches are willow, pine and a generic
  default. Branches, clusters and birds are programmatic curves, ovals and short paths. There
  is no Maple asset load, GLB/USDZ import, or runtime mesh contract in that drawing.
  `AnuxeveWorldPanel.kt` (blob `7248cd3b644b89f8d0e63f04c444c27e0c399313`)
  independently resolves the visitor/world growth panel to the same `AnuxeveTreeDrawing` at line 310.
- iOS `apps/ios/Pulse/Features/Profile/ProfileView.swift` (blob
  `929561cb7554362d0f37d7a9cec5a4b3db4a7aac`), line 98 mounts the world panel. Lines 1906–1975
  define SwiftUI Canvas, height 168pt, same normalized layout and style cases; lines 2000 and
  2567 call the drawing for the owner and world fields. There is no native mesh import in it.
- Android `apps/android/app/src/offlineDemo/java/app/pulse/android/OfflineTreeGallery.kt` and
  `apps/android/app/src/offlineDemo/assets/offline_trees/v1/maple-*.webp` are an offline Gallery
  flavor. It is neither this Profile card nor a continuous growth asset. The separate main
  `maple_canopy.png` / `MapleCanopy` and bare keys PNG resource names are not loaded by either
  identified Profile living-tree drawing.
- This inspected main does not establish a Profile triangle, draw-call, texture or frame-time
  budget. The picture's 360x168 canvas and display size are layout constants, not 3D budget.

## Disabled reader (not a renderer or supported export format)

- `apps/native-profile-tree-v1.md` (blob `7edce6b8bc38b5ef79152ebd22b2c1e3718fe7dd`) describes
  opt-in, authorized, transient JSON. Neither platform constructs it on Profile appearance.
- Android `apps/android/data/src/main/kotlin/app/pulse/data/remote/NativeProfileTreeAccess.kt`
  (blob `d8ee3bbc7dc65c7c3852662e18042023076a7215`) lines 88–105 confirms
  `SURFACE_RELEASED=false`; lines 232–247 enforce exact signed HTTPS origin and response,
  private/no-store and authorization vary, a 512 KiB frame cap, and a 1–5,000ms lease.
- iOS `apps/ios/Pulse/Core/Networking/NativeProfileTreeAccess.swift` (blob
  `4cadc63f026c395339004cc92962e07db2c57d6e`) lines 71–96 and 115–117 mirror those
  limits and keep `surfaceReleased=false`.
- Android `apps/android/protocol/src/main/kotlin/app/pulse/protocol/ProfileTreeFrame.kt`
  (blob `7df2c6fc4363cfe489716b2cc8a470fd31b2d2d5`) lines 31–38 and 152–165 and iOS
  `apps/ios/Pulse/Core/Networking/ProfileTreeFrame.swift` (blob
  `d68e4860fa37ebce15f878271d503a2282caf1ba`) lines 107–123 and 157–166:
  version 1, explicit right-handed +Y-up meters and root-collar origin, 1–384 stems,
  at most two leaves per stem and at most 32 flowers, 32 birds and 2 habitat marks.
  These limits constrain permissioned JSON, not mesh/render budgets or a GLB file surface.
- `services/anuxeve/optional/profile_tree_v1.md` confirms off-by-default process/database
  gates, only a juvenile model and separate native/device/visual and live consent acceptance.

Decision: do not advertise a Blender/GLB/USDZ render as the real Profile or silently enable
reader/rendering. Use an exact-R10 whole-tree art improvement instead; a separate
renderer/permissions/platform integration lane must establish device performance bounds.
