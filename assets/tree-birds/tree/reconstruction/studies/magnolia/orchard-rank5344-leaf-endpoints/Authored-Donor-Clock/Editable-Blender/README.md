# Magnolia Orchard rank 5344: editable detached source donor

This standalone Blender 4.3.2 donor study combines the exact [published untouched donor target OBJ](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/2b5d3e67b30f44366a1594b4580b281ced8e169e/assets/tree-birds/tree/reconstruction/studies/magnolia/orchard-rank5344-leaf-endpoints/) and the [published original owned clock](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/1a586e6fd811de14fc11f4f7f69728d9ea7fac76/assets/tree-birds/tree/reconstruction/studies/magnolia/orchard-rank5344-leaf-endpoints/Authored-Donor-Clock/). It does not open an original Blender file. It removes only the OBJ display offsets and requires all three source float32 hashes, original 343 points/211 n-gons, the five exact frame/weight knots and 30 fps. It reconstructs editable Blender Key.1052 shape blocks and owned Key.1052Action for that clipped interval, not a new interpolation, loop, on-tree instance, or animation of seasonal visibility. The viewport boundary rounds up to f9846; the actual end knot is f9845.5 and no additional authored knot is added.

The source's original material IDs and face-slot assignments are retained as ancestry, not shading: 72 blade, 17 midrib and 122 petiole faces. The original Mesh face attribute is int32 with SHA-256 `c2073de02b31e19b62580f9ff1926ceab5f996aa444017262fe5ad95fab5dca6`; the donor Object has no slot overrides. All three editable slots use explicitly neutral stand-ins, not the original shader closure. The original special donor gate `9669.5 < frame < 9837.5` plus visibility does not mount this asset or prove which authored shapes appeared in the original Orchard.

One clean author process saved this file. Independent static inspection verified the actual serialized point arrays, polygons, material index buffer and owned action curves, and checked the whole browser/render path fields. It was not cold-opened or rendered. This is not a mounted leaf, tree scene or app asset.

Use the pinned inputs directly to reproduce:

```sh
blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 17 \
  --python build_rank5344_editable_donor.py -- build ORIGINAL_ENDPOINTS.obj ORIGINAL_CLOCK.gltf NEW_DONOR.blend
python audit_rank5344_blend_paths.py NEW_DONOR.blend
```

The geometry/clock scanner verifies the exact supplied candidate (not a different rebuild) and imports the [published SDNA verifier](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/57284d50d7e779c05193db08b5ce321f374f8e87/assets/tree-birds/tree/reconstruction/studies/magnolia/orchard-cup-source-review/verify_orchard_station_ledger.py). Neither static scanner launches Blender.
