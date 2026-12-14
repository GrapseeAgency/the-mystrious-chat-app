# Magnolia × soulangeana · Unfurl

[Editable magnolia](Magnolia-Unfurl.blend) · [Watch the film](Magnolia-Unfurl.mp4) · [Same-camera comparisons](Magnolia-Axil-and-Unfurl.jpg)

Start with [one leaf](Magnolia-Unfurl.jpg). At first you can barely make it out between its scales. By midsummer you can turn it over and find the same ribs on both sides. [A 5.2 mm close-up](Magnolia-Beneath.jpg) shows the fine hairs that are hard to see at ordinary viewing distance. Then [follow that very leaf as it falls](Magnolia-Last-Flight.jpg). The camera travels with it without turning the horizon.

**Full-size pictures** · [Opening](renders/Sprig.png) · [By the midrib](renders/Network.png) · [Below the leaf](renders/Back.png) · [Along the edge](renders/Nap.png) · [Autumn](renders/AutumnUnder.png) · [Next spring](renders/NewBud.png) · [The low fork](renders/Hem14.png)

## Where to look in scene 01

| Study | Camera | Frames |
|---|---|---|
| [Opening shoot](Magnolia-First-Blades.jpg) | Spur, Sprig, Reach and Above | 1271–1319 |
| [Both sides of leaf 06](Magnolia-Unfurl.jpg) | Sprig, Reach, Pinnate, Underside, Lightwell and Nap | 1285, 1294 and 1319 |
| [Veins through autumn](Magnolia-Veins-and-Light.jpg) | Above, Network, Underside and Pinnate | 1319, 1390 and 1434 |
| [Leaf 08 in a fixed view](Magnolia-Passage.jpg) | Passage | 1442–1452 |
| [Following leaf 06](Magnolia-Last-Flight.jpg) | Drift | 1450–1463 |
| [A scar and a bud at 02](Magnolia-A-Leaf-and-Its-Bud.jpg) | Amber and Silvery | 1326, 1424, 1466.32, 1473, 1509, 1610 |
| [The same fork](Magnolia-Where-Wood-Meets.jpg) | Heel and Hem | 3334, 4429, 5889, 9904 |
| [Early summers and later springs](Magnolia-From-Stem-to-Canopy.jpg) | Ledger, then Years | 1326, 1691, 2056, 2682, 5602, 9617 |
| [Mature seasons](Magnolia-Seasonal-Life.jpg) | Silk, April and Honey, then Hearth and Years | 458–489 and 9633–9904 |

## What changed

**First spring.** On each form the young leaves can tilt out of the wood before they open fully. At frame 1285 the blade at station 06 measures 25.8 mm from its pivot to the furthest lamina point, compared with 14.5 mm in Axil. At first the blade lengthens faster than it widens. The stalk and bud scales respond together. At [the original leaf seats](internodes.json), 237 of 237 sampled live stalks intersected the surface triangles of their own collar. The largest difference from the specified seating depth of 0.34 mm was 0.000007 mm. The [two protective scales](unfurl-readback.json) carry 4,598 inherited fibres between them.

**Summer.** Each of the 16 leaf shapes now carries the relief of 18 lateral veins on both sides. The veins use the folded leaf itself to find their positions. The unrelated colour pattern was softened so the fine net is still visible without competing with the larger ribs. Across 73 matched samples, the [largest measured vein-to-blade gap](leaf-contact.json) was 0.0320 mm on the donor before placement.

The little hairs are narrow, tapered strips, not painted dots. Their roots use a point on a real edge of the leaf and follow the changing surface normal. Each donor has 1,954 strips. Initially, 112 fibre observations had a valid support edge but no triangle intersection. Moving the 6 affected roots to [nearby inner edges](edge-fit.json) closed those gaps. A separate [geometry check](fine-hairs.json) found a triangle intersection with the lower surface for 93,792 of 93,792 fibre observations across the 16 donors on three dates.

**Autumn.** Leaf 06 is an instance of Blade 11. Its stalk parts at frame 1450.748; the fall runs until 1462.038. Its origin descends 350.0 mm over the [tracked interval](journey.json). This leaf follows its inherited path. Four other leaves catch a short crosswind, shifting by up to 37.1 mm in flight on sampled dates. Their paths do not change the attachment or landing targets.

Compared with [Axil on the same 27 dates](leaf-contact.json) per form, observations where a leaf blade cut through the trunk or a temporary shoot changed from **17 to 0 among 848 shared observations**. Each leaf counts at most once per date. The largest sampled shift at an attached pivot was 0.000000 mm; after landing it was 0.000000 mm. This test excludes other leaves, stalks, flowers and soil.

**Growing wood.** The new detail at the shoulder of the lower fork follows pressure on the existing bark rather than covering the trunk uniformly. On the same arm at 1.8908 m, the first ring measures 24.63, 117.40 and 277.56 mm across at the ends of years 7, 14 and 25. The [junction survey](unions.json) found triangle contact in 136 of 136 arm and date samples. Separately, the parent surface had raised contact points in 122 of them. The two meshes remain separate.

## One life, two forms

The annual timeline follows summers 2 through 25. Add the day from 1 to 365 to 1144 + 365 × (year − 2). Frame 1326 is the first shown midsummer. Early side shoots are temporary and not counted among the lasting main arms. The numbers here come from the [orchard’s summer growth controls](verification.json), not from the camera framing.

