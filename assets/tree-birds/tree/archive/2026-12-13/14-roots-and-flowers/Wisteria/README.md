# Nebari | At the soil line

Open **Wisteria-Nebari.blend** in Blender 4.3.2 with automatic scripts off.
This is Kioku’s existing trained Japanese wisteria. The file opens at full
bloom, on 726. The studio floor is still at its original height.

Pick camera **49** and scrub 219 to 527 to follow the widening trunk. Instead
of roots hovering over the ground like narrow prongs, much of their length
now stays below the surface. Their upper edges become visible little by
little as the same roots thicken. Five sweeping shoulders now rise away
from buried ends rather than hanging off the trunk.

To see below grade, move the object named **Sweep** down to **Z = −0.39 m**
temporarily. Do not move the plant. Pick **51** for the cutting at 1–80,
**52** for a side root at 220–430 and **50** for the whole basal study.
Restore the floor to **Z = 0.018 m** before returning to the normal view.
Frames 526 and 527 straddle the original handover from separately growing
roots and stem to their welded mature collar. Compare them on camera 53.

The heel near the soil line follows the young stem, with a little swelling
whose two ends taper back into its surface. At the buried end of the
cutting, a softer edge develops around the first four slender roots.

The hairline branches are selectively modelled near the base, not a
complete underground system. Root depths, rates and branching are artistic
choices and time is compressed. The presence of live roots below a cutting,
a visible flare as it establishes and continuity of planting depth inform
the design. See [RHS on wisteria](https://www.rhs.org.uk/plants/wisteria/pruning-guide)
and [Minnesota Extension on woody root flares](https://extension.umn.edu/news/planting-future-why-technique-matters-trees).
These are not measurements of a particular vine.

The original training, seasonal poses, crown, flower cascades and layout
are retained. Cameras 20 and 21 show the full specimen and the framing
for a profile. Camera 42 follows the old training cut at 232–325.
The live app and the separate grass master are not edited in this file.

Input: [Kioku on main](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/bec5b7954ffe028c2d19cb42e8898fa9a64292eb/assets/tree-birds/tree/archive/2026-12-13/13-living-wood/Wisteria).
Git blob 947945a5135d363f7079ed9f807fae45b6e543f7; SHA-256
83e4086cb42cfd8038d27b4c4b1cb348d35d32b5027ff04767057ae7e4a7dc33.

## See what changed

[Watch At the Soil Line](Nebari-At-the-Soil-Line.mp4) · 150 native Cycles
frames, 608 × 448 at 18 fps. The first three views take away the studio
surface so you can see how the cutting puts down roots. The last returns
to the normal soil level. The seasons and adult bloom are still in the
1,092-frame scene; this short film focuses on the base.

| First roots | Later branches | Established base |
|:---:|:---:|:---:|
| ![The rooted cutting](Nebari-First-Roots.png) | ![New fine branches](Nebari-Fork.png) | ![Below the collar](Nebari-Underground.png) |

The cutaways expose portions of the stem and training canes normally
hidden by soil. Several buried ends remain blunt. At the extreme close
view on 527 a few leaves from the inherited low shoot pass through wood.
This is a study of the root base, not a collision-free whole plant.

The two comparisons below use the same plant, frame, camera and render
settings in the previous and current files. Look at the narrow ends
in front of the trunk rather than the crown.

| Earlier Kioku | Current Nebari |
|:---:|:---:|
| ![Kioku at 219](Kioku-Same-Camera.png) | ![Nebari at 219](Nebari-Same-Camera.png) |
| ![Kioku at 357](Kioku-Shoulder.png) | ![Nebari at 357](Nebari-Shoulder.png) |

See also the [cutting](Nebari-Cutting.png), [adult in flower](Nebari-Adult.png)
and [profile mock-up](Nebari-Profile.png). The two close-ups at
[526](Nebari-Before.png) and [527](Nebari-After.png) show the same
Nebari plant on consecutive frames as it switches to joined geometry.

## What the saved scene was checked for

- The previous four primary roots and five shoulders had
  1,258 of 2,805 sampled tip rings entirely above the
  floor. The maximum height of a primary tip’s lower edge was
  13.76 mm. Including the five shoulders, the maximum was 174.89 mm;
  that includes tiny first growth still inside the trunk and is **not**
  the size of a visible air gap.
  In the new file no terminal ring is above the floor: even the highest
  tip vertex was 3.14 mm below. These are repeated measurements of
  nine roots through frame 527, not a count of distinct roots.
- Four early root sprays and twenty later ones carry two finer branches
  each. Their 6,968 parent and 13,936 fork checks compare moving
  junction centres before smoothing, not a collision test.
- Both rims of the young swelling sit inside the stem. The widest sampled
  rim vertex was 82.4% of the way from the section centre to the
  parent surface. The four earlier, shorter root bases passed
  748 separate checks on frames 1–187.
- The mature collar still takes over on 527. All 4,270 welded vertices were
  checked against the five original growth surfaces. The 99th percentile
  difference between the stored tissue dates and the closest triangle
  at that pose went from 248.33 to 0.0001 frames. This measures
  shader inputs rather than rendered colour. Near a seam, two plausible
  source triangles can disagree. The largest difference was
  121.0 frames.
- The original primary diameter table is byte-identical across 527 poses:
  6.48 to 155.69 mm at the same station. The six permanent arms
  still appear on the same dates. At frame 726 the model retains
  712 compound leaves, 179 hanging clusters and 6,306 visible flower objects.
- The profile check compared 155 poses. The largest change in a sampled
  profile edge was 1.987 px at 752 × 1483. No measured text
  region was crossed at bloom. The same 19 other sampled poses retain
  intersections with reference overlays from falling leaves, petals or
  a pod. The checks use control vertices, not rendered UI pixels.

See [reproduction and verification](source/REPRODUCTION.md), the paired
[Kioku](kioku-stations.json) and [Nebari](nebari-stations.json) measurements,
[profile comparison](lineage.json), [film checks](movie-check.json) and
[SHA-256 manifest](SHA256SUMS).
