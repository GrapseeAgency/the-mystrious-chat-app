# Orchard rank 5344 authentic donor clock

This self-contained glTF animates the isolated **original** leaf donor for Magnolia Orchard rank 5344, not an Orchard scene or an observed leaf. It is a timing follow-up to the [unanimated archived leaf endpoints](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/2b5d3e67b30f44366a1594b4580b281ced8e169e/assets/tree-birds/tree/reconstruction/studies/magnolia/orchard-rank5344-leaf-endpoints). It contains no twig, placement, season-wide inference, material, lights, renderer or app integration. It is not a new cycle and has no invented loop.

## Original clock and boundaries

Raw Key.1052 on `Blade flex 01.25.5344 | original tissue` owns Key.1052Action. The emitter requires the original unmasked relative keys and the two original scalar F-curves, checks for no drivers, NLA, curve modifiers, layered actions or scene remapping, and only admits explicitly saved LINEAR segments over this narrow original 25th-season donor clip. Original source frame rate is 30 fps. These are **author-set** knots, not a generic linear blend:

| Original frame | Opening blade | Drying margins |
| ---: | ---: | ---: |
| 9635 | 1 | 0 |
| 9665.599609375 | 1 | 0 |
| 9690.599609375 | 0 | 0 |
| 9822.5 | 0 | 0 |
| 9845.5 | 0 | 1 |

The summer basis has both weights zero. The source then has further drying weights beyond this clip; they were not approximated or appended. Duration is 7.0167 seconds at source 30 fps. The Orchard special donor routing gate is **9669.5 < frame < 9837.5 plus original visibility**. Early full Opening blade and late full Drying margins portions of this donor-only clip fall outside that route; the scene could use separate fallback donors. This animation is **not** evidence that the branch emitted this individual leaf for the whole clip or has these visible phases on specific dates. The original leaf's world rotation, scale, seasonal shaders and branch seating are not exported.

All three exact original shape arrays were hash checked. Morph targets are relative float32 deltas from the original summer basis, with checked endpoint reconstruction error <30 nm/component. The frozen original 343 vertices and 211 source polygons are preserved by identity; glTF displays 424 triangle-fan faces, and the original polygon indices are also included in extras. Blender Z-up source is expressed as glTF Y-up. A glTF time float represents the original knots within 0.00000668 original frame (the original-frame values and weights are also saved in extras). No claims about viewer-specific shading or playback are made.

## Reproduce without Blender

Use Python 3.11+, zstandard, and the [published station verifier](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/57284d50d7e779c05193db08b5ce321f374f8e87/assets/tree-birds/tree/reconstruction/studies/magnolia/orchard-cup-source-review/verify_orchard_station_ledger.py) on the Python import path:

```sh
python emit_rank5344_authored_clock.py EXACT_MAGNOLIA_R10.blend > Orchard-Rank5344-Authored-Donor-Clock.gltf
```

Only the exact original pinned archive is accepted; it is read as serialized data and not modified.

