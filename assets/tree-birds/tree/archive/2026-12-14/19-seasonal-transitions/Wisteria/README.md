# Fuyume · The vacant place

[Watch the film](Fuyume-The-Vacant-Place.mp4) · [Open the editable vine](Wisteria-Fuyume.blend) · [Cameras, controls and reproduction](source/REPRODUCTION.md)

Follow the leaf on the first training branch. In [the last attached pose](Fuyume-Socket.png) the base of its stalk covers the joint. [Two frames later](Fuyume-Trace.png), three tiny marks appear where it came away. They stay on the branch through winter. Above them, the scales of the brown bud separate around a green fold.

[![A resting bud on the first training branch](Fuyume-Sleeping.png)](Fuyume-Sleeping.png)

## Two close views of the same vine

* **The nursery branch.** [First cutting](Fuyume-Cutting.png) · [resting bud](Fuyume-Sleeping.png) · [the first gap between scales](Fuyume-Waking.png) · [opened scales](Fuyume-Unwrapping.png) · [a folded leaf](Fuyume-Folded.png) · [the returning stalk](Fuyume-Young-Leaf.png). Cameras 70 and 71 track the original leaf on lateral 01, station 03. The camera follows its base, not its falling tip.
* **The lower cane.** [Still attached](Fuyume-Attached.png) · [the new scar](Fuyume-New-Scar.png) · [bare wood](Fuyume-Old-Cane.png) · [next spring](Fuyume-Scales.png) · [early leaf](Fuyume-New-Stalk.png). Cameras 72 and 73 revisit that joint in [another winter](Fuyume-Next-Winter.png), [as it opens again](Fuyume-Second-Start.png) and [under a new leaf](Fuyume-Mature-Leaf.png).
* **Out from the branch.** See the stem [young](Fuyume-Slender.png) and [older](Fuyume-Older.png) without a change in magnification. The six main arms keep their previous order of emergence. [Flowering](Fuyume-Flowers.png) · [whole plant](Fuyume-Adult.png) · [portrait mock-up](Fuyume-Profile.png).

## Same camera, same date

| View · frame | Aoba | Fuyume |
| --- | --- | --- |
| 36 · 151 | [First winter](Aoba-First-Winter.png) | [First winter](Fuyume-First-Winter.png) |
| 37 · 186 | [New growth](Aoba-First-Return.png) | [New growth](Fuyume-First-Return.png) |
| 55 · 570 | [Under the turning leaves](Aoba-Gold.png) | [Under the turning leaves](Fuyume-Gold.png) |
| 55 · 624 | [Lower runner](Aoba-Bare.png) | [Lower runner](Fuyume-Bare.png) |

These controls show how little a few millimetres change the distant view. The details are easiest to read through the four new lenses. [Native photographs](still-check.json) carry their Blender camera and scene stamps. The [film record](close-check.json) ties all 134 frames to their original Cycles images and to the H.264 decode. The 11.17-second film is an edited time-lapse, not continuous playback of all 1,092 frames.

## What remains from Aoba

This is the direct continuation of [the archived Aoba vine](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/25f4c805a55eb91128056c23f053dd308011ed6d/assets/tree-birds/tree/archive/2026-12-14/18-living-detail/Wisteria). The [Aoba signatures](aoba-identity.json) and [Fuyume signatures](fuyume-identity.json) match for object names and parentage, the recorded positions and timing of the 101 changed nodes, and the measured meshes and motions outside them. All [527 original core diameters](primary-growth.csv) still match at 84 mm above the model origin. They describe the central stem, not the surrounding braid. [Blade shapes](fuyume-pinna.json), [flower attachments](attachment-check.json), [the first flight of 296 spent florets](air-check.json), [roots](fuyume-stations.json) and [wood](wood-check.json) have separate readbacks.

The [bud record](traces.json) covers 77 early nodes, 24 later nodes, 92 departures and 77 returns on the original leaf calendars. 1,041,768 control-grid cells were checked across distinct sampled states per node; 0 had opposing triangle normals. There are four basic folded forms, oriented around their own stalks. Fibres change direction near each insertion on eight young laterals and four later canes. The new wood shading and rounded render surfaces do not change the growth curves.

[Before](aoba-seats.json) and [after](fuyume-seats.json) tests use render-level subdivision. Nursery branches: 397 of 429 sampled node poses showed the bud surface crossing its own cane, compared with 404 in Aoba. Later canes: 624 of 624 sampled node poses showed the bud surface crossing its own cane, compared with 598 in Aoba. The other 24 young main-stem sites are covered by the [pivot and leaf checks](cutting-checks.json), not by that triangle test. Intersecting triangles establish contact, not a watertight join. A node completely inside its stem can have no detectable crossings. The [coverage test](wood-coverage.json) examined the 32 such nursery poses. All 288 outer probes and 32 pivots met the surrounding wood in all 64 directions. That supports burial at those sampled points rather than a gap; it is not a proof for every point on each surface.

## Interpretation and limits

The low oval scar, three vascular marks and brown folded bud take their cues from photographs of Japanese wisteria in the [Matsue plant record](https://matsue-hana.com/hana/nodahuji.html) and [Hanamoku Sanpo](https://hanamokusanpo.jp/book/3417). The animation is an artistic model. Its timing, dimensions, three visible scales and four variations are interpretations, not measurements from one wild plant. It does not replace the whole garden with a new bud system or simulate nutrient transport.

The young stalk drops quickly. At frame 120 its base is already about 21 mm from the joint. The older cane is easier to follow at 579–582. At extreme magnification the young cushion still looks rather cylindrical, the scale tips can look blunt at 179 and the three marks follow a regular pattern. The tip of green within the scales is an animated fold; the returning compound leaf is a separate, associated organ. In the short flower study, passing leaves partly cover the open petals by frame 717. Leaves may hide or pass through nearby parts. No exhaustive collision or subframe simulation is implied. The [layout comparison](lineage.json) records 19 sampled dates with vertices inside the reference text zones out of 155 tested. Frame 726 clears those zones. Earlier falling flowers can still cross the text rectangles. This is a projected control-mesh check, not a count of obscured text pixels. The portrait uses the separate foreground only for that render; it is not a running app or a hardware test.
