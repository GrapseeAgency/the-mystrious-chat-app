# Magnolia Form03: two isolated editable archival source states

This standalone Blender study contains independently editable **Tightly furled** and **Open** states from the [published original Form03 endpoint OBJ](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/926007d34228f596272b601643635b87b105435e/assets/tree-birds/tree/reconstruction/studies/magnolia/form03-archive-phenology-endpoints/), [original anatomy and seat records](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/57284d50d7e779c05193db08b5ce321f374f8e87/assets/tree-birds/tree/reconstruction/studies/magnolia/orchard-cup-source-review/), and the proven original component correspondences documented by the [separate complete neutral donor study](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/9d52cb3e03b4259f295fe9bf39df03e0d8f7c9b8/assets/tree-birds/tree/reconstruction/studies/magnolia/form03-neutral-heel-seat-source/Complete-Neutral-Cup-OBJ/). Its neutral seating patch is **not** applied here.

For each of nine real tepals, the JSON preserves the actual archive point/face correspondence and atlas rank/whorl/heel linkage. The report includes paired endpoint measurements and exact bytes, not a per-frame motion path. The two original states have 1,620 vertices and 1,518 original ordered polygons each. All 486 heart/filament vertices are unchanged. The two selectable scenes have original unsplit surfaces, generated face/point selection tags, and an individual vertex group for each of the 48 archived connected parts. The generated selection tags are editorial metadata, not original Blender attributes or material identities.

There is no authenticated pairing to actual late winter or bloom time, branch mount, Orchard visibility, original shader, or f9615 appearance. Both endpoints remain frozen, with no intermediate poses, season interpolation, animation keys, ground, or other organs. This is not a new version of the separately authored leaf donor.

Run this recipe as plain Python for static source evidence. Use the exact original published files:

```sh
python build_form03_editable_states.py ORIGINAL_ENDPOINTS.obj Orchard-Cup-Anatomy.source.json Orchard-Archived-Seat-Candidates.json
```

Choose **Form03 | Tightly furled archive** or **Form03 | Open archive** from Blender’s scene selector. Static reads of the actual saved file confirm both original poses, face order, and each of the 1,620 editable vertex memberships per scene. File-browser and render path storage passed a full-field static audit. The new file was not cold-opened or rendered. No original Blender archive was opened.

For a new editable reconstruction in Blender 4.3.2:

```sh
blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 17 \
  --python build_form03_editable_states.py -- ORIGINAL_ENDPOINTS.obj Orchard-Cup-Anatomy.source.json Orchard-Archived-Seat-Candidates.json \
  --new-detached-blend NEW_COMPARISON.blend
```

The saved-state scanner verifies the exact supplied candidate and uses the [published archive SDNA parser](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/57284d50d7e779c05193db08b5ce321f374f8e87/assets/tree-birds/tree/reconstruction/studies/magnolia/orchard-cup-source-review/verify_orchard_station_ledger.py). The path scanner uses the `zstd` CLI. Neither scanner opens Blender.
