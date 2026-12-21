# Form 03 neutral donor seating diagnostic

The OBJ contains two actual Magnolia R10 meshes: the original Cup 03 heart and the original rank-00 tepal with the published neutral hinge correction. It is a neutral donor-space diagnostic of one seating junction, not a complete flower, Blender evaluation, render or f9615 observation. No master is included or changed. Source polygons are retained without triangulation or topology edits: 168 vertices and 156 polygons. No materials, lights, camera or animation are included.

Original named Object-to-Mesh links and saved buffers match the [pinned archived seat receipt](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/57284d50d7e779c05193db08b5ce321f374f8e87/assets/tree-birds/tree/reconstruction/studies/magnolia/orchard-cup-source-review/Orchard-Archived-Seat-Candidates.json), including heart face 20 and tepal edge 242. The heart stays in its original neutral local coordinates. The original tepal coordinates receive only the exact replacement hinge vector from the [published override](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/d897f64d42a8b563a4917916192ebc01811a9738/assets/tree-birds/tree/reconstruction/studies/magnolia/form03-neutral-heel-seat-source/Form03-Rank00-Neutral-Hinge.override.json): (0.01655447483062744, 0.0006427058251574636, 0.04667171463370323) metres, decoded as little-endian float32 before addition. The export uses Blender source axes (Z up), in metres. No owner, growth, live flower phase, release or pose transform is represented. Actual f9615 seating remains unverified.

Run with Python 3.11+, zstandard, and the [published station verifier](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/57284d50d7e779c05193db08b5ce321f374f8e87/assets/tree-birds/tree/reconstruction/studies/magnolia/orchard-cup-source-review/verify_orchard_station_ledger.py) on the import path:

```sh
python emit_form03_neutral_obj.py ORIGINAL_R10.blend OVERRIDE.json ARCHIVED_SEATS.json > Form03-Neutral-Rank00-Seating.diagnostic.obj
```

The emitter reads serialized source and prints OBJ text; it never launches Blender or writes Blender data.

