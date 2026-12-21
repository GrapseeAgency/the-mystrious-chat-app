# Magnolia Orchard Year 25: original cork POINT inputs

The lossless binary sidecar adds just three saved wood shader inputs for all **63,777 source vertices**, across **1,025** exact wood owners: `FW Cork born` (one float), `FW Cork coordinates` (three floats) and `FW Mature cortex` (three floats). It contains no copy of the Year 25 positions or topology. These are the original stored shader fields, not new UVs, sampled colors, evaluated values, or PBR.

Use only with the [exact published Year 25 raw wood PLY and owner provenance](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/3923759f54e62b702d8cbb69807f30a18d1ab4ae/assets/tree-birds/tree/reconstruction/studies/magnolia/orchard-year25-raw-wood-scaffold/). The extractor verified every original owner's absolute Year 25 XYZ coordinate bytes in the exact order of the corresponding published PLY vertex slice. The stable owner index and `first_vertex` are from that published provenance. The per-owner raw POINT field fingerprints also reproduce the [independent original bark-role map](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/0e988f8b1b3d18956b4c9072085770eee7629386/assets/tree-birds/tree/reconstruction/studies/magnolia/orchard-year25-raw-wood-scaffold/Original-Bark-Source-Roles/).

After gzip decoding, each of the three field blocks contains contiguous original little-endian float32 components in the **global published PLY vertex order**. For field `f` and owner-local vertex `j`, take `4 * component_count` bytes at `f.byte_offset + 4 * f.component_count * (owner.first_vertex + j)`. The provenance gives the exact offsets/checksums; no numeric transforms or unit changes were applied. Storage is not interleaved between fields.

This is a strictly pre-modifier input supplement. The original shader nodes, materials, runtime `Velvet crease`/Forkline outputs, additional Imprint values, grade, rendering and appearance are not included. It cannot by itself reproduce the native bark.

The extractor accepts only the pinned read-only original archive (as data), published wood provenance, published PLY gzip, and published role JSON, using the [pinned station SDNA reader](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/57284d50d7e779c05193db08b5ce321f374f8e87/assets/tree-birds/tree/reconstruction/studies/magnolia/orchard-cup-source-review/verify_orchard_station_ledger.py) on the Python import path. It never launches Blender.

```sh
python emit_orchard_raw_cork_fields.py EXACT_R10.blend Orchard-Year25-Raw-Wood.provenance.json \
  Magnolia-Orchard-Year25-Raw-Wood.ply.gz Orchard-Year25-Wood-Original-Roles.source.json NEW_DIR
```
