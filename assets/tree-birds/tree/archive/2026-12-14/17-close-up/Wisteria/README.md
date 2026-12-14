# Kasaneiro | In the Fold

Watch the point where the pale upper petal meets the two darker ones. In Fuji, little dark triangles came through the front of the flower as it turned. The lower petals moved more slowly than the upper one, but their bases also lagged behind the moving stalk. In Kasaneiro the bases move with the cup. The delay is out toward the tips.

**[Watch the two springs](Kasaneiro-In-the-Fold.mp4)** · **[Open the editable vine](Wisteria-Kasaneiro.blend)** · **[See the cameras and source](source/REPRODUCTION.md)**

| Fuji, frame 696 | Kasaneiro, frame 696 |
|:---:|:---:|
| ![Earlier view of the junction](Fuji-Lifting.png) | ![Lower petals turning out of the pale throat](Kasaneiro-Lifting.png) |
| **Fuji, frame 706** | **Kasaneiro, frame 706** |
| ![Open flower on the earlier plant](Fuji-Open.png) | ![The same flower with a higher ridge and deeper folds](Kasaneiro-Open.png) |

The comparison uses [the published Fuji project](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/6495b69ea1eca2b23af58dd238332d406f18d16e/assets/tree-birds/tree/archive/2026-12-14/16-restored-proof/Wisteria). These are native Cycles renders at matching camera positions, times, sample counts and resolutions. The new follow-focus lenses are **not** used for these comparisons.

## One flower, two springs

| In bud | Beginning to open | Seen from the side |
|:---:|:---:|:---:|
| ![At 679](Kasaneiro-Rolled.png) | ![At 686](Kasaneiro-Opening.png) | ![At 699](Kasaneiro-Claws.png) |
| **A second spray** | **Before the upper petal leaves** | **Three frames later** |
| ![A nearby floret at 715](Kasaneiro-Spray.png) | ![A banner still attached at 752](Kasaneiro-Release.png) | ![As it falls at 755](Kasaneiro-Falling.png) |
| **Return, frame 1047** | **Open again, frame 1064** | **Farther away** |
| ![The next spring](Kasaneiro-Second-Turn.png) | ![Same site in the second spring](Kasaneiro-Second-Spring.png) | ![Flowers along the hanging raceme](Kasaneiro-Curtain.png) |

The broad upper petal is called a **banner**. A fine ridge runs between its two pale patches. Below it, two **wings** curl around the smaller pair of petals called the **keel**. The keel petals meet along the underside. The narrow base of each petal, the **claw**, is paler than the outer folds. Five small points on the outer cup turn back away from the petals.

| Fuji, near halfway | Kasaneiro, near halfway |
|:---:|:---:|
| ![Earlier turn at 689](Fuji-Midpoint.png) | ![New turn at 689](Kasaneiro-Midpoint.png) |
| **Fuji, ageing** | **Kasaneiro, ageing** |
| ![Earlier side view at 741](Fuji-Tired.png) | ![The same view as the tips soften at 741](Kasaneiro-Tired.png) |

The camera follows **K • 000.06** as it opens. A leaf from the same vine grows in front of the first lens. The film moves to a neighbouring spray, comes back to the first flower from the side, then follows a different flower at release. It cuts ahead to the original site in the next spring. [Sampled sightlines](sightlines.json) record which views the leaves obstruct. Nothing was cut off the vine to clear the camera.

## What moves, what stays

* **304 flowers on eight forward sprays** have the new folds, petal attachments and inner lining. The 296 that do not cast their banners bend slightly in response to the existing movement of their own spray. Their pigment changes on a separate clock, so the brief movement does not make the colour flicker. The breeze response is baked into editable keys. It is not a fluid simulation.
* The full-open banner shapes of the **156 falling sheets** are retained, including the eight on these sprays. They still separate on their original dates. The shared petal materials change across the vine. The other 6,002 flowers retain the earlier geometry.
* The [1,092-frame master](Wisteria-Kasaneiro.blend) still starts as a cutting. Its woody core grows from 6.48 to 155.69 mm across at 84 mm above the origin, before the outer braids are counted. [All 527 readings](primary-growth.csv), the six principal arms, 179 flowering sprays, and the identities and bud calendars of the 6,306 flowers are checked against Fuji. There is no new stem, leaf or root model in this pass.

