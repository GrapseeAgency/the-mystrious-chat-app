# Magnolia · Circlet

[Film](Magnolia-Circlet.mp4) · [The leaf scar](Magnolia-Circlet.jpg) · [First fork](Magnolia-First-Fork.jpg) · [Bark comparison](Magnolia-Bark-Comparison.jpg) · [First leaves](Magnolia-First-Leaves.jpg) · [Growth](Magnolia-From-Stem-to-Canopy.jpg) · [Seasonal life](Magnolia-Seasonal-Life.jpg) · [Profile comparison](Magnolia-Profile-Comparison.jpg)

![The same saucer magnolia from a living leaf base to its winter scar](Magnolia-Circlet.jpg)

Open [the editable tree](Magnolia-Circlet.blend) in Blender 4.3.2. Choose **01 • Magnolia | Orchard**, then the **Amber** camera. Compare frame **1326** with **1509**. A ridge circles the young stem just above the leaf stalk. The stalk has fallen by winter, leaving tiny dark marks on a small dry patch of wood.

## Find it in the film

- **0:00** · The young leader flushes. **0:05** · The third leaf stalk comes away and the scar dries.
- **0:11.67** · The first winter, then summers. **0:14.83** · One fork thickens. **0:19.50** · The crown fills out in spring.
- **0:23.75** · One bud opens. **0:27.83** · Tepals detach from that flower. **0:31.17** · The view drops to the ground beneath the adult tree.
- **0:32.67** · Year 25 returns to bare branches.

## Look closer

The [third leader leaf](renders/NewLeaf.png), 24.7 cm above the reference plane in that first summer, has the same station it had in Anthesis. In this calendar its petiole comes away at frame **1465.32**. Scrub in fractions of a frame: the study uses a calendar day per frame, so an entire fall can fit inside one day. Compare [fresh tissue](renders/Aside.png) with [the winter scar](renders/WinterNode.png) and the [next spring](renders/Closing.png). The new cork gradually covers the old shoulder. For another angle, [walk around the stem](Magnolia-The-Other-Side.jpg). The camera follows the moving surface point rather than a height in space.

