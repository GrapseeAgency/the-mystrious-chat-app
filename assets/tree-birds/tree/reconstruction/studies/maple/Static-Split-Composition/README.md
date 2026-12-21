# Maple: core + laterals, by reference

This Python 3 standard-library loader writes a glTF 2.0 scene descriptor for the two existing authoritative static source studies. It does not create a new GLB, copy geometry into the descriptor, alter either source, weld branches, evaluate modifiers or render. The output coordinates and actor lineage remain the source originals. The originals are untextured geometry studies; there is no age, season, rendered visual, production or app claim.

| Exact file needed next to the generated descriptor | Pinned study |
| --- | --- |
| `Maple-R11-Original-Core-Wood-Surfaces.glb` (decompress the published `.glb.gz` first) | `Original-Core-Wood-Surfaces` at `9e6715de1425be14e092fb7f4b8a475b12bf4279` |
| `Maple-R11-Original-Lateral-Surfaces.glb` (already uncompressed) | `Original-Lateral-Surfaces` at `0b1ca6ab13ec3441e444d54536fc49dd3a483004` |

Place the two originals and descriptor in one directory. A viewer must support relative external binary buffers. Here the buffer URIs use the original GLB names and byte ranges inside their BIN chunks; the viewer should read their bytes as buffers, not recursively parse them as scenes. No special extension is used. Relative external buffers follow the [glTF 2.0 buffers and buffer views specification](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html#buffers-and-buffer-views). Importer interoperability was not tested.

```sh
gzip -dc Maple-R11-Original-Core-Wood-Surfaces.glb.gz > Maple-R11-Original-Core-Wood-Surfaces.glb
python3 compose_maple_studies.py > Maple-R11-Core-and-Laterals.gltf 2> receipt.json
```

The descriptor has three named scenes: both groups, core only, and laterals only. The flags `--scene both`, `--scene core`, and `--scene laterals` choose the default. All 3,381 meshes are individually named and remain separate nodes. Repeat `--hide-core WOOD_ID` or `--hide-lateral SOURCE_NODE` to take particular actors out of the named scenes without modifying any original records or bytes. IDs use the original extras: `source_organ_id` for core and `source_node` for laterals. This is nonrecursive by design: hiding a host does not hide a lateral. A viewer with a node visibility interface can also use the two groups and original named actors directly. The loader does not install or implement a viewer.

`--core` and `--laterals` accept explicit read paths for the exact pinned filenames. For source authoring only, `--core` can read the published exact gzip; the descriptor still references the decompressed basename and that file must exist for consumption. The receipt attests to source identities, actor selection and the exact unchanged accessor byte ranges, not to rendering.
