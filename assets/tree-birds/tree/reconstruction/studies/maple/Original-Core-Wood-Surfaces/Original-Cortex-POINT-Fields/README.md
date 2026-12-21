# Native Cortex point fields for the resident Maple core

This lossless sidecar holds the original stored Blender `bark_birth` and `bark_light` float32 point fields for all 516,480 vertices of the exact original resident-core surface GLB. No vertices, triangles, shader, material assignment, or season are added or changed. These are raw shader inputs, not RGB data, age inferred at playback, visual quality, or shader parity.

After gzip decompression, interpret the binary as two adjacent arrays of little-endian float32s: 516,480 `bark_birth` values at byte 0, then 516,480 `bark_light` values at byte 2,065,920. There is no header. For either field, each node's span begins at the sum of preceding nodes' POSITION accessor counts and spans that node's exact count. Order is scene 0 node order, then each original POSITION accessor order, not sorted by organ ID. Use only with core GLB SHA-256 `1922a0fe7c07aada99c63c5dc952f929152818625f6340b05f78fc038748d010`. Do not apply to a merged, deduplicated, reordered, or runtime-modified mesh. The same Cortex role appears in the role ledger at `8b81697ed57fdd0c68e2327eff7217056f976d5c`.

For source provenance, the original native archive is pinned at `5593abf167cb595431aa0c5a9ca3071004fd7b8c` (source Blender archive, not opened). Reproduce with the exact published `make_upper_fork_pair.py` and `make_original_wood_scaffold.py`, Python 3, NumPy and zstd:

```sh
python3 extract_core_cortex_point_fields.py make_upper_fork_pair.py make_original_wood_scaffold.py ORIGINAL.blend Maple-R11-Original-Core-Wood-Surfaces.glb.gz > Maple-R11-Core-Cortex-POINT.f32.gz 2> receipt.json
```
