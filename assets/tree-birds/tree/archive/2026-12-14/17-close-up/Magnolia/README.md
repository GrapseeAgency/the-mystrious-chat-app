# Magnolia × soulangeana · Velvet

[Open the Blender tree](Magnolia-Velvet.blend) · [Watch the native study](Magnolia-Velvet.mp4) · [Compare Circlet and Velvet](Magnolia-Circlet-and-Velvet.jpg)

A twig in winter shows both last summer and the next spring. Look just below the bud: the small exposed patch marks the old leaf stalk. The narrow line running around the twig is a separate scar where the protective tissue fell away.

**Native details:** [Resting bud](renders/Flax.png) · [Bronze leaves](renders/Twig.png) · [Green shoot](renders/Blade.png) · [Inside the fork](renders/Hem14.png) · [Open flower](renders/Heart.png)

### Follow the same plant in Blender

| Subject | View in scene 01 | Frames |
|---|---|---|
| [A leaf releases, a bud remains](Magnolia-Velvet.jpg) | Amber, then Flax and Fawn | 1326, 1466.32, 1509, 1610 |
| [Leaves open and age](Magnolia-First-Blades.jpg) | Spur and A leaf 04 | 1271–1287, 1300–1434 |
| [The first permanent fork thickens](Magnolia-A-Living-Fork.jpg) | Heel and Hem | 3334, 4429, 5889, 9904 |
| [Stem to flowering crown](Magnolia-From-Stem-to-Canopy.jpg) | Ledger, then Years | 1326, 1691, 2056, 2682, 5602, 9617 |
| [Bloom, tepal drop, leaves and bare wood](Magnolia-Seasonal-Life.jpg) | Silk, April, Honey, then Hearth and Years | Mature study 458–491; year 25 at 9633–9904 |

The annual calendar runs from the second through the twenty-fifth summer. Select a day from 1 to 365 and add it to 1144 + 365 × (year − 2). The mature flower study happens in a separate earlier section of the same timeline. It follows tip 558 through the loss of nine individually moving tepals. The fallen tissue on the orchard floor is from the wider year-25 view.

### New tissue on the original tree

* **Winter.** The same two protective half-scales have a folded skin, irregular overlapping edges and a total of 4,598 tapered fibres across the two reusable donors. The original basal points are unchanged. A fresh read of the two closed skins found a direct triangle intersection with every strand. At frame 1509 the orchard shows 14 paired coverings, the trained tree 15. Both have none at midsummer frame 1326. The initial Flax lens opens at frame 1509. Switch to Amber to see the entire joint.
* **Leaves.** Small folds deform outside the petiole and follow each blade through motion. Light picks up a fine web between its larger veins, a paler underside and the fibres of the stalk. Seven local turns reduce blades cutting across the wood. Across nine dates per form, the [native comparison](leaf-contact.json) found 40 intersections in Circlet and 16 in Velvet, counting each blade once per date (281 observations). Pivots were unchanged to the recorded precision. Of the 16 remaining, 14 involved very small blades below 0.10 of the donor’s first-axis length. Two involved larger blades at autumn frame 1445, one per form.
* **Stem.** Nineteen early leaf sites across the orchard and trained tree have asymmetric patches of cork and small broken groups of vascular traces. Each patch is projected back onto the growing, moving stem. The first spring’s scars are covered in the next growth cycle.
* **Fork.** A local pressure fold takes part of the rise out of each branch collar. Its shape depends on the changing angle, the live parent surface and the radius of that particular arm. Compare the original support at 1.89 m, first in Heel and then in the tighter Hem framing. At the end of years 7, 14 and 25 the first ring of that arm measures 15.09, 122.91 and 312.89 mm across. Heel withdraws as the wood spreads; Hem follows the same path at a longer focal length.

