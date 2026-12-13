# Magnolia · Understory

[Film](Magnolia-Understory.mp4) · [One leaf](Magnolia-One-Leaf.jpg) · [Orchard floor](Magnolia-Beneath-the-Crown.jpg) · [Seasonal crown](Magnolia-Year-25.jpg) · [Young shoots](Magnolia-First-Year.jpg) · [The growing tree](Magnolia-From-Stem-to-Canopy.jpg) · [Before and after](Magnolia-Before-and-After.jpg) · [Profile](Magnolia-Life-in-Profile.jpg)

![An autumn crown, a single yellowing blade and the grass beneath the tree.](Magnolia-Understory.jpg)

Open [Magnolia-Understory.blend](Magnolia-Understory.blend) in Blender 4.3.2 and choose **01 · Orchard**. At frame **9721**, leaves weigh down the long outer arms. By **9839** the canopy is opening. Switch to **Hearth** at **9843** to see the same tree from underneath. Go back to **Years** at **9904** for the bare winter crown.

The leaves no longer have to disappear from the branches for autumn to happen. In Budbreak, 2,383 of 46,508 long-lived orchard sites were enabled to travel to the ground. The others receded on the branch. Now all those sites have a flight path. That is a count of **potential sites**, not the number actually in leaf in a given year. In summer of year 25, 45,624 are active.

## One leaf comes down

[The close-up](Magnolia-One-Leaf.jpg) follows leaf site **2590** on **Leaf • living calendar**. At release its stalk is 6.79 m above the reference ground. The blade turns from green through straw to ochre, drops and rolls, and its base settles at 3.9 cm. At that point it darkens while the base stays put.

The [flight trace](flight.json) measures the source index, leaf mesh, stalk and inner blade point. It includes **25 subframe samples** from 9836.4736 to 9837.2754. The camera tracks the same instance throughout. The movie uses a closer view than the comparison stills. Watch the centre of the shot. The blade turns almost edge-on and passes behind a twig and other leaves. Around sample f10 the foreground briefly obscures it. See [the reproduction notes](source/REPRODUCE.md) for these review cameras. At normal speed one whole calendar day passes per frame, so the older leaves can fall between displayed frames. The film slows the movement by sampling Blender subframes, not by morphing pictures.

## What happens under the crown

Spring growth adds weight to the arms. The longest outer wood bends most. A shared field carries stems, twigs, buds and leaf bases together. The collar remains pinned. In **Wind • through the crown**, compare **Leaf load • strength** at 1 and 0 on frame **9721**. In the orchard, the largest measured change on tagged wood was **165.0 mm**. The measured collar displacement was **0.000 mm**. These are animation choices, not measured stiffness values for real wood.

The original meadow also responds. Early in the season, grass is shorter near the stem. In summer the growing crown shades a wider area. The two base vertices of each of the 126,828 grass blades stay fixed as the tips yield. In the sampled 0.9–1.8 m band the median grass height changed from 81.8 mm in year 2 to 51.0 mm in year 25. It is a seasonal field on the existing grass mesh, not a light or soil simulation.

**Year 25 · orchard.** These are measured leaf instances at each date. Ground counts fall again as the litter recedes; they are not cumulative.

Plant day | Frame | Attached | Airborne | Landed
---:|---:|---:|---:|---:
182 | 9721 | 45,624 | 0 | 0
282 | 9821 | 42,109 | 548 | 2,945
293 | 9832 | 29,919 | 654 | 13,180
300 | 9839 | 21,114 | 1,040 | 16,178
304 | 9843 | 16,268 | 490 | 17,101
312 | 9851 | 6,511 | 408 | 16,949
318 | 9857 | 1,800 | 237 | 14,391
328 | 9867 | 0 | 0 | 5,014
335 | 9874 | 0 | 0 | 904
365 | 9904 | 0 | 0 | 0

The [reopened-file check](abscission.json) compares 470,174 orchard leaf positions across 18 dates against their points entering the instancer. It also checks the separate trained form. The floor comparison uses each point’s assigned resting height, not a surface collision test. A leaf may overlap another leaf or a blade of grass. Litter thins after its individual hold. This is an edited time scale, not a physical simulation of descent or decay. The separate trained form uses shorter flight intervals.

