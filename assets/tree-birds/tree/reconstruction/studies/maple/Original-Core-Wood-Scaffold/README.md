# Maple R11: original resident wood scaffold

A neutral, full-core centerline scaffold derived from the actual stored meshes in the original `Source woody axes` collection. All **2,889** original core actors are present, plus their original parent IDs and authored attachment parameters. The source wood surface bounds measure about 4.07 m wide, 4.55 m deep and 3.81 m tall. No limb has been invented, repositioned or extended.

Every exported point is the center of a verified original 16-vertex wood ring at its saved actor position; each axis retains its measured section radii at those points. Edges follow consecutive rings on the same original actor. No artificial cross-actor curves or welds were created. The 757 original zero-radius terminal rings are retained as tip points, not artificially inflated. The stored parent graph has one source root and all 2,888 declared child/parent links. The mesh-derived child-base center distances are inside the interpolated parent radius plus child radius and a 0.25 mm margin. That is a conservative consistency check, not a proof of surface intersections or seating after evaluation.

## What this is not

This is the original **resident design scaffold**, before Blender shape keys, lattice or Geometry Nodes. It is not the evaluated f2897 or any other particular authored scene frame; the saved actors still have those live stacks. It excludes independently generated annual extensions and the separate 493-actor laterals collection, foliage, floor and roots below the source shaft. It is not a complete mature tree skin, render, seasonal result, or app asset. The neutral GLB uses standard line primitives. A standard viewer can display the centerlines but need not use the custom radius field.

## Reproduce

Use [the pinned R11 Blender master](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/5593abf167cb595431aa0c5a9ca3071004fd7b8c/assets/tree-birds/tree/reconstruction/r11/maple/Master) and the [pinned published original source reader](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/2630fc5b8aa393aa2167e7189d5ea8cc3b3c5659/assets/tree-birds/tree/reconstruction/studies/maple/Original-Upper-Fork-f128-f136/make_upper_fork_pair.py) with Python 3.12, NumPy 2.3.5 and zstd long-window support. Both input hashes are enforced. The source reader is reused only for Blender file parsing; no Blender process is opened.

```sh
python3 -I -B make_original_wood_scaffold.py make_upper_fork_pair.py ORIGINAL_R11.blend \
  > Maple-R11-Original-Core-Wood-Scaffold.glb 2> receipt.json
```

Each point's `_WOOD_RADIUS` is metres; `_WOOD_ACTOR` is an exact integer row number carried as float32 for vertex alignment. The mesh extras table records source organ ID, parent row (−1 at root), original attachment value, first ring and ring count. Source provenance and dimensions are in the receipt.
