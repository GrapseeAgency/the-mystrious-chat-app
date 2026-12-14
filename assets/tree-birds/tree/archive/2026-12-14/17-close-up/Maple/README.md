# Japanese maple | Side Veins

Watch a single point on a twig through a year. The leaf that turns amber in autumn is gone by winter. The green blade next spring opens from a bud at that same node.

For a close look on a phone, play **[Maple-From-Crown-to-Edge.mp4](Maple-From-Crown-to-Edge.mp4)**. For motion, use **[Maple-Side-Veins.mp4](Maple-Side-Veins.mp4)**. For a direct comparison with the last release, open **[Maple-Side-Veins-Comparison.png](Maple-Side-Veins-Comparison.png)**.

## What changed

**Maple-Side-Veins.blend** continues [the published First Green scene](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/c4071cea0ba63260de63aff84a58130097e63391/assets/tree-birds/tree/archive/2026-12-14/16-restored-proof/Maple/). The original tree, branch identities, leaf and flower controls, wind, cameras and calendar remain in the new file. Open it in Blender 4.3.2 with script auto-execution off. The scene runs from frame 1 to 2772 at 18 fps. No plug-in or external cache is required.

**From a vein to a tooth.** The older 19 leaf forms had broad, often straight edges. Each new blade takes its outline from the actual deformed rings of the previous one. A small tooth usually falls between two larger points. Fine branches of the main veins reach towards these points, and a tuft of short hairs sits under the blade where it meets the stalk. These are moving mesh edges, not a flat texture pasted over the tree. The same guide stays on each of the 19 fallen forms after release. The seven-lobed outline has 736 rays on each of five rings. The veins use a surface field, not separate floating objects.

**Where the next pair grows.** This spring adds **216 extending shoots** to **178 fourth-cohort branches** and **1,728 new leaf sockets** in opposite pairs. On AE the tracked extension starts near frame 2667. At frame 2772 the centreline measures 393.3 mm from its join to the tip. The more distant pairs now sit on a stronger section of the same stem. The growth rate varies along the twig. At the tip the wood remains finer than at the base, and a change in colour sits just below each pair. The new AN camera travels with a point on the second node, not with the sky behind it.

**Tissue age.** Small recessed marks with paler rims follow the older grey grain. The red sepals and lighter petals cup as they open. Each of the eight filaments supports two small pollen sacs whose contours change as the bloom ages. The inherited paired fruits and their release paths remain in the file.

