# Fuji | Pale Silk

Look at the two flowers closest to the lens. The pale upper petal is called the **banner**. In Hikari the banner almost folded through itself midway between bud and bloom. Here it lifts out first. The two darker wings lag behind, still cupped around the lower keel.

| Hikari · 689 | Fuji · 689 |
|:---:|:---:|
| ![Original halfway pose](Hikari-Midpoint.png) | ![Same opening on the arc](Fuji-Midpoint.png) |
| **Hikari · 706** | **Fuji · 706** |
| ![Earlier open flower](Hikari-Open.png) | ![Same flower with a yellow guide, curved wings and patterned banner](Fuji-Open.png) |

These are native Blender Cycles views of the same two flowers, lit, framed and sampled identically. The comparison adds one camera in memory to [the unmodified Hikari master](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/4e186d75ae7327ac1c7a1d013cf41e698f67aff8/assets/tree-birds/tree/archive/2026-12-13/15-seasonal-continuity/Wisteria). Frame 689 is just shy of the selected flower’s true halfway point at 689.46.

**[Watch Pale Silk](Fuji-Pale-Silk.mp4)** (77 Cycles images, 12 fps) · **[Open the editable vine](Wisteria-Fuji.blend)** · **[Reproduce the proof](source/REPRODUCTION.md)**

| Bud | Lift | Open |
|:---:|:---:|:---:|
| ![Starting to open](Fuji-Rolled.png) | ![Rising banner](Fuji-Lifting.png) | ![Newly unfurled flower](Fuji-Open.png) |
| **Next spray** | **Before separation** | **After separation** |
| ![Another spray](Fuji-Spray.png) | ![Attached standard](Fuji-Release.png) | ![Loose banner](Fuji-Falling.png) |

The large leaf that crosses the first view really grows there. At frame 741 it covers all thirteen sample points on the first flower in camera 60. [Camera 61](Fuji-Tired.png) sees the same flower from the side. At separation the film uses camera 41 on the next spray. No leaves were hidden to clear the lens. [Read the sightline checks.](sightlines.json)

| The same site next spring · 1047 | Reopened · 1064 |
|:---:|:---:|
| ![The banner lifts again](Fuji-Second-Turn.png) | ![The same flower site in a second spring](Fuji-Second-Spring.png) |

For a more distant look, [the complete hanging raceme](Fuji-Curtain.png) shows the upper flowers open above the smaller lower buds. [The side view at 689](Fuji-Fold.png) shows the wing and keel still together. At high magnification, a dark edge of the flower cup can still appear through the wing junction, especially at frame 696, and some tips look angular. These are visible limits of the mesh.

## Which parts changed?

The original 6,306 flowers still hang from the same 179 sprays. They have the same opening sequence in both springs. Their short stalks now end inside the flower cups in the closed and open shapes. Fine veins follow the petal as it bends. A broken ivory patch with a yellow centre sits on the face of the banner. Its back transmits a fainter trace of colour.

The more detailed movement is local to **304 flowers on eight forward sprays**. In the editable file, select **K • 000.06**. The original **In bud** key sets its clock. **Fuji • unfurling turn** carries the banner forward in an arc between the old endpoints, while the wings separate more slowly. **Fuji • tired silk** bends the petals down later. Where a banner must separate, its final attached shape is left alone to match the departing sheet. The 156 such transfers are the original casting choreography, not a new physics simulation.

This is still the same trained Japanese wisteria, with a cutting at the beginning and another spring at the end. At 84 mm above the stem origin, the original woody core grows from 6.48 mm across to 155.69 mm, before counting its outer braids. All 527 growth readings match Hikari. The work in this pass concerns flowers. It does not replace the roots, bark, woody growth, leaves, ground or profile layout.

| Whole vine, frame 726 | Profile study, frame 726 |
|:---:|:---:|
| ![Original vine at bloom](Fuji-Adult.png) | ![Blender reference layout with grass](Fuji-Profile.png) |

## Measurements, not a realism score

* [Same 608 opening midpoints](lineage.json) across the two springs. Median distance from heel to tip was **25.80%** of the average closed and open reach in Hikari. It is **100.04%** here. The number describes a straight local chord, not the length of a curved petal.
* [Stalk seating](fuji-petals.json) at 12,612 endpoint shapes. [Hikari](hikari-petals.json) had 3,107 tip-ring centres behind the first plane of the cup. Fuji has none. This measures a ring, not a fully sealed surface.
* In the same 632,320 sampled control cells, 69,612 previously had opposing normals across at least one diagonal. **Four still do**. The test concerns cage geometry before subdivision. It does not rule out clipping or every folded tip; small creases, grazing surfaces and angular edges can remain at close range.
* [Flower attachment and release](attachment-check.json), [wood](wood-check.json), [cutting](cutting-checks.json), [shoots](fuji-runners.json), [stem measurements](primary-growth.csv), [framing](verified.json), [film](close-check.json) and [stills](still-check.json) are separate checks, not a claim of complete physical realism or live phone performance.

There were 111,258 stalk-to-spray checks across 20 poses, with a maximum attachment error of 0.0021 mm or less. The 156 falling banners transferred from their attached shapes with a maximum discrepancy under 0.00025 mm in the control mesh. These numbers describe the digital match, not botanical measurement precision.

The 155 sampled views retain the original framing and visible-object counts. The previous control-mesh test found vertices inside reference text zones on 19 of those dates, especially during leaf fall. They remain in Fuji. Frame 726 clears the zones. These measurements are not pixel occlusion tests. The profile image is a native Blender mock-up using the original Verge, not a deployed or responsive app.

## Botanical cues

Japanese wisteria opens from the base of the hanging spray toward its tip ([Gleason & Cronquist, New York Botanical Garden](https://sweetgum.nybg.org/science/world-flora/monographs-details/?irn=7139)). For the banner folding back near the base and the texture of its raised marks, see [Compton and colleagues, *PhytoKeys* 125](https://doi.org/10.3897/phytokeys.125.34877). The contrast of pale banner, yellow guide and darker wing and keel is informed by [Royal Botanic Gardens Victoria’s *HortFlora* description of ‘Macrobotrys’](https://hortflora.rbg.vic.gov.au/taxon/f659be88-5340-11e7-b82b-005056b0018f). It is a colour reference, not a cultivar identification for this trained vine. The exact contours, timing and degree of ageing here are artistic interpretations.

