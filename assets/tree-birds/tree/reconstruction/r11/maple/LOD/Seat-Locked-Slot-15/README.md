# Maple R11 · Detached seat-locked summer leaf 15

One editable append prototype from the actual Japanese maple's retained
seven-lobed summer slot 15. In Blender 4.3.2 use File → Append → Object →
“Maple R11 | summer leaf 15 · 7 lobes · seat-locked LOD”. No source scene,
extra leaf, growth or fall animation, dynamic branch attachment, mobile
renderer, or app edit. The existing 01 and 04/08 libraries and R11 master are
separate and unchanged.

[Published exact live f2897 inventory](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/58f34da0265829d90e5ed556e319acd312a52c31/assets/tree-birds/tree/reconstruction/r11/maple/Complexity/native-inventory.receipt.json):
“Leaf · seven lobes · 15”, native “Editable prototype 15 area64.001”,
1,692 qualifying viewport occurrences. Not the distinct 115 summer remnants
of dry Windrow slot 15. The isolated four-object native probe validated the
embedded seven-lobed lineage, inherited key 6ecf8f725dd6b83b6d8959b2 and
original petiole/stencil pointers at exact 18fps source clock. Slot15 differs
from original 08 at 3,961 of 3,965 native coordinate rows. Slot08 is a
bit-exact known-source control only, not part of the resulting one-object
library. The selective probe does not re-count individual active owners.

| Frozen prototype measure | Result |
| --- | --- |
| Exact original → detached triangles | 7,006 → 3,432 (51.01% fewer) |
| Guarded untouched original faces | 1,356: all 294 stalk, 88 hairs, 974 near-seat lamina |
| Exact original open boundary edges | 876 |
| Exact original POINT fields on each retained vertex | 12 |
| Relative lamina area change | −1.17714% |
| Worst measured silhouette IoU | 0.9957741 |
| Maximum outline difference | 0.034939 assumed px |
| Two-way sampled surface max @ 12px | 0.053783 assumed px |

Every selected mask pair shares the original PCA basis, camera direction and
scale: 12 angular directions (including back and grazing) × two assumed chord
sizes, 6 and 12px, at 64× supersampling. The native seat guard protects the
original stalk/hair plus near-attachment lamina face ring exactly; it isn't
a branch world contact measurement. Source positions, winding, material
indices, smooth flags, local origin and shader graph/node values/actions
were checked. The 2,892-triangle candidate failed the predeclared mask/surface
gates and was not saved. This is an unlit diagnostic, not a rendered foliage
comparison or device result.

At the original measured population, a hypothetical exact replacement
would reduce 11,854,152 → 5,806,944 expanded triangles (6,047,208 fewer,
2.344% of the 258,009,313 original whole summer count). Nothing is rewired
and these are not draw calls, frame time, actual rendered visibility or an app
saving. The isolated append library holds one canonical set of four original
material IDs; automatic cross-library material deduplication is not claimed.

## Reproduce without the original scene

- Use signed Debian Blender 4.3.2 (4.3.2+dfsg-2, executable SHA
  0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4).
- Source [immutable R11 archive](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/5593abf167cb595431aa0c5a9ca3071004fd7b8c/assets/tree-birds/tree/reconstruction/r11/maple/Master/Maple-Light-at-the-Lateral-R11-Rebuilt.blend)
  is 104,056,687 B SHA
  9c0b5d037dc1d7a6a229dc44f33240a4216f2dd2f1afd3ac8c645877a1af68e1.
- Reuse the unchanged source files native_helpers.py, guard.py,
  contract_seat_locked.py, compare_seat_locked.py, verify_leaf_lod.py
  and read_stored_scene_clock.py from the [exact published 04/08 proof
  source](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/1e9c379a45e2ac07f43282019d688e68ffff101b/assets/tree-birds/tree/reconstruction/r11/maple/LOD/Seat-Locked-Set/Source)
  alongside the slot15-specific native_pair.py here. Retrieve both exact
  [08 control files](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/1e9c379a45e2ac07f43282019d688e68ffff101b/assets/tree-birds/tree/reconstruction/r11/maple/LOD/Seat-Locked-Set/Control)
  (raw geometry and original native receipt, never the 08 LOD). Control NPZ
  SHA 0236c9e6d62ad4bd026d8ff979351d869216aed6b49fcd91aae2117753cdc599;
  control receipt SHA
  bee53b6dab46a29dd522eaef474a9d709defc7db4defd5dddf824bb892fdd516.
- Numerical tools used Python 3.12, NumPy 2.3.5, SciPy 1.17.0 and Pillow 13.0.

In a separate folder, with the above dependency scripts under Source and the
two prior inputs under Control, set MASTER to the authenticated path:

```sh
mkdir proof
python Source/read_stored_scene_clock.py "$MASTER" > proof/stored-scene-clock.json
blender -b --factory-startup --disable-autoexec -t 3 --python-exit-code 23 \
  --python Source/native_pair.py -- extract "$PWD/proof" "$MASTER" "$PWD/Control/source.npz"
python Source/contract_seat_locked.py proof/source15/source.npz proof/slot15
python Source/compare_seat_locked.py proof/source15/source.npz proof/slot15
blender -b --factory-startup --disable-autoexec -t 3 --python-exit-code 23 \
  --python Source/native_pair.py -- seal "$PWD/proof" "$MASTER" "$PWD/Control/source.npz"
blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 23 \
  --python Source/native_pair.py -- cold "$PWD/proof"
```

The independently cold-loaded sealed file is a 266,084 B append library;
reference SHA
be6d5e3c4c9df4cd15ccfd5a5413de95667927c5995e9787809abfee4593aa41.
The evidence receipts provide native mesh and semantic fingerprints; regenerated
Blender archive serialization need not byte-match.
