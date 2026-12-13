# Magnolia · Budbreak

[Film](Magnolia-Budbreak.mp4) · [Before and after](Magnolia-Before-and-After.jpg) · [First season](Magnolia-Shoot-by-Shoot.jpg) · [New branch](Magnolia-At-the-Node.jpg) · [Three springs](Magnolia-One-Branch.jpg) · [Growth](Magnolia-From-Stem-to-Canopy.jpg) · [Year 25](Magnolia-Year-25.jpg) · [Profile](Magnolia-Life-in-Profile.jpg)

![The young magnolia puts on height. One site on the old tree rests between two flowering seasons.](Magnolia-Budbreak.jpg)

Open [Magnolia-Budbreak.blend](Magnolia-Budbreak.blend) in Blender 4.3.2. In **01 · Orchard**, choose **First light • low portrait** and compare frame **1222** with **1326**. Watch the low twig. The stem grows past it; the twig does not ride up the stem. A second branch pushes out near the tip. Keep watching after the leader stops gaining height and the stem is still getting thicker.

The [comparison sheet](Magnolia-Before-and-After.jpg) uses the older **First summer** lens at identical dates and the same Cycles sampling settings. The three images at left are the original First Light renders. Previously the two first shoots and full first-summer height were present at the start of that spring. Now the little tree spends its winter with one short lateral.

## A first year at ground level

Day | Frame | Stem tip | Stem width | Young shoots | Leaves
---:|---:|---:|---:|---:|---:
78 | 1222 | 26.5 cm | 9.78 mm | 1 | 0
106 | 1250 | 28.2 cm | 9.80 mm | 1 | 1
124 | 1268 | 34.3 cm | 10.18 mm | 1 | 6
130 | 1274 | 36.7 cm | 10.48 mm | 2 | 10
144 | 1288 | 41.6 cm | 11.39 mm | 2 | 16
166 | 1310 | 44.0 cm | 12.80 mm | 2 | 18
182 | 1326 | 44.0 cm | 13.25 mm | 2 | 18

These are **orchard** measurements from [the reopened file](verification.json), not a scale factor applied to a mature model. Tip height is the top of the main stem, not the highest leaf. Width is the mean X/Y span of the stem section 12 cm above the reference ground. By summer, the higher branch extends beyond the leader and brings the whole woody outline to 47.1 cm.

- **Spur • the second lateral** watches the 34.3 cm node. At day 130 the new branch is only 7.6 mm long. By day 144 it measures 74.4 mm along its curve. The lower branch remains attached around 21.8 cm. As these two temporary shoots retire, the scar rims at their original nodes close under successive years of bark.
- Paired sheaths now follow the forming nodes instead of waiting in a cluster at summer height. Young blades unfold, broaden towards the tip and show a paler reverse. Different portions of the stem gain girth later than they gain length. The new fields live in **Spring extension • shoot then wood** ahead of the inherited curves, shading and wind.
- At **1449**, four petiole origins are within 5 cm of the ground. At **1477**, all 14 remaining blades are that low. By **1509**, there are no blades left and 14 new sheath pairs wait on the wood. These are animated flights, not collisions. The mature crown retains the original mix of visible flights and simpler releases.

An additional [insertion check](insertions.json) reads the wind-deformed viewport geometry on 40 dates in year 2 before fall. It measures 70 branch heels and 479 blade pivots across those dates. All sampled branch heels were inside the stem. The largest measured pivot distance outside the stem or shoot was 0.091 mm, at day 157. The check uses ray parity and nearest surfaces. It does not measure every leaf surface, render-level subdivision or later years.

## One site, three springs

In [the branch study](Magnolia-One-Branch.jpg), follow site **1737** on the flower carrier. In year **19** (frame **7427**) its broad winter bud opens into a cup. In year **20** (**7792**) a narrower vegetative bud remains while nearby branches flower. In year **21** (**8157**) the flower returns. The lenses get closer for the small bud. [Terminal measurements](terminals.json) identify the native instance at each visit, matched in world space against that same site under wind.

The next flower is decided during the previous growing season. Each station has its own 24-spring record. Exposure, a reserve allowance, the last crop and a local seasonal variation affect whether that station rests. The record governs the casing, cup, its released tepals and the fruit subset. A missing bloom cannot leave a floating petal or a fruit in its place under that record. This is an authored behaviour, not a horticultural forecast. [The shoot ledger](shoots.json) includes the programmed growth samples and terminal counts.

## The rest of the calendar

**Frames 1–231** revisit 24 summer keys at ten-frame intervals. **231–1144** retain the established seasonal survey. **1145–9904** start with the sapling and run years 2 to 25. The cut into that longer calendar is deliberate. Use `frame = 1144 + 365 × (year − 2) + day` with days 1–365. For the first three summers use **Ledger** at **1326**, **1691**, **2056**. Switch to **Years** to follow the developing canopy; the lens steps back with it.

