# Magnolia through the year

Open `Magnolia-Through-the-Year.html` from your files. The first screen already has four original Blender stills of one mature saucer magnolia: buds in winter, open flowers in spring, green foliage in summer, and autumn leaf colour and fall. There is no network request and nothing to download while viewing it.

For the three fixed-camera 3D growth poses, switch to **Three growth stages** and choose the exact three files in the `growth-packets/` folder. The sapling, juvenile first boughs, and growing crown stand on their own original cameras. The control for seasons is independent of the control for age; returning to either restores the last chosen view. If the browser does not support local WebCrypto, gzip or WebGL2, the seasonal stills still work as local image data, but the 3D side can't open there.

## One original tree, seven original views

The live asset that supplied every view was the published [R10 Lower Bough Succession master](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/e61e1e44f10e8cec011ff05e6fff7f66e6aea969/assets/tree-birds/tree/reconstruction/r10/magnolia/Master/Magnolia-R10-Lower-Bough-Succession.blend) (SHA `9f25761bc645c631be460fcfbd079863273f24b2512f6dea591a36654ef557b7`, Light-trained form). Every seasonal PNG was looked at and is embedded byte-for-byte, with original alpha, native lighting, full 203×400 raster and no crop. The native seasonal provenance is in the [dormant/spring publication](https://github.com/GrapseeAgency/the-mystrious-chat-app/commit/bff3ff4fa82c051cd56f05c4ee139846f50a7fe5) and the [summer/autumn publication](https://github.com/GrapseeAgency/the-mystrious-chat-app/commit/4fa515721fbee33e8a7ff88d4c4ddd648afa0529). The pixels were authored earlier; they were not generated or rendered here.

The three recompiled R1 packets f1258 / f3770 / f6250 were regenerated from the exact official capture archives and limited two-stipule fixed-view overlays, then admitted only if they matched the previously sealed compressed and decompressed digests. This recovers the exact former R1 data, not a new pose or the differing pre-R1 portable bytes. The two overlays retain exact actor placements, camera and structure; this 3D viewer is for the original final portrait camera at no more than 168 CSS px / DPR2, not a movable camera, native Blender shader match or close inspection.

This is a coherent offline review of seven discrete views, not a continuous growth or seasonal animation, or a claim of a real time-based installed app. No Blender/native run, app/target change, new render, device, CI or Git push. Browser pixels were not tested here. `COMBINED-PROOF.json` exercises the exact merged page in instrumented Node, including all four original PNG bytes and all three geometry routes. The actual Android/iOS app work and offline target acceptance remain separate.

## Restore

1. With the exact published source inputs available, run `python3 source/restore-inputs.py --growth` (reads pinned official GitHub files only).
2. Run `python3 source/restore-recompiled-r1.py > RESTORED-GROWTH.ndjson`. A wrong source or codec/digest refuses to admit the packet.
3. Run `python3 source/build-review.py Magnolia-Through-the-Year.html > REVIEW-MANIFEST.json`, using a new output path.
4. Run `node source/verify-combined-review.mjs .`. Results should match the existing proof byte-for-byte on the execution version used here.
