# Magnolia Orchard: raw adult wood scaffold

A standalone raw source export of **1,025 original wood parts** from the pinned R10 **01 • Magnolia | Orchard** scene: 1,016 trunk/branch/twig axes and 9 root flares. It contains the exact stored absolute **Year 25** KeyBlock XYZ float32 coordinates, not evaluated vertices at any frame. This is an adult authoring scaffold before any original modifier or scene effects, not a complete tree visual or the previously held f9564 adult render.

- **Geometry:** 63,777 vertices, 58,708 original polygons and 240,870 polygon corners. The 120,435 original undirected edges are fully recoverable from the unchanged polygons; no separate display-line collection is added. Each polygon has a `wood_object` index to its original Object, Mesh, parent, raw key, and vertex/face ranges in the provenance JSON.
- **Coordinates:** original specimen-local Blender axes, Z up and metres. Bounds are approximately X −5.10 to 4.19 m, Y −3.89 to 5.10 m, Z −0.086 to 9.63 m. All exported owners share the same serialized specimen-local basis, and the sidecar preserves the original root-to-world matrix with its exact float32 digest. Apply that matrix as a separate placement transform only if world placement is needed; it was not baked into the PLY.
- **Explicit exclusions:** no original Open Dome displacement, bark or flourish modifiers, render subdivision, wind, lights, material, normals or texture data, camera, animated hierarchy, terrain, leaves, buds, flowers, birds or annual litter. No contact with terrain, full-tree appearance, seasonal behavior, or app suitability is claimed. No original data blocks are modified.

Decode the gzip once to use the binary little-endian PLY in a compatible model viewer. Gzip is lossless transport only: the sidecar records both gzip and decoded PLY hashes. No uncompressed duplicate is bundled.

Reproduce with Python 3.11+, zstandard and the [pinned station verifier](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/57284d50d7e779c05193db08b5ce321f374f8e87/assets/tree-birds/tree/reconstruction/studies/magnolia/orchard-cup-source-review/verify_orchard_station_ledger.py) on the import path:

```sh
python emit_orchard_year25_scaffold.py ORIGINAL_R10.blend NEW_OUTPUT_DIR
```

The producer requires the exact pinned archive and a new output directory. It reads serialized Blender blocks only, checks original Scene membership and ancestry, contiguous source attributes and edge closure, then writes the independent PLY transport and provenance. It never launches Blender or saves a scene.

