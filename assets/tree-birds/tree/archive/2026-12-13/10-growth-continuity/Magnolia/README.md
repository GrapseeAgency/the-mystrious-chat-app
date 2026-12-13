# Magnolia · First Light

[Watch the short film](Magnolia-First-Light.mp4) · [The sapling](Magnolia-First-Seasons.jpg) · [First leaf](Magnolia-Leaf-Unfolding.jpg) · [Growth](Magnolia-Growing-Into-Light.jpg) · [Leaf fall](Magnolia-Above-the-Grass.jpg) · [Trained profile](Magnolia-Life-in-Profile.jpg)

![Five native views of the same saucer magnolia across 24 years of growth](Magnolia-First-Light.jpg)

Start with the small tree in **Scene 01** of [Magnolia-First-Light.blend](Magnolia-First-Light.blend). Choose the **First summer** camera and move from frame **1222** to **1509**. The stem has just two temporary shoots. Narrow buds open, copper leaves relax outwards and the leader bends in the breeze. By late autumn the blades are lying in the grass. Next year's buds are already there.

For a size comparison, switch to **Whip** and jump between **1326**, **1691** and **2056**. The camera stays put through three summers. The tree's stem thickens from 13 to 33 mm. For the first flowers use **Years** at **2682**. Compare that view with **5602** and **9617**. Each is the same day in a different spring, but now the camera steps back with the crown.

## In Blender

Use Blender 4.3.2, with auto-run off. The file opens on the familiar established tree at 485. All the geometry, textures, animation and light for the tree are inside the file. F12 renders the active camera. The trained tree is separate from the foreground plate.

- **01 · Orchard** is the living tree. **First summer**, **First frost**, **Whip** and **Grove** are fixed lenses for different stages. **Years** follows the growing tree. **Field** remains a stationary wide view. Two extra review cameras, **Scale 04** and **Above the meadow**, can be added with [optics.py](source/optics.py). See **00  READ ME** inside Blender for timeline landmarks.
- **02 · Earlier spring** keeps an older view. **03 · Editable organ library** holds shared geometry including both halves of the young leaf sheath. The paired shells use the existing nursery leaf sites. The leaf rotates from its own stem, not the centre of the blade.
- **04 · Light-trained form** follows the same seasons but uses the separate trained shape and the original fixed **Mirror** camera. Its ground is 44 mm lower in world space than the orchard's reference plane; a negative measured Z for a resting leaf does not imply it is under that ground.

## Where to look

**Frames 1–231** compare summer growth with a key every ten frames. **231–1144** retain the mature seasonal survey. **1145–9904** return to the sapling for 24 full 365-day cycles, years 2 through 25. To find any day, use `frame = 1144 + (year - 2) * 365 + day`, with days numbered 1 through 365. The cut to frame 1145 is deliberate.

A small annual offset shifts the start of the flushing and flowering periods. Autumn can move separately. The tree, its organs and its new wood share that seasonal clock; the sun still follows calendar days. [Year timings](timings.json) records the shifts. They are designed to vary the animation, not taken from weather records. Each spring opens on the previous summer's wood. The new extension comes later.

**Young shoots.** Narrower leaf buds remain closed past the opening of big flower buds. Each leaf starts steep and then lowers as its stalk extends. Pale lenticels and fine ring scars now break up the young bark. The upper stem gives in gusts and springs back while the root stays planted. Orchard grass responds to the same passing wind. The trained foreground remains the separate approved verge.

**Autumn.** The original nursery blades now travel down instead of vanishing on the young tree. They drift, roll, settle among the grass and fade. Most of the older tree's leaves still use the inherited mix of visible flights and simpler releases. Selected spent tepals fall farther from a high tip than a low one. These trajectories are animated, not a collision simulation.

## Measured in the reopened orchard

Spring counts are on day 78. Leaves and stem diameter are measured on day 182, at 12 cm above the soil for the stem. Year 2's 18 leaves grow on a stem about 47 cm tall, with no permanent arm yet. By year 25, the summer wood is about 9.63 m tall and has ten permanent main arms.

Year | Spring cups | Summer leaves | Stem diameter
---:|---:|---:|---:
2 | 0 | 18 | 13.25 mm
4 | 0 | 130 | 33.21 mm
6 | 19 | 471 | 68.28 mm
10 | 67 | 2,400 | 180.12 mm
14 | 396 | 10,472 | 348.55 mm
20 | 3,209 | 34,740 | 573.77 mm
25 | 6,280 | 45,624 | 692.67 mm

The separate mature survey shows 7,288 cups at frame 492 on the finished crown. Year 25's 6,280 flowers open before that final summer of growth.

