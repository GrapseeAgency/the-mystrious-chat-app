# Saucer magnolia · editable mature study

This is a standalone source checkpoint for **Magnolia × soulangeana**, not the final Profile tree or a production runtime. It is intentionally housed under studies: the earlier source and its documented fixtures remain unchanged. The reference is deciduous; this is not evergreen Southern Magnolia.

The original generator builds separately named editable trunks, branches, bud casings, stalks, nine-tepal cups, receptacles, leaf blades and petioles in metres with +Z up. The same topology persists between seasons. Low asymmetric laterals and gradual superior-branch reorientation extend the original tree while preserving the six young fixtures. Mature colors change at each leaf according to emergence and abscission timing rather than a crown-wide autumn switch. There is no wind acceptance, device integration, bird mounting, telemetry, build or deployment in this checkpoint.

## Reproduce

From this directory, with Node 18+ and Blender 4.3:

```sh
node magnolia.mjs verify
node magnolia.mjs samples ./six-early-samples
node magnolia.mjs scene ./mature-bloom 25 78
node magnolia.mjs scene ./mature-summer 25 182
node magnolia.mjs scene ./mature-autumn 25 290
node magnolia.mjs scene ./mature-winter 25 350
blender -b -t 2 --disable-autoexec --python-exit-code 2 --python inspect_blender.py -- ./mature-summer ./summer-review --render --resolution 448
blender -b -t 2 --disable-autoexec --python-exit-code 2 --python contact-all.py -- ./summer-review/magnolia.blend ./mature-summer/manifest.json
```

Each destination must be new. Source parameters, stable editable object names, grouped OBJ/MTL and a per-scene manifest are emitted. The Blender import saves an actual editable scene. To obtain other checked ages, pass 21 or 23 instead of 25.

## Evidence and limits

`verification.json` records the measured candidate. Actual evaluated Blender triangle BVH at three mature summer ages (21, 23 and 25) detected no lamina-to-lamina overlaps and no new IDs relative to the previous safe comparator; 13 inherited nonparent woody and two inherited lamina-to-wood pairs remained at each sampled age. Actual spring measurements derive from a byte-identical export comparator and retain eight non-woody contacts at each age. These are static topology checks, not continuous or swept clearances; a BVH overlap test may miss exact coplanarity or containment and excludes intended direct parent wood attachments. The spring shaping and mature visual fidelity remain work in progress.

Botanical references: [NC State Extension: Magnolia × soulangeana](https://plants.ces.ncsu.edu/plants/magnolia-x-soulangeana/), [Smithsonian Gardens specimen](https://gardens.si.edu/collections/explore/object/ofeo-sg_2011-0490A), [Virginia Cooperative Extension: Saucer Magnolia](https://www.pubs.ext.vt.edu/content/dam/pubs_ext_vt_edu/HORT/HORT-24/HORT-24.pdf). No reference images are bundled.
