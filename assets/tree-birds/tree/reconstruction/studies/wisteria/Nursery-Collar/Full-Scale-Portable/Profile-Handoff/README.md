# Wisteria Profile handoff: f217 nursery

Use the existing [pinned GLB](../Wisteria-f217-Full-Scale-Nursery-With-Optional-Grade.glb). This folder does not contain a copy. Load **scene 0** by default: eight exact captured actors in a shared metre basis (living stem and three roots, split cedar stake, three loose training loops). **Scene 1** references those eight same nodes and a separately authored grade disk; select it only on an explicit opt-in. Replace, do not append, the previous scene. If the loader cannot select scenes, keep the default. No soil is substituted in scene 0.

The [consumer manifest](wisteria-f217-profile.json) specifies the existing asset identity, source ownership, exact per-node and scene bounds, and a **new consumer-only** orthographic review view. It is not the original production camera. Keep the actual asset in metres, use glTF Y-up and no extra scaling/rotation, and use the resolver’s eye, target, camera up, and frustum without editing the GLB. The view fits every source actor’s bounding box at the reference 390×640 portrait and accepts viewport aspect ratios from 0.45 through 0.90. It does not guarantee unobscured parts or appearance. The [separate original-camera evidence](../../../../../r12/wisteria/Audit/Wisteria-R12-Training-Studio-Stage.native.receipt.json) is a geometric witness only and is not used here.

From a checkout, resolve the geometry-only scene:

```sh
python3 -I resolve_f217_profile.py --viewport 390 640
```

Add `--authored-grade` only for the optional non-native scene, or use `--asset /path/to/exact.glb` to check an explicitly placed local copy. This standard-library resolver never fetches an asset or renders; it checks the pinned binary and complete scene closure before returning one consumer selection and frustum.

The source capture contains no foliage. Neutral unlit material roles are not the original shaders; the grade disk is not original soil or a contact solve. This is the nursery capture only, not a complete seasonal plant, mobile integration, or a device/runtime verification.
