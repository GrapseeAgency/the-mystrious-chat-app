# Magnolia × soulangeana · Axil

[Editable tree](Magnolia-Axil.blend) · [Watch the study](Magnolia-Axil.mp4) · [Compare Velvet and Axil](Magnolia-Velvet-and-Axil.jpg)

Watch the joint where a leaf stalk meets the twig. In summer a small green cushion holds it. The next bud forms beside the leaf before it falls. When the stalk gives way, the bud stays on the wood. The old attachment closes, leaving a dry lip around a group of tiny vascular marks.

**Close views** · [Summer attachment](renders/NewLeaf.png) · [Veins](renders/Network.png) · [The stalk parts](renders/Aside.png) · [Winter covering](renders/Flax.png) · [The lower fork](renders/Hem14.png)

## What to follow in Blender

| Open a sheet | Scene 01 lens | Frames |
|---|---|---|
| [A leaf comes away](Magnolia-Axil.jpg) | Amber, Silvery (1424) and Flax (1610) | 1326, 1424, 1466.32, 1473, 1509, 1610 |
| [Leaves open and turn](Magnolia-First-Blades.jpg) | Spur and A leaf 04 | 1271–1282 and 1319–1434 |
| [Along the midrib](Magnolia-Veins-and-Light.jpg) | Above, Pinnate and Network | 1298–1434 |
| [One growing fork](Magnolia-Where-Wood-Meets.jpg) | Heel and Hem | 3334, 4429, 5889, 9904 |
| [From stem to canopy](Magnolia-From-Stem-to-Canopy.jpg) | Ledger, then Years | 1326, 1691, 2056, 2682, 5602, 9617 |
| [Spring to winter](Magnolia-Seasonal-Life.jpg) | Silk, April and Honey, then Hearth and Years | 458–489 and 9633–9904 |

## What changes on this plant

**Bud and stalk.** Nineteen early leaf seats across the two forms respond to their own date of release. Each stalk now takes its movement from the surface of its seat rather than from a point near the centre of the stem. The bud keeps the old inner socket. Its next covering starts to develop on day 192 instead of day 224 in this first growing season. On reopening the master, [the attachment check](internodes.json) found 237 active leaf observations. The largest difference from the intended 0.34 mm seating depth measured along the local ray was 0.000007 mm. An accurate pivot alone is not enough: smoothing pulls the actual surface of a cut end inward. After extending the basal tissue within each donor, the rounded stalk meets its collar in all 30 [focused observations](seat-test.json). All 237 observations in the wider sample showed direct contact between the triangles of the stalk and its collar. These are numerical checks of the scene, not species measurements. The [two scale donors](axil-readback.json) retain 4,598 fibres between them; at frame 1509 the orchard and trained tree show 16 and 17 pairs respectively.

**Leaf.** The last leaves to open on the young leader can now expand instead of remaining caught as tiny points in the bark. Each of the 16 editable blade donors retains its own shape keys. The rib and eighteen finer vein strips follow the actual folded surface. The [paired vascular checks](leaf-contact.json) measure the gap between the original side strips and blade in donor space before the instance is scaled. Across 73 matched donor observations the largest sampled distance changed from 4.571 to 0.032 mm. The target for a fine ribbon is 0.032 mm above the surface.

Three falling blades drift differently around the wood, with no measurable change at their tested resting positions. On Velvet’s original nine dates, **16 → 0** of 281 shared blade observations intersected the trunk or a temporary shoot. The wider sample of 27 dates per form recorded **53 → 17** among 846 shared observations. Two additional blades became visible in the sample; neither intersected the wood. This counts a blade at most once on a date. The blade check is not exhaustive and does not test leaf-to-leaf, stalk, flower or ground contacts.

