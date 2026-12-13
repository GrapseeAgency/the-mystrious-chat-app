# Kioku | The wood remembers

Open **Wisteria-Kioku.blend** with Blender 4.3.2. It is the same Japanese
wisteria as Kasumi. The file opens on the flowering adult at 726. There is
no need to run any script. The changes are easiest to see from close by,
earlier in the life of the vine.

**Pick camera 42 and drag from 222 to 325.** One temporary side branch
emerges towards the viewer. At frame 233 the gardener has cut it back. An
oval of pale exposed wood darkens. Its outline closes from the outside in
as the stem thickens. The mark stays at the branch's own insertion point.

**Then pick camera 43 and drag from 1 to 527.** This view does not zoom.
The first soft, green cane becomes a brown stem, then a fluted, greyer
braid. The little ridges now swell with the surfaces beneath them.
Actual gaps between the separate climbing shoots are intentional.

| Camera | Frame | What to follow |
| --- | --- | --- |
| 25 | 1, 77, 121, 155, 182 | Cuttings, leaves in the wind, first winter and the new flush |
| 45, 46 | 150, 148 | Two early cuts at different heights |
| 42, 47 | 232, 233, 265, 324 | Second side shoot and the changing wound margin |
| 43 | 1, 93, 219, 401, 527 | Secondary thickening, same magnification |
| 44, 48 | 451, 552, 726, 840 | Sheltered folds, older wood and the new return shoot |
| 20, 21 | 726 | Entire flowering plant and the retained profile camera |
| 38, 39, 41 | 689, 718, 752 | Kasumi's opening, cascade and petal drop |
| 20 | 832, 904, 978, 1084 | Pods, autumn, the bare vine and the spring after that |

## Where the changes live

The first stem, growth dates, trained crown, leaves and all 6,306 flowers
belong to the existing project. Select any of the eleven longitudinal
ridges on the climbing stems and extension to inspect its **Kioku host**.
The ridge's inner edge uses the same section of that host in each of the
stored growth poses. Eight shorter ribs are fitted to the main stem.

The new **Kioku** wood material has a developmental clock at each station.
Some parts of one shoot can still be green when others are setting to
wood. Longitudinal grain is mapped onto the rest geometry and stays
with it as it grows. The adult surface has shallow fluting rather than
the cracked plates of a forest tree.

In collection **18**, each of eight branch marks names its parent cane,
temporary shoot, cut frame, height and position on the original section.
An uneven contour of woundwood little by little covers the cut surface.
The pre-existing dormant stub recedes inside that tissue. The vine may
wind over a mark, so not every angle shows all eight.

This is an authored training sequence compressing several growing seasons.
Training and pruning happen off screen. The timing and dimensions of closure
are artistic decisions, not forecasts or pruning recommendations. These
are offline Blender images, not a live application or a device test.

## Continuity and reading

Based directly on the [Kasumi native master](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/c0b57905c8ea2c9dad65ab56c041f266d275e7d2/assets/tree-birds/tree/archive/2026-12-13/12-botanical-continuity/Wisteria).
Input Git blob `7a7bc788607582f15b87878653e97bd20d169c9c`, SHA-256
`a4c726844cad2799d86adf5106a0fb04888a19303930ed31c4078420f2603e96`.

The form and colour of the old wood follow [Virginia Tech Dendrology](https://dendro.cnre.vt.edu/dendrology/syllabus/factsheet.cfm?ID=327)
and [UW–Madison](https://renzweedscience.cals.wisc.edu/invasiveplantid/woody-vines/).
See [RHS on wisteria training and pruning](https://www.rhs.org.uk/plants/wisteria/pruning-guide)
and [Purdue Extension, Tree Pruning Essentials, pp. 11–12](https://extension.purdue.edu/extmedia/FNR/FNR-506-W.pdf#page=11)
for the general branch-collar response informing the wound study.

## Reading the native proof

- [Short film](Kioku-Living-Wood.mp4): the wood during training, frames 1 to
  527 of the 1,092-frame scene. The camera cuts closer to follow a branch.
  This is a time-lapse of selected dates, not the entire seasonal timeline.
- [As a cutting](Kioku-Cutting.png), [first laterals](Kioku-Green.png) and
  [an earlier mark](Kioku-Brown.png). The last two use the same lens and
  show the base of the stem rather than the complete vine. The original
  roots still stand proud of the plain studio ground in some early poses.
- [Branch at 228](Kioku-Lateral.png). Camera 42 then stays on its joint:
  [232](Kioku-Uncut.png), [233](Kioku-Cut.png), [269](Kioku-Closing.png),
  [325](Kioku-Trace.png). The raised rim develops unevenly, so the last
  dark part need not be at the centre of the mark.
- **Compare frame 401** on [Kasumi](Kasumi-Same-Camera.png) and
  [Kioku](Kioku-Same-Camera.png). Both use the inherited camera 26, lights,
  sample count, frame, resolution and renderer. Look first at the outside
  edge of the right-hand cane, then at the curve rising from the lower left.
- [Close coils](Kioku-Coils.png), [base at 527](Kioku-Silver.png),
  [full specimen at 726](Kioku-Adult.png) and [profile mockup](Kioku-Profile.png).
  The profile alone temporarily includes the existing Anuxeve Verge Front
  and layout; neither was changed or installed into the master.

## What the reopened scene confirms

The [core series](primary-growth.csv) is identical to the previous 527
measurements. Here are five measured dates. The 84 mm station is on
the main stem; the diameter does not include neighbouring canes.

| Frame | Core diameter | Permanent arms visible |
| ---: | ---: | ---: |
| 1 | 6.48 mm | 0 |
| 93 | 14.85 mm | 0 |
| 219 | 28.33 mm | 0 |
| 401 | 94.33 mm | 6 |
| 527 | 155.69 mm | 6 |

[Wood checks](wood-check.json) measure 77,829 long-ridge sections
and 14,410 short rib positions, plus 306 keyed sockets on the eight
branch marks. At the cut filmed here the sampled exposed ring shrinks
from a mean radius of 3.71 mm to 0.34 mm. This measures control geometry,
not visible area. The tests do not certify every surface contact between
poses or the absence of all intersections.

[Continuity](lineage.json) compares the old and new scene at 155 common
poses. No measured profile edge moved more than 1.94 pixels, relative to
the 752 × 1,483 mockup. All sampled control meshes stayed in frame.
At 726 the 5.42 m vine has 712 compound leaves and 179 flower clusters.
The bloom pose clears the layout text boxes; at 19 other sampled poses,
leaves or falling petals can still pass behind those regions, exactly as
in the previous scene. See the [frame audit](verified.json) for dates.

[Reproduction steps](source/REPRODUCTION.md) include instructions to
open and regenerate the project, review saved checks and reproduce
only the pictures of interest. The evidence concerns this offline scene.
