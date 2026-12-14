# Japanese maple | First Green

For a phone-sized view, start with **Maple-Crown-and-Detail.mp4**. It pairs the whole tree with a closer view at reading pace. For movement, play **Maple-First-Green.mp4**.

In Blender, start at frame **2657** in camera **AD**. At one of last year’s nodes the two sides of a bud part. The first copper blade lengthens while still folded. Then its palm opens and it begins to turn green, at a different pace from the leaves around it.

**Maple-First-Green.blend** opens in Blender 4.3.2 with script auto-execution off. No plug-ins, linked files or external cache are required. The original camera **F** follows the crown. Choose **A** to compare sizes from the first fork at a fixed distance. The timeline runs from 1 to 2772 at 18 fps.

## What stayed and what changed

This continues [the published Windrows master](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/81a8899dd70318e06198b8d26656fccf277efd20/assets/tree-birds/tree/archive/2026-12-13/15-seasonal-continuity/Maple/) in a new file. After the working draft became unavailable, the saved authoring code was restored on that exact master. This is not a byte-identical copy of the draft: the new shoot selection and camera AE were recalculated. The existing maple has not been replaced. The checks and images here use the restored file.

This spring adds **216 extending shoots** to **178 fourth-cohort branches** and **1,728 new leaf sockets** in opposite pairs. On AE the tracked extension starts near frame 2667. At frame 2772 the centreline measures 393.3 mm from its join to the tip.

The last spring begins at frame 2649. Point attributes **fg_base**, **fg_axis** and **fg_time** hold the base, growing cross sections and local timing of each new shoot. The wood and its leaf sockets lengthen together before wind deforms both. Each successive pair turns about a quarter-turn. The supporting arms thicken under the new growth. The fifth flush extends into summer. Its next autumn is beyond the timeline.

Each of the ten leaf fields uses the **First green | from the scale to the lamina** node group. Dates come from the individual stations. At existing bud sites separate curved scales swell, part and wither. The fine fringe at their base is actual mesh. A new fold on all 19 leaf forms preserves stalk vertices while the blades change width, length, angle and colour. The finer network sits between the inherited primary veins.

Under the leaves, sepals roll back as flower centres darken and anthers age. Wing attachment, release and descent use the existing fruit sites. On mature branches a grey-green bloom follows the older grain. Fourth-cohort twigs and their young extensions have smaller pores and warmer skin.

