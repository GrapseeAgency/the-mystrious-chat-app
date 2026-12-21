# Maple resident core: original Cortex material role ledger

A compact material-ready sidecar for the existing `Original-Core-Wood-Surfaces` GLB. It changes neither geometry nor materials in the original files. Within that exact published GLB, every source node uses the same role selector. The original 2,889 Blender meshes use mesh-linked slot 0 with no object material override and no per-face material-index layer. The same role therefore resolves all 476,034 saved polygons and their 1,021,404 portable triangles.

The stored Material viewport-display RGBA can be used as an explicitly labeled native **viewport swatch**. It is not the physically rendered bark or a glTF PBR base color. The original node shader is enabled. Its authored constants, ColorBand stops/modes, and direct wiring are recorded as source parameters only, without guessing at age, light, textures, photometry or color conversion. Runtime Geometry Nodes may change generated material use and are deliberately not replayed. No app integration or baked shade is delivered.

The raw input is the exact original R11 native archive at `5593abf167cb595431aa0c5a9ca3071004fd7b8c` beside the existing portable core GLB.gz at `9e6715de1425be14e092fb7f4b8a475b12bf4279`. Reproduce using the existing pinned `make_upper_fork_pair.py` and `make_original_wood_scaffold.py`, Python 3, NumPy and zstd:

```sh
python3 extract_original_core_material_roles.py make_upper_fork_pair.py make_original_wood_scaffold.py ORIGINAL.blend Maple-R11-Original-Core-Wood-Surfaces.glb.gz > Cortex-Original-Core-Material-Roles.json
```
