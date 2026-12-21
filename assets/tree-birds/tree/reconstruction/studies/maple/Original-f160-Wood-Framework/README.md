# Maple f160: seven-shaft young wood framework

This static source study widens the earlier fork and palmate-shoot packets without inventing a path between them. Those two independently published GLBs have only one common actor, the original shaft `69992…`. Instead of assuming their other parts correspond, the exporter recovers the seven original shafts and both lateral arms from the **same exact stored f160 key**, in the original unmodified world coordinates.

The three lower shafts reproduce the positions and topology of the published f160 shoot byte-for-byte. Four actors retain the published upper study's original f136 connectivity, not its pose; this is all f160. Source parent IDs and strict original child-edge crossings cover the six wood joints in this specimen. These checks are on stored geometry before modifiers, not evaluated attachment. The seven-shaft frame ends at the original upper leader and excludes root, terrain, leaves, light and native scene evaluation. No animation, timing, visibility, render or app readiness is claimed.

## Reproduction

Exact inputs: [R11 master](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/5593abf167cb595431aa0c5a9ca3071004fd7b8c/assets/tree-birds/tree/reconstruction/r11/maple/Master), [original f160 shoot](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/91fa3a12d62130d1ac85a4501bd77c1508c82182/assets/tree-birds/tree/reconstruction/studies/maple/Original-Palmate-Shoot), and [f128/f136 pair plus its producer](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/2630fc5b8aa393aa2167e7189d5ea8cc3b3c5659/assets/tree-birds/tree/reconstruction/studies/maple/Original-Upper-Fork-f128-f136). Python 3.12, NumPy 2.3.5, zstd long-window support. All four input hashes are enforced, and originals are never rewritten.

```sh
python3 -I -B make_f160_wood_framework.py make_upper_fork_pair.py ORIGINAL_R11.blend \
  Maple-R11-f160-original-palmate-shoot.glb Maple-Upper-Fork-f128-f136.glb \
  > Maple-f160-Seven-Shaft-Framework.glb 2> receipt.json
```
