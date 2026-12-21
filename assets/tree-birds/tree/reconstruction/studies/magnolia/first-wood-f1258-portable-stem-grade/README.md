# Magnolia Orchard f1258: First Wood stem and original grade

This 314,156-byte GLB carries **two actual meshes from the same original f1258 capture**: the 5,154-vertex stem and its original four-vertex Orchard grade. It does not combine the age-comparison wood with a later terrain record. The default scene includes both meshes and a new close orthographic review camera; a second scene shows the same stem alone. The camera is editorial, not the original Orchard camera. The floor is the full original **±900 m** quad at z ≈ −2 mm; no crop, fitting, relighting, or invented seat was applied.

Mesh positions retain the exact native local float32 bytes, with each original captured world matrix carried on its GLB node. One proper axis conversion places them in glTF Y-up. The display primitive uses ordered triangle fans. Each mesh's `extras.source_archive_bufferViews` additionally points to original native edge pairs, polygon corner indices and polygon offsets as unchanged little-endian int32 bytes. Those buffers preserve exact original untriangulated topology, even though standard display primitives are triangles. Keep this GLB intact if you need the custom archive buffers; generic conversions may drop extras.

Both meshes came from the already-published exact standalone First Wood capture (14,470,074 bytes, SHA-256 `a9f9e207995b6667c2f696853e3d7883a9ed3949b9dfde57fb8eb861c3dae4f6`) and its capture geometry JSON, not a new Blender open or original-scene evaluation. The included static decoder matched all original serialized native buffers and affines and rederived the **112 archived stem-edge plane crossings**. This is a static geometry identity check, not a physics, live contact, visual or device result.

The source shape and transform derive from original narrative frame **f1258** only. Grass, nursery organs, materials, original camera, sky, lights, animation, and app integration are not included. The asset was not loaded by Blender, viewed in a renderer, or imported into the app.

Use the [pinned SDNA archive parser](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/57284d50d7e779c05193db08b5ce321f374f8e87/assets/tree-birds/tree/reconstruction/studies/magnolia/orchard-cup-source-review/verify_orchard_station_ledger.py) with zstandard; the optional checker additionally uses pygltflib 1.16.5. Supply the exact detached capture and its source geometry receipt:

```sh
python emit_first_wood_portable.py Magnolia-First-Wood.blend Magnolia-First-Wood.geometry.json > Orchard-f1258-First-Wood-Stem-and-Grade.glb
python audit_first_wood_portable.py Orchard-f1258-First-Wood-Stem-and-Grade.glb Magnolia-First-Wood.blend Magnolia-First-Wood.geometry.json
```
