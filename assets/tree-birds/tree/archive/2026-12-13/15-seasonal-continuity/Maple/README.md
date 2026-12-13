# Japanese maple | Windrows

Select **Y** in **Maple-Windrows.blend**. Watch the patch of grass beyond the lowest fork at **2596, 2618, 2631, 2645, 2669 and 2700**. The first fans slip between the blades before the last leaves have left the crown. The most exposed ones disappear into the turf. In the more sheltered pockets, dry leaves are still there when fresh ones open above them.

The master opens in Blender 4.3.2 without linked assets, add-ons or script auto-execution. This is the same 2,772-frame, 154-second tree as [One Bark on main](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/4c786797b60d79a737ec65b3dea40b87efcac4b3/assets/tree-birds/tree/archive/2026-12-13/13-living-wood/Maple). All 81 files in that archive were checked against the commit. The edit uses the existing moving branches, open leaves, seasonal dates and positions, not an unrelated field of fallen leaves.

## What to look for

- **Maple-After-the-Last-Leaf.png** compares the same view on both files. **Maple-Windrows-Comparison.png** adds a closer look and the original garden camera. Y and Z were loaded temporarily into the earlier version for those two matching controls; camera F uses an unchanged original exposure.
- **Maple-Windrows.png** follows the first few leaves through the mature autumn and the next flush. Camera F follows the tree and changes its framing. **Maple-Fixed-Scale.png** holds camera A in place through six ages instead. The diameter labels measure the original basal wood ring inside the bark. 
- **Maple-Frost.png** holds camera Y through six seasonal dates. **Maple-At-Grass-Level.png** holds Z, closer to the turf. The extra diagnostic views in **proof/** look down through the branches (AA), across the blades (AB), and back at the trunk (AC). The upper right of AC shows where the original distant backdrop ends.
- **Maple-Windrows.mp4** uses 96 direct Cycles frames at 512 × 384 and 18 fps. This 5.33-second proof cuts between growth stages, then follows the autumn under the branches and returns to new foliage. It is a selection, not playback of all 2,772 frames. No interpolated movie frames.
- **Maple-Profile-Windrows.png** uses the existing 390 × 844 portrait lens, grass, masks and UI registration. A Blender placement study, not a live app or a device performance test.

## What changed in the tree

The earlier field used a shared end-of-year cutoff. Some leaves shrank during descent, and dormant blades disappeared with the year instead of lying under the opening buds. Now a leaf remains full length to its own arrival. A wind front can catch it after release, never while it is still on the petiole. The same station then carries a matching, late-season fold of that leaf on the ground. It can slip a little, roll and settle. The next live leaf and the previous dry one can coexist.

Each of the nine station meshes owns its own **wr_touch**, **wr_slide**, **wr_shelter** and **wr_age_limit** attributes. The original landing coordinates, retention and flight duration remain editable. The new targets are derived from those original points, exposure, the turned leaf's underside and a local estimate of the surrounding grass. The base is a compressed envelope sampled from the existing five ground meshes, not a new floor plane. The visible leaf does not shrink on the grass: its surface gradually descends into the turf.

**Windrows | memory of the last leaf** is the shared Geometry Nodes group. It checks the date against the lifespan of that shoot, tracks days since each landing, and lets old blades remain independent of the renewing canopy. The nineteen variants in **21 | In the litter** keep the old vertex indexing, petioles and vein paths. Each is a late-season pose of the matching original leaf, not a flat texture. Their material has a separate clock, so they can turn brown without picking up spring green from the canopy. **Windrows | from a socket to turf** in the Text Editor records the data behind the edit.

The colour study draws on [Nakashima and Yamakita's daily observations of Japanese maple](https://www.mdpi.com/2075-1729/13/10/2030). The idea of a layer remaining under new growth follows [Penn State Extension on leaf litter](https://extension.psu.edu/leaves-are-treasure-not-trash). Timing, persistence, wind and burial are authored, not predictions for a cultivar, a climate or the weather.

## Checks on the saved file

The linked shoots were checked in the re-opened Blender file, not inferred from the film.

- **checks/identity.json** covers 19,893 existing meshes across 16 collections. It compares original names, IDs, parents, positions, matrices, vertex-loop indices, the original opening dates, and the profile registrations and tracking camera. It does not compare the intentionally changed material or modifier graphs. **checks/provenance.json** lists the earlier Git objects and both masters.
- **checks/windrows.json** follows 43,051 stations on nine fields. It checks 129,812 resting-field instances at 24 dates against independently evaluated positions, original variant indices and blade lengths. The earlier and later parts of this check include both the young and mature tree. These are counts of instances, not guaranteed unobstructed leaves. Some held blades are already descending below the grass.
- **checks/contacts.json** follows three named blades through release. It checks each petiole immediately before and after contact and at the end of its skid. The widest measured position change over the 0.025-frame interval straddling arrival was 0.0309 mm. The surface folds need not coincide vertex for vertex.
- **checks/growth.json** covers 59 poses from first forks to new leaves. At frame 1 the basal wood is 5.05 mm across with 2 side starts. At 2596 that same inner ring measures 286.31 mm. **forks.json**, **spent.json** and **weights.json** cover branch attachments, shedding and wood clocks. **coverage.json** checks 146,368 rays into the retained bark at 25 dates. **ground.json** and **flight.json** include the 90 wing landings and spring sites.
- **checks/fixed.json**, **comparison.json**, **profile.json** and **labels.json** record camera geometry, matching controls and six rectangular checks on the phone study. **checks/movie.json** lists the Blender source positions, Cycles image hashes and 96 distinct decoded H.264 frames.

| Frame | Live or drifting blades above 10 cm | In the resting layer | Of those, left from the previous year |
|---:|---:|---:|---:|
| 2596 | 33,721 | 0 | 0 |
| 2609 | 31,875 | 1,337 | 0 |
| 2618 | 24,943 | 6,852 | 0 |
| 2628 | 7,136 | 22,577 | 0 |
| 2636 | 9 | 25,957 | 0 |
| 2645 | 0 | 14,771 | 0 |
| 2648.875 | 0 | 10,500 | 0 |
| 2649.125 | 0 | 10,277 | 10,277 |
| 2669 | 31,874 | 4,689 | 4,689 |
| 2704 | 31,947 | 3,081 | 3,081 |

During the reset of the seasonal clock at 2649, **4,282** resting leaves remained at their measured points at all three observations: 2648.875, 2649.125 and 2669. The greatest measured movement among those three readings was 0.00000 mm. This excludes skidding and sinking leaves. These counts separate the generated station fields from the older individual leaf objects.

The relative heights are estimates from the grass at an older stage. They do not solve collisions with other leaves, every grass blade, roots or seed wings. Some thin tips can intersect or rest above the nearest blade. The separate study field changes how the leaf is posed and shaded on contact; it is not a continuously simulated bending sheet. The ground at close range is still angular in places. Original bark sleeves, early seams and garden constraints from the preceding study are unchanged. In the tracking, macro, portrait and film exports, the old individual leaves and scar layer are unloaded temporarily to save memory. All remain editable in the master. The six fixed full-tree renders retain every collection.

## Reproduce

Use a working copy of this folder. **PREVIOUS** is the One Bark directory linked above, **PROFILE** is the earlier **07-species-realism/Maple/Profiles/Maple-390x844.svg** in the same dated archive at that commit. Use Blender 4.3.2 with Cycles and OpenImageDenoise, FFmpeg, Inkscape and Python 3. The first Blender command is optional and recreates the edit in a new file. Use empty frames and proof directories for independent rendering; the scripts skip existing shots. Output may vary slightly by machine.

```sh
P="$PREVIOUS/Maple-One-Bark.blend"
M=Maple-Windrows.blend
blender -b -t 1 --disable-autoexec "$P" --python-exit-code 2 -P source/windrows.py -- fresh.blend
blender -b -t 1 --disable-autoexec "$M" --python-exit-code 2 -P source/identity.py -- "$P" checks
for check in winter contact inherited; do
  blender -b -t 1 --disable-autoexec "$M" --python-exit-code 2 -P "source/$check.py" -- checks
done
for mode in fixed photos; do
  blender -b -t 5 --disable-autoexec "$M" --python-exit-code 2 -P source/render.py -- "$mode" proof
done
blender -b -t 5 --disable-autoexec "$P" --python-exit-code 2 -P source/render.py -- prior proof "$M"
blender -b -t 5 --disable-autoexec "$M" --python-exit-code 2 -P source/portrait.py -- proof
python3 source/studies.py "$PREVIOUS"
python3 source/phone_pair.py "$PREVIOUS"
python3 source/fixed.py
python3 source/profile_plate.py "$PROFILE"
python3 source/labels.py proof checks/labels.json
blender -b -t 5 --disable-autoexec "$M" --python-exit-code 2 -P source/render.py -- film frames
bash source/encode.sh frames study.mp4
python3 source/verify_movie.py frames study.mp4 checks/movie.json
```

