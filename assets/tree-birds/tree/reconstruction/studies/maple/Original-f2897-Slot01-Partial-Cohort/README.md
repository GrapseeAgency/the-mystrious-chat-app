# Maple slot 01: archived adult-summer instance cohort

One exact evaluated leaf prototype and 1,727 actual original Maple leaf occurrences from a previously captured R11 f2897 `ViewLayer` snapshot. This is 3.52% of the measured 49,015 adult-summer leaf-bank occurrences, not a complete canopy, tree, replacement leaf rig or an on-branch seating assertion. No Blender re-evaluation, wood, shader reconstruction, render or app work was performed.

The GLB requires `EXT_mesh_gpu_instancing`. It reuses one prototype with three primitive partitions based on actual native numeric material indices 0, 1 and 3. The archived material receipt lists source names in name-sorted order; these names are preserved as provenance but are not assigned to particular indices without evidence. The appearance is explicitly neutral, not material parity, mobile SDK compatibility or performance validation.

An extras buffer view holds the exact original Blender 4×4 float64 world matrices (row-major, little-endian), and the instance IDs retain their archived owner name and persistent occurrence tuple. The documented right-handed axis change is applied to both world pose and prototype. The runtime TRS paths reject reflection and measurable shear; tiny serialized source orthogonality drift is removed only inside the bound reported by the receipt. The exact original matrices remain available, separate from the portable float32 TRS. This package includes neither the raw unfiltered capture JSON nor a claim that the source identity tuples prove surface contact.

Reproduce only when the four exact pinned historic source records are available, using Python 3, NumPy and SciPy. The producer itself never imports Blender. Input custody is listed by SHA-256 in the producer and receipt. The receipt from this authoring shows byte/axis/placement consistency, not runtime or independent renderer evaluation.

```sh
python3 make_slot01_instance_cohort.py exact-actor-camera.npz native-census.json exact-source-geometry.npz native-source-and-candidate.json > Maple-R11-f2897-Slot01-Partial-Cohort.glb 2> receipt.json
```
