# Living Maple

Open **Maple-Living.blend** in Blender 4.3.2. Press **F12** for the shaded view. It opens at the red canopy on frame 803. No Python autorun, downloaded textures or simulation cache is required.

- **Maple-Motion.mp4**: nearly eight seconds of native Cycles animation. Watch the crooked upper leader while the leaf canopy opens and falls away. This excerpt runs from the fourth spring into the next spring, not from the beginning of the tree’s life.
- **Maple-Growth.png**: six moments with exactly the same portrait camera. The small left fork on the young tree is still visible through the mature winter branches.
- **Maple-Profile-Guide.png**: the same tree on three portrait canvases, with proposed controls marked separately. **figures/** holds the eight untouched Blender renderings. Both comparison boards also have editable SVG copies with embedded renders.

## Timeline

The scene has 972 frames at 18 fps. This is a compressed art timeline, not a growth forecast. It progresses forward; the final frame does not loop back to a sapling.

| Frame | What to inspect |
|---:|---|
| 1 | Approved day-1800 crown and original first leaves |
| 203, 390, 577 | Successive extensions and radial wood growth |
| 670–780 | Fourth growth flush and summer canopy |
| 794, 803, 815 | Gold, red, then falling leaves |
| 837, 845 | Bare branches, settled litter and winter buds |
| 869, 941 | Copper-green opening leaves and the next summer canopy |

## Editing the tree

This is the previous **Maple.blend** advanced in place and saved as a separate file. Its 2,889 woody axes, 3,678 first leaves, buds, scars, 8,764 extension shoots and 33,933 potential leaf stations carry forward. The source scene remains untouched. The starting crown comes from the [pinned day-1800 continuation](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/cf183ac9dfa7dafa67983e1ce06a2c3799b121d6/assets/tree-birds/tree/continuation).

- **Source woody axes** → **Annual cambium** changes the actual cross sections of the existing trunk and branches. **05 | Annual extensions** separates the opening of new shoots from thickening. The growth curves now ease in and out.
- **09 | Field and cameras** → unhide **Acer | breeze field** in the Outliner. Its four keyed lattice shapes control the main gust, lateral response, delayed crown and leeward tips. The lowest control rows stay fixed. The upper twigs move more than the trunk. The centre of the fluted base may move by a fraction of a millimetre under the smooth lattice interpolation.
- **06 | Leaf stations** deforms with the wood *before* the Geometry Nodes instancer. The petioles pivot locally, while the inherited 19 leaf meshes supply blade flex, curl and edge detail. Edit point attributes such as **bud_break**, **abscission**, **float_days**, **sway** and **amplitude**. The **landing_point_m** destination stays in world-aligned station coordinates rather than travelling with the branch. Detached blades settle, dry and disappear as the next cohort arrives.
- The file keeps the Garden whole-tree camera. Choose that camera and a **1520 × 1180** output for a wide view. The three added orthographic cameras use square pixels at the dimensions in their names. Change the active camera and output dimensions together, not the model scale.

## Framing assumptions

These are proposed **full-profile art studies**, not device captures. The app references at the pinned revision are [MirrorProfile.kt](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/cf183ac9dfa7dafa67983e1ce06a2c3799b121d6/apps/android/app/src/main/java/app/pulse/android/mirror/MirrorProfile.kt#L1170) and [ProfileView.swift](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/cf183ac9dfa7dafa67983e1ce06a2c3799b121d6/apps/ios/Pulse/Features/Profile/ProfileView.swift#L1664). Their existing 168-unit tree area was not changed.

| Camera | Header reserved | Controls reserved |
|---|---:|---:|
| 360 × 640 | 70 px | 90 px |
| 390 × 844 | 86 px | 110 px |
| 430 × 932 | 91 px | 116 px |

The crown top and root anchor are framed between the two bands. The broad peripheral crown intentionally extends beyond the left and right edges. Soil and fallen leaves continue behind the lower band. The profile guide shows a dark backing for controls. Actual text, device insets, interaction and app performance have not been tested.

## Evidence and limits

After reopening with autorun disabled, the scene was evaluated at 35 timeline positions. The mean base-flare diameter grew from 3.45 cm to 28.63 cm, measured across opposite vertices at the first ring, not at breast height. Relative to the corresponding still-air geometry, the maximum sampled motion of the root-ring centre was 0.221 mm. An upper twig tip moved up to 79.7 mm. Frames immediately around each of the five seasonal resets had no generated blade bases more than 10 cm above ground.

At frames 752, 869 and 941, all 88,603 sampled leaf-instance origins coincided with an evaluated bending socket. This tests origin placement, not whether every individual blade stays clear of its neighbours. At six mature poses across the three portrait cameras, the projected root-to-crown height occupied 90.1–91.2% of the art area **between** the bands. The minimum sampled clearance was 26.87 px above the crown and 16.64 px below the root anchor.

See **checks/identity.json** for comparison to the prior saved file; **checks/motion-and-framing.json** for evaluated geometry, leaf mounts, canopy projections and the five seasonal boundaries; **checks/timeline.json** for every excerpt frame; **checks/video.json** and **checks/decoded.json** for playback and decoding checks. The model is an editable authoring scene, not a phone runtime. The breeze and fall are authored animation, not physics. Static geometry measurements are not guarantees against every intersection during flutter or leaf fall.

The movie uses 143 different Blender timeline evaluations at 270 × 584, with a fixed camera throughout. Time moves faster through summer and spring and slows during leaf fall. There is no optical flow, still-image morph, cross-fade or repeated hold frame. The small proof uses two Cycles samples plus OpenImageDenoise; buried scars and the already retired first cohort are hidden only for this clip. The stills use six or eight samples and the full asset. The stored scene uses a higher quality render setting. Noise and fine-detail shimmer can remain in this lightweight movie.

## Reproduce

Use the official Blender 4.3.2 Linux build with CPU Cycles and OpenImageDenoise for images. Verification and animation editing do not need the denoiser. Start in this folder; use empty output folders for a clean render. The optional movie verification needs FFmpeg and ffprobe. To regenerate the boards, run the two plate scripts with Python 3 and rasterize their SVGs in Inkscape using DejaVu fonts.

```sh
blender -b -t 2 --disable-autoexec Maple-Living.blend --python-exit-code 2 -P source/verify.py -- fresh-checks
blender -b -t 3 --disable-autoexec Maple-Living.blend --python-exit-code 2 -P source/render.py -- proof fresh-stills
blender -b -t 3 --disable-autoexec Maple-Living.blend --python-exit-code 2 -P source/render.py -- motion fresh-frames
bash source/encode.sh fresh-frames proof.mp4
python3 source/verify_movie.py fresh-frames proof.mp4 fresh-checks/decoded.json
```

The prior version is needed only for provenance verification or rebuilding the edits, not for viewing, animating or rendering. The expected prior SHA-256 is `b0bdcea359f32a1b29430375089de91786ad6d722ee87d7bc3b809ee9588bded`. Replace the previous-file path below as appropriate. The edit script refuses a different input or an attempt to save over the source.

```sh
blender -b -t 2 --disable-autoexec Maple-Living.blend --python-exit-code 2 -P source/identity.py -- ../previous/Maple.blend fresh-checks
blender -b -t 2 --disable-autoexec ../previous/Maple.blend --python-exit-code 2 -P source/animate.py -- new-copy.blend
```