| Summer | Woody height | Stem width 12 cm above ground | Main arms | Leaves |
|---:|---:|---:|---:|---:|
| 2 | 0.471 m | 13.25 mm | 0 | 18 |
| 3 | 0.991 m | 22.11 mm | 0 | 59 |
| 4 | 1.604 m | 33.21 mm | 0 | 130 |
| 6 | 2.849 m | 68.28 mm | 1 | 471 |
| 7 | 3.457 m | 90.74 mm | 2 | 729 |
| 14 | 7.104 m | 348.55 mm | 10 | 10,472 |
| 25 | 9.485 m | 692.68 mm | 10 | 45,624 |

The independent seasonal readback samples five dates a year in both forms. Day 365 shows no leaf blades in any of those winter samples. [Flower opening and tepal loss](flowerproof.json) use a mature tip in the earlier section of the same timeline. [Leaf flight](abscission.json) follows its own schedule. Growth and seasonal colour are separate.

[Scene 04 in the profile](Magnolia-Life-in-Profile.jpg) shows the trained tree over the original foreground grass. The camera steps back during growth. [At 104 measured dates](profile-meter.json), movement of the projected root stayed within 0.00027 pixels of its fixed point. [Raw plate overlaps](profile-safe-areas.json) within the reserved control rectangles, above 8/255 alpha: bloom 811; summer 5; autumn 2,699 pixels. The other sampled views have none. The illustrated controls cover all those pixels. Some canopy may run to the edge of this composition. These are Blender views, not an app build or a phone benchmark.

## Source and proof

This is a separate save of [the published Axil master](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/1d9a1bc35289f5f812ea303c86b7384e4dc4c934/assets/tree-birds/tree/archive/2026-12-14/18-living-detail/Magnolia). [Reopening both projects](continuity.json) confirmed the original 1,016 woody axes per form, their attachment and age controls, the seasonal carriers, flower shapes, packed maps and fixed profile camera. [A second, binary comparison](key-blocks.json) matched 7,398,995 original positions in 26,625 named keys on 2,126 mesh objects. Two hidden references point to the original stem meshes so the branches can read the incoming stem before the visible bark rises. They are not additional trees.

The [four comparisons](Magnolia-Axil-and-Unfurl.jpg) show unretouched native images at matching camera, time, resolution and sample count. Three Axil stills come straight from its archive. For the other photograph, only the new fixed Nap camera was brought into an unsaved copy of Axil. [Playback verification](playback.json) compares the full camera matrices, focus distances and every decoded film frame above the captions against its native source. The largest per-frame mean absolute RGB difference on a 0–255 scale was 2.83.

A separate [fifth comparison](Magnolia-Beneath.jpg) uses one temporary camera on the same underside in both files at frame 1319. Depth of field is off for inspection. In [Unfurl](renders/Loupe.png), a 181 × 181 ray grid hit 100 different strips, against none in [Axil](baseline/Loupe.png). That is a geometry measurement, not a count of strands visible in the denoised image. [Loupe.py](source/loupe.py) reproduces the camera without adding it to either saved file. This pair is outside the film and the still counts below.

The [shot list](shots.json) includes 147 distinct native views. 56 come from the 64 [larger stills](evidence.json). The other views were rendered specifically for this edit. Holds keep the small changes legible over 699 playback frames at 12 fps (58.25 seconds), without generated in-betweens. The edit samples the timeline; it is not real-time playback of the full life of the tree.

[Authoring code](source/unfurl.py) · [Reproduce and inspect](source/REPRODUCE.md) · [Organ register](unfurl.json) · [Bark contacts](scar-contact.json)

**Where it still looks like a model.** The tightest view makes individual hairs look like angular dark strips. At high magnification some side ribs taper out before the visible midrib. The dry blades can form sharp folds, and the shoulder of the branch can show a seam. Other leaves pass in front as the tracked blade falls. All its vertices stayed inside the frame at 29 measured poses, but that does not mean they were unobscured. Flight and growth follow authored curves rather than a wind or collision simulation. These sampled checks do not establish biological accuracy or a collision-free tree.

Botanical references: [Virginia Tech’s twig and bud description](https://dendro.cnre.vt.edu/DENDROLOGY/syllabus/factsheet.cfm?ID=388), [NC State’s saucer magnolia photographs](https://plants.ces.ncsu.edu/plants/magnolia-x-soulangeana/) and [Yale’s leaf observations](https://naturewalk.yale.edu/trees/magnoliaceae/magnolia-x-soulangeana/saucer-magnolia-306). Timing, attachment offsets, surface relief and branching are authored observations of this digital specimen, not a model calibrated against a particular garden tree.

Seven inherited packed maps are from [Poly Haven, CC0](https://polyhaven.com/license): Sergej Majboroda’s [Meadow 2](https://polyhaven.com/a/meadow_2) and Charlotte Baglioni’s [Japanese Camphor Bark](https://polyhaven.com/a/japanese_camphor_bark), [Japanese Hackberry Bark](https://polyhaven.com/a/japanese_hackberry_bark) and [Grass Ground](https://polyhaven.com/a/grass_ground).

