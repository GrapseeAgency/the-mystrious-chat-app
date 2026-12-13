# Anuxeve · Fieldwork

Open **Anuxeve-Fieldwork.blend** in Blender 4.3.2. The scene opens at frame 211, with the gardener watering the tree. Jump to frame 1 and press Space to play the care cycle. Use F12 for the full Cycles materials.

### Try different care conditions

1. Go to frame 1. In the Outliner, expand **VERGE → 00 Weather and care**. Select **FIELD / Manual overrides**.
2. In Object Properties → Custom Properties, set **Use overrides** to 1. Change the values below. They drive the actual mesh positions and pigment, not a background image.
3. Return **Use overrides** to 0 to restore the story. The controls do not rewrite its keyframes.

| Condition | Controls to try |
| --- | --- |
| Healthy, uncut | Root water 1, Food reserve 1, Days uncut 1, Under leaves 0, Trim strength 0 |
| Low food | Keep the water high and lower Food reserve to 0.1. Compare the growth. |
| Drought | Lower Root water to 0.05. More vulnerable shoots turn straw-coloured and shrink first. |
| Neighbouring green and sparse patches | Restore Root water to 1 and raise Under leaves to 1. The strongest effect is under the old leaf mat. |
| A fresh cut | Set Trim strength to 1. Move Mower X from −6 to 1.6 to sweep the cut edge across the field. |

These are artist-controlled values on a 0–1 scale, except Mower X in metres and the animated breeze phase in radians. **Days uncut** is a fraction of the growth interval. The controls affect grass independently of the human action track. They are not a physical forecast or a real-time game simulation.

### The 428-frame sequence

| Frames | Action |
| --- | --- |
| 1–92 | The grass moves in the breeze. Leaves settle, the soil dries, and a thinner patch emerges under the mat. |
| 93–142 | The gardener pulls the leaf cover into a pile with two rake strokes. The injured grass stays thin. |
| 143–174 | Two handfuls of compost increase the nutrient reserve. Dry grass does not turn green immediately. |
| 175–226 | The gardener walks the verge, tilts a watering can and waters the root flare. The water and damp mulch are separate geometry. |
| 227–307 | Green shoots return. The covered patch recovers later. As the interval without a cut lengthens, taller clumps overtake the short grass. |
| 308–398 | The gardener pushes a mower. The moving cut front leaves shorter shoots behind it. This time-lapse compresses multiple swaths into one visible pass. |
| 399–428 | The short grass starts growing again. |

**Fieldwork.mp4** is a silent Blender Workbench preview with shot headings. It plays every other frame at 12 fps, preserving the duration of the 24 fps animation. The PNGs in **Views/** are independent Cycles renders. The final phone proof temporarily replaces the static trunk with a complete copy of the earlier Magnolia. It is a placement study, not an app screenshot.

### Reuse and audit

Append **VERGE** alone for the editable grass. The previous sod extension remains in place, so there is no exposed vertical front cut. Natural topsoil at the tree and in the stressed patch is intentional. The 89,993 blades retain their permanent root sites while a Geometry Nodes group evaluates water, nutrients, time without mowing, local leaf cover, individual stress response and wind. The two soil volumes are unchanged. The full live field is a studio master, not a phone-optimised mesh.

The human and tools have separate mesh parts and editable transform keys. The leaf mat, compost and spray have native shape keys. **STUDY** is a removable static lower trunk and root flare extracted from the archived Magnolia at frame 596. Hide this collection before adding a different full tree. No source file, script activation, download, or linked model is needed for normal use.

**verification.json** records measurements from a fresh reopen. Height statistics are medians over sampled blade vertices originally above 63 mm, not individual leaf-tip lengths. The source SHA-256 identifies the grass-front master and the earlier Magnolia. The previous models were not overwritten.

### Optional reproduction

Use a fresh folder and the original inputs named below. The source scripts refuse a modified predecessor. Run from the folder containing this README, with Blender 4.3.2, FFmpeg, Python and DejaVu Sans installed.

```sh
blender -b --disable-autoexec /path/to/Anuxeve-Verge-Front.blend --python-exit-code 1 -P Source/cycle.py -- rebuilt /path/to/Magnolia-Portrait.blend
blender -b --disable-autoexec Anuxeve-Fieldwork.blend --python-exit-code 1 -P Source/verify.py -- reopened.json
blender -b --disable-autoexec Anuxeve-Fieldwork.blend --python-exit-code 1 -P Source/motion.py -- frames
python3 Source/encode.py frames Fieldwork-copy.mp4
blender -b --disable-autoexec Anuxeve-Fieldwork.blend --python-exit-code 1 -P Source/renders.py -- stills Fieldwork:1:7:68:01-Verge Fieldwork:85:7:68:02-Leaf-Mat Litter:104:8:78:03-Raking Litter:154:7:73:04-Feeding Care:211:10:93:05-Watering Fieldwork:261:7:68:06-Recovery Fieldwork:304:7:68:07-Wild Fieldwork:355:9:75:08-Mowing Fieldwork:403:7:68:09-Cut
blender -b --disable-autoexec Anuxeve-Fieldwork.blend --python-exit-code 1 -P Source/profile.py -- /path/to/Magnolia-Portrait.blend stills
```
