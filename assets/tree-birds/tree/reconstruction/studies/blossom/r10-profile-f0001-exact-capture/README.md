# Yoshino R10 Profile: Two side shoots

This archive captures frame 1 of the exact original Yoshino R10 Profile in
Blender 4.3.2. “Two side shoots” is the original timeline marker. It
preserves the eligible evaluated **viewport** mesh scene, the original
`Fork / Portrait` shot and `Profile | 390 × 844` camera, and the original
world zero and trunk transform. XYZ is Blender Z-up, with native metric
scale 1; no new calibration, rescaling or centering was applied.

- **2,049 eligible mesh occurrences:** 2,024 direct, 25 instances, 1,612
  distinct evaluated mesh prototypes.
- Source-role labels: 1,503 original woody-collection rows, one original
  trunk, one nursery-forks row, one young-crown actor/carrier, one named
  bird/rig helper and 544 unclassified source rows. Role labels can overlap.
- The native **Icosphere** rig helper is preserved as one direct eligible
  mesh row. It is not a bird or evidence of visible art at this frame.
  The separate original frame-203 shot previously showed helper pixels;
  this f1 geometry archive does not claim any helper or bird raster pixels.
- 16 rows failed the original camera/render object-flag filter and 30
  mesh rows had empty geometry. Eight cameras, four empties and one
  armature are counted as nonmesh rather than converted.

The unchanged source is
[Yoshino-R10-Nursery-Cork-Profile.blend](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/466d4ace97822c9538bf83e893dc6c7911159b8d/assets/tree-birds/tree/reconstruction/r10/blossom/Master/Yoshino-R10-Nursery-Cork-Profile.blend)
(SHA-256 `8261639dea8499390d9a2de2b04109e5b2cb45891a07164632e462376375f203`).
The author source preserves evaluated positions, original affine occurrence
transforms, corner normals, triangle/corner/face correspondence, UVs and
effective material slot identities. It does not bake native materials or
lighting, reproduce the render dependency graph, claim camera visibility,
prove seasonal timing/motion beyond this frame, or integrate the app.

Keep `manifest.json` and all 37 `.part` files in the same directory,
without adding documentation files inside that directory. To fetch or copy
the binary data, keep the original bytes and exact names; do not extract
parts separately. With Python 3 on a system that supports regular
same-filesystem hard links:

```sh
python segment_f0001.py Yoshino-R10-Profile-f0001-segments Yoshino-f0001.meshzip
```

This checks the part sizes and hashes, full ordered archive SHA, ZIP
contents and the original source/frame before creating a new file without
replacement. Reassembled archive: **44,773,807 bytes** (123,492,717 decoded),
SHA-256 `a4a5c87cebc0c3dc6493072483e45ac3e3e8f82d5ad5d9e8cf47de7762fa3eef`.
The earlier f1 attempt exceeded a 42 MiB packed limit during metadata append
and released no output. The successful author kept strict 64 MiB packed
and 145 MiB decoded limits and unchanged native machine guards.
