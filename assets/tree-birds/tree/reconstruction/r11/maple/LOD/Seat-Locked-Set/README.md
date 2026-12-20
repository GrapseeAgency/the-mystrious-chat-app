# Maple R11 · Detached seat-locked leaf 04 and 08

A small editable Blender append library with two actual native Japanese maple
summer leaf prototypes: authored five-lobed slot 04 and retained seven-lobed
slot 08. Both come from the same original summer frame, 2897. This is not a
new tree master, leaf-bank swap, renderer integration, wind or live branch
attachment proof. The previous frozen slot01 add-on stays separate.

Use Blender 4.3.2: File → Append → this .blend → Object, then choose either
exact numbered leaf. Each retains its original prototype origin, not the
location of a particular leaf on a branch. Season/growth/release and live
placement are not part of the append library. Native shader definitions and
clock actions survive; appearance parity outside that Blender context is not
established.

| Detached variant | Source → LOD triangles | Exact stalk / hair / lamina guard | Worst matched mask IoU | Max boundary difference |
| --- | ---: | ---: | ---: | ---: |
| 04, five lobes | 7,006 → 4,062 | 294 / 88 / 1,026 | 0.997264 | 0.03125 assumed px |
| 08, seven lobes | 7,006 → 4,062 | 294 / 88 / 970 | 0.997893 | 0.015625 assumed px |

Both reduce raw unique prototype triangles by 42.02%, preserve all 876
physical open edges per mesh, and retain 12 original POINT fields exactly on
surviving source vertices. All triangles in the seat guard retain winding,
endpoint coordinates, native material assignment and smooth flags. The
attached edge region covers every stalk/hair face and the fixed incident ring
of lamina faces near those source surfaces, including when petiole and lamina
are separate topological shells. The 1% guard radius is a conservative local
prototype coordinate rule, not a botanical or live branch tolerance.

Each matched unlit mask used the same view, basis and scale for the native
original and candidate, with 12 directions (including back/grazing) at assumed
6 and 12px leaf chord, supersampled 64×. Two-way sampled surface maxima at
12px were 0.047767 and 0.055613px, not certified continuous Hausdorff bounds.
Lamina area changes by −1.19627% and −1.19924%. More aggressive candidates
were rejected by the diagnostic silhouette or surface gates.

The pinned [R11 summer inventory](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/58f34da0265829d90e5ed556e319acd312a52c31/assets/tree-birds/tree/reconstruction/r11/maple/Complexity/native-inventory.receipt.json)
counted 1,704 and 1,727 occurrences respectively. If those exact occurrences
were hypothetically substituted, the expanded pair would be
24,037,586 → 13,936,722 triangles, or 10,100,864 fewer (3.915% of the
258,009,313-triangle expanded whole scene). No bank was changed. These are
expanded geometry counts, not measured GPU cost, latency, draw calls or
availability in the app. Unique prototype triangles are 14,012 → 8,124.

## Inputs and reproducibility

Use the [immutable R11 master](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/5593abf167cb595431aa0c5a9ca3071004fd7b8c/assets/tree-birds/tree/reconstruction/r11/maple/Master/Maple-Light-at-the-Lateral-R11-Rebuilt.blend),
104,056,687 B SHA-256
9c0b5d037dc1d7a6a229dc44f33240a4216f2dd2f1afd3ac8c645877a1af68e1. The main
scene is never opened for this workflow. Signed Debian Blender 4.3.2
(4.3.2+dfsg-2; binary SHA-256 0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4)
appends four exact objects (the two variants and two node-linked supports), five
meshes, 5,417 stored vertices, no source scene. Use Python 3.12,
NumPy 2.3.5, SciPy 1.17.0 and Pillow 13.0.0 for the detached proof.

Example from this directory, with a fresh scratch directory and a local path
to the authenticated master:

```sh
mkdir proof
MASTER=/path/to/authenticated/Maple-R11.blend
python Source/read_stored_scene_clock.py "$MASTER" > proof/stored-scene-clock.json
blender -b --factory-startup --disable-autoexec -t 3 --python-exit-code 23 \
  --python Source/native_pair.py -- extract "$PWD/proof" "$MASTER" "$PWD/Control/source.npz"
for i in 04 08; do
  python Source/contract_seat_locked.py "proof/source$i/source.npz" "proof/slot$i"
  python Source/compare_seat_locked.py "proof/source$i/source.npz" "proof/slot$i"
done
blender -b --factory-startup --disable-autoexec -t 3 --python-exit-code 23 \
  --python Source/native_pair.py -- seal "$PWD/proof" "$MASTER" "$PWD/Control/source.npz"
blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 23 \
  --python Source/native_pair.py -- cold "$PWD/proof"
```

The original scene's stored clock is 18fps, decoded directly from its sealed
Blender DNA. Factory 24fps failed exact comparison and was not used. On 18fps,
extracted slot08 matches the older true native whole-scene detached geometry
and every recorded POINT array bit-for-bit. The Control input is included for
this equality gate, not an older LOD. The shipped result was separately loaded
with no master, exact native shader definitions and actions, geometry, material
indices, smooth flags, origin, protected faces and authored POINT data checked.
Native Blender archive compression metadata need not byte-match on regeneration.
