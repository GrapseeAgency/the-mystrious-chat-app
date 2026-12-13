# Hikari | Finding daylight

The old wisteria had a small problem near the roots: a green leaf seemed
to sprout straight from the bark. The rest of its stalk was inside the
braid. Follow the **same shoot** in the two views below. It now turns out
in front of the stem, fans out to either side and bends back toward the
light. Three other runners farther up the plant received the same care.

| Nebari, frame 527 | Hikari, frame 527 |
|:---:|:---:|
| ![Earlier runner disappearing into the wood](Nebari-Same-Camera.png) | ![The same runner turning around the braid](Hikari-Same-Camera.png) |

Both are native Cycles renders on the same lens with the same ground,
lighting, frame and samples. The left view comes from the exact earlier
[Nebari archive](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/58fbd51bb2f007d809ec47a752c727cdb176626c/assets/tree-birds/tree/archive/2026-12-13/14-roots-and-flowers/Wisteria).
It was opened read-only and given the comparison camera in memory.

**[Watch Finding Daylight](Hikari-Finding-Daylight.mp4)**. The camera
stays still. Look at how each new leaf holds its tip high, settles under
its own weight and moves at a slightly different moment from its neighbours.
At the end of the season the stalk lets go. Its little brown bud stays
on the cane after the leaf is gone. Watch those same joints in spring.

| New growth | First flush | Axil |
|:---:|:---:|:---:|
| ![New shoot](Hikari-First.png) | ![Opening leaflets](Hikari-Unfurling.png) | ![Small axillary bud](Hikari-Axil.png) |

| Autumn | Falling | Winter | Spring |
|:---:|:---:|:---:|:---:|
| ![Ochre leaves](Hikari-Ochre.png) | ![Leaves falling](Hikari-Landing.png) | ![Exposed cane](Hikari-Winter.png) | ![Spring return](Hikari-Return.png) |

**[Watch Bark to Bloom](Hikari-Bark-to-Bloom.mp4)** for a second view of
this same Hikari file. Start at the cutting. Watch the young lateral,
the edge growing around an old cut and the braid gaining thickness,
then move in on the hanging flowers. Several blooms open at different
times along the same spray. At the end, a pale banner detaches from
its flower. These are the plant's existing training and bloom animations,
re-rendered from the new master, not new flower geometry in this pass.
The camera cuts forward between stages and the clocks are compressed.

## Follow the vine in Blender

Open [Wisteria-Hikari.blend](Wisteria-Hikari.blend) in Blender 4.3.2,
with automatic Python execution off. No linked libraries are needed.
It opens at the existing full bloom on frame 726. Pick a camera, then set
the render aspect to that camera's Width and Height custom properties.

- **55** at frames 404–731 follows the low shoot; **56** on 527 moves
  closer to the leaf joint. The model's own studio surface is at 18 mm.
- **57**, **58** and **59** on 527 visit the other three runners:
  [two metres up](Hikari-Lower-Runner.png), [the reverse of the braid](Hikari-Reverse.png)
  and [the highest of these shoots](Hikari-Upper-Runner.png).
- **20** is the [whole flowering plant](Hikari-Adult.png). **21** is
  framed for the [profile demonstration](Hikari-Profile.png), which adds
  a separate verified Verge and the reference UI only while rendering.
  This is not a screenshot or a live app change.
- Edit the four existing **Aerial runner** meshes 10–13 in collection
  12, the 24 **Unfurling pinna** objects in 03 and the **Axillary bud**
  objects in 20. Each bud has three curved scales. The controls in the
  original 1,092-frame scene are available, including the first cutting
  (camera 25), subsequent growth, roots, training cuts and two blooms.

The plant is a trained Japanese wisteria. Its alternating compound leaves
and the warmer colour of new growth draw on the
[NC State plant profile](https://plants.ces.ncsu.edu/plants/wisteria-floribunda/).
The long green shoots are informed by the
[RHS guide to training wisteria](https://www.rhs.org.uk/plants/wisteria/pruning-guide).
The bends, wind, timing and individual leaf trajectories are animation
choices, not measurements or a physical simulation. The daylight film speeds up
seasonal time and covers only the lower runner. The high floral and pod
groups and spent corollas are omitted in that close film only, so distant
shadows may differ from the complete scene. A fallen leaf rests briefly
and is then hidden on its inherited calendar. There is no accumulating
ground simulation here.

## What was checked

- **Shoots and leaves.** Across [nine sampled frames](lineage.json),
  the same 194 visible compound-leaf poses were checked against the
  main wood, leaders, braid, scars and training cuts. In Nebari, 49
  leaf poses crossed one or more of those surfaces. In Hikari, none
  of the 194 did. These are repeated observations of 24 leaves, not
  194 different leaves. The test uses control meshes; it does not
  certify the absence of all intersections or account for subdivision.
- **Attachments and fall.** [Reopening the saved scene](hikari-runners.json)
  gave a maximum deviation of 0.0042 mm or less at 11,415 leaf attachment
  checks and less than 0.00002 mm at 15,758 bud joints. For 48 releases
  over two seasons the lowest tested vertex stayed 0.208–0.211 mm above
  the studio ground for four frames at rest. This is not a grass collision test.
- **Growth.** The [first 527 trunk measurements](primary-growth.csv)
  match Nebari byte for byte. At 84 mm above the origin the main stem
  grows from 6.48 mm to 155.69 mm across that sequence, excluding the
  outer braid. The same six permanent arms emerge at their earlier dates.
  Frame 726 retains 712 compound leaves, 179 flower sprays and 6,306
  flowers. [Flower sockets and release checks](attachment-check.json)
  cover inherited bloom timing and 156 falling corollas.
- **Profile limits.** The four shoots' 24 moving leaves had no vertex
  hits in the selected text regions on any visible integer frame, with
  at least 14 px to the edge of the 752 × 1483 portrait. In the
  [whole-plant comparison](lineage.json) on 155 dates, 19 still have
  control vertices inside a text region, as in the older file. A hit
  need not cover a letter. There were none on frame 726. The largest
  change in a whole-plant image margin was 14.44 px or less. This audit
  does not establish readability on a physical phone.
- **Native previews.** All [14 stills](still-check.json) retain their
  frame, lens and sample stamps. [Finding Daylight](movie-check.json)
  contains 134 distinct Cycles frames (608 × 448, 15 fps, 8.93 s).
  [Bark to Bloom](close-check.json) contains 84 (384 × 512, 10 fps, 8.4 s).
  Each decoded video frame was compared with its own native render.
  Both films are time-lapses. There are no generated in-betweens.
  The low-sample films are for motion; see the stills for surface detail.

For the exact source, comparison procedure, limitations and render
commands see [Reopen and verify Hikari](source/REPRODUCTION.md).
