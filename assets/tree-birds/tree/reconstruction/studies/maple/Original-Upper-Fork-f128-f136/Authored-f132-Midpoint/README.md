# Maple: exact f132 midpoint of the original upper fork

One additional pre-modifier wood sample between the [published f128 and f136 poses](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/2630fc5b8aa393aa2167e7189d5ea8cc3b3c5659/assets/tree-birds/tree/reconstruction/studies/maple/Original-Upper-Fork-f128-f136). R11 contains **no independent f132 wood mesh key**. For each of the four original actors, the saved native FCurves explicitly specify LINEAR interpolation from f128 to f136: the f128 relative key goes 1→0 and f136 goes 0→1. At f132 their source-defined coefficients are both 0.5; no other key has nonzero weight. This is the exact source-prescribed intermediate shape, not an artist-imagined midpoint, native playback, or a blanket interpolation rule.

The original upper leader's max height is 397.98033 mm here, between 384.54801 mm and 411.41266 mm at the authored endpoint samples. The neighboring lateral is 342.62550 mm. The four original wood actors retain their same topology; strict original-edge intersections across the three intended source joints are 7/16/11, with five reciprocal hits at the lateral. These are stored shape contacts before modifiers, not native attachment. The GLB has one scene, 768 vertices and 1,520 triangles. No leaves, velocity, animation, native render or app claim.

Input archive, exact scope and source controls are inherited from the pinned f128/f136 producer. The wrapper refuses other producer bytes and checks the saved LINEAR keys and exact f132 coefficients before exporting. Use Python 3.12, NumPy 2.3.5 and zstd long-window support. Reproduce from exact [published producer](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/2630fc5b8aa393aa2167e7189d5ea8cc3b3c5659/assets/tree-birds/tree/reconstruction/studies/maple/Original-Upper-Fork-f128-f136/make_upper_fork_pair.py) and the [R11 master](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/5593abf167cb595431aa0c5a9ca3071004fd7b8c/assets/tree-birds/tree/reconstruction/r11/maple/Master):

```sh
python3 -I -B make_authored_f132.py make_upper_fork_pair.py ORIGINAL_R11.blend > Maple-Upper-Fork-f132.glb 2> receipt.json
```
