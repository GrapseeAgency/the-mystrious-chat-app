# Original Wisteria early cedar training, frame 420

This is a standalone **evaluated geometry capture**, not a render or a GLB. The unchanged [R10 master](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/132e22928a3ee7e3981af66b7e35f8f9a3cb076b/assets/tree-birds/tree/reconstruction/r10/wisteria/Master/Wisteria-R10-Living-Bark.blend) was evaluated at f420, scene `Ochiba • Japanese wisteria`, in Blender 4.3.2 with autoexec and networking disabled. The original `Fujidana · matched front` camera was used as an inspection station at 390×640 without altering it or changing the bound scene camera. Original captured geometry had measured left/bottom/right/top insets of 26.18 / 53.32 / 56.09 / 37.77 px in that station. These are projected bounds and native geometric first hits, not pixel, lighting, mobile-layout, or shader parity.

The archive preserves 477 distinct evaluated placements and mesh buffers, 302,505 vertices, 1,045,646 corners, 261,961 polygon records and all 521,724 evaluated triangle rows. The mesh arrays keep original per-face slot roles, evaluated corner normals and UVs, and exact evaluated world transforms. The 837 used placement/slot buckets (30 used original material roles) are **geometry partitions, not measured renderer draw calls**. The included independent readback counted 85 exactly zero-area native triangle rows; they remain unchanged in the capture. This is not a mobile optimization or a replacement asset for the app.

The eight real fibre seats/tethers each have two native provenance records: their canonical Curve and their self-carried evaluated Mesh component. Actual carrier identity, root persistent ID, material, complete surface bytes, and world placement matched before a single shared placement was written. Both rows remain in metadata. No original actor was removed by a name rule and no replacement guide was added.

The live early vine, source leaf actors and original cedar were geometrically visible (details in the [receipt](capture-verified.receipt.json)). The separate prior same-source arm4/batten4 witness measures a 31.909 mm open gap at that section; this does not imply that all other attachments are open or load-bearing. The actual studio sweep is a ray witness only and is not in the plant archive: no field soil, grade mesh, grounding, contact solve, biological season sequence, mature canopy or app playback is claimed.

## Use the exact capture

The ten [ordered parts](capture-parts.json) reconstruct the one 11,933,091-byte ZIP (whole SHA-256 `523ad49c40d19ecb848be7f825a208d865e69e69d8284d1389e92d3361b4c1fb`). No part exceeds 1,228,800 bytes. The repository contains only the parts, not a second full ZIP or a master copy here.

```sh
python3 -I rejoin_f420_capture.py
python3 -I rejoin_f420_capture.py --write-zip Wisteria-f420-Early-Cedar-Profile.meshzip
```

The independent reader first verifies every part, whole bytes, ZIP CRC and decoded member closure, actor identities, component pairing, and every typed array's digest, finite values, topology and assigned slots. Rejoin needs no Blender or network. The first command verifies in memory; the second writes only a new file after complete verification. The ZIP describes `actors.ndjson`, `stage.json`, and standalone little-endian arrays; the source coordinate frame is Z-up metres.

The [capture recipe](capture_wisteria_whole_profile_f420_self_component_exact.py) and its adjacent exact [scene role](f420-exact-scene-role-manifest.json), [fibre](f420-exact-fibre-source-witness.json) and [carrier](f420-authored-carrier-closure.json) inputs specify the original read-only capture. The producer takes the exact pinned original, literal frame `420`, and a new output path after Blender’s `--` separator. It authenticates the signed Blender 4.3.2 binary and original master. Use a separately authorized, factory-empty, offline, no-autoexec and read-only-original execution with two threads and the documented guards: 150 s, 7 GiB address space, 4,700,000 KiB RSS, 1,450,000 KiB host floor, 5,950,000 KiB free-memory start, ≤42 MiB packed/128 MiB decoded. The independent rejoin does not recapture or render.
