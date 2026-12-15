# Magnolia · Silver Skin

An editable saucer magnolia (*Magnolia × soulangeana*), continuing **First Wood** on Anuxeve/Grapsee. This pass follows the bark from soft green first growth through hazel-brown young wood to largely smooth, mottled silver gray on older stems. It does not change the wood framework, leaf opening, flower opening, timing or leaf-fall behavior. This is a natural-history and presentation revision, not a finish claim for the whole asset or a live app update.

## Start here

- [Magnolia-Silver-Skin.blend](Magnolia-Silver-Skin.blend) is the native Blender 4.3.2 master, with packed maps. The branch labels, controls, original views, axils and source organ libraries are retained. Old bark materials are still present for comparison or restoration.
- [Magnolia-Silver-Skin.mp4](Magnolia-Silver-Skin.mp4) takes the same young orchard from shoot to mature tree, with cutaways to its low fork. The film holds selected native Cycles frames to read the detail; it is not continuous real-time capture.
- [Cork and Silver](Cork-and-Silver.png) compares new and incoming at equal framing and calendar dates. [From Shoot to Shade](From-Shoot-to-Shade.png) steps back with the growing tree. [Blossom, Leaf, and Rest](Blossom-Leaf-Rest.png) follows one mature orchard year.
- [Grove Profile](Grove-Profile.png) and the seven full-size profile pictures are illustrations of how the trained planting fits a 752 × 1482 phone frame, not screenshots. The native tree plates are in `renders/`. Illustrative controls, sky and the previously approved separate Verge grass plate are composited in front of and behind the plant.

## Edit and inspect

| Scene and camera | Suggested dates |
| --- | --- |
| 01 · Orchard, **First Wood** | 962–1144, the opening season. Try 978 (first shoot), 1069 (first summer), 1133–1145 (first winter and the same stem handing off to the next year). |
| 01 · Orchard, **Years** | 1145–9904, 24 illustrated orchard years. Try 1326 (second summer), 3151 (young crown), 4976 (age twelve), 9617/9721/9826/9904 (last spring/summer/autumn/winter). |
| 01 · Orchard, **Sprig** and **Underside** | 1285 and 1319 for young leaves from existing native material. |
| 01 · Orchard, **April** | 481 for the inherited mature spring flower study. |
| 04 · Light-trained form, **Grove** | A new, margin-safe portrait lens. **Seedbed**, **Mirror** and **Nurse** remain. Seven named plates cover the first shoot, young tree, framing development and the four later seasons. |

For scale, the pinned orchard's native wood-height readings were about **47 cm** in its second summer, **3.46 m** in year seven, **6.11 m** in year twelve and **9.49 m** in year twenty-five. Those are the authored tree’s earlier measured geometries, not claims about the growth rate of an actual magnolia. Its existing animation holds insertion stations and seasonal organ libraries while the old bark gets weathered in the new material.

Neither planting was replaced. They are two trained forms, not two camera views of an identical geometry. The range 1–961 is retained as the earlier survey. In the combined orchard, calendar frame = `1144 + 365 × (year − 2) + day of year`.

## Wood and botanical references

The original shape keys and junction surfaces carry a new shader along the surface. For the 1,016 inherited branch axes in each planting, local coordinates come from the ordered growth rings of their earliest keyed appearance. Two circular coordinates and one arc coordinate give the grain a continuous path with no angular seam. An independent bank in expanded wood coordinates adds centimeter-scale mottling and matte relief without stretching the tiny pore pattern. On the first lateral, the last winter weeks fade back to the same original cinnamon material used by that identical later shoot at the handoff. The baked first-season leader receives the **same evaluated** coordinate attribute as the live leader at the winter join. Terminal shoot, leaf and flower structures remain edit-ready. Nine existing root shapes in each planting carry the surface, too. Palette age, pore scale and bark roughness are present-day rendering choices, not field measurements or physically based tissue growth.

- [NC State Extension](https://plants.ces.ncsu.edu/plants/magnolia-x-soulangeana/) describes smooth gray bark and conspicuous lenticels on brown stems, 9-part cup-shaped flowers before leaf-out, and yellow-brown fall leaves.
- [Yale Nature Walk](https://naturewalk.yale.edu/trees/magnoliaceae/magnolia-x-soulangeana/saucer-magnolia-306) describes a mottled, silvery gray bark on a multi-stem specimen.
- [UF/IFAS](https://ask.ifas.ufl.edu/publication/ST386) describes the increasingly broad habit and comparatively smooth showy bark of saucer magnolia. Colour and flowering time differ among cultivars and climates. The illustrated years show a temperate cycle, not location-specific predictions.

The pore mask is fine and irregular. It is not the conspicuous rows of holes left by sapsucker activity. The texture adds no cracked plate relief or displacement, and it does not invent deep longitudinal fissures at maturity. Seasonal bud and leaf behavior remain inherited. The held close-up frames still show some angular shoot silhouettes and inherited crowded foliage. No exhaustively collision-free contact, live profile, physical gardener, runtime performance, biological calibration or animation of new lichen is claimed. Fine spurs made by separate particle/curve carriers keep their original bark materials in this edition.

## What reopened unchanged

The [independent native readback](proof/readback-978-9904.json) compared both actual Blender files. The same **2,948 meshes and 10,374,451 base/shape-key XYZ positions** matched, including the 1,016 tagged axes in each planting. The original **1,626 actions / 166,629 curve keys and 82 cameras** matched. Twenty evaluated poses matched visible wood and organ-instance transforms, including their counts: in the final orchard year the sampled early-spring image held 6,225 living cups before leaf-out; the summer image held 45,624 leaf blades; the winter sample held dormant buds and no leaf blades. These are authored scene counts. The shared bark coordinates and first-year handoff preserve the independent animation controls; the new surface does not physically remodel a leaf, root or woody joint.

## Provenance and reproduction

Pinned on `main` at [664a6d7f2d7f5b96e2cc73d10001b92b9695e5f1](https://github.com/GrapseeAgency/the-mystrious-chat-app/commit/664a6d7f2d7f5b96e2cc73d10001b92b9695e5f1), folder `assets/tree-birds/tree/archive/2026-12-15/22-native-continuity/Magnolia`. Input master SHA-256 `040983f04a3ecd8ccc7fbdb573403c2a3648868d41e832914bc5247f161ab707`. Earlier published Unfurl and Silk history remains in those releases. Seven inherited Poly Haven CC0 texture/HDRI items remain packed (Japanese Camphor Bark, Japanese Hackberry Bark, Grass Ground and Meadow 2). The new bark material uses newly authored procedural textures rather than those two other species’ bitmap bark.

Run [source/replay.sh](source/replay.sh) with `INPUT` pointing at the pinned master. Rendering, proof photos, image safety checks and native continuity readback are described in [source/REPRODUCE.md](source/REPRODUCE.md). SHA256SUMS covers the delivered files.