Botanical references: [Illinois, Japanese maple buds](https://woodyplants.nres.uiuc.edu/plant/acepa20), [Virginia Tech, scales and fringe](https://dendro.cnre.vt.edu/dendrology/syllabus/factsheet.cfm?ID=272), [Purdue, Acer palmatum](https://www.arboretum.purdue.edu/explorer/plants/23/). This is an authored animation, not a prediction of a particular cultivar’s timing or climate.

## Where to look

- **Maple-First-Green.png** is the visual index. **Maple-First-Green-Comparison.png** compares five views on independently opened masters. Camera transforms, focus, exposures and frame hashes are recorded in **checks/comparison.json** and the **sightlines** files. Matching observation lenses were created temporarily in the older scene.
- **Maple-In-the-Bud.png** and **Maple-One-Leaf.png** follow the same bud seat. AD changes its distance. AH has a fixed distance from that point on the mature twig. At frame 2512, before the twig reaches the centre of that view, the camera looks through a bare patch. The seasonal plate starts at 2561.
- **Maple-At-the-Tip.png** follows a different branch. Camera AE stays with its base, so any length gained is new wood, not a camera move. AF looks at its uppermost pair. **Maple-The-First-Fork.png** follows the lower trunk through several ages.
- **Maple-Tiny-Flowers.png** shows a flower just a few millimetres across. AG looks up at flower 07/00; O sees winged fruit developing beneath the leaves. Q follows one release in frames 2602–2619.
- **Maple-Fixed-Scale.png** and **Maple-On-the-Tree.png** show the whole tree at a fixed scale and with the original following camera. **Maple-Profile-First-Green.png** places four views under the same 390 × 844 study layout, including the foreground grass. This is a Blender placement study, not a deployed app or physical phone test.
- **Maple-Crown-and-Detail.mp4** is a 936 × 1664 companion study: 21 pairs of native stills, each held for two seconds. The opening pair compares the seedling with the young tree. Subsequent pages hold the crown above a detail. The camera and frame for each view are printed along the bottom; a close detail can be slightly earlier or later than its crown view. The sequence covers the fork (0:00), flowers (0:06), keys and bark (0:12), the same leaf site across autumn and winter (0:18), a new blade (0:26) and a shoot extending (0:34). **checks/paired_views.json** records the input files, hashes and decoded comparison for every pair.
- **Maple-First-Green.mp4** is a chronological selection of 140 native Cycles frames at 512 × 384, encoded at 18 fps (7.78 seconds). No synthetic in-between frames. It is not a real-time recording of all 2,772 frames. **proof/** contains the original stills without the plate labels.

## Checks on the reopened scene

**checks/first_green.json** compares the new shoots with their supporting wood after wind deformation. Across 18 observations, the largest offset of branch and new ring centres was 0.00303 mm. The largest distance between a new socket and its ring centre was 0.00354 mm. The largest measured offset between a new attached leaf’s origin and a socket was 0.00000 mm. The diameter in this table is the base of the tracked shoot, not the trunk.

| Frame | Shoots over 10 mm | Attached leaves on new shoots | Tracked length | Tracked basal diameter |
| ---: | ---: | ---: | ---: | ---: |
| 2652 | 0 | 0 | 0.00 mm | 0.00 mm |
| 2666 | 96 | 67 | 0.00 mm | 0.00 mm |
| 2680 | 206 | 956 | 74.45 mm | 0.78 mm |
| 2693 | 216 | 1620 | 227.38 mm | 0.94 mm |
| 2718 | 216 | 1728 | 402.23 mm | 1.30 mm |
| 2772 | 216 | 1728 | 393.25 mm | 1.50 mm |

The same readback follows the scales and blade at socket 8094, the small flowers and the eight authoring modules embedded in the editable file.

- **identity.json** compares 19,912 existing meshes across 17 collections. It checks the stored names, source and parent IDs, base positions, world transforms, vertex-loop indices, original calendar, profile registrations and tracking camera, not the new modifiers or shaders. **provenance.json** identifies the archived files and both masters.
- **windrows.json** checks 129,812 instances at 24 dates on 43,051 existing stations, against separately evaluated origins, prototype indices and blade lengths. A counted leaf may be concealed by grass. **contacts.json** follows three blades through release, landing and skid. The largest measured origin change across the 0.025-frame landing interval was 0.0309 mm.
- **growth.json** covers 59 poses. At frame 1 the basal wood is 5.05 mm across with 2 side starts. At frame 2596 the same inner ring measures 286.31 mm. **forks.json**, **spent.json** and **weights.json** cover branch attachments, shedding and growth clocks. **coverage.json** checks 146,368 rays into the bark at 25 dates. **ground.json** and **flight.json** include 90 wing landings and spring sites.
- **fixed.json**, **comparison.json**, **profile.json** and **labels.json** record camera geometry, matching controls, registration and six rectangles in the profile study. **movie.json** lists the frame positions, still hashes and 140 distinct decoded movie frames.

## Reproduce the edit and evidence

Use Blender 4.3.2, Python 3, FFmpeg, FFprobe, Inkscape and the DejaVu fonts. Work in a fresh copy of this folder containing just **source/**. Set **OLD** to the archived Windrows file and **PROFILE** to the original Anuxeve profile SVG identified by **checks/provenance.json**. Never render into a folder containing unrelated or stale frames.

```sh
blender -b -t 1 --disable-autoexec "$OLD" --python-exit-code 2 -P source/first_green.py -- Maple-New.blend
M=Maple-New.blend
mkdir -p checks proof frames
blender -b -t 1 --disable-autoexec "$M" --python-exit-code 2 -P source/identity.py -- "$OLD" checks
for test in awaken winter contact inherited; do
  blender -b -t 1 --disable-autoexec "$M" --python-exit-code 2 -P "source/$test.py" -- checks
done
for study in fixed photos; do
  blender -b -t 7 --disable-autoexec "$M" --python-exit-code 2 -P source/render.py -- "$study" proof
done
blender -b -t 7 --disable-autoexec "$OLD" --python-exit-code 2 -P source/render.py -- prior proof "$M"
blender -b -t 7 --disable-autoexec "$M" --python-exit-code 2 -P source/portrait.py -- proof
python3 source/profile_plate.py "$PROFILE"
python3 source/labels.py proof checks/labels.json
python3 source/studies.py
python3 source/fixed.py
python3 source/paired_views.py temporary-pages
blender -b -t 7 --disable-autoexec "$M" --python-exit-code 2 -P source/render.py -- film frames
bash source/encode.sh frames Maple-First-Green.mp4
python3 source/verify_movie.py frames Maple-First-Green.mp4 checks/movie.json
```

Every frame uses the scene’s geometry, materials and lights. The fixed comparison retains every object. For the other views the temporary render copy excludes two archived source collections (**Permanent leaf scars** and **Editable leaf organs**). Neither is removed from the editable scene. Very slender twigs can fade at film resolution; the 936 × 702 frames make their connections clearer. The evidence samples contacts and deformation at selected times, not every pairwise surface clearance at every subframe.