The botanical references are [Flora of China](https://www.efloras.org/florataxon.aspx?flora_id=2&taxon_id=200013064) on the irregular double teeth, [Royal Botanic Gardens Victoria](https://vicflora.rbg.vic.gov.au/flora/taxon/283b2e3a-db31-4db1-a845-d732610df06e) on the tuft, flower and leaf timing, and [Virginia Tech](https://dendro.cnre.vt.edu/dendrology/syllabus/factsheet.cfm?ID=272) on twig, bark and paired fruit. The scene interprets these features. Its calendar and dimensions are not predictions for a specified cultivar, age or climate.

## Where to look

- **[Maple-Side-Veins.png](Maple-Side-Veins.png)** is the index. Begin in camera **AJ** at frame **2596**. In the comparison plate the left column contains six original First Green PNGs, verified byte for byte against their published checksums. The right column uses the retained cameras in this release. The two sets match on frame, projection, lens, focus, aperture, exposure and sample count. See **checks/comparison.json**.
- **[Maple-At-the-Node.png](Maple-At-the-Node.png)** and **[Maple-Opening.png](Maple-Opening.png)** show the same leaf site. **AH** stays at the socket. **AD** moves back as the bud opens near frame 2657. **AJ** moves our attention to the margin.
- **[Maple-A-New-Pair.png](Maple-A-New-Pair.png)** follows the shoot from its base in **AE**, then looks closer with **AK** and **AN**. **AF** sees the uppermost pair from above.
- **[Maple-Flowers-and-Keys.png](Maple-Flowers-and-Keys.png)** follows a flower from below in **AG** and **AL**, and shows winged fruit elsewhere in the crown in **O**. Select **Q** in the Blender file to follow one release. These are views of the same tree, not a claim that the fruit shown developed from the individual flower pictured.
- **[Maple-Wood.png](Maple-Wood.png)** follows one lower fork through four ages. **[Maple-At-One-Scale.png](Maple-At-One-Scale.png)** locks the camera to compare the size of the tree. **[Maple-On-the-Tree.png](Maple-On-the-Tree.png)** follows the crown instead.
- **[Maple-Profile-Side-Veins.png](Maple-Profile-Side-Veins.png)** uses the existing 390 × 844 layout and foreground grass. It is a Blender placement study, not a deployed app or phone performance test.
- **Maple-From-Crown-to-Edge.mp4** is a portrait study, 21 pairs of complete native stills held for two seconds each at 936 × 1664. After the first pair, the top shows the crown and the bottom shows the detail. The two Blender frame numbers are printed separately. The sequence covers growth (0:00), flowers (0:06), keys and wood (0:12), autumn and winter (0:18), the next bud (0:28) and a new shoot (0:34). **checks/paired_views.json** records both source files and a decoded image comparison for each page.
- **Maple-Side-Veins.mp4** is a chronological sequence of 112 separate native Blender Cycles images encoded at 12 fps, 512 × 384, for 9.33 seconds. No synthetic motion or added in-between frames. This is a time-compressed sample, not a recording of all 2,772 frames. **proof/** holds the unlabelled stills.

## Editing

To inspect a leaf’s original cage, disable the final **Side Veins** modifier on its template. The construction stencils in collection 24 are shared guides, not separate trees. The guide pulls its actual coordinates from the earlier shape keys on the individual leaf. The pigment and relief follow the blade. Edit the shared node groups to change this behaviour across the crown or the litter. The new wood factors are in the **First green | the next internode** group. The shared floret forms retain their earlier controls plus a **Side Veins** key. The **Side Veins | opening the file** text and the authoring modules are inside the scene.

## Checks on the reopened scene

**checks/veins.json** records 1,617,242 point comparisons over 11 dates, each across 38 live and litter forms. The largest difference from a separate numerical evaluation was 0.00000022 leaf template units. All 2,768,832 sampled blade triangles had nonzero area in 3D. At 14,630 intersections of ribs and rings, the greatest offset from the associated vein was 0.00000009 units. The seven petiole rings maintained their former centres within 0.00000001 units. This comparison occurs on the deformed leaf templates, before they are instanced and scaled in the crown.

At the second pair on shoot 16, the twig widened from 0.771 mm at frame 2687 to 1.509 mm at 2772. Across 207,360 points before wind, the largest difference from the independent time and radius calculation was 0.000485 mm. After wind, the camera’s intended focus on that node was within 0.000569 mm of the tracked surface vertex at the sampled dates. The same check follows the flower keys in two spring periods and verifies the bases of the individual petals, sepals and filaments.

**checks/first_green.json** compares the new shoots with their supporting wood after wind deformation. Across 18 observations, the largest offset of branch and new ring centres was 0.00303 mm. The largest distance between a new socket and its ring centre was 0.00382 mm. The largest measured offset between a new attached leaf’s origin and a socket was 0.00000 mm. The diameter in this table is the base of the tracked shoot, not the trunk.

| Frame | Shoots over 10 mm | Attached leaves on new shoots | Tracked length | Tracked basal diameter |
| ---: | ---: | ---: | ---: | ---: |
| 2652 | 0 | 0 | 0.00 mm | 0.00 mm |
| 2666 | 96 | 67 | 0.00 mm | 0.00 mm |
| 2680 | 206 | 956 | 74.45 mm | 0.79 mm |
| 2693 | 216 | 1620 | 227.38 mm | 0.98 mm |
| 2718 | 216 | 1728 | 402.23 mm | 1.37 mm |
| 2772 | 216 | 1728 | 393.25 mm | 1.58 mm |

The same readback follows the scales and blade at socket 8094, the small flowers and the eight First Green authoring modules retained in the editable file.

- **identity.json** compares 19,920 existing meshes across 20 collections. It checks the stored names, source and parent IDs, base positions, world transforms, vertex-loop indices, original calendar, profile registrations and tracking camera, and the former leaf and flower shape coordinates, not the new modifiers or shaders. **provenance.json** identifies the exact earlier master and its six original control images.
- **windrows.json** checks 129,812 instances at 24 dates on 43,051 existing stations, against separately evaluated origins, prototype indices and blade lengths. A counted leaf may be concealed by grass. **contacts.json** follows three blades through release, landing and skid. The largest measured origin change across the 0.025-frame landing interval was 0.0309 mm.
- **growth.json** covers 59 poses. At frame 1 the basal wood is 5.05 mm across with 2 side starts. At frame 2596 the same inner ring measures 286.31 mm. **forks.json**, **spent.json** and **weights.json** cover branch attachments, shedding and growth clocks. **coverage.json** checks 146,368 rays into the bark at 25 dates. **ground.json** and **flight.json** include 90 wing landings and spring sites.
- **fixed.json**, **comparison.json**, **profile.json** and **labels.json** record camera geometry, matching controls, registration and six rectangles in the profile study. **movie.json** lists the frame positions, still hashes and 112 distinct decoded movie frames.

## Reproduce the edit and evidence

Use Blender 4.3.2, Python 3.9 or later, FFmpeg, FFprobe, Inkscape and the DejaVu fonts. Work in a fresh copy of this folder containing just **source/**. Set **PREVIOUS** to the First Green directory at the commit above and **PROFILE** to the original **Maple-390x844.svg** with the SHA-256 recorded in **checks/profile.json**. The renderer will skip large PNGs already at the requested path. Always start with empty output directories.

```sh
OLD="$PREVIOUS/Maple-First-Green.blend"
M=Maple-Side-Veins.blend
mkdir -p checks proof frames
python3 source/controls.py "$PREVIOUS"
blender -b -t 1 --disable-autoexec "$OLD" --python-exit-code 2 -P source/maple.py -- "$M"
blender -b -t 1 --disable-autoexec "$M" --python-exit-code 2 -P source/identity.py -- "$OLD" checks
for test in inspect_veins awaken winter contact inherited; do
  blender -b -t 1 --disable-autoexec "$M" --python-exit-code 2 -P "source/$test.py" -- checks
done
for study in fixed photos; do
  blender -b -t 7 --disable-autoexec "$M" --python-exit-code 2 -P source/render.py -- "$study" proof
done
blender -b -t 7 --disable-autoexec "$M" --python-exit-code 2 -P source/portrait.py -- proof
python3 source/profile_plate.py "$PROFILE"
python3 source/labels.py proof checks/labels.json
python3 source/studies.py
python3 source/fixed.py
python3 source/paired_views.py temporary-pages
blender -b -t 7 --disable-autoexec "$M" --python-exit-code 2 -P source/render.py -- film frames
bash source/encode.sh frames Maple-Side-Veins.mp4
python3 source/verify_movie.py frames Maple-Side-Veins.mp4 checks/movie.json
```

The fixed comparison retains every object. Other views unload two archived source collections, **Permanent leaf scars** and **Editable leaf organs**, in temporary render copies. These objects are still present in the saved master. The timeline ends in the fifth summer. Hairline details can disappear at low film resolution. A twig overlaps the amber blade in AJ at 2596. The angle between leaf stalks and the narrow twig in AN, and some of the finer veins, can still look angular this close. These checks do not cover every surface clearance or every subframe, and this is still a Blender model, not a biological simulator.



