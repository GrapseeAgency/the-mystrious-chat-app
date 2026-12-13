# Magnolia · Anthesis

[Film](Magnolia-Anthesis.mp4) · [One flower](Magnolia-One-Flower.jpg) · [One piece comes down](Magnolia-A-Single-Tepal.jpg) · [Flower to fruit](Magnolia-From-Flower-to-Fruit.jpg) · [Year 25](Magnolia-Year-25.jpg) · [Stem to canopy](Magnolia-From-Stem-to-Canopy.jpg) · [Before and after](Magnolia-Before-and-After.jpg) · [Profile](Magnolia-Life-in-Profile.jpg)

![The same saucer magnolia from a single flower to the garden crown.](Magnolia-Anthesis.jpg)

Open [the editable tree](Magnolia-Anthesis.blend) in Blender 4.3.2. In **01 • Magnolia | Orchard**, choose **April • nine to none** and scrub frames **465–493**. Look at the base of the flower: the pink outer pieces open away from the cup, the inner ones catch up and the bare centre remains as the flower comes apart. Switch to **Honey** at **482** to look down between the inner pieces, then **Pearl** at **500** for the exposed centre. These lenses follow an established fertile tip, number 558 in the mature survey. This is a separate section of the timeline from year 25.

Magnolias have large petal-like parts called *tepals*. This tree uses nine per flower. Earlier versions used one mesh per cup and a smaller, separate set of falling pieces. Here each tepal belongs to its own flower throughout. It stays hinged to the centre while it opens and ages. Its rim develops small tawny marks, its pink fades, it separates, turns and settles. Eventually the tissue darkens and clears. Another flower on the same branch can still be opening.

## One flower, then the crown

On the camera-facing tip, the number of attached tepals goes from **9 → 6 → 3 → 0** at frames 485, 487, 489 and 491. The first piece to fall is number 0, counting from zero. [The trace](flowerproof.json) records its path at 13 subframes. Its base leaves the flower at 7.10 m and comes to rest 3.8 cm above the reference plane. Its resting position is unchanged as the tissue darkens. [The moving camera](tepal-flight.json) follows the midrib of that same piece from a separate read of its actual Blender instance. A twig briefly crosses it near the start of its descent. The original 19.24 cm piece is the one that lands, rather than a second mesh.

**Year 25 · orchard.** The left two counts are flowers; the right three are individual tepals. They include only tissue still present in the scene at that instant, not a running total. Spent flower centres with no attached pieces are excluded from the flower columns.

Day | Frame | All nine | Partly shed | Attached | Airborne | On ground
---:|---:|---:|---:|---:|---:|---:
54 | 9593 | 1,785 | 0 | 16,065 | 0 | 0
66 | 9605 | 5,093 | 0 | 45,837 | 0 | 0
74 | 9613 | 6,145 | 74 | 55,738 | 106 | 172
78 | 9617 | 5,806 | 345 | 54,029 | 340 | 1,656
82 | 9621 | 5,056 | 776 | 49,162 | 916 | 5,922
86 | 9625 | 3,998 | 1,090 | 40,981 | 1,320 | 13,409
90 | 9629 | 2,959 | 1,104 | 31,597 | 1,317 | 21,254
94 | 9633 | 1,875 | 1,105 | 21,802 | 1,407 | 26,739
98 | 9637 | 926 | 964 | 12,520 | 1,276 | 28,796
102 | 9641 | 250 | 697 | 5,261 | 852 | 27,434
107 | 9646 | 5 | 172 | 607 | 246 | 20,668
115 | 9654 | 0 | 0 | 0 | 0 | 5,468
125 | 9664 | 0 | 0 | 0 | 0 | 32
133 | 9672 | 0 | 0 | 0 | 0 | 0
151 | 9690 | 0 | 0 | 0 | 0 | 0

Across years 6 and 25, the [native instance check](flowerproof.json) compares 583,685 orchard and 226,212 trained tepal positions over 23 dates per pose. On day 74 of year 25, a separate check reconstructs where each attached piece meets the centre. It tests 84,403 attachments across both poses; the largest discrepancy is 0.00096 mm. The check is about placement, not the absence of intersections.

## Finding the young and adult tree

The first three renders in [Stem to canopy](Magnolia-From-Stem-to-Canopy.jpg) use **Ledger** at **1326**, **1691** and **2056**. They have the same scale. The three later renders use **Years** at **2682**, **5602** and **9617**. Here the camera steps back as the tree grows. For spring litter on the meadow switch to **Hearth** at **9633**. Back in **Years**, compare the green crown at **9721** with the yellow leaves at **9830** and winter wood at **9904**.

