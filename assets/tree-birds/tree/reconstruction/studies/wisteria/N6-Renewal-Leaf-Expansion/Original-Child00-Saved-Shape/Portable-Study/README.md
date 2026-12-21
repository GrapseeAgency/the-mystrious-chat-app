# Renewal 00: portable Wisteria leaf fold study

The GLB is a standalone, neutral display of one original saved Japanese-wisteria compound leaf. It opens at its saved **Full form** cage. To inspect the authored folded endpoint, set the mesh's **Folded primordium (saved)** morph weight to 1 in a glTF-capable editor; set it back to 0 for the original full cage. There is deliberately no animation in the GLB. The separate timing receipt records the original authored curve and its source frame estimates; this file does not fire those keys automatically. No app or viewer integration is included.

This records the saved geometry of `Renewal · arm0.side0.shoot0 · 00` from the [unchanged R10 master](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/132e22928a3ee7e3981af66b7e35f8f9a3cb076b/assets/tree-birds/tree/reconstruction/r10/wisteria/Master/Wisteria-R10-Living-Bark.blend), not an evaluated f1016 leaf. All 1,102 saved vertex indices remain in order. All 878 source polygons are partitioned into exact original blade and rib material roles, then deterministically triangulated (952 blade triangles, 772 rib triangles) with winding preserved. The glTF Y-up conversion is the proper rotation `(x,z,-y)` in metres. The exact native folded coordinates are encoded as a relative float32 position target with less than 0.000008 mm maximum reconstructed endpoint rounding. The neutral color names describe source roles; no original shader, texture, colour animation, native evaluated modifier or flex is recreated. Raw shape input fields are not included.

Files: [standalone GLB](Wisteria-Renewal00-Stored-Fold-Study.glb), [exporter](export_saved_child00_glb.py), and the already-published [exact saved timing metadata](../saved-child00-timing.receipt.json), SHA-256 `7abe36b54e5624d27119f8bd843fd8f2f3ea8195e6865e18734e3525b7e573d7`. The GLB metadata names this same optional timing file; it is not bundled again and is never played by the GLB. The exporter writes its numeric readback receipt only to the newly chosen scratch output directory. The exporter performs structural, position, morph and index readback on the assembled file before emitting it. No Blender, real-time viewport, external conformance tool, image, or complete native timeline was used.

To reproduce, use ordinary Python and the pinned published [original-shape decoder](../read_child00_saved_leaf.py) (SHA-256 `8e2896a1ad88497f0c69b0d83865cb6b2c4fcaed456a21aef58f05a6c510b807`), the already-published [SDNA helper](../../../Season-Continuity-Source-Review/Next-Cohort-Bud-Design/exact_f832_saved_actor_metadata.py) (SHA-256 `7fc811c2055a2a653231e730d996f9c172df8daee14c659a04eaf4e301ece6a2`), and the original master and timing receipt. These inputs are read only. The output argument must name a new directory.

```sh
PYTHONDONTWRITEBYTECODE=1 python export_saved_child00_glb.py "$MASTER" \
  "$SHAPE_READER" "$SDNA_HELPER" "$PINNED_TIMING_RECEIPT" "$NEW_OUTPUT_FOLDER"
```

This is not evidence of attachment, material parity, native growth playback, rendered appearance, or app readiness.
