# Magnolia · Portrait edition

Open **Magnolia-Portrait.blend** in Blender 4.3.2. It starts at frame 492, in bloom. Jump to frame 1 and press Space to watch the whole tree grow from the same planted position. Use Rendered mode or F12 for pigment changes. Solid mode shows the structure, not the animated seasonal colours. No external asset files, add-ons or script permissions are required to use the model.

**Magnolia-Motion.mp4** follows one growing tree through summer, leaf fall, winter, flowering, tepal release and renewed foliage. It compresses frames 1–600 to 229 actual sampled Blender frames at 24 fps (9.54 s). The fixed camera does not pan or zoom. This low-resolution Cycles playblast uses normal-based lighting and lower subdivisions to make the motion legible without spending full studio render time on every frame. There is no image tweening, still-frame fade or simulation of camera motion. The PNGs in **renders/** are the full-material Cycles proofs; they use the file’s studio lighting and OpenImageDenoise.

## Timeline and editing

| Frames | What to look for |
| --- | --- |
| 1, 31, 71 | The 54 cm sapling at age 2, then ages 5 and 9. |
| 111, 151, 191, 231 | Ages 13, 17, 21 and 25. The scaffold fills out, twigs spread and the trunk thickens. |
| 338, 399 | Leaf fall, then dormant wood with closed buds. |
| 471, 492, 512 | Bud break, open cups and falling tepals. |
| 551, 596 | New blades unfurl, then the canopy fills in. |
| 704, 714, 764 | The next autumn, leaf release and winter. |
| 857, 915, 961 | Return of bloom, new leaf growth and the second full summer canopy. |

Frames 1–231 compare summer growth at ten frames per year. The mature tree then follows a seasonal calendar at one frame per day. The timings are art controls, not a forecast for a specific climate.

- **Scene 01** is the editable specimen. Its 1,016 named woody axes retain the previous hierarchy and yearly shape keys. The new leader grows through a gently curved trunk. The first scaffold starts at 1.90 m instead of 0.39 m and the highest woody tip reaches 9.38 m instead of 5.44 m. The change comes from reshaping and lifting the actual axes and reseating their organ sites, not from vertically stretching the scene, leaves or flowers.
- **Scene 02** preserves the earlier spring checkpoint. **Scene 03** contains the shared leaf, bud, cup and tepal meshes. Template edits propagate to instances. Branch edits alone do not move the matching keyed point carriers. Use the text block **Station index • JSON** to locate the matching leaf and flowering sites before changing branch lengths.
- In Scene 01, look for **Leaf • living calendar**, **Flower • before leaves**, **Bud • winter casing** and **Falling tepals • spring**. Their Geometry Nodes and mesh attributes govern emergence dates, scale, wind, release paths and landing. Leaves roll open and dry; the petals on the cups soften open before foliage returns. Selected sites trace visible falling arcs. The remaining organs taper away on their own schedules. This is authored motion, not a collision or wind simulation of every organ.

## Three portrait cameras

In the Outliner, select the camera named **Anuxeve • [width] × [height]** and press Ctrl + Numpad 0. Match the output width and height to that camera, or use a whole multiple of both. The default 780 × 1688 output is twice 390 × 844. Keep pixels square. All three cameras use the same angle and a uniform orthographic scale for each viewport.

| View | Assumed top / bottom reserves | Side target |
| --- | --- | --- |
| 360 × 640 | 62 / 84 | 16 |
| 390 × 844 | 81 / 108 | 17 |
| 430 × 932 | 89 / 118 | 19 |

**Magnolia-Phone-Proof.jpg** places each frame-492 PNG at its actual pixel size and marks the hypothetical control areas in green. These are full-profile art studies, not device screenshots, app changes or measurements of shipped UI. The existing 168-high profile card is not the framing target. **camera-fit.json** records the design envelope, while **verification.json** measures the reopened Blender geometry at sampled poses. The latter includes falling tissue and root pieces below the ground surface, but not shadows or studio scenery. It is not an all-frame collision or device-performance test.

## Provenance and reproduction

This edit starts from the exact prior **Magnolia.blend** (SHA-256 26bf242552e8f153dc3dd2be57d1bf872351c1cf4e8871b26eda33d6d7fe90bd). It continues GrapseeAgency/the-mystrious-chat-app, revision cf183ac9dfa7dafa67983e1ce06a2c3799b121d6, magnolia/lifecycle V67 and the inherited native spring checkpoint. No app files or GitHub content are changed. The prior native file is preserved separately; you do not need it to open the portrait edition.

Optional commands from this folder with Blender 4.3.2 and FFmpeg available:

```sh
blender -b --disable-autoexec Magnolia-Portrait.blend --python-exit-code 1 -P source/verify.py
blender -b --disable-autoexec Magnolia-Portrait.blend --python-exit-code 1 -P source/photos.py -- renders 12 100 492:390 492:360 492:430 596:390 704:390 764:390 512:390 111:390 961:390
blender -b --disable-autoexec Magnolia-Portrait.blend --python-exit-code 1 -P source/motion.py -- frames
ffmpeg -framerate 24 -i frames/frame-%04d.png -c:v libx264 -crf 15 -pix_fmt yuv420p -movflags +faststart Magnolia-Motion.mp4
```

The frame-to-timeline mapping is **source/times.json**. To recreate the two presentation sheets, run `node source/proof.mjs` and `node source/seasons.mjs` with ImageMagick installed. To reproduce the structural edits from the previous version, use a fresh output folder: `blender -b --disable-autoexec /path/to/Magnolia.blend --python-exit-code 1 -P source/continue.py -- rebuilt`.

### Reopened-file measurements

Across 29 sampled timeline poses, all three views cleared the illustrated reserves. At frame 492 the projected tree occupied 73.08%, 70.82% and 70.62% of the full screen height for the short, narrow and tall profiles respectively. The smallest sampled gap to a reserved band, including released tissue and the underground root pieces, was 6.27, 16.68 and 19.66 pixels respectively. No camera motion is used to keep the tree inside the frame.

The reopened file grew from 8 visible leaf instances at frame 1 to 22,759 at frames 231, 596 and 961. Frames 399 and 764 each retained 1,796 winter buds without leaves. Frames 492 and 857 each showed 1,776 open or opening cup instances. In **verification.json**, “Falling” counts the separated tepal instances, including those settling. At frame 512 there were 497. The 24 annual control cages, mature summer leaf anchors and winter bud anchors all measured under 0.01 mm from their named support centerlines. Those precision checks concern the original control geometry before smoothing, not visual seams between all final mesh surfaces.
