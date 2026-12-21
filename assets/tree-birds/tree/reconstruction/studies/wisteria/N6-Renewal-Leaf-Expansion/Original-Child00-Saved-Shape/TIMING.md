# Wisteria Renewal 00: original saved leaf-opening timing

The unchanged R10 `Renewal · arm0.side0.shoot0 · 00` leaf belongs to the original Whip. Its three shapes are described in the [saved cage notes](README.md). Its Folded primordium and distal flex curves belong to the leaf mesh's own `Key.490 → Key.490Action`, a legacy action with no saved Key drivers or NLA. The child's visibility and scale are separately owned by its Object action.

| Original event or proposed study sampling | Source frame | Stored fold value or raw-handle estimate |
|---|---:|---:|
| Folded primordium keyed at full influence | 1004.66333 | 1.00 |
| Object keyed to show in both channels | 1004.70020 | Separate visibility event |
| Early candidate | 1005 | 0.99980 |
| Intermediate candidate | 1038 | 0.50562 |
| Folded primordium reaches zero | 1086.19189 | 0.00 |
| Unfolded-with-flex candidate | 1087 | 0.00 |

The saved fold channel takes **81.52856 authored frames** from 1 to 0, or **81.49170 frames** from the separate visibility key to zero. A monotone-time calculation from the stored Bézier handles puts the fold's 0.5 crossing near f1038.483. The 81-point native distal-flex curve and the Object scale keys remain independent. Zero fold is not a guarantee of the neutral cage, visible pixels or attachment; the candidate dates are not new curve keys or a verified visual sequence. The raw `Awase` packed field was not decoded. The [optional cup](../fold_native_lamina.py) is not this original animation.

The [compact timing receipt](saved-child00-timing.receipt.json) stores numbers and selected fold-curve controls only, no native geometry arrays. The [reader](read_child00_saved_timing.py) authenticates the immutable R10 master and reuses the [existing SHA-pinned SDNA helper](../../Season-Continuity-Source-Review/Next-Cohort-Bud-Design/exact_f832_saved_actor_metadata.py). From this directory, with the pinned original described in the [cage notes](README.md) and ordinary Python with `zstandard`:

```sh
PYTHONDONTWRITEBYTECODE=1 python read_child00_saved_timing.py "$MASTER" \
  ../../Season-Continuity-Source-Review/Next-Cohort-Bud-Design/exact_f832_saved_actor_metadata.py |
  cmp - saved-child00-timing.receipt.json
```

This is a static saved-file read. No Blender execution, master save, render, or app integration is part of this package.
