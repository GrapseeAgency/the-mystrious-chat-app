# Maple juvenile wood: editable derivative
**Dated checkpoint:** 2026-12-22 (Dhaka). **Authored source pose:** main-study frame 49.

`Maple-R11-Main-f049-Editable-Static-Derivative.blend` is a small standalone Blender 4.3.2 edit file made from the published neutral juvenile GLB at commit `900e4b2edc9d0915729e3c4a7db3fd3ae0532f7b`. It is not the original Blender master, an R20 assembly, a native evaluated shot, or a finished tree. It has 55 individually editable flat triangle meshes, 10,080 vertices and 19,940 triangles. Original source-organ IDs and source-parent IDs are custom properties; the latter are metadata, not active Blender parenting. Positions, transforms and triangle order matched the pinned source before saving. No smoothing, camera, animation, terrain, birds, foliage, render or app integration was added. The file was not cold-reopened.

The compressed file is 233,794 bytes, SHA-256 `c8e5bb9934c370349d6cfe441a2d6ed3f4a51271271d2548fdd0fe285c42acb8`. The static SDNA audit inspected both whole saved path fields and their data after NUL, not just the visible strings. The relative placeholder is neutral; any remaining filler is benign. The detailed evidence is in `receipt.json`.

The author operates only on the exact read-only `Maple-R11-Original-Juvenile-f049.glb` (313,988 bytes, SHA-256 `3db5468b6aa0eeb8b523745abe50b85b3cf40b3ff7b28fef02d89225a052af6c`) from the parent `Original-Juvenile-Main-f049` study. Working in a new empty directory, with the pinned offline Blender installed, use its factory startup to author a new derivative; do not use this command to overwrite a file.

```sh
blender --background --factory-startup --disable-autoexec --offline-mode --threads 1 --python-exit-code 17 --python author_maple_f049_editable.py -- Maple-R11-Original-Juvenile-f049.glb
```

The author prints one path-free JSON payload prefixed `MAPLE_EDITABLE_RECEIPT`. Save that JSON payload alone as `author.json` and run the optional static auditor (Python 3 and zstd). Re-authoring can change nongeometry bytes such as Blender bookkeeping, so the published file’s digest describes the exact delivered bytes, not an asserted regeneration hash.

```sh
python3 audit_maple_f049_blend_paths.py Maple-R11-Main-f049-Editable-Static-Derivative.blend author.json
```
