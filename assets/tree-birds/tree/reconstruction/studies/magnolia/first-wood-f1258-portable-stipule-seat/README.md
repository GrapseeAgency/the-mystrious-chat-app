# Magnolia Orchard f1258: original two-half stipule on the stem

This GLB carries the exact original same-frame stem and one two-half **young stipule casing** from First Wood f1258. A stipule casing is leaf-associated tissue, not a winter flower bud or a bloom. The preserved nursery instances are **02** (Velvet half A, original ID prefix [0,11]) and **08** (half B, prefix [0,1]), both emitted by Field / Nursery flush in the same capture. They share their original world origin. Neither half has been repositioned or reconstructed. This study does not reuse the floor from the [separate f1258 soil portability scope](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/7f9dbc113ca763525fc27ee6dea5dad8b8144b57/assets/tree-birds/tree/reconstruction/studies/magnolia/first-wood-f1258-portable-stem-grade/).

The two scene views show the same three meshes, with newly authored overview and seat-detail cameras. No floor, lamina, bloom, shading, motion, renderer, or app work is included. Both halves retain their real skin and fibre surfaces. Archived material names and native face slot assignments are preserved as data only.

The standard triangle primitives use unchanged source Float32 positions and original world affine values. Mesh extras reference lossless original native int32 edge pairs, polygon corners and polygon offsets; the two casing meshes also preserve their original face material-index bytes. The untriangulated surfaces remain recoverable without copying the source capture. Generic GLB editing or export tools may drop these custom archive references.

The static decoder recovered **17** original Half A and **29** Half B basal skin edges that strictly cross the original stem surface under both diagonals of its original quads. The measure uses original skin-slot edges whose endpoints are both in the first 3 mm of the donor's local X coordinate, excluding fibres from the evidence. These are same-capture geometric intersections, not a new runtime or biological development claim.

Reproduce using the already-published detached First Wood capture and geometry receipt, with the [pinned archive parser](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/57284d50d7e779c05193db08b5ce321f374f8e87/assets/tree-birds/tree/reconstruction/studies/magnolia/orchard-cup-source-review/verify_orchard_station_ledger.py) on the Python import path. The extractor reads bytes only. The decoder uses pygltflib 1.16.5 and NumPy.

```sh
python emit_first_wood_stipule.py Magnolia-First-Wood.blend Magnolia-First-Wood.geometry.json > Orchard-f1258-Stem-and-Original-Stipule.glb
python audit_first_wood_stipule.py Orchard-f1258-Stem-and-Original-Stipule.glb Magnolia-First-Wood.blend Magnolia-First-Wood.geometry.json
```