**Fork.** Compare the same low arm at 1.8908 m, not a different branch farther up the stem. At the ends of years 7, 14 and 25, its first control ring measures 24.63, 117.40 and 277.56 mm across. The arm presses into the moving bark as before. This time the stem also rises around the arm, particularly underneath it. [The junction survey](unions.json) checks both sides of the meeting: 136 of 136 arm/date samples have intersecting visible surfaces; 122 have raised wood at the contact. The meshes remain separate, not a watertight union.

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

[Scene 04 in the profile](Magnolia-Life-in-Profile.jpg) shows the trained tree over the original foreground grass. The camera steps back during growth. [At 104 measured dates](profile-meter.json), movement of the projected root stayed within 0.00027 pixels of its fixed point. [Raw plate overlaps](profile-safe-areas.json) within the reserved control rectangles, above 8/255 alpha: bloom 811; summer 3; autumn 2,698 pixels. The other sampled views have none. The illustrated controls cover all those pixels. Some canopy may run to the edge of this composition. These are Blender views, not an app build or a phone benchmark.

## Source and proof

This is a separate save of [the published Velvet master](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/8f9954071c6716d60038d6118181a935063e72f0/assets/tree-birds/tree/archive/2026-12-14/17-close-up/Magnolia). [Reopening both projects](continuity.json) confirmed the original 1,016 woody axes per form, their attachment and age controls, the seasonal carriers, flower shapes, packed maps and fixed profile camera. [A second, binary comparison](key-blocks.json) matched 7,398,995 original positions in 26,625 named keys on 2,126 mesh objects. Two hidden references point to the original stem meshes so the branches can read the incoming stem before the visible bark rises. They are not additional trees.

The [four comparisons](Magnolia-Velvet-and-Axil.jpg) show unretouched native images at matching camera, time, resolution and sample count. Because the tracking camera follows the new seat, [FixedSummer](renders/FixedSummer.png) takes one extra exposure at the previous location. [NewLeaf](renders/NewLeaf.png) and the film keep the live tracking. [Playback verification](playback.json) compares the full camera matrices, focus distances and every decoded film frame above the captions against its native source. The largest per-frame mean absolute RGB difference on a 0–255 scale was 2.77.

The [shot list](shots.json) includes 114 distinct native views. 43 come from the 52 [larger stills](evidence.json). The other views were rendered specifically for this edit. Holds keep the small changes legible over 548 playback frames at 12 fps (45.67 seconds), without generated in-betweens. The edit samples the timeline; it is not real-time playback of the full life of the tree.

[Authoring code](source/axil.py) · [Reproduce and inspect](source/REPRODUCE.md) · [Organ register](axil.json) · [Bark contacts](scar-contact.json)

**Limits.** At this magnification, a few leaf tips and the cork ridge can still look angular. Some fine veins appear doubled against the underlying colour pattern. The last bud close-up crops the tip. Of the 17 remaining blade crossings, 15 were also present in Velvet. Two are new: orchard station 08 at frame 1447 and trained station 07 at frame 1285. These checks cover selected poses, not every interaction on the tree.

Botanical references: [Virginia Tech’s twig and bud description](https://dendro.cnre.vt.edu/DENDROLOGY/syllabus/factsheet.cfm?ID=388), [NC State’s saucer magnolia photographs](https://plants.ces.ncsu.edu/plants/magnolia-x-soulangeana/) and [Yale’s leaf observations](https://naturewalk.yale.edu/trees/magnoliaceae/magnolia-x-soulangeana/saucer-magnolia-306). Timing, attachment offsets, surface relief and branching are authored observations of this digital specimen, not a model calibrated against a particular garden tree.

Seven inherited packed maps are from [Poly Haven, CC0](https://polyhaven.com/license): Sergej Majboroda’s [Meadow 2](https://polyhaven.com/a/meadow_2) and Charlotte Baglioni’s [Japanese Camphor Bark](https://polyhaven.com/a/japanese_camphor_bark), [Japanese Hackberry Bark](https://polyhaven.com/a/japanese_hackberry_bark) and [Grass Ground](https://polyhaven.com/a/grass_ground).

