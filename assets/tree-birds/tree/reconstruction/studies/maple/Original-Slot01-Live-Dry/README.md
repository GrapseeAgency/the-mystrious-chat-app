# Maple slot 01: original live blade and its dry counterpart

This is one matched later-season blade lineage, not a recolor or two unrelated leaf models. The original R11 `Windrow · 01` stores `from_lamina = Leaf · seven lobes · 01`, variant 1 and fold-pose metadata 2612. Its saved mesh is `After release · 01`. Although the old live object name still says seven lobes, the original R8/R11 palette ledger lists slot 01 as an authored **five-lobed** live/dry pair.

The first scene is the live blade's original relative shape keys on the adult source f2897. The second scene is the corresponding original stored dry blade; 2612 is its stored fold-pose metadata, not a claimed winter render time. Both retain their original normalized prototype axes and units. This dry endpoint is narrower and shorter in those axes; its overall depth changes only slightly. All four native face/edge/corner index arrays are byte-identical; both neutral representations use one shared index buffer and the exact source palmate-ray field. There are 694 vertices and 1,139 surface triangles per scene. Read the receipt for actual local-space changes. Geometry is before the original two modifier graphs (including vein detailing), not the fully evaluated native LOD.

This is a shape-only, untextured comparison of palette prototypes, not proof the same individual leaf was followed, mounted or falling. No interpolated transition, season timing, custom recolor, native rendering, material parity or app integration.

## Reproduce

Inputs: [exact original R11 master](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/5593abf167cb595431aa0c5a9ca3071004fd7b8c/assets/tree-birds/tree/reconstruction/r11/maple/Master) and [pinned published raw-archive producer](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/2630fc5b8aa393aa2167e7189d5ea8cc3b3c5659/assets/tree-birds/tree/reconstruction/studies/maple/Original-Upper-Fork-f128-f136/make_upper_fork_pair.py). The producer is used only for its pinned Blender file reader. Python 3.12, NumPy 2.3.5 and zstd long-window support.

```sh
python3 -I -B make_matched_late_leaf.py make_upper_fork_pair.py ORIGINAL_R11.blend \
  > Maple-Slot01-Live-and-Dry.glb 2> receipt.json
```
