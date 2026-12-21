# Magnolia Orchard: original sapling and juvenile wood

Two independently loadable PLYs preserve the original **Year 02** and **Year 09** raw absolute shape keys from the Orchard. Both use the same original specimen-local, Z-up metre basis. No endpoint was relocated, scaled, re-meshed, smoothed or merged into the existing adult study. These are editable source cages, not captured frames or beauty renders.

| Stored target | Authored comparison clock knot | Original wood owners | Original vertices and polygons | Highest raw Z |
| --- | --- | --- | --- | --- |
| Year 02 | f1 · 02 • Sapling | 3 axial objects + 9 flares | 1,380 / 1,218 | 0.441 m |
| Year 09 | f71 · 09 • Juvenile crown | 115 axial objects + 9 flares | 10,596 / 9,634 | 4.671 m |

The scene's short age-comparison clock is separate from the later narrative/seasonal timeline. Its f1/f71 markers and original per-owner `eval_time` action knots bind the archived key names and positions, not what the materials, render modifiers or visibility show. A wood owner appears only when that exact stored key exists; no new branch, future-axis stand-in or in-between shape was generated. A stored cage may still be tiny or have dormant/withheld visibility in the original scene. Neither cage count nor raw bounds measures frame visibility, terrain contact, foliage or rendered silhouette.

All twelve Year 02 objects are independently identified in the Year 09 file; all twelve preserve their original topology and carry changed archived position bytes. There are another 112 exact Year 09 key owners. The PLY's face `wood_object` value is the stable [published Year 25 raw wood](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/3923759f54e62b702d8cbb69807f30a18d1ab4ae/assets/tree-birds/tree/reconstruction/studies/magnolia/orchard-year25-raw-wood-scaffold/) owner index, not a row ordinal in either PLY. Each endpoint's original parent membership closes back to the common root. The JSON maps each owner to its original ID names, exact clock and buffer provenance, enabling raw source matching without copying the adult asset. To use either with the [authored habitat basis](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/062cd7c0e37093988d3f31113d06e0b57a6b8a92/assets/tree-birds/tree/reconstruction/studies/magnolia/orchard-year25-raw-wood-scaffold/Wood-Habitat-Composition/), apply the shared original specimen-to-world matrix once. Do not recalibrate grade or infer a seat from a raw overlay.

Use Python 3.11+, zstandard and the [pinned archive verifier](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/57284d50d7e779c05193db08b5ce321f374f8e87/assets/tree-birds/tree/reconstruction/studies/magnolia/orchard-cup-source-review/verify_orchard_station_ledger.py) on the import path. This process reads the exact R10 archive and exact published Year25 provenance, never Blender or a renderer:

```sh
python emit_orchard_raw_early_pair.py ORIGINAL_R10.blend Orchard-Year25-Raw-Wood.provenance.json NEW_OUTPUT_DIR
```
