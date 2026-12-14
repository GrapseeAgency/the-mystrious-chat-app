# Japanese maple | Paired Buds

Follow one branch to its tip. The newest summer leaves have a smaller story just inside their stalks: two red points that will remain when the leaves are gone. The study ends while the leaves are still attached. It does not show these particular buds opening next year.

**[Crown and buds](Maple-Crown-and-Buds.mp4)** pairs the tree with close studies in portrait format. **[Paired Buds](Maple-Paired-Buds.mp4)** shows the movement. **[The same cameras, before and after](Maple-Paired-Buds-Comparison.png)** compares this pass to the previous one.

## What changed

**Maple-Paired-Buds.blend** continues [the published Side Veins scene](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/f3a32da8d23fbfb709ea8f8320df9ddbe3ada219/assets/tree-birds/tree/archive/2026-12-14/17-close-up/Maple/). Open in Blender 4.3.2 with script auto-execution disabled. Branch identities, the seasonal calendar, the established tree’s wind, the tracking lens and the original leaf and flower controls all remain. The scene spans frames 1–2772 at 18 fps and needs no external cache.

**A bud for each leaf.** The previous scene already carried **216 extending shoots** to **178 fourth-cohort branches** and **1,728 new leaf sockets** in opposite pairs. On AE the tracked extension starts near frame 2667. At frame 2772 the centreline measures 393.3 mm from its join to the tip. On this inherited growth, the thin bark swells into a shoulder that runs between the two leaf bases. A small, separate bud forms just above each stalk. The last two nestle together at the tip. A taller bud at the centre would interrupt that pair. Five pairs of overlapping scales curl around each point. Their thin edges carry tiny hairs, and the skin darkens as the stems firm up. The opposing sides are not perfectly simultaneous. The first spring scales still open the original leaves; this edit replaces just the following generic shells on these new shoots.

**The same piece of wood.** Each shoulder’s centre, size and direction come from the present position of two rings of wood. A bud’s base sits inside the bark, then grows upwards and out. The collar ends taper into the stem instead of forming an open lip. The cross-sections are taken *after* the inherited growth and breeze have bent the stem. The mesh can stay light: there are four shared shape guides, not a second tree.

**At the other end of the season.** A tapered joint wraps the base of each of the 15 flowering sprays. A fine red-green skin follows its stem into fruit. At the other end a small collar under the sepals fills out as each flower opens. The 177 blossoms still share the same ten source forms, opening times and flower seats.

