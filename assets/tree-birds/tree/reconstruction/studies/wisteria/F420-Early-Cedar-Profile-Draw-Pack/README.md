# f420 Profile draw pack: reproducible source

This recipe compiles the [published f420 native capture](../F420-Early-Cedar-Profile-Native-Capture/README.md) into an indexed, material-batched **renderer input**, not a GLB and not an app integration. Use the published capture’s `rejoin_f420_capture.py --write-zip` first. Create a fresh empty directory, then run:

```sh
python3 -I generate_f420_profile_draw_pack.py Wisteria-f420-Early-Cedar-Profile.meshzip EMPTY_OUTPUT_DIRECTORY
```

The compiler authenticates the original ZIP and every source array, derives the packed data, then independently verifies every role, triangle owner and corner byte after rereading the output. The pinned output [receipt](f420-profile-draw-pack.receipt.json) records the actual checked result: **8,730,553 bytes**, SHA-256 `1099c5a7c2b82a327e811be61fc4ca4d1552353016695f25e099d7f9d47c98f1`. The generated binary is not part of this source handoff. The published 11,933,091-byte native ZIP remains the editable/source reference; do not replace it with the packed rendering representation.

## Bind one exact authored stage

- Read `profile.json` first and verify each typed member against the listed byte count and SHA-256. Upload the 477 original local-to-world matrices from `actor-matrix-palette.f32` without baking, rebasing or normalizing plant coordinates. Matrices contain exact little-endian f32 values in row-major order; `actors.ndjson` is the original captured actor metadata byte-for-byte.
- Each batch has uint32 LE indices and a 28-byte vertex stride: local float3 position at 0, exact source float3 corner normal at 12, uint32 actor ID at 24. One indexed dispatch per batch is possible without drawing each stem/leaf independently. The 30 batches are not measured device draw calls. If using a matrix texture and integer vertex attributes, store the four matrix rows in x=0…3, y=actor ID; use four dot products with the local homogeneous vertex to recover world position, then multiply by the archived world-to-clip transform. Keep row/column convention explicit. Feed the verified `linear_preview_rgba` for each original role; these are swatches, not a shader reconstruction. Sparse UVs and archive triangle ordinals are specified in the manifest and can be recovered exactly.
- Use the archived `Fujidana · matched front` optics at 390:640, depth-tested in the original Z-up metre frame. Letterbox/pillarbox any other aspect; do not crop or reset the lens. The packed manifest includes the unchanged authored camera world/projection and the derived f32 world-to-clip for the consumer. Archive normals, UVs, and the 85 original zero-area rows were not cleaned or simplified. The eight canonical Curve/Mesh provenance pairs remain in the metadata, with only one exact-equal physical placement each.
- This pack contains all 477 f420 early-training placements and all 521,724 capture triangles. The original studio sweep is **ray evidence only**, not a draw batch, background colour, or field soil. No grade or replacement cord was added; the same-source arm4/batten4 section retains its measured 31.909 mm open gap. No viewer, renderer, app, attachment/load, lighting, or device claim is made.
