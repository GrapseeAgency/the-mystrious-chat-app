# Form 03 archived comparison: Tightly furled and Open

Two actual frozen native shape-key targets on the same authored R10 Cup 03 archive mesh, exported at matched scale. These are the original `Tightly furled` and `Open` arrays in Blender `Key.1028`, not an invented animation or two separate donor species. Each object retains the same 1,620 indexed vertices and 1,518 original polygons. Only presentation placements differ: furled at X −0.125 m, open at X +0.125 m, Z up. No shader, lighting, texture or animation data were exported.

The 1,116 changed positions all lie within the original nine tepals. All 486 heart/filament positions and the complete face topology remain identical across the two arrays. `Open` is also byte-identical to the archived mesh's original Position field. In the original shape-key coordinates, maximum horizontal tepal radius is 52.13 mm furled versus 124.30 mm open. These are source geometry measurements, not projected pixels or simulated growth.

This is a distinct untouched comparison, not a re-export of the [localized neutral heel candidate](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/9d52cb3e03b4259f295fe9bf39df03e0d8f7c9b8/assets/tree-birds/tree/reconstruction/studies/magnolia/form03-neutral-heel-seat-source/Complete-Neutral-Cup-OBJ). The neutral patch is **not** applied to either endpoint here. These archival targets are not proof that the Orchard graph used them at any specified date. No f9615 evaluation, branch seating, bloom timing, visibility, or finished image is implied. No original file or saved shape key was edited.

To regenerate, use Python 3.11+, zstandard and the [pinned station verifier](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/57284d50d7e779c05193db08b5ce321f374f8e87/assets/tree-birds/tree/reconstruction/studies/magnolia/orchard-cup-source-review/verify_orchard_station_ledger.py) on the import path:

```sh
python emit_form03_archived_endpoints.py ORIGINAL_R10.blend > Form03-Archived-Furled-and-Open.endpoints.obj
```

The source parser requires the exact original R10 bytes and independently asserts the hash of each raw endpoint.