- **1–231:** the earlier set of 24 annual summer keys.
- **231–1144:** the earlier survey, including the fertile close-up.
- **1145–9904:** years 2–25. Frame = 1144 + 365 × (year − 2) + day, starting with day 1. There is a cut back to the young stem at 1145.
- **02:** the earlier study. **03:** editable organ library, including the 16 whole source flower sculpts. **04:** the trained version of this plant and its original Mirror lens.

[Growth measurements](verification.json) cover every annual summer key, five dates per year, selected moments of the survey, and the earlier close study of the juvenile. At the first three summer keys the stem measures 13.25, 22.11 and 33.21 mm across at 12 cm above the reference plane. In year 25 the summer key shows 9.485 m of wood, ten main arms, a 692.68 mm stem and 45,624 leaves. The [autumn readback](abscission.json) repeats the checks on 680,255 leaf positions across both poses and confirms the earlier spring and summer changes in branch loading and grass height.

## Viewing the evidence

The 39.67-second film has 153 distinct native Cycles images and 476 playback frames including holds at 12 fps. [Shot list](shots.json) records each lens, frame and hold. Watch the centre of the cup in the close-up. Individual branches and parts may be lost in the 376 px film. For more detail open the PNGs in renders/ or re-render from Blender. The fruit pictures use a temporary camera that follows the loaded tip. The earlier Embers view in the master predates this bending and can clip the fruit. To apply the temporary camera see [lenses.py](source/lenses.py).

[Six profile examples](Magnolia-Life-in-Profile.jpg) use the existing Verge, the original Mirror camera and an illustrated layout. Measured raw tree pixels above 8/255 alpha in control rectangles: **Bloom**: avatar (25), name (22), tabs (154), details (610); **Summer**: avatar (1); **Autumn**: avatar (207), tabs (294), heading (70), details (2104). The opaque control backings hide these from view. [All 42 checked regions](profile-safe-areas.json) are clear after backing. The young stem remains tiny at the fixed adult scale. In the seedling view, 398 pixels exceed 8/255 effective alpha in a 38 × 36 pixel area after the grass covers the base. This is a Blender study with sample UI, not an application screenshot, hardware benchmark or Three.js build.

## Provenance and limits

The native starting point is [Magnolia-Understory.blend](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/8b856e2c1b5c39c35fd34c474627875f8a8c3686/assets/tree-birds/tree/archive/2026-12-13/12-botanical-continuity/Magnolia/Magnolia-Understory.blend), SHA-256 72f2610fcd22ac4b02f0369742e9d9a357e56aff7ba8809e74693c8ff2c5e36c. [The authoring script](source/anthesis.py) refuses any other base. [The separate-file comparison](continuity.json) checks both poses against that base: 1,016 axes, 25,233 keyed wood shapes and 1,619,676 wood positions per pose, plus the listed organ positions, rest-season masks, all 16 original flower shape libraries and seven packed maps. These are the inherited controls, not the new material or motion fields. Three original orchard renders are included for direct comparisons.

Every old 1,620-vertex cup is still editable. The new [organ register](anthesis.json) records how 144 double-sided pieces, 16 centres and 16 rings of 37 stamens came from those originals. It also maps the six existing flower carriers to 309,744 branch-end positions over 24 years. The older, separate falling-flower studies remain in the file with visibility turned off so the new and old falls cannot overlap.

The flower form draws on [Virginia Tech Extension](https://www.pubs.ext.vt.edu/HORT/HORT-24/HORT-24.html), the bloom before leaf-out on [NC State Extension](https://plants.ces.ncsu.edu/plants/magnolia-x-soulangeana/) and the winter bud on [Smithsonian Gardens](https://gardens.si.edu/collections/explore/object/ofeo-sg_2011-0490A). The dates, angles, movement and wear are authored, not measurements. Each piece comes to rest at its assigned site above the grass. This is not a collision solver: a piece can pass through a neighbour and two can overlap. The trained form has shorter flight and ground retention. One calendar frame is one plant day, so fast falls can happen between displayed frames.

Seven inherited packed maps are from [Poly Haven, CC0](https://polyhaven.com/license): Sergej Majboroda’s [Meadow 2](https://polyhaven.com/a/meadow_2) and Charlotte Baglioni’s [Japanese Camphor Bark](https://polyhaven.com/a/japanese_camphor_bark), [Japanese Hackberry Bark](https://polyhaven.com/a/japanese_hackberry_bark) and [Grass Ground](https://polyhaven.com/a/grass_ground). The ground and environment are inherited; the trees and all animated organs are native geometry.

See [source/REPRODUCE.md](source/REPRODUCE.md) for authoring, readback and proof commands.