[Flora of China](https://efloras.org/florataxon.aspx?flora_id=2&taxon_id=200013064) describes the small buds and fringed scales. The [University of Illinois](https://woodyplants.nres.uiuc.edu/plant/acepa20) describes the two points often found at shoot ends. Their sizes, timing and colour in this Blender study are artistic interpretations rather than predictions for a given climate or cultivar.

## Where to look

- **[Where buds form](Maple-Where-Buds-Form.png)** is the index. Start at frame 2772 in **AO**, then step back to 2705. **[Beside the leaf stalk](Maple-Paired-Buds.png)** compares that second pair at multiple dates. **[Near the shoot tip](Maple-A-New-Pair.png)** shows the shoot in **AE** and the top pair in **AP**.
- The left column of **[Matched views](Maple-Paired-Buds-Comparison.png)** holds eight original Side Veins PNGs matched byte for byte against the previous manifest. The right column uses the same cameras, frames, projection, aperture, focus, exposure and sample counts. Look especially at **AN** at frame 2772; forward-facing views of the flower will show less of the change below the petals than **AQ**.
- **[A place on the twig](Maple-At-the-Node.png)** shows an older leaf socket through a full year's colour, leaf drop and winter rest. The following spring the bud opens near frame 2657. **[Flowers and fruit](Maple-Flowers-and-Keys.png)** looks at that species' spring bloom. **AR** and **AS** locate a flowering stalk, **AQ** looks behind the sepals, and **O** follows a fruit elsewhere in the same crown. This is not a claim that the fruit shown developed from the photographed flower.
- **[Wood](Maple-Wood.png)** follows one lower fork through four ages. **[One scale](Maple-At-One-Scale.png)** locks the camera to compare actual size. **[The whole tree](Maple-On-the-Tree.png)** follows the spreading crown instead.
- **[Anuxeve profile](Maple-Profile-Paired-Buds.png)** uses the existing 390 × 844 layout and foreground grass. It is a Blender placement study, not a deployed app or a performance test.
- **Maple-Crown-and-Buds.mp4** holds 21 pairs of complete native stills for two seconds each at 936 × 1664. The top and bottom frame numbers are printed separately. See **checks/paired_views.json** for source hashes and middle-frame comparisons.
- **Maple-Paired-Buds.mp4** samples 112 original Cycles poses in time order at 12 fps, 512 × 384, for 9.33 seconds. No inserted or generated in-between frames. This is a short time-compressed sample of the editable animation, not a recording of all 2,772 frames. **proof/** contains the unlabelled PNGs.

## Editing

Open **Opposite | opening the file** in the text editor. Collection 26 contains the new carrier and stem cuffs. Its only node modifier reads the original moving geometry. Four masters in collection 27 are kept outside the scene, accessible through Blender File view in the Outliner. Collection 28 adds six cameras. **AT** is an additional view at the very tip. A first shot was blocked by a leaf. The second pass adjusted four cameras, including the top view, without removing the leaf. The scale and bark shaders are labelled **Opposite**. On a floret, **Paired Buds | the narrow neck below the sepals** changes only the first three rings of its base. The pre-existing Side Veins and First Green shape keys still control petal folding and opening. As with the older shoot and blade modifiers, preserve point order when editing a guide.

## Checks on the reopened scene

**checks/paired_buds.json** reads the actual evaluated geometry in the new scene. It follows the 15 original flower stalks and 177 flower origins across two spring dates and examines 6 poses of the young extension. At frame 2772 it sees 864 paired shoulders, 1,296 lateral buds and 432 buds at shoot ends. The largest measured discrepancy between a computed socket and an observed instance centre was 0.00096 mm. The largest observed direction error was 0.0485°. These are distances and angles in Blender, not tolerances observed in nature.

| Frame | Shoulders | Buds | Second node diameter | Two bud heights along the stem |
| ---: | ---: | ---: | ---: | :--- |
| 2687 | 798 | 117 | 0.771 mm | Not visible |
| 2705 | 864 | 1286 | 0.889 mm | 0.077 mm |
| 2720 | 864 | 1713 | 1.144 mm | 0.452 mm / 0.613 mm |
| 2740 | 864 | 1728 | 1.389 mm | 1.385 mm / 1.608 mm |
| 2772 | 864 | 1728 | 1.509 mm | 2.039 mm / 2.163 mm |

Bud heights are instance scale lengths along each local Z axis, not the curved distance over the scales.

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

- **identity.json** compares 19,922 existing meshes across 21 collections. It checks the stored names, source and parent IDs, base positions, world transforms, vertex-loop indices, original calendar, profile registrations and tracking camera, and the former leaf and flower shape coordinates, not the new modifiers or shaders. **provenance.json** identifies the exact earlier master and its eight original control images.
- **windrows.json** checks 129,812 instances at 24 dates on 43,051 existing stations, against separately evaluated origins, prototype indices and blade lengths. A counted leaf may be concealed by grass. **contacts.json** follows three blades through release, landing and skid. The largest measured origin change across the 0.025-frame landing interval was 0.0309 mm.
- **growth.json** covers 59 poses. At frame 1 the basal wood is 5.05 mm across with 2 side starts. At frame 2596 the same inner ring measures 286.31 mm. **forks.json**, **spent.json** and **weights.json** cover branch attachments, shedding and growth clocks. **coverage.json** checks 146,368 rays into the bark at 25 dates. **ground.json** and **flight.json** include 90 wing landings and spring sites.
- **fixed.json**, **comparison.json**, **profile.json** and **labels.json** record camera geometry, matching controls, registration and six rectangles in the profile study. **movie.json** lists the frame positions, still hashes and 112 distinct decoded movie frames.

## Reproduce the edit and evidence


Use Blender 4.3.2, Python 3.9 or later, FFmpeg, FFprobe, Inkscape and the DejaVu fonts. Work in a fresh copy of this folder containing just **source/**. Set **PREVIOUS** to the Side Veins directory at the commit above and **PROFILE** to the original **Maple-390x844.svg** with the SHA-256 recorded in **checks/profile.json**. The renderer will skip large PNGs already at the requested path. Always start with empty output directories.

```sh
OLD="$PREVIOUS/Maple-Side-Veins.blend"
M=Maple-Paired-Buds.blend
mkdir -p checks proof frames
python3 source/controls.py "$PREVIOUS"
blender -b -t 1 --disable-autoexec "$OLD" --python-exit-code 2 -P source/paired_buds.py -- geometry.blend
blender -b -t 1 --disable-autoexec geometry.blend --python-exit-code 2 -P source/refocus.py -- reframed.blend
blender -b -t 1 --disable-autoexec reframed.blend --python-exit-code 2 -P source/tapered_joints.py -- "$M"
blender -b -t 1 --disable-autoexec "$M" --python-exit-code 2 -P source/identity.py -- "$OLD" checks
for test in audit_pairs inspect_veins awaken winter contact inherited; do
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
bash source/encode.sh frames Maple-Paired-Buds.mp4
python3 source/verify_movie.py frames Maple-Paired-Buds.mp4 checks/movie.json
```

The fixed comparison retains every object. Other views unload two archived source collections, **Permanent leaf scars** and **Editable leaf organs**, in temporary render copies. These objects are still present in the saved master. The timeline ends in the fifth summer. Hairline details can disappear at low film resolution. This camera study tests selected surfaces, centres and relationships. It does not guarantee watertight unions, free clearance between all overlapping leaves or every intermediate pose. At the shoot tip, the near leaf stalk partly hides one of the buds from AP. AO at the second pair gives a more open view. The smallest leaf stalks and branches still have faceted cross-sections. A working seasonal animation is not a biological growth simulator.


