# Bind original Cortex fields to the exact neutral Maple core

The binder maps the two published native POINT arrays to the exact 2,889 resident core mesh actors. Each match is by the original `source_organ_id` and the exact local POSITION accessor index (plus native-coordinate point and transform checks in Blender), not by mesh order in the recipient scene, spatial nearest matches, inferred age, or material names. The caller may reorder objects, but must not reorder or otherwise change their local vertices or face indices. The native Cortex role is stored as metadata; the binder does **not** assign or bake a shader, change geometry, or color the tree.

The three inputs are the original core surfaces GLB.gz at `9e6715de1425be14e092fb7f4b8a475b12bf4279`, its Cortex POINT sidecar at `cbf8d9d07f3a8c88151b3a3174db1fb17648e009`, and the original Cortex material role ledger JSON at `8b81697ed57fdd0c68e2327eff7217056f976d5c`. The binder verifies complete file SHA-256s and the exact decompressed input and field coverage. The original stored data has no evaluated age, season, lighting, camera, or view claim.

Run mapping-only with standard Python; it does not import Blender:

```sh
python3 bind_original_core_cortex_fields.py Maple-R11-Original-Core-Wood-Surfaces.glb.gz Maple-R11-Core-Cortex-POINT.f32.gz Cortex-Original-Core-Material-Roles.json
```

There is a separate future opt-in mode `--apply-to-current-blender-scene` for a permitted Blender 4.3.2 session already containing the exact editable neutral core. It opens and saves no .blend, rejects foreign/modified meshes or preexisting field names, validates the complete recipient before adding anything, and checks written attr bytes or cleans up newly added attrs on failure. This native mode has **not** been run. A loaded app, modifier output, reindexed geometry, or camera-ready render is not a supported join target.
