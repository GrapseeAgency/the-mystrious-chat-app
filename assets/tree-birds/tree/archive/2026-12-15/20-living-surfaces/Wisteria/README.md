# Sprig | Before summer

When the stalk drops, look for three tiny marks just below the folded bud. In spring, fine down catches the light at the edge of the new leaf. It disappears as the blade opens.

[Watch the native close study](Sprig-Before-Summer.mp4) · [Open the editable scene](Wisteria-Sprig.blend) · [Cameras, controls and reproduction](source/REPRODUCTION.md)

**10.58 seconds · 127 distinct Cycles frames · 12 fps.** The camera follows the first side shoot, steps back to show the thickening trunk, then finds an older cane through two springs. The 31 new stills and eight earlier controls preserve more detail than the film.

## Two places on one vine

| A young side shoot | A second site on a mature runner |
|---|---|
| [The last day of the leaf](Sprig-Socket.png) · [The exposed scar](Sprig-Trace.png) | [Still attached](Sprig-Attached.png) · [New scar](Sprig-New-Scar.png) |
| [Winter](Sprig-Sleeping.png) · [The scales part](Sprig-Unwrapping.png) | [Old wood](Sprig-Old-Cane.png) · [The next spring](Sprig-Scales.png) |
| [Folded leaflets](Sprig-Folded.png) · [First blade](Sprig-Down.png) | [New stalk](Sprig-New-Stalk.png) · [New leaflet](Sprig-Young-Silver.png) |
| [Thinning down](Sprig-Thinning.png) · [Fully green](Sprig-Clear.png) | [Leaf margin](Sprig-Margins.png) · [Another spring](Sprig-Return.png) |

Step back: [cutting](Sprig-Cutting.png), [first slender stem](Sprig-Slender.png), [older wood from the same lens](Sprig-Older.png), [flowering](Sprig-Flowers.png), [whole vine](Sprig-Adult.png), [profile study](Sprig-Profile.png). The portrait is a Blender composition with the existing Verge foreground, not an app screenshot.

## What changed

This is the trained Japanese wisteria from [Fuyume on main](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/e5c20760e6708b2ffa4e16416862b55e3a6df735/assets/tree-birds/tree/archive/2026-12-14/19-seasonal-transitions/Wisteria), not a regenerated plant. Its original wood, flower sprays, clocks and leaves are still here.

* The old stalk cushion sits lower against the cane. Its heel extends down the wood; the scar is a compressed oval with three uneven impressions. The folded centre and overlapping scales now bend to tapered tips, and light enters the thinner tissue.
* The existing leaves at those 101 buds grow a fine, short-lived coat. Its roots sit on the unfolding surface and travel with the leaf in the wind. Individual clocks matter: a late leaf can still carry down when its neighbour is already clear.
* These choices follow the **short hairs on young leaflets**, the shape of the dormant bud and the three vascular traces in the [Matsue field photographs and description of Noda wisteria](https://matsue-hana.com/hana/nodahuji.html). The exact transitions, sizes and durations are artistic controls, not measurements of a living specimen.

For direct comparisons open the previous [winter bud](Fuyume-Sleeping.png) and [parted scales](Fuyume-Unwrapping.png) alongside the [current winter bud](Sprig-Sleeping.png) and [parted scales](Sprig-Unwrapping.png). Eight original Cycles controls are included with their matching dates, lenses, resolutions and sample counts. See [still-check.json](still-check.json).

## What the native checks establish

* [Lineage](lineage.json): all six recorded signatures match: object identities, wood, underlying leaves, flowers, bud pivots and the hidden original collection. The 101 reshaped bud surfaces are intentionally outside the shape equality test. The [first 527 stem gauges](primary-growth.csv) still go from 6.483 to 155.686 mm across six permanent arm starts. All 155 sampled profile envelopes match. The mature vine retains its 179 sprays and 6,306 linked flowers.
* [Bud surfaces](traces.json): 77 juvenile and 24 older sites, 92 release events and 77 returns. No opposing triangles in 1,041,768 distinct quad checks sampled from 27,048 visible whole-frame node poses. This tests the control grids, not every intersection between organs.
* [Leaf surfaces](bristles.json): all 178 starts on the 101 leaf clocks matched. Two leaves were compared with and without their actual native modifier at 54 dates, counting the same sites again as they moved. The greatest nearest-vertex offset of a shaft root was 0.01928 mm in local space. On the young shoot, median modelled shaft length grew to 0.386 mm at frame 191 and fell to 0.098 mm at 197. No shaft remained at 201. The older leaf had none by 724 and grew a new coat in its next spring.
* [Shoot contact](sprig-seats.json): 624/624 sampled runner poses and 381/429 sampled nursery lateral poses crossed their own wood. The lower shape is more often buried than before: 48 nursery poses did not cross, up from 32 in the [previous check](fuyume-seats.json). At those 48 poses, 432 extremal probes and the pivots each found surrounding wood along all 64 tested directions. At frame 75 the selected tiny leaf crosses the wood directly but not the bud. These [coverage probes](wood-coverage.json) support burial rather than an exposed gap. They cannot certify a closed volume or clearance between samples. The 24 separate young main-stem sites use [pivot checks](cutting-checks.json), not this surface test.
* [Film record](close-check.json): the original Cycles frame hashes and per-frame H.264 decode checks are provided. The cut changes cameras and speeds up long intervals. Wind and organ motion are animated, not a collision solver. The finest hairs are subtle at phone size and can shimmer in motion. Some nearby surfaces overlap and a few leaflet edges still look angular in close views. The inherited text-mask test registers hits on 19 of 155 dates but not at the profile render on frame 726.