Year | Flowers on day 78 | Leaves on day 182 | Summer stem width
---:|---:|---:|---:
2 | 0 | 18 | 13.25 mm
4 | 0 | 130 | 33.21 mm
6 | 19 | 471 | 68.28 mm
14 | 395 | 10,472 | 348.55 mm
20 | 3,120 | 34,740 | 573.77 mm
25 | 6,201 | 45,624 | 692.67 mm

By year 25, ten permanent main arms support a 9.63 m woody outline. There are ten fruit instances in that summer. The separate mature survey at frame 492 shows 7,288 flowers **after** the final framework is in place. The 6,201 in this table refer to the spring **before** the last summer of growth.

The [timing file](timings.json) is the unmodified First Light record. Its **clock** data still apply, but its earlier nursery opening dates and old provenance are historical. Use the new [verification](verification.json) for this edition. It covers both forms, 24 summer snapshots, 17 mature survey frames, five sampled dates per year and 52 dates in the first year. Measurements are of this model, not field observations.

## What is included

- [The film](Magnolia-Budbreak.mp4) uses **129** native Cycles frames, including fourteen consecutive frames of summer wind, edited into 29.75 seconds at 12 fps. [Shots](shots.json) gives every lens, frame and playback hold. No image interpolation or replacement tree. At preview scale the youngest twig can blend into the tall grass and some outer twigs disappear against the sky. The low-sample motion proof also loses fine vein detail. The individual PNGs in **renders** and the editable scene are better for close inspection.
- Scene **02** retains the older study; **03** contains the individual editable organ meshes. The file opens on the familiar crown at 485. It needs no script execution to play. The separate macro review cameras are available via [lenses.py](source/lenses.py).
- **04 · Light-trained form** uses the same principles on the separate trained form with the original **Mirror** camera. [Profile studies](Magnolia-Life-in-Profile.jpg) use the unaltered front grass plate and example controls. The raw **Bloom** plate crosses three control regions (avatar, tabs, details) and **Autumn** crosses four (those three plus the name). The other four plates are clear. With the illustrated opaque backing in front, no tree pixels show through any of the 42 tested control rectangles. [The rectangle checks](profile-safe-areas.json) are for six 752 × 1482 frames only. They are not live screenshots, responsive tests or hardware performance measurements. This work does not implement care controls, a game or a Three.js runtime.

The original trained camera fits the adult tree. At the scale of this phone study the little tree is easy to miss: above the grass in **Seedling**, 398 tree pixels remain at more than 8/255 effective opacity. Their bounding box is just 38 × 36 pixels near the lower right. To reproduce that test before the control backings, count pixels where the alpha in `1326-Trained.png` multiplied by (255 − the alpha in `Verge-Front.png`) exceeds 8 × 255. Use the first-season and node studies for a closer view.

## Source and continuity

The starting file was [Magnolia-First-Light.blend at e65d382](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/e65d3828a2ef5c0cac7d3132c1ae973ba7b3055c/assets/tree-birds/tree/archive/2026-12-13/10-growth-continuity/Magnolia/Magnolia-First-Light.blend), SHA-256 `33ffb7a068b2e87e2e118b1b5de50eebf267c31e2e0787f3e3150630d3ca8673`. [The authoring script](source/budbreak.py) rejects any different source. [Independent comparison](continuity.json) confirms that both 1,016-axis hierarchies, 25,233 tagged wood cages, 1,619,676 keyed positions, eight listed carrier meshes per pose and seven packed maps still match. That comparison covers raw controls. The downstream growth, materials and rendered geometry deliberately change.

Botanical cues: [Purdue Arboretum](https://www.arboretum.purdue.edu/explorer/plants/376/) for alternate leaves with broader tips and paler undersides; [NC State Extension](https://plants.ces.ncsu.edu/plants/magnolia-x-soulangeana/) for flowers on bare branches and bud development in the preceding season. [WSU Extension](https://extension.wsu.edu/pnw-gardeners-handbook/basic-botany/) and [Montana State Extension](https://nios.montana.edu/extension/forestry/windbreaks/Pruning_2016_final.pdf#page=11) inform the distinction between terminal extension and thickening on older wood. No photographs were used to replace the geometry.

Seven inherited packed maps are from [Poly Haven, CC0](https://polyhaven.com/license): Sergej Majboroda’s [Meadow 2](https://polyhaven.com/a/meadow_2) and Charlotte Baglioni’s [Japanese Camphor Bark](https://polyhaven.com/a/japanese_camphor_bark), [Japanese Hackberry Bark](https://polyhaven.com/a/japanese_hackberry_bark) and [Grass Ground](https://polyhaven.com/a/grass_ground). The ground and environment are inherited; the trees and all animated organs are native geometry.

See **source/REPRODUCE.md** for authoring, readback and proof commands.

