# Magnolia Orchard: original grade and near-root verge

This is a pair of actual archived habitat meshes for the [Year 25 raw wood scaffold](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/3923759f54e62b702d8cbb69807f30a18d1ab4ae/assets/tree-birds/tree/reconstruction/studies/magnolia/orchard-year25-raw-wood-scaffold), not a new substrate, fabricated grass patch, or scene render.

- **Original grade:** the full four-vertex `Orchard floor • 01 only` / `Plane.001` quad, with the original static scale and altitude (world z ≈ −0.002 m, XY ±900 m). This very large grade is separate so it can be toggled off while inspecting the root window; it is not reshaped, cropped, or intended as the only visible floor.
- **Original verge excerpt:** from `Hummocks • 01 only` / `Verge • tapered leaves`, retain the **11,760 complete archived five-vertex/two-polygon components** whose vertices are all within a world horizontal radius of 1.25 m around the original specimen origin. This preserves all **58,800 original float32 vertex positions and 23,520 original polygons** in that selection; no new grass, clipped polygons, material, normals or textures. PLY faces retain their original source blade index. The original raw mesh has 126,828 components; the explicit excerpt is not a full habitat export.

Both are in the original Orchard world axes (Z up, metres). The prior wood PLY is instead in specimen-local axes: **apply its original root-to-world matrix from that wood package's sidecar** before placing it with these objects. The verge original object has an identity base and terminal authored unit delta scale after f1145. The separate `Grass • travelling breeze` modifier is not evaluated or baked. Annual litter and all nonselected grass are excluded. This package establishes original raw spatial context, not plant seating, root or grass contact, evaluated f9564, rendered grass, or a whole-tree preview.

Unpack the lossless PLY gzip before importing it as a static mesh. The original grade has no procedural replacement; its source material and UV are not exported. No decompressed duplicate is bundled. The provenance records object names, original mesh-buffer hashes, original floor transforms and world-space vertices, selection boundaries, and hashes for both compressed and uncompressed PLY.

Reproduce with Python 3.11+, zstandard and the [pinned station verifier](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/57284d50d7e779c05193db08b5ce321f374f8e87/assets/tree-birds/tree/reconstruction/studies/magnolia/orchard-cup-source-review/verify_orchard_station_ledger.py) on the import path:

```sh
python emit_orchard_root_habitat.py ORIGINAL_R10.blend NEW_OUTPUT_DIR
```

The emitter only reads the exact pinned archive and writes standalone diagnostic geometry into a new directory. It does not launch Blender, modify an original, or render.