## The same tree

For the young stem select **First light • low portrait** at **1222** and **1326**. The existing leader advances from 26.5 cm to 44.0 cm, retaining its lower shoot at 21.8 cm. The second lateral pushes out near 34.3 cm. Compare **Ledger** at **1326**, **1691**, **2056**. For spring flowers switch to **Years** at **2682**, **5602**, **9617**. The first three images use one fixed lens. The last three step back with the crown.

The [calendar readback](verification.json) checks both poses, all 24 annual summer keys, 17 mature survey dates, five calendar dates per year and 52 first-year dates. Year 25 reaches 9.48 m of wood and 692.68 mm stem diameter measured at 12 cm. The 6,201 flowers at frame 9617 precede the final summer extension. The separate earlier survey at 492 keeps the established crown with 7,288 cups.

**Frames 1–231**: 24 annual summer keys. **231–1144**: earlier seasonal survey. **1145–9904**: the long calendar, years 2 to 25. Use frame = 1144 + 365 × (year − 2) + day, starting at day 1. The cut at 1145 is intentional. **02** retains the older study, **03** the organ collection, and **04** the trained form with the unchanged Mirror lens.

## Proof and scope

The film has 126 different native Cycles images and 389 playback frames including holds (32.42 seconds at 12 fps). [Shots](shots.json) records every lens and time. The 376 px preview can lose fine twigs against the sky. Use the full PNGs or the editable scene for close inspection.

[Phone plates](Magnolia-Life-in-Profile.jpg) combine six native transparent renders with the existing foreground grass and an example layout. At alpha above 8/255, the raw **Bloom** plate crosses three control rectangles (avatar, tabs, details). **Summer** intersects one avatar pixel. **Autumn** crosses the avatar, tabs, heading and details. The other three plates are clear. With opaque backings in front, no tree pixels show through any of the 42 checked rectangles. [The checks](profile-safe-areas.json) cover only the six 752 × 1482 plates. The young tree is easy to miss at the fixed adult scale. In Seedling, 398 pixels remain at more than 8/255 opacity after foreground grass, in a 38 × 36 pixel box near the bottom right. To reproduce, use the alpha of 1326-Trained.png multiplied by (255 − alpha of Verge-Front.png), then count values above 8 × 255. These are not device tests, live app screenshots or a Three.js integration.

The source was [Magnolia-Budbreak.blend](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/6ad1c41a275f4e4474eeca135bfb3d1aea0fd980/assets/tree-birds/tree/archive/2026-12-13/11-living-tree/Magnolia/Magnolia-Budbreak.blend), SHA-256 352f7e81bc35d7689c1d5460b817837c6c3273484c84ceb4e684a15f3c50ce2e. The authoring script rejects a different base. [The lineage check](continuity.json) matches both hierarchies with 1,016 named axes each, 25,233 keyed wood cages, 1,619,676 keyed positions, eight carrier geometries per pose and all seven packed maps. It compares those raw controls, not the modifiers, attributes or appearances intentionally extended here. The three baseline stills are unchanged prior renders.

The autumn palette follows the yellow-to-brown leaves described by [NC State Extension](https://plants.ces.ncsu.edu/plants/magnolia-x-soulangeana/) and the yellow fall colour in [Smithsonian Gardens](https://gardens.si.edu/collections/explore/object/ofeo-sg_2011-0490A). The timing, bending model and paths are interpretive.

Seven inherited packed maps are from [Poly Haven, CC0](https://polyhaven.com/license): Sergej Majboroda’s [Meadow 2](https://polyhaven.com/a/meadow_2) and Charlotte Baglioni’s [Japanese Camphor Bark](https://polyhaven.com/a/japanese_camphor_bark), [Japanese Hackberry Bark](https://polyhaven.com/a/japanese_hackberry_bark) and [Grass Ground](https://polyhaven.com/a/grass_ground). The ground and environment are inherited; the trees and all animated organs are native geometry.

See **source/REPRODUCE.md** for authoring, readback and proof commands.

