# Maple: original juvenile wood, main-study frame 49

This is one static, neutral snapshot of the original R11 main-study wood shape at main frame 49, not the original opening scene’s frame 49. It expands seven inherited organ IDs into an actual 55-actor juvenile branching framework. Every actor comes from the original `Source woody axes` collection; every authored spring start is on/before f49 and every corresponding tip time is earlier than f49. The original parent chains all lead to the same source root. This is not a claim about all evaluated or camera-visible objects.

Every actor has its own exact authored f49 `First-year wood` weight. Twenty-four additional active weights use the original constant endpoint mode. Other tracks contribute only zero, verified at the required keys, from explicitly constant endpoints, or from flat segments. Positions are generated from the original saved relative shape arrays in their original stored order; no generated growth poses, branch shapes or velocities. The output preserves separate stored source coordinate transforms and native face loops via deterministic triangle fans, before original Breeze and Geometry Nodes. Fifty-two parent joints have strict pre-modifier edge/triangle crossings. For the other two end-on joints, the respective cap centers touch the actual opposite cap surfaces within the sub-millimetre tolerance reported in the receipt. No surface is welded.

The GLB contains no actual camera or animated visibility, terrain, leaves, birds, seasonal transition, visual sign-off, device/app runtime or Blender-evaluated contact. This is distinct from the seven-shaft opening f160 specimen, and cannot establish continuity across the composite edit or resolve the suspended opening f89 leaf issue.

Reproduce with Python 3 (assertions enabled), NumPy and zstd from the exact R11 archive at `5593abf167cb595431aa0c5a9ca3071004fd7b8c` (Git blob `dfd0836dffa50cb7ebb8ff1be839072fd83966c5`). Exact parser pins are the Maple study files `make_upper_fork_pair.py` at `2630fc5b8aa393aa2167e7189d5ea8cc3b3c5659` and `make_original_wood_scaffold.py` at `893f20e17367c6ef5f4f588a2f9ca5c3501ef5b8`. Their paths are under `assets/tree-birds/tree/reconstruction/studies/maple/`. Only the known source-reader fragments are used. No original file is modified.

```sh
python3 make_original_juvenile_f049.py make_upper_fork_pair.py make_original_wood_scaffold.py ORIGINAL.blend > Maple-R11-Original-Juvenile-f049.glb 2> receipt.json
```
