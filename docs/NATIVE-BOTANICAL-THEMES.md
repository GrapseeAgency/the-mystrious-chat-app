# Native botanical appearance

Autumn remains the default (`glass`). Cherry Blossom (`sakura`) and Silver Birch (`birch`) are native app appearance choices, independent of the conversation wallpaper and tint. The original vectors are drawn locally: cached Compose paths on Android and a decorative SwiftUI canvas on iOS. They do not load external content, accept touches, or add animation. Existing settings and room data do not migrate.

## Botanical references

- [National Park Service: Cherry Blossom Types of Trees](https://www.nps.gov/subjects/cherryblossom/types-of-trees.htm) and [Tidal Basin Loop Trail](https://www.nps.gov/subjects/cherryblossom/tidal-basin-loop-trail.htm): the Yoshino composition uses a spreading branch habit, clustered pale blooms and no competing foliage at peak bloom.
- [Woodland Trust: Silver birch](https://www.woodlandtrust.org.uk/trees-woods-and-wildlife/british-trees/a-z-of-british-trees/silver-birch/): pale bark with dark fissures, lightly drooping twigs and pointed, toothed leaves.
- [USDA Forest Service: Sugar maple](https://research.fs.usda.gov/feis/species-reviews/acesac) and [Forest Products Laboratory species profile](https://www.fpl.fs.usda.gov/documnts/usda/amwood/246smple.pdf): five-lobed autumn leaf silhouettes and branching veins.

The illustration is newly drawn. No site photographs or models are redistributed. A Three.js prototype could inform the art direction, but the [Three.js WebGL renderer](https://threejs.org/docs/pages/WebGLRenderer) depends on a WebGL context and isn't needed for these native appearance layers.

## Release boundary

Do not add Winter Snow until all three existing choices pass a device review. Compare the main tabs, room and thread, composer, sheets, profile, settings, calls and media controls on both platforms; include dark and light system settings, large text, reduced motion and an existing per-room wallpaper. Treat system-owned UI and media shown in its own colors as intentional exceptions. This is a source implementation checkpoint, not an app-wide verification result.
