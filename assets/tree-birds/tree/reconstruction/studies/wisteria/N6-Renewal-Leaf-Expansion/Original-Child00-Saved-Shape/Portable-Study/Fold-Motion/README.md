# Wisteria Renewal 00: saved fold motion

[This separate GLB](Wisteria-Renewal00-Saved-Fold-Motion.glb) adds one standard glTF morph-weight animation to the previously published neutral Renewal 00 leaf. In an editor/player that supports glTF morph animation, select **Renewal 00 | original saved fold progression only** and play it once. The clip starts folded at weight 1 and reaches the exact neutral target weight 0 after about 2.718 seconds at the original 30 fps conversion. The model's default rest weight remains untouched. Auto-play and looping are player choices; no player or renderer was run for this release.

The [original neutral GLB](../Wisteria-Renewal00-Stored-Fold-Study.glb) stays unchanged, SHA-256 `029748eeb487d44f87ba834763a154fc4043569ba905c744e381d9560b70d9aa`. The motion GLB retains its 36,792 bytes of position/morph/index data, both materials and all mesh/node/accessor ownership. Playback is derived from the three exact saved Key.490Action Bézier segments f1004.663330–1086.191895 in the [existing saved timing receipt](../../saved-child00-timing.receipt.json), SHA-256 `7abe36b54e5624d27119f8bd843fd8f2f3ea8195e6865e18734e3525b7e573d7`. This interval starts at the authored fold reset, about 1.23 ms before the stored Object visibility key; actual visibility is intentionally not reproduced.

## Error control

There are 90 ordered float32 timestamps and weights, connected by standard glTF LINEAR interpolation. Source Bézier time is strictly monotone. For each authored segment, the derivatives' Bézier control values bound slope and curvature; the latter gives the chord error bound `max(|w''|) × dt² / 8`. Timestamp rounding adds at most source slope times the largest piecewise clock warp; weight rounding and inversion residual are added separately. The [numeric receipt](fold-motion.receipt.json) records the bound of **0.00011917** in normalized weight, equivalent to **0.01264 mm** at the vertex with greatest saved fold displacement. This is a bound against the stored raw curve and encoded LINEAR weights, not rendered or device playback accuracy, and does not include other native modifiers.

This clip does not include distal flex, Object scale or visibility, original materials, an evaluated leaf-on-whip joint, the remaining plant, or app integration. It is distinct from the design study of a basal bud, and does not reuse its geometry. No Blender, renderer, CI, or external player was run.

The motion GLB SHA-256 is `20e17d2299662b63659cbcd92f45714da7063d1fdc9bef3d80a1ecfe078fbbcd`; verify it against `sha256sum Wisteria-Renewal00-Saved-Fold-Motion.glb` or the linked numeric receipt. Supply the exact previously published neutral GLB and timing receipt to the [source assembler](animate_saved_fold.py); it writes only into a directory that does not already exist.

```sh
PYTHONDONTWRITEBYTECODE=1 python animate_saved_fold.py "$NEUTRAL_GLB" \
  "$SAVED_TIMING_RECEIPT" "$NEW_OUTPUT_DIRECTORY"
```
