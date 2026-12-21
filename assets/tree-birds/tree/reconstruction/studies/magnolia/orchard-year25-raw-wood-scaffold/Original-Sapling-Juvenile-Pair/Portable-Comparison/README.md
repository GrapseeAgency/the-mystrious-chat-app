# Magnolia Orchard: portable early wood comparison

This source-only compiler produces one small neutral binary glTF with separate **Year 02 Sapling** and **Year 09 Juvenile** scenes. It gives a downstream viewer the same metre scale and one fixed orthographic comparison-camera definition for both stages. This is a **new review camera**, not an original Orchard camera. The standalone 292,824-byte GLB is included as an interchange result; the already published source cages remain canonical.

The exact [published young pair](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/726ae822072226e189164dca04c6dabc1ddd9817/assets/tree-birds/tree/reconstruction/studies/magnolia/orchard-year25-raw-wood-scaffold/Original-Sapling-Juvenile-Pair/) supplies the untouched float32 position buffers. Existing source owner indices are preserved in contiguous display-triangle runs, allowing a viewer to address wood owners without a separate draw call for each. The placement uses the same authenticated original local-to-world matrix exactly once, followed by one proper conversion to glTF Y-up. The file contains the two original stored states only, with a display triangle fan for each source polygon. No UV, material, shader, fabricated branch, continuous morph or staging light is included. The original untriangulated polygons remain in the published PLYs.

## Context remains separate

The comparison knots f1 and f71 are from the archived short age clock. Existing soil-contact evidence is for original evaluated **narrative** f1258 and f3770, not those raw comparison knots. The [authentic habitat archive](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/8e4fe2506814d1a5548cf302620fc20d90dc2bec/assets/tree-birds/tree/reconstruction/studies/magnolia/orchard-year25-raw-wood-scaffold/Original-Root-Habitat/) shares the original world basis, but establishes the raw verge's unit delta scale only from f1145 onward; the breeze modifier was not evaluated. There is no common evaluated wood/grade/verge receipt for these two earliest targets. Grass is therefore not exported. The optional **original full grade** is a third reference-only scene, not shown together with either tree, and **does not establish plant seating**. Native beauty or app runtime testing was not performed.

Use exact published files only; the pose folder contains its pair provenance and both PLY gzip files, and the optional habitat folder contains its own provenance and actual grade OBJ:

```sh
python assemble_orchard_early_comparison.py EXACT_POSE_DIR \
  --separate-grade EXACT_HABITAT_DIR > Orchard-Early-Separate-Scenes.glb
```

Omit `--separate-grade` for just the two wood scenes, or add `--receipt-only` to print the compiled size and geometry digests without emitting binary bytes.

The independent `pygltflib` 1.16.5 decoder checks the supplied GLB's actual binary position and index accessors, all source-owner runs, original basis, and scene separation without a renderer. It verifies the exact supplied GLB, not a separately rebuilt file. See the decode receipt.
