# Maple | one tree through the seasons

Open **Maple.blend** in Blender 4.3.2, then press **F12** for the shaded view. It opens at frame 803, in autumn. Enter **1** in the timeline to see the approved young crown. The camera stays fixed so the shape and thickness of the tree can be compared directly. No scripts need to run.

| Frame | What to look for |
| ---: | --- |
| 1 | Original day-1800 geometry and first leaf cohort |
| 203, 390, 577 | Successive summers and secondary wood growth |
| 752 | Broad summer crown |
| 794, 803 | Gold through vermilion, with uneven colour across the canopy |
| 815 | Leaf release in progress |
| 837 | Dormant crown, buds and drying litter |
| 869, 941 | Bud break, then a new canopy on the same woody structure |

The timeline has 972 frames. The seasons are compressed, not a promise that a real tree reaches this size in four calendar years.

## What remains editable

- **Source woody axes** retains the 2,889 positive-length wood objects. Select an axis and inspect its **Annual cambium** shape key. The shared action thickens the original cross-sections during four growth windows, pausing over winter. Averages of opposite vertices at the base flare measure 3.45 cm at frame 1, 8.21 cm at 203, 14.15 cm at 390, 21.24 cm at 577 and 28.63 cm at 803. These are scene measurements at the base, not diameter at breast height.
- **Editable leaf organs** retains 3,678 individual first-cohort blades, with their original object IDs, sources, petioles, veins and editable shape keys. The original cohort falls and retires. Change to frame 1 to select it. Make a shared mesh single-user before a one-leaf vertex edit.
- **05 | Annual extensions** adds 8,764 shoots. Each flush has its own mesh with editable **Open internodes** and **Layer secondary wood** keys. The point attribute **shoot_id** maps a shoot to the parent and attachment station in the embedded **Maple · extension ledger.json**. The low left fork and bent main leader come directly from the young tree.
- **06 | Leaf stations** uses native Geometry Nodes and 19 inherited seven-lobed prototypes. Edit an individual mesh point or its attributes (for example **chord_m**, **rest_facing**, **bud_break**, **abscission**). Its keyed socket follows the growing shoot. The 33,933 stations do not all carry a leaf at once: 30,717 blades are active at frame 803; after winter, 28,943 return at 941 as shaded stations retire. Additional annual growth and the calendar are editable, not a sequence of swapped trees.

## Origin and checks

The starting scene was rebuilt from the pinned [day-1800 continuation](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/cf183ac9dfa7dafa67983e1ce06a2c3799b121d6/assets/tree-birds/tree/continuation) using its Original Garden Stage, authored records, leaf generator and facing fit. Input and output pose hashes matched for 720, 1080, 1440 and 1800. The new scene reuses that fitted file. A separate portrait camera, light adjustments and shader edits make the same geometry legible over a wider span. The original camera is still present.

**checks/evaluated.json** records 14 evaluated samples after reopening with autorun disabled. The seven **checks/lamina-*.json** reports cover frames 1, 203, 390, 577, 752, 803 and 941. At each, the test considered all pairs with an AABB broad phase, then tested the overlapping boxes using 945 evaluated membrane triangles per blade. No blade intersections were detected at these samples. One close pair at 203 was corrected by changing one renewal socket's rest pitch by 14 degrees, without reducing its size or moving the socket. All seven poses were checked after this edit.

This is a detailed Blender authoring scene, not a device-ready asset. Fall and flutter are authored motion, not a physics calculation. The sample checks do not establish clearance for every in-between frame, falling litter, wind, coplanar cases, stems, grafts, or bird loading. Wood junctions overlap rather than forming a single watertight mesh. No app, entitlement or live-service settings were changed.

## Reproduction

**Maple.blend** is standalone. The additional **source/origin** folder holds the exact subset of pinned inputs needed for a rebuild. The checked authoring environment used Blender 4.3.2, system Python 3.13.5 and NumPy 2.2.4. Using a different math library can change a last decimal and fail a strict hash check. To regenerate into a fresh directory on Linux:

```sh
PYTHON_BIN=/usr/bin/python3 BLENDER_BIN=blender bash source/rebuild.sh /absolute/new-directory
```

The PNGs in **figures** were rendered directly from the final scene by the official Blender 4.3.2 CPU Cycles build with OpenImageDenoise. The saved scene defaults to more samples without denoising for compatibility with Blender builds that omit this feature. To repeat the preview renders using the official build:

```sh
blender -b -t 4 --disable-autoexec Maple.blend --python-exit-code 2 -P source/render.py -- figures 960 6 803 1 752 837 869 390 815 577
```