| Whole vine, frame 726 | Profile study, frame 726 |
|:---:|:---:|
| ![The whole flowering plant](Kasaneiro-Adult.png) | ![Offline profile layout](Kasaneiro-Profile.png) |

## Checks and limits

Read from the reopened projects, not from the scripts that authored them:

| Same panel test, eight sprays | Fuji | Kasaneiro |
|:--|--:|--:|
| Poses with a petal passing through a sepal tooth | 8,836 | 0 |
| Poses with one petal passing through another | 8,836 | 0 |
| Petal bases outside the mean radius of the cup, out of 44,180 | 4,852 | 0 |
| Largest separation between matching lower keel points | 1.10 mm | 0.00 mm |
| Cells with opposing triangle normals on either diagonal, out of 632,320 | 4 | 0 |

[The panel test](throat-check.json) uses **8,836 poses**: 13 samples for each of 608 openings and 932 additional samples as the flowers age. The opening curves contain 21 samples beyond the end of the timeline. These count as curve tests only. The tests use the editable control grids before subdivision. The crossing test counts strict intersections, not tangency, overlap between neighbouring flowers or contact with the lining. Lengths in this table are local to the flower.

The [separate surface check](margin-check.json) follows the three camera subjects after evaluating their subdivision at render levels. Across 20 poses it finds 0 crossing triangle pairs between petals and 0 between petals and sepal teeth. 100 of 100 tested panels enter the flower cup. The largest sampled nearest distance to that cup is 0.0000 mm. This measures selected faces, not a watertight seal or a collision-free animation.

Before wilting, the sampled wing tip moves by a median peak of **0.36 mm** in the flower’s local frame. The full aged pose moves it a median **4.40 mm** from open, compared with 2.48 mm in Fuji. The bloom changes a little in the breeze, then much more as the tissue droops. The original 156 releases are preserved, with less than 0.0003 mm between the sampled departing sheets and their last attached shapes. These checks measure digital continuity, not botanical precision.

At frame 741 a leaf intercepts 13 of 13 test rays from camera 60, and 0 from the side camera 65. The close film is an edited time-lapse of 77 different native images at 512 × 442, 12 fps, 6.42 seconds. Look near the bottom just right of centre in the [full-height still at 755](Kasaneiro-Falling.png) to see the pale falling banner. That release passes quickly near the lower edge of the movie. Viewed straight on, fine gaps reveal the background between the lower wings and the keel. Some outer tips and distant leaf folds still appear angular.

The [lineage check](lineage.json) compares 155 original framing samples. As before, some vertices enter the reference text rectangles on 19 dates, but not on the pictured frame 726. This is a geometry test, not a pixel test. The portrait is an offline Blender study with the original Front Verge ground, not a live app or device test.

[Opening curves](kasaneiro-petals.json) · [Original curves](fuji-petals.json) · [Flower attachments](attachment-check.json) · [Wood](wood-check.json) · [Roots](kasaneiro-stations.json) · [Young foliage](cutting-checks.json) · [Shoots](kasaneiro-runners.json) · [Framing](verified.json) · [Film](close-check.json) · [Stills](still-check.json)

## Botanical cues

The raised middle of the banner, pale throat and darker folded lower pair were informed by the [Fukuoka University of Education flower study](https://staff.fukuoka-edu.ac.jp/fukuhara/keitai/fuji.html), especially the [front](https://staff.fukuoka-edu.ac.jp/fukuhara/keitai/pict/fuji_hana1.jpg) and [side](https://staff.fukuoka-edu.ac.jp/fukuhara/keitai/pict/fuji_hana2.jpg) views. No photographs are used as textures. The timing, colour, twist and ageing are artistic interpretations, not measured growth data.
