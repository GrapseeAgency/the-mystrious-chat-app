# Aoba · Through the Leaves

[Watch the film](Aoba-Through-the-Leaves.mp4) · [Open the editable vine](Wisteria-Aoba.blend) · [Inspect the source and reproduction steps](source/REPRODUCTION.md)

A leaf passes in front of the flowers in the [previous garden](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/702d9c9511360e6ebb8a026b2d57c429ef5e9a83/assets/tree-birds/tree/archive/2026-12-14/17-close-up/Wisteria). Follow that leaf now: its blades are broader near the stem, narrower at their points, and the point bends a little further than the central vein. Then look past it. One spent flower leaves the spray with its slender stalk, turns in the air and comes to rest.

[![A compound leaf in front of the hanging spray](Aoba-Falling.png)](Aoba-Falling.png)

## One season, two scales

* [Young cutting](Aoba-Cutting.png) → [bare axil](Aoba-First-Winter.png) → [returning leaf](Aoba-First-Return.png). Compare [young wood](Aoba-Slender.png) and [the older stem](Aoba-Older.png) at the same magnification. All [527 core measurements](primary-growth.csv) match Kasaneiro, from 6.48 to 155.69 mm at a fixed height. The six arms still emerge in their original order.
* [Gold](Aoba-Gold.png) → [bare](Aoba-Bare.png) → [flower opening](Aoba-Opening.png). The four earlier contact-tested runners keep their original leaf meshes. Leaf colour and veins take the new surface treatment.
* [Whole vine](Aoba-Adult.png) · [profile mock-up](Aoba-Profile.png) · [through the pinnae](Aoba-Pinna.png) · [the same tip, closer](Aoba-Taper.png). The leaf checks cover 815 compound leaves on 717 distinct mesh blocks. On the edited blades, the median turn at the last two central-vein segments changes from 1.19° to 7.02°. The sharper point comes from a local change in the blade's profile, not from scaling the plant.
* [First free movement](Aoba-Freed.png) → [a gust](Aoba-Carried.png) → [descending](Aoba-Descent.png) → [on the floor](Aoba-Rest.png). In camera 67 it is the same floret, K • 000.06. The camera follows it. At 751 it is still attached, by 752 it is in the air, at 785 it meets the studio floor. The film then jumps to the [next spring](Aoba-Second-Spring.png).

## Identical cameras and dates

| Detail | Kasaneiro | Aoba |
| --- | --- | --- |
| 60 · 696 | [Unfolding](Kasaneiro-Lifting.png) | [Rounder shoulders and a narrower fold](Aoba-Lifting.png) |
| 61 · 741 | [From the side](Kasaneiro-Tired.png) | [Arch of the stalk](Aoba-Tired.png) |
| 41 · 752 | [At release](Kasaneiro-Release.png) | [Foliage crossing the spray](Aoba-Release.png) |
| 41 · 755 | [Three frames later](Kasaneiro-Falling.png) | [Point and margin](Aoba-Falling.png) |

The [stills log](still-check.json) records camera, source, frame, sample count and image hash. The [film log](close-check.json) follows 119 distinct native frames through H.264 decoding at 512 × 442, 12 fps. This is an edited 9.92-second time-lapse, not continuous footage of everything on the 1,092-frame timeline.

## What the checks establish

The [lineage comparison](lineage.json) records matching parent identities, 179 sprays, all 6,306 flower calendars and the original full-size donor banners. The near eight sprays have 304 flowers. Eight keep their original single-banner handoff; the other 296 share their native mesh with a new falling control instead of shrinking away on the stalk. The earlier 156 banner flights are still present across the plant. These counts are not additive flower counts.

* [Leaflet forms](aoba-pinna.json) and [stalk contacts](blade-checks.json): 1,095,192 stored blade cells on both diagonals, 0 opposing normals versus 4 before. The [young-growth check](cutting-checks.json) follows all whole frames through the last formative cut.
* [Flower geometry](throat-check.json): 8,836 matched poses, 0 proper crossings of the sepal teeth against petals and 0 between petals of an individual flower. [Three close subjects](margin-check.json) are also measured after enabling their render subdivision levels. These are sampled tests, not a guarantee against all overlaps.
* [Stalk to calyx](aoba-socket.json) after render-level subdivision: Among 1,728 matching poses, the number where the stalk surface could not be confirmed to enter its own cup fell from 1,485 to 0. In the new scene the test confirmed contact in 2,413 of 2,413 sampled poses, including loose florets. The test detects intersections between surfaces; an unconfirmed junction need not mean a visible gap. [The same camera sprays in the prior master](kasaneiro-socket.json) serve as controls.
* [Departure](air-check.json): 296 handoffs, comparing every point of each linked mesh in world space on the final attached frame. Largest measured difference: 0.000985 mm. [Original attachments](attachment-check.json) and [control-geometry framing](verified.json) have their own records.

## Interpretation and limits

The opposite leaf pairs, pointed tips, changing widths and spring-to-summer handoff take cues from [Oregon State](https://landscapeplants.oregonstate.edu/plants/wisteria-floribunda), [Okayama University of Science](https://www1.ous.ac.jp/garden/hada/plantsdic/angiospermae/dicotyledoneae/choripetalae/leguminosae/fuji/fuji2.htm) and [Gardens by the Bay](https://www.gardensbythebay.com.sg/en/learn-with-us/explore-resources/whats-blooming/wisteria.html). The animation is an artistic interpretation. The eight nearby sprays have richer motion than the more distant flowers. The falling study covers the first mature shedding season. There is no biological clock, pollination model or collision solver.

Other blooms and leaves sometimes cross the focus point. In particular one flower passes in front of the leaf in 66. The foliage hides the moment of release in 67; the loose flower comes into clear view at 754. Neighbouring loose stems can pass through each other near the floor. Some small stalks and fine veins become hard to resolve in the movie. The hero overlay at frame 726 clears the test rectangles. The control-vertex screen test nevertheless finds hits on 19 of 155 dates, and the shed flowers pass behind the same layout rectangles during frames 749–788. A projected hit is not a count of covered text pixels. See [the camera test](air-check.json) and [pose log](lineage.json). The close landing is on the original studio surface. The portrait adds the separate Front Verge in memory and is not a live app or a physical-device test.
