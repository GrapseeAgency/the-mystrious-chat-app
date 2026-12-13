# Magnolia · A year at a time

[Motion study](Magnolia-Almanac.mp4) · [Growth](Magnolia-Age-and-Season.jpg) · [Bud to fruit](Magnolia-Flower-to-Fruit.jpg) · [Four seasons](Magnolia-Four-Seasons.jpg) · [Profile](Magnolia-Trained-Profile.jpg)

![Orchard specimen, trained form, sapling, flower and seeds, all from the Blender scene](Magnolia-Almanac.jpg)

**Open Magnolia-Almanac.blend in Blender 4.3.2.** It opens at the familiar spring view in **Scene 01**. The new calendar begins at **1145**. The same specimen has a winter, a spring, a summer and a fall in every one of its 24 modelled years. A handful of flowers appear on thin young shoots long before the tree carries its broad, full crown.

**To see the change:** use the Years camera and compare **2682**, **5602** and **9617**. Those are all day 78, in years 6, 14 and 25. Then jump to day 182 of the same years: **2786**, **5706**, **9721**. For the phone layout, switch to **Scene 04**; the dates are identical but Mirror never zooms. Use F12 for the lit view. All geometry, lighting and animation required by both scenes are in the master. No auto-executing scripts or missing external textures are needed.

## Two clocks on one tree

- **1–231** keeps the comparison of all 24 summer growth poses, ten frames per interval. **231–961** keeps the original seasonal survey at the largest age, now with moving wood, finer leaves and flowers, and a light fruit set. **962–1144** ends the second mature year. There is a deliberate cut back to youth at **1145**.
- **1145–9904** is a continuous set of 24 annual cycles. Frame = **1144 + (year − 2) × 365 + day**, for year 2–25 and day 1–365. Use the timeline markers to find a winter, cup season, summer or first fall colour. Early years remain vegetative. Day 78 shows flowers on established wood before leaf-out. A year’s new shoots and trunk growth develop between days 96 and 182; the following spring therefore starts with the *previous* summer’s wood, not the *next* summer’s full crown.
- A real juvenile tree grows over several years before this kind of flowering. The particular dates, ages, set rates and dimensions are design choices for this illustration. The 365-day calendar is not an astronomical, horticultural or climate prediction.

## What to edit

The source is the **same** Annual Rings master from GitHub main **13fe43e468a02f878b3b6c1e486ab0d1660fdeb8**, `assets/tree-birds/tree/archive/2026-12-13/08-natural-growth/Magnolia/Magnolia-Rings.blend`, git blob **1feaa70ea00c91fc4f6195332817bae87c4f9fbd**, SHA-256 **34619dbf9611a775d239499bdc3dc74e324b3134768da230456effd2f0770a32**. The authoring script rejects other inputs. It extends both keyed forms in place, not a re-model or a second lifetime scene. Scene 02 retains the earlier checkpoint. Scene 03 is the shared library of editable organ meshes.

**Wood.** Both poses retain their 1,016 tagged axes, with 8,389 supplementary orchard shoots and 2,410 in the trained form. A single **Wind • through the crown** node group deforms the existing wood, casings, flower and fruit sites, and the starting points of living leaves. Its strength value controls how much the upper canopy moves; the root stays seated. The local circulation of a blade on its own petiole is a separate movement that ends as the leaf settles. Fallen blades and tepals find their resting heights from the *current* tree, not from an adult height baked into a young drop.

**Spring.** Each juvenile flower centre follows a keyed terminal on the earlier temporary shoots. The first sparse bloom gives way to many more flowers as the framework establishes. The six original bud meshes now have parting scale seams and tapered down. The sixteen original double-sided cup forms have a delayed inner opening, a separate outer flare, warm filaments, cream anthers, and varying blush. The edges age before the spent flower disappears. Selected tepals actually fall; not every disappearing organ has its own flight.

**Summer and fall.** Young leaves flush bronze, then turn green. Their arcing secondary ribs, smaller reticulate veins, edge wear and wax variations follow the existing leaf shapes and UVs. A few of the previous spring's terminals carry knobbly ripening fruits, opening to show orange-red seeds. They are part of the same canopy, not props placed in front of the camera. The material changes remain editable in the library.

