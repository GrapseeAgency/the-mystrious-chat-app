# Morrow Ridge: original Profile horizon

Original fictional terrain authored for the Anuxeve Profile sky in Blender 4.3.2. The editable master includes the two mesh collections, modeled scrub volumes, orthographic camera and a cross-light. The distant knuckles, asymmetric saddle, branching erosion cuts and lower tree line are modeled and rendered, not a resized photo, a generated image, map data, or a screenshot. The art does not depict a named mountain, real weather, or astronomy. No outside media was used.

The normal-contrast Classic native scene grades these four transparent masks with its own current civil-time colors. The geometry does not change the clock or existing sun, moon, stars, clouds or swallow trajectories. It does not change profile access, covers, native layout, paid scenes, panning rules, high contrast, reduced motion, or iOS Reduce Transparency. The far cutout/relief comes behind the lower wooded cutout/relief, exactly where the older two horizon shapes were drawn. Relief carries a modest amount of the active neighboring palette color. The same 1152 x 420 PNGs are shipped on both platforms; nothing is downloaded at runtime.

## Reproduce

Run in two separate directories:

    blender -b --python make_morrow_ridge.py -- /absolute/render/output
    python3 finish_morrow_ridge.py /absolute/render/output /absolute/plate/output

Pillow and NumPy preserve/resample the original Blender alpha and extract its light pass. Each silhouette alpha matches the resampled Blender alpha; light masks derive from the corresponding rendered luma. The optional art-only comparison compares horizon shapes against illustrative civil-time swatches. It is not a copy of a native frame or an installed-app screenshot.

For separately approved handset verification, check that elevated contrast and transparency alternatives retain the prior silhouettes, covers still take precedence, and the horizon colors change with time without shifting the existing moon, stars or flight paths. This art source and export review is not device or runtime proof.