At **1268** the orchard sapling has 16 unfurling leaves and 12 sheath pairs. At **1326**, 18 spread leaves and no sheaths remain. At **1449**, four leaf bases are within 5 cm of the ground. At **1477** all 14 remaining leaf bases are that low. At **1509** no blades remain; 14 pairs of bud sheaths wait on the stem.

Across seven early summer samples the young orchard tip moved 9.71 mm across X and 8.37 mm across Y. The sampled collar did not move. Nine later samples measured a mature tip range of 91.54 mm by 27.25 mm, again with a fixed base. See [verification.json](verification.json) for both poses, the 24 annual keys, 17 mature survey dates, five readings per year and 43 dates in the first year. These are measurements of this model, not biological predictions or an exhaustive collision check.

## Lineage

The input is [Magnolia-Almanac.blend at 3f5d78c](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/3f5d78c907c66c0b7a4d6830b2bf0eca940a1c2b/assets/tree-birds/tree/archive/2026-12-13/09-seasonal-detail/Magnolia/Magnolia-Almanac.blend), SHA-256 `72bb79a50d89495d85cb1542dee765bfec24fc4e1e9380d09d36c02dcd2e691c`. The authoring script checks that digest before extending the native scene. [Continuity](continuity.json) compares both saved files. The two hierarchies, each with 1,016 identified axes, match exactly across 25,233 annual cages and 1,619,676 wood control positions. The eight listed support meshes in each pose and seven packed maps also match. This check covers raw keyed positions, not the downstream animation, materials or surfaces that changed.

## Visual checks

[The motion study](Magnolia-First-Light.mp4) condenses the calendar into a 28-second cut. It uses 151 Blender Cycles renders, including 26 consecutive frames of juvenile movement. Some moments hold for several playback frames. [Shots](shots.json) lists the native frame, lens and hold length. No image morphs, generated frames or replacement trees are mixed in. The small, low-sample motion proof can lose detail on the thinnest twigs. The editable model and stills are the better place to inspect those.

[The profile study](Magnolia-Life-in-Profile.jpg) places the six transparent native passes over a sample background, with the original, unchanged front-grass plate and example controls. In four passes all reserved areas were clear in the raw image. Petals in year 25's spring and leaves in autumn do pass behind some control positions. The illustration gives its controls an opaque backing: the raw renders remain intact, with zero tree pixels showing through any of the 42 sampled control rectangles in the composite. The very young tree is small beside the verge because the profile camera stays fixed across the whole lifetime. [Measured rectangles](profile-safe-areas.json) refer only to the six displayed frames at 752 × 1482. These are layout checks, not live screenshots, hardware benchmarks or tests of responsive behaviour. This edition does not implement user activity, care mechanics, the gardener or a Three.js runtime.

## Sources

Leaf-bud and shoot references: [Kwantlen Polytechnic University](https://dplantdatabase.kpu.ca/Plant/maso) for narrow leaf buds, larger flower buds and lenticels; [UF/IFAS](https://ask.ifas.ufl.edu/publication/FR296) for the encircling scar; [Naturalis, Blumea 31](https://repository.naturalis.nl/pub/524995/BLUM1985031001004.pdf#page=10) for the separating sheath; and [USA National Phenology Network](https://mynpn.usanpn.org/npnapps/species/Magnolia/soulangeana) for the distinction between bud break, leaf emergence and leaf fall. All construction and timing choices here are interpretive.

Botanical cues: [The Morton Arboretum](https://mortonarb.org/plant-and-protect/trees-and-plants/saucer-magnolia/) for silky buds, the bronze flush, fruit set and fall colouring; [NC State Extension](https://plants.ces.ncsu.edu/plants/magnolia-x-soulangeana/) for nine-part goblet flowers on bare wood, split caps and exposed twig detail. Growth lineage: [UF/IFAS](https://ask.ifas.ufl.edu/publication/ST386) and [UNH Extension](https://extension.unh.edu/blog/2025/01/how-trees-grow-part-i). No photographs from these references are used as the model.

Seven inherited packed maps are from [Poly Haven, CC0](https://polyhaven.com/license): Sergej Majboroda’s [Meadow 2](https://polyhaven.com/a/meadow_2) and Charlotte Baglioni’s [Japanese Camphor Bark](https://polyhaven.com/a/japanese_camphor_bark), [Japanese Hackberry Bark](https://polyhaven.com/a/japanese_hackberry_bark) and [Grass Ground](https://polyhaven.com/a/grass_ground). The ground and environment are inherited; the trees and all animated organs are native geometry.

See **source/REPRODUCE.md** for authoring, readback and proof commands.

