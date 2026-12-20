# Maple R11: ground and season-role evidence only

Two separate measurements. The editable tree, original actions, scene, terrain,
Profile, and app are unchanged. Neither receipt proves production readiness.

- **Juvenile native ground at f844:** 346 original Resting on the leaves
  instances, 17 near-zero excluded; 329 real remaining centers hit the named
  base soil. Verified world-space rays on 43,615 vertices of 11 actual dry
  leaves against measured native soil, moss and grass. Sampled raised points
  and crossings of the mapped cover are not a confirmed defect, because
  neighboring settled support and occlusion were not exhaustively checked.
  No correction. The interrupted adult attempts produced no eligible terrain
  results at late fall, winter or recovery. The latest opened the exact archive
  but was killed before evaluating the adult frame. No retry is proposed here.
- **Adult seasonal inventory (different prior experiment):** at f2897/f3004
  the known native live leaf palette goes 30,499 → 0 and the dry Windrows go
  1,796 → 16,017. This is the selected native viewport graph, not a camera
  visibility test. Valve-named geometry is accounted separately without an
  anatomy inference. The same named `Kaede | paired samaras` direct mesh is
  present at both dates (7,305 triangles each); this proves actor/mesh presence,
  not that any individual seed remained, stayed attached, or flew.

## Pins and compact replay

- [Exact editable R11 master](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/5593abf167cb595431aa0c5a9ca3071004fd7b8c/assets/tree-birds/tree/reconstruction/r11/maple/Master/Maple-Light-at-the-Lateral-R11-Rebuilt.blend),
  SHA-256 `9c0b5d037dc1d7a6a229dc44f33240a4216f2dd2f1afd3ac8c645877a1af68e1`.
- [Pinned R11 native inventory](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/58f34da0265829d90e5ed556e319acd312a52c31/assets/tree-birds/tree/reconstruction/r11/maple/Complexity/native-inventory.receipt.json),
  SHA-256 `617ec45af06e1e93a81509c28d704fc083da8d4e331d2f50f067a77079dccaee`.
- [Inherited native foliage/dry selection and palette identity](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/d4ad40c1988aaae138027e0f3b8a97e1b0eb922a/assets/tree-birds/tree/reconstruction/r8/maple/Source/five_and_seven.py),
  Git blob `ecfc3f1f8bf92f1621c3607aabeb1bd4f5badb91`.
- [Earlier ground-state authoring](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/f2f81faea8b959cba54d63a1c2e81107a5a75a88/assets/tree-birds/tree/archive/2026-12-17/40-staying-with-the-moss/Maple/Source/staying_with_the_moss.py),
  Git blob `fe00fb4be5c49a61d05f3e029647c9e4cb387e9c`. Its 4.8 mm cap
  is late weathering displacement from an authored touch point, not the
  clearance of every vertex over uppermost terrain.

The ground script replays only the verified f844 date in stock Blender 4.3.2,
with a fresh scratch output path and no save. The packaged single-date variant
was syntax-checked, not rerun. The original completed per-date receipt and
actual native audit-source digests are pinned in the compact ground receipt;
no generated meshes, video, screenshots, scratch logs, or bulk rows are included.

```sh
blender -b --factory-startup --disable-autoexec -t 4 /path/to/pinned-R11.blend \
  --python-exit-code 17 --python Source/measure_juvenile_ground.py -- /path/to/fresh-scratch-output
python Source/separate_native_season_roles.py /path/to/pinned-native-inventory.receipt.json /path/to/new-scratch-role-proof.json
```

The second command is a statically auditable cross-tab of the existing
published native receipt and needs no Blender, renderer, device or app input.
