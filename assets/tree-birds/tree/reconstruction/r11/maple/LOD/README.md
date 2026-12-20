# Maple R11: one detached summer leaf LOD

This scratch-origin checkpoint is **one editable Blender leaf**, not a new Maple
master, tree version, mobile asset, whole-tree render, or dynamic exporter.
It never rewires the adult leaf bank or changes the app. The native modifiers
were evaluated and frozen at frame 2897. Exact shader and clock definitions
survive inside Blender, but there is no native-growth, wind, attach/release,
material appearance, glTF/USDZ or Profile runtime parity claim.

## Proven input and correct variant identity

- [Published Maple R11 master at the exact immutable commit](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/5593abf167cb595431aa0c5a9ca3071004fd7b8c/assets/tree-birds/tree/reconstruction/r11/maple/Master/Maple-Light-at-the-Lateral-R11-Rebuilt.blend),
  104,056,687 bytes, SHA-256
  `9c0b5d037dc1d7a6a229dc44f33240a4216f2dd2f1afd3ac8c645877a1af68e1`.
- Actual mature summer scene `Maple | Between the Lobes`, frame 2897. The exact
  shared named prototype `Leaf · seven lobes · 01` appeared at 1,727 native
  instance occurrences and shared one evaluated mesh. That name is historical:
  [R8's authored paired-palette reconstruction](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/d4ad40c1988aaae138027e0f3b8a97e1b0eb922a/assets/tree-birds/tree/reconstruction/r8/maple/Source/five_and_seven.py)
  assigns slot 01 to the **five-lobed** subset while retaining its original
  display name. The matched dry counterpart is `Windrow · 01`.
- [R11 whole-tree inventory and exact measured population](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/58f34da0265829d90e5ed556e319acd312a52c31/assets/tree-birds/tree/reconstruction/r11/maple/Complexity).
  No savings are extrapolated into phone frame rate or actual Profile geometry.

## Measured detached result

| Metric | Exact original | LOD |
| --- | ---: | ---: |
| Triangles | 7,006 | 2,802 (60.0% fewer) |
| Vertices | 3,965 | 1,863 |
| Exact open-boundary edges by original endpoint IDs | 876 | 876 |
| Authored point fields on surviving original vertex IDs | 12 | 12, byte-equal |

Lamina area changes by −1.19919%. All surviving geometry remains at exact source
vertex positions and each retained triangle inherits its source material
partition. Cross-material boundaries and physical open edges were protected.
An initial simple-dissolve trial was rejected even where its mask looked close:
it shortened the real boundary and changed lamina area.

The cold Blender 4.3.2 read checks the 12 authored point fields, material
assignments, native shader graph definitions, material action definitions and
editable triangle data without the master loaded. Exact field names:
`bl_fibre`, `bl_mix`, `bl_remaining`, `bl_source`, `palmate_ray`,
`seat_local_annual`, `sv_bands`, `sv_curve`, `sv_path`, `sv_relief`,
`sv_slot`, `sv_surface`. The candidate is 250,774 bytes, SHA-256
`cf8ea5f15208481b5346c2e9f3c9adfd85e8a09207d5a058c29389bc1e701d8f`.
The asset is a standalone Blender append library; use File → Append → Object,
then select `Maple R11 | summer leaf 01 · detached LOD`.

## Assumed-scale test (no master/Profile camera)

The longest axis of the exact detached prototype, from its native geometry PCA,
sets an assumed 12-pixel leaf chord inside an assumed 168-pixel-tall panel.
Nine orthographic views use one common projection scale and origin, with
azimuth/elevation parameters `(0,0), (25,0), (-25,0), (0,25), (0,-25),
(40,30), (-40,-30), (65,0), (0,65)` relative to the PCA basis and angular model
in the verifier. Masks are unlit and 64× supersampled per assumed pixel.
Worst mask IoU = 0.998067, face-on IoU = 0.999630, and worst silhouette
displacement = 0.034939 assumed px. The independent bidirectional sampled
surface comparison uses a 66-point barycentric sampling grid per triangle
before deduplication; max nearest-sampled distance is 0.059842 assumed px.
These are diagnostic projections, not an acceptance target for a real phone.

## Reproduce in a fresh scratch copy

Use stock Blender 4.3.2, Python 3.12, NumPy 2.3.5, SciPy 1.17.0 and Pillow 13.0.0
for the independent offline calculations. `R11.blend` below must be the pinned
archive above. Run inside a fresh copy of this folder; no command touches an
existing master or app asset. The first script writes exact detached geometry and
records the rejected dissolve controls; production candidate selection uses the
subsequent endpoint-only contraction.

```sh
cd Source
blender -b --factory-startup --disable-autoexec -t 4 /path/to/exact-R11.blend \
  --python-exit-code 17 --python leaf_lod_native_v2.py -- pilot-v2
python contract_leaf.py pilot-v2/exact-source-geometry.npz contraction-v1
python compare_contraction.py pilot-v2/exact-source-geometry.npz contraction-v1
blender -b --factory-startup --disable-autoexec -t 4 /path/to/exact-R11.blend \
  --python-exit-code 17 --python seal_leaf_native.py -- seal
blender -b --factory-startup --disable-autoexec -t 2 \
  --python-exit-code 17 --python seal_leaf_native.py -- cold
```

Check semantic digests, material/field definitions and geometry receipts;
file compression and Blender-specific metadata need not serialize identically
on a different stock platform. The published candidate itself is pinned above.

## Most discriminating next sample

Use native slot 08 at the same summer date, a retained true seven-lobed form
per the R8 ledger, with 1,727 measured occurrences and 7,006 source triangles.
Compare both basal lobes and the smallest tooth pairs under the same 12-pixel,
nine-view gate, protecting exact source boundary and normal/material area. This
tests morphological generalization without changing instancing or conflating it
with season. For a later seasonal control, use paired `Windrow · 01` at winter
frame 3004 (949 occurrences) and separately check folded outline and contact
height; a summer palette is not a substitute for dry/litter behavior.