Botanical references: [Virginia Tech’s twig and bud description](https://dendro.cnre.vt.edu/DENDROLOGY/syllabus/factsheet.cfm?ID=388), [NC State’s saucer magnolia photographs](https://plants.ces.ncsu.edu/plants/magnolia-x-soulangeana/), [Yale’s leaf observations](https://naturewalk.yale.edu/trees/magnoliaceae/magnolia-x-soulangeana/saucer-magnolia-306) and [UF/IFAS on twig identification](https://ask.ifas.ufl.edu/publication/FR296). These informed the visual study; the fibres, vessel patterns, fold depths and timing are authored, not measurements of the pictured plants.

### Evidence and limits

The [continuity comparison](continuity.json) covers all 1,016 wood axes in each form, their keyed ages and supports, other seasonal carriers, the 16 original blade and six reproductive bud donors, 16 cup sculpts, 176 parts, the seven packed maps and fixed Mirror framing. This is a continuation of the [published Circlet](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/c75744472b97fbc2785132b5da1ce300d39b78d3/assets/tree-birds/tree/archive/2026-12-14/16-restored-proof/Magnolia). An [independent binary comparison](key-blocks.json) also matched 7,398,995 stored positions in 26,625 named keys across 2,126 mesh objects, including repeated uses of shared data. Both the old and current forms remain editable. [Source](source/velvet.py) · [Reproduce](source/REPRODUCE.md) · [Tissue register](velvet.json) · [Skin and fibre checks](velvet-readback.json).

[Socket and lens checks](internodes.json) covered 182 active petiole origins and 32,452 stem contacts. After [retesting the broad-distance outliers](scar-contact.json) the largest sampled upper bound was under 0.000014 mm. [Branch collar checks](unions.json) covered 136 arm-and-age combinations, with 2,295 samples against the parent wood. All ten arms in each form responded to local pressure. These are numerical consistency checks, not real-world tolerances.

The [24-year readback](verification.json) sampled five dates per year in both forms. In the orchard’s summer survey, the same plant grows from 0.471 m of wood to 9.485 m; stem diameter 12 cm above the ground increases from 13.25 mm to 692.68 mm. The two small lateral shoots are temporary. Ten permanent primary branches eventually support the crown. [Flower and tepal checks](flowerproof.json) and [leaf flight](abscission.json) are recorded separately.

[Profile examples](Magnolia-Life-in-Profile.jpg) use the trained tree in scene 04. Nurse eases back toward the fixed Mirror framing as the tree grows. The front grass is the original Verge. [Projection across 104 dates](profile-meter.json) puts the root within 0.00027 pixels of its fixed origin in the 752 × 1482 composition. The [raw tree plates](profile-safe-areas.json) place 811 above-threshold pixels inside reserved controls at bloom, 2 in summer and 2,691 in autumn. The opaque illustration covers them; the other five sampled plates have no such overlaps. The mature canopy extends past the right edge of the profile. These are Blender plates behind an illustrative interface, not a running app or a device-performance test.

The moving Amber lens follows the height of the scar, shifting about 0.13 mm between the two versions. The [winter comparison](renders/FixedWinter.png) uses one extra exposure from the prior exact position. The [tracked view](renders/WinterNode.png) and the movie keep the natural camera movement.

In all four matched pairs the camera matrix, focal length, focus distance and aperture match the prior measurement exactly. The biggest visible difference is at the resting bud. The wider fork comparison is deliberately subtle: look where the branch meets the trunk, not at the outline of the tree.

The [shot list](shots.json) uses 94 native Cycles views with holds over 450 playback frames (37.5 s at 12 fps). Thirty-five views come from larger stills. The rest were rendered specifically for the film. No motion interpolation was used. [Native source checks](evidence.json) cover the 45 stills. [Playback checks](playback.json) compare all 450 decoded views above the captions against their scaled sources. Mean absolute RGB differences on the 0–255 scale were 1.81 at the median and 2.92 or lower for every frame.

The first cup is small just as the tepals emerge. The close lens cuts off the top of the swelling bud to follow the joint. Some leaf margins and small twig ends are angular at high magnification. Fine hairs and mottling soften in the smaller movie; the full-size PNGs preserve more of this detail. This is a selectively detailed visual study, not a physical solver for every branch, leaf, hair or flower collision.

Seven inherited packed maps are from [Poly Haven, CC0](https://polyhaven.com/license): Sergej Majboroda’s [Meadow 2](https://polyhaven.com/a/meadow_2) and Charlotte Baglioni’s [Japanese Camphor Bark](https://polyhaven.com/a/japanese_camphor_bark), [Japanese Hackberry Bark](https://polyhaven.com/a/japanese_hackberry_bark) and [Grass Ground](https://polyhaven.com/a/grass_ground).