[Virginia Tech’s saucer magnolia description](https://dendro.cnre.vt.edu/DENDROLOGY/syllabus/factsheet.cfm?ID=388) describes the continuous stipule scar around the twig. [University of Florida IFAS](https://ask.ifas.ufl.edu/publication/fr296) distinguishes it from the leaf scar and the little bundle marks left by the vascular strands. The rings and leaf seats here are raised, shaded geometry on nine early orchard nodes and ten in the trained form, not a repeating printed band. The terminal fan is excluded. The count, spacing and colour of the marks are authored, not a magnified scan of a specific twig.

## One fork across decades

Choose **Heel** and compare frames **2969**, **5889** and **9904**. These are winter views of the same main arm in years 6, 14 and 25. Its springing point stays near 1.891 m. The diameter of the first control ring goes from **13.16 mm** to **117.40 mm** to **277.56 mm**. The arm’s skin thickens into the parent stem, more on the underside than the top. The camera steps back so the whole joint stays visible. [Compare Anthesis and Circlet](Magnolia-Bark-Comparison.jpg) using matched camera transforms and settings.

The change uses the inherited control cages and the live distance to the trunk surface. All ten main branches in both poses have their own growing collar. This is surface relief, not a welded wood union or a structural load model. See [Virginia Cooperative Extension's tree manual](https://vtechworks.lib.vt.edu/bitstream/handle/10919/103953/Tree_Steward_Manual_%28low_res%29.pdf?isAllowed=y&sequence=7#page=73) for the biological distinction between a collar and a plain cylindrical join.

## A whole flowering season

**Ledger** stays put in the first three summers: **1326**, **1691**, **2056**. **Years** follows spring in years 6, 14 and 25: **2682**, **5602**, **9617**. In that last year compare **9721** for summer, **9830** for autumn and **9904** for bare branches. The **April** lens uses a separate mature survey: **465–493**. The original flower on tip 558 opens and sheds its nine individual tepals. Watch the receptacle remain. **Hearth** at **9633** looks across the shed tepals on the ground below the crown.

## The trained form

The [profile series](Magnolia-Life-in-Profile.jpg) uses a new **Nurse** lens in scene 04. At the first summer the lens is 3.65× closer, easing back to the inherited **Mirror** crop by maturity. This is a change in framing, not a second tree or extra biological growth. Switch back to Mirror for the true fixed-scale comparison. The unchanged foreground Verge and opaque illustrative controls are separate layers over the straight Blender alpha plates. [Camera check](profile-meter.json): of the 104 projected positions, the base moved less than 0.00027 pixels relative to Mirror. Eight use a separate evaluated-camera cross-check. [Ten frame layouts](profile-safe-areas.json) show some raw tree pixels over reserved controls in spring (811), summer (1) and autumn (2,675), using alpha > 8/255. The illustrated opaque backing masks those overlaps. The trained crown can reach the right boundary. These are not app screenshots, device tests or Three.js exports.

## Source, checks and limits

This edition restores the Circlet changes to the [exact Anthesis master](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/707eef6f364e79fc896e316bc7cdea7d78be4c55/assets/tree-birds/tree/archive/2026-12-13/14-roots-and-flowers/Magnolia/Magnolia-Anthesis.blend), SHA-256 ea1d767cc315953d346a68600853d1778547c4e9d37617abfa7d16da0398327b. The prior interrupted Circlet binary is **not** the source of this release. The new file is evaluated independently. [Authoring](source/circlet.py) · [Reproduce](source/REPRODUCE.md) · [Input and restored geometry](continuity.json) · [Station register](circlet.json).

**What was preserved.** Both forms still have their original 1,016 main and smaller wood axes before additional spur wood. Their age-keyed coordinates, original leaf and flower carriers, 16 whole-flower studies, 176 individual flower parts, reproductive bud histories, Mirror framing and seven packed maps match Anthesis. Surface, shader and study-lens changes are intentional.

**What was checked.** The [annual series](verification.json) covers 24 years in each form and five calendar dates per year, including bare winter. Orchard summers run from 47.1 cm of wood, 18 leaves and two temporary shoots to 9.485 m of wood, 45,624 leaves and ten primary arms. The [flower](flowerproof.json) and [leaf](abscission.json) checks include 809,897 tepal origins and 680,255 leaf origins across multiple dates and both forms; these are observations, not unique organ counts.

The [node checks](internodes.json) find a living blade at the expected moving socket in 182 of 182 active samples. A wider [triangle search](scar-contact.json) tightened the original local estimate on seven dates. The final upper bound for bark anchor distance in 32,452 samples was 0.000013 mm. These are computed positions, not physical measurement accuracy. The [branch checks](unions.json) cover 136 arm/date pairs at different ages; the smallest changes at a new fork can be nearly invisible. The year-6 view partly hides the fork behind another branch, so see the [reverse angle](renders/Reverse6.png) too.

**Visual limits.** The pointed nursery bud still looks smooth and geometric in the extreme close-up. On some leaf seats the two upper marks and curved lower row form a face-like pattern. Overlap between the first leaves and their supporting twig is visible in the [side view](renders/Blade.png).

**Film.** The [shot list](shots.json) schedules 110 distinct native Cycles views over 458 playback frames (38.17 seconds, H.264 at 12 fps including holds). It uses 32 of the full-size stills and 78 separately rendered 376-pixel views. Captions sit below the 376 × 376 image. There is no interpolation. The [source checks](evidence.json) verify 48 separate Circlet stills (38 orchard, ten trained); the three fresh Anthesis comparisons are separate from that count. [Playback verification](playback.json) compares every decoded picture, excluding the caption, against its original render. The largest per-frame mean absolute RGB difference after downsampling and encoding was 2.937 levels out of 255.

This is a selectively detailed visual study. It does not resolve collisions between every pair of organs, determine the weather or drive a live app. Very close views reveal procedural surfaces and, where leaf seats and stipules overlap, occasional edge intersections. The inherited animation compresses real seasonal time. The paired comparison renders use the previous native file with a temporary inspection lens; the previous file is never resaved.

Seven inherited packed maps are from [Poly Haven, CC0](https://polyhaven.com/license): Sergej Majboroda’s [Meadow 2](https://polyhaven.com/a/meadow_2) and Charlotte Baglioni’s [Japanese Camphor Bark](https://polyhaven.com/a/japanese_camphor_bark), [Japanese Hackberry Bark](https://polyhaven.com/a/japanese_hackberry_bark) and [Grass Ground](https://polyhaven.com/a/grass_ground).

