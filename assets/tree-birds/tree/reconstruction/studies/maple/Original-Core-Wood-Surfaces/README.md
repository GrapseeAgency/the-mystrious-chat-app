# Maple: original resident core wood surfaces

This optional static study uses the actual saved mesh vertices and face loops of all 2,889 Japanese maple actors in the original R11 **Source woody axes** collection. It is not a tube skin inferred from the wire study. No bark material, laterals, annual extensions, separate root or foliage geometry, growth, season, original modifier result, welded intersections, render or app integration is provided. The objects are kept separate and in their original coordinates.

Decompress `Maple-R11-Original-Core-Wood-Surfaces.glb.gz` once to obtain a self-contained glTF 2.0 binary. This is ordinary lossless gzip, not a glTF extension. The binary keeps 2,889 separate mesh nodes for identity and reversible exact position+translation storage, rather than draw-call batching. Neutral untextured material; display normals are left to the importer. The packet is not an optimized runtime asset.

The producer verifies the SHA-pinned original archive at commit `5593abf167cb595431aa0c5a9ca3071004fd7b8c`, Git blob `dfd0836dffa50cb7ebb8ff1be839072fd83966c5`, under `assets/tree-birds/tree/reconstruction/r11/maple/Master/Maple-Light-at-the-Lateral-R11-Rebuilt.blend`. It reads only stored Blender blocks using two pinned source parsers. Point samples and per-node translations are the original float32 bit patterns mapped from Blender `(x,y,z)` to glTF `(x,z,-y)`; the mapping reverses without rounding. Parent IDs are metadata only. The original ordered quad and 16-corner cap loops are recoverable from the exact shared face templates specified in the GLB extras. The GLB represents those same loops by a fixed winding-preserving triangle split, not by claiming Blender's evaluated triangulation. The zero-area triangles at coincident original points are deliberately retained.

Reproduce with Python 3 (not optimized mode), NumPy and zstd. Obtain the exact `make_upper_fork_pair.py` from the `Original-Upper-Fork-f128-f136` study at `2630fc5b8aa393aa2167e7189d5ea8cc3b3c5659`; obtain `make_original_wood_scaffold.py` from `Original-Core-Wood-Scaffold` at `893f20e17367c6ef5f4f588a2f9ca5c3501ef5b8`. Both paths are under `assets/tree-birds/tree/reconstruction/studies/maple/`. Arguments are read-only inputs. The producer writes the compressed packet to stdout and its receipt to stderr after checking the decoded packet against source.

```sh
python3 make_original_core_surfaces.py make_upper_fork_pair.py make_original_wood_scaffold.py ORIGINAL.blend > Maple-R11-Original-Core-Wood-Surfaces.glb.gz 2> receipt.json
```