**Macro views.** From frames 414–779, Silk, First light, Anthers and Embers follow the same flower station **558** on the open tree. Crown and August follow station **1643**. These cameras stay close to their twig as the wind passes through. Years and Field remain the travelling and locked whole-tree views. The phone illustration uses the original 752 × 1482 Mirror framing, with an unchanged, separate front grass plate and example controls. It is not a live-app or hardware test.

**Daylight.** The existing sun changes elevation and warmth as the calendar advances. The sky and orchard grass take on cooler, more muted tones in winter and warmer colours in fall. The independently composited phone verge remains unchanged.

## Orchard measurements

Flowers are sampled on day 78, leaves and stem width on day 182. A main arm is a permanent branch emerging from the trunk. The year 2 sapling has two temporary shoots and no permanent arms.

Year | Main arms | Spring flowers | Summer leaves | Stem width at 12 cm
---:|---:|---:|---:|---:
2 | 0 | 0 | 18 | 13.25 mm
6 | 1 | 19 | 471 | 68.28 mm
10 | 6 | 77 | 2,400 | 180.12 mm
14 | 10 | 396 | 10,472 | 348.55 mm
20 | 10 | 3,219 | 34,740 | 573.77 mm
25 | 10 | 6,280 | 45,624 | 692.67 mm

On the **25th spring** (frame 9617), 6,280 cups open on wood from year 24. The separate **mature survey** (frame 492) shows 7,288 on the completed year 25 crown. The two views describe different moments, not copies scaled to look older.

## Verification

**continuity.json** records a direct comparison of the input and output files in Blender. Their two hierarchies and all 1,619,676 XYZ positions across 25,233 tagged annual wood cages matched exactly. So did the original growth geometry of the eight listed carriers in each pose and the seven packed images. This check concerns the inherited control data before deformation. The surfaces, calendars, downstream modifiers and shared organ meshes intentionally change.

The reopen report in **verification.json** checks the 24 old summer keys and 17 seasonal samples on each pose, then five dates in **each of 24 years** in both poses. It also checks the origins of the new stations against their original bud or flower cages and measures nine skyward-tip and root positions in summer. The cross-check for each resumed summer requires the same leaf count and a diameter within 0.1 mm at 12 cm above ground. That measurement is taken across the evaluated mesh, not at breast height. The breeze can slightly alter a section interpolated between two surface rings. These are sample checks, not an exhaustive collision audit; stems remain editable intersecting surfaces. This Blender study does not simulate care inputs, user activity, mobile performance or a running Three.js client.

**Profile.** All four native 752 × 1482 transparent tree passes registered zero nontransparent pixels in seven reserved rectangles per pass. See [the measurements](profile-safe-areas.json). This covers only the displayed frames and the example layout.

**Motion.** The [17-second study](Magnolia-Almanac.mp4) samples 83 different moments in Blender. Each occupies one or more frames of the 12 fps film. The [shot list](shots.json) identifies the camera, scene frame, caption and number of playback frames for every cut. It is a condensed review, not a real-time recording. In small previews some fine twigs fall below one pixel. Increase the native camera resolution and sampling for detail work.

## Sources

Botanical cues: [The Morton Arboretum](https://mortonarb.org/plant-and-protect/trees-and-plants/saucer-magnolia/) for silky buds, the bronze flush, fruit set and fall colouring; [NC State Extension](https://plants.ces.ncsu.edu/plants/magnolia-x-soulangeana/) for nine-part goblet flowers on bare wood, split caps and exposed twig detail. Growth lineage: [UF/IFAS](https://ask.ifas.ufl.edu/publication/ST386) and [UNH Extension](https://extension.unh.edu/blog/2025/01/how-trees-grow-part-i). No photographs from these references are used as the model.

Seven inherited packed maps are from [Poly Haven, CC0](https://polyhaven.com/license): Sergej Majboroda’s [Meadow 2](https://polyhaven.com/a/meadow_2) and Charlotte Baglioni’s [Japanese Camphor Bark](https://polyhaven.com/a/japanese_camphor_bark), [Japanese Hackberry Bark](https://polyhaven.com/a/japanese_hackberry_bark) and [Grass Ground](https://polyhaven.com/a/grass_ground). The ground and environment are inherited; the trees and all animated organs are native geometry.

See **source/REPRODUCE.md** for authoring, readback and proof commands.

