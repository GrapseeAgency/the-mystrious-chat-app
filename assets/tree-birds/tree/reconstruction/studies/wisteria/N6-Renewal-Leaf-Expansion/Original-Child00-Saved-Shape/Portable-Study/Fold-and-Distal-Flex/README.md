# Renewal 00: original saved fold and signed distal flex

[This separate GLB](Wisteria-Renewal00-Saved-Fold-and-Distal-Flex.glb) layers the original `Air · distal flex` shape on the [previously published 2.718-second fold-only leaf clock](../Fold-Motion/README.md). It keeps the exact original portable mesh, two neutral role colours and all 90 original encoded fold timestamps and values. The [published fold-only GLB](../Fold-Motion/Wisteria-Renewal00-Saved-Fold-Motion.glb) is unchanged.

The original saved R10 Mesh points to its actual `Key.490` datablock. In this datablock, both `Folded primordium` and `Air · distal flex` are relative to index 0 (`Full form`), enabled and not restricted by vertex groups. The latter's slider is −1 to +1. The source readers preserve the original signed distal shape delta and named Key action. Of the 81 original flex keys, only the nine Bézier segments intersecting the existing f1004.663330–1086.191895 clock are sampled here. The resulting single two-weight glTF channel uses signed values, not a clamped range or a fabricated second oscillation.

In a glTF editor that supports signed morph weights, select **Renewal 00 | saved fold + signed distal flex**. No viewer, device, Blender or render was run, so signed-weight handling by any particular player is not claimed. No Object scale, visibility switch, modifier stack, attached native plant, full source motion, material parity, render or app integration is built into the clip.

The [readback receipt](saved-fold-flex.receipt.json) records 383 combined float32 timestamps. Every original fold key remains exact and extra fold samples lie on its published linear curve within 0.0000000298 weight. An analytic chord plus clock/weight error bound keeps the distal curve within 0.000160549 weight (0.003925 mm at the largest native distal displacement), apart from an independently measured float32 endpoint rounding error below 0.000001 mm. This is saved-coordinate and encoded interpolation evidence only. The emitted GLB is decoded in the same assembly to check exact neutral geometry bytes, role materials, signed morph delta, timeline and weights before output.

The two read-only exact static extraction sources are included. They use the [already-published pinned SDNA reader](../../../../Season-Continuity-Source-Review/Next-Cohort-Bud-Design/exact_f832_saved_actor_metadata.py). The [already-published fold-only source assembler](../Fold-Motion/animate_saved_fold.py) is also pinned, so its helpers and fold input are not duplicated here. No raw shape array dumps are shipped; the standard GLB carries the derived morph data.

Verify with `sha256sum -c SHA256SUMS`. Run ordinary Python with `zstandard` and the pinned files only, providing a fresh output directory if separate authorization allows recreation:

```sh
PYTHONDONTWRITEBYTECODE=1 python assemble_saved_fold_flex.py "$ORIGINAL_R10" \
  "$SDNA_READER" "$FOLD_ONLY_ASSEMBLER" "$FOLD_ONLY_GLB" "$NEW_OUTPUT_DIR"
```
