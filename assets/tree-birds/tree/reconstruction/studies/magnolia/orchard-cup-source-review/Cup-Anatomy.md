# Orchard: bud to cup anatomy, from saved sources only

This is an additive review of the original Magnolia R10 seasonal graph, not a new scene or an image. It gives the existing three authored stations specific anatomical targets. The [NC State Extension species profile](https://plants.ces.ncsu.edu/plants/magnolia-x-soulangeana/) corroborates the reference shape (large cup, nine segments and flowers ahead of leaves); the source-specific offsets, sizes, asymmetries, and timing below are from the original artwork, not botanical constants or observations of the evaluated tree.

| Authored station | Cup form | Exact heel-atlas rows | Stamen seat lookup |
| --- | ---: | ---: | ---: |
| Main 50, ledger 1200 | 03 | 27–35 | 27 |
| Main 1157, ledger 27768 | 02 | 18–26 | 18 |
| Side 100, ledger 45504 | 14 | 126–134 | 126 |

The original `Heel index • from 16 source flowers` mesh has 144 points. Across all 16 forms its original `Identity` attributes encode nine part ordinals in three groups of three. Its per-piece `Hinge`, `Natural angle`, `Length` and `Wheel` values are fingerprinted; the 27 selected source hinges are in the receipt with the separate stamen seat for each form. This is not nine visible tepals per cup at any particular frame. The receipts retain the source's asymmetry, nested whorl stations and nonuniform donor lengths instead of reconstructing a generic radial flower.

## What the original graph actually says

- **At the spur:** the intact heart comes from the separate `Receptacles • anthers and carpels` bank via `Rooted to the branch`. Its form and scale are not the tepal trajectory. The original `Living heart` selector uses a size threshold, not anatomy visible through the cup. At winter the casing covers this site in the authored pairing, but no named casing-to-cup pair has been observed natively.
- **Opening around a fixed structure:** `The nine parts` duplicates a selected original point into nine ranks. `Tepal index` uses `9 × form + Whorl number`. `Read Hinge` and `Read Natural angle` read that atlas address. The graph scales each hinge by `Eligible base`, rotates it by the current flower pose, and adds the bent canopy position for `Attached heel`. The petal lift scalar is authored separately from the heart. The stamen seat uses `9 × form`, scales by receptacle size, and rotates in the flower pose rather than being placed at the tepal heel.
- **After release:** `Days since release` drives `Free of the spur` and the saved `Lost contact` field. `Continuous flight` mixes the attached heel towards the floor, and the output geometry uses the resulting trajectory. `Ledger row` helps address the separate `Last winter • individual flower sites` history; `Read Winter site` feeds prior height and landing XY. A historical-site sample is not the live branch junction. A tepal donor's name says “attached to ground” in both contexts, so name alone never proves attached, detached or settled.

## Required before an accepted stage or crop

1. First run the previously reviewed no-injection **identity** witness on isolated, authentic f9564 and f9615. Use the source ledger and exact origin/matrix disambiguation for each pose, not matching persistent IDs or nearest candidate locations. If additional phase detail is later authorized, f9596 (“Pink through the casing”) and f9607 (“Opening flowers”) are separately labelled control candidates; f9631 is a detached-state discriminator. These are source markers, not verified events.
2. **Seating** is two different measurements. For casing/heart to wood, authenticate the true basal surface (not donor origin or flight history), jointly trace the original twig and its branch ancestry, and measure actual donor edge/face to wood triangles. For tepal to cup, recover each part's original form/rank, actual current matrix, saved insertion point and release state; independently measure heel on current receptacle geometry while attached. Require association to the right station, inspect all observed attached pieces before claiming a complete cup, and report clearance/collision rather than forcing contact.
3. **Aperture and phenology** must stand apart from part provenance. Preserve the source's uneven cup silhouette; inspect actual outer/middle/inner radial opening, differential lift around heels, and independent visible geometry of reproductive parts. Do not crown-wide interpolate, force synchronized opening, add ornamental pieces, blend through an absent pose, use the same flower as a repeated stand-in, or infer flowering from the action clock. Report nearby live leaves separately and label living tissue versus detached ground tissue from actual data.
4. **Appearance** remains held. First accept measurable phase/contact at one preselected primary (main 50, then use the other two only to check variant behavior or if the first is documented invalid). For later visual review retain genuine camera, original render modifiers, denoise, materials and lights. Matched scale/site provenance matters more than a decorative zoom. A cropped pixel image is not a substitute for real native attachment or whole-tree seasonal continuity.

## Reproduce the source receipt

With Python 3.11+, `zstandard`, and the existing `verify_orchard_station_ledger.py` (SHA-256 `d8f343fa3728694957b176323783caeac7864f8ad99b0c2100365dff8e08d750`) available in this folder or on `PYTHONPATH`:

```sh
python verify_cup_anatomy.py /path/to/Magnolia-R10.blend > cup-anatomy.json
cmp cup-anatomy.json Orchard-Cup-Anatomy.source.json
```

The original Blender file is hash-checked and opened only as serialized data. The receipt contains 40 pinned saved socket links, exact atlas fingerprints, and the three source anatomical stencils. Nothing here starts Blender, alters or exports the master, or verifies f9615 activation, attachment, aperture or visibility.
