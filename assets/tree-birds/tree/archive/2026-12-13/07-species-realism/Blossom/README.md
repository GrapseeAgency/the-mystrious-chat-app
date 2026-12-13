# Blossom | Yoshino in the wind

Open **Yoshino-Wind-in-the-Branches.blend** in Blender 4.3.2. The file opens in full bloom at frame 440. It includes the wood, organs, growth animation, wind controls, cameras, lights and a removable studio meadow. No scripts or external libraries are needed to view, play or edit the tree.

## How to see the work

1. **F12** renders the active whole-tree camera. For the moving view, choose **Yoshino | growing leader** as the scene camera. The root stays planted as this camera pulls back, then the camera holds.
2. **Shift + Left Arrow** returns to frame 1. Press **Space** to play. The timeline spans 760 frames at 24 fps. On a slower workstation the viewport may play below real time. Use **Yoshino-Motion.mp4** to see the time-lapse without waiting for viewport evaluation.
3. **Studies/** contains full-tree and close-lens Cycles renders. The spring and summer studies now use the same materials as the wide view, including petal shading and secondary leaf veins.
4. **Portraits/** shows the planting in the supplied profile layout, not a live application. The three original portrait cameras keep the upper crown intentionally offscreen and the planting on the right. The renders use the approved separate grass-covered Verge instead of the studio field. Each layout is rendered at 2× its nominal dimensions. The profile text is illustrative.

## Timeline

| Native frame | What to look for |
| ---: | --- |
| 1 / 37 / 111 | A grafted whip extends, forks and carries its first leaf fans. |
| 195 / 222 / 373 | Blossom opens on the young wood. Outer sprays extend and fill out. |
| 385 / 409 / 440 | Mature winter wood, swelling buds and a full canopy of pale blossoms. |
| 461 / 481 / 514 | Loose petals drift below the branches as green leaves unfold. |
| 557 / 580 / 598 | The leaves yellow, release at different times and settle. |
| 625 / 645 / 681 | The bare frame and closed buds lead into the next full bloom. |
| 703 / 727 / 760 | A second petal fall gives way to a green canopy. |

The film samples every third native frame from 1 through 760. Its 254 Cycles frames play at 20 fps, 380 × 456, for 12.7 seconds. It is a compact, accelerated viewing proof, not a full-resolution export of the 24 fps timeline. No still-image dissolves, invented frames or motion interpolation are used. Small twigs and petals are softer here than in full renders.

## What changed in this pass

The central leader now carries more wood below its forks. The original upper shoulders were thicker than the stem supporting them. Their first rings now taper where they meet the leader. Immature rings travel together at the current growing tip instead of spreading to their separate adult widths. The crown opens out to the sides and the older trunk bends gently back towards the light.

The surface keeps the earlier cherry-bark markings. Fine ridges, irregular grooves and small lichen patches break up the smooth coating. Open petal edges are rounded and shaded from their pink throat toward the margin. Detached petals have their own matching colour coordinates.

One lattice deforms the wood and all organ stations. The growing shoulders lean with the main breeze while the outer sprays bend and recover later. A separate seasonal pose weighs down the canopy when the leaves fill out and lets it lift as they fall. Shoots on different sides of the tree open at slightly different times. Release time and time in the air vary separately.

## Editing

- **01 Woody organs** retains the 1,503 source member IDs and growth-key layout. The trunk and its eight main arms have reshaped ring profiles. Smaller native members retain their original keyed positions before deformation.
- **02–05** and **07** are the earlier carriers for buds, flowers, leaves and falling material. The lattice must remain before the instancing modifiers. **06** contains the 12 lateral fans and their 966 axes. Their per-object axis tables retain parent stations and extension times. **08** holds the roots.
- **09 | Shared crown and wind controls** contains the hidden lattice **Wind | prevailing breeze and crown habit**. Reveal it in the Outliner and select its data properties. Key 01 controls the resting form, keys 02–05 carry the different wind components, and key 06 carries seasonal weight. Use the Graph Editor to adjust their animation curves. The controls are ordinary Blender shape keys, not scripted drivers.
- **80** is the studio field and background. Exclude this collection from renders and enable Film → Transparent for a cutout. The grass used in the portrait studies is separate. **81** contains cameras and lights. **90** holds the editable source organ templates. Leave the template collection itself hidden in final renders.
- The organ stations are authored rather than dynamically grafted to arbitrary edits. If changing the structure of an individual branch, edit the corresponding stations as well. The shared wind rig moves both together.

## Saved-file checks

The saved tree retains the original 6,286 wood key names and the same 455,898 vertex slots across those keys. The 1,494 smaller members matched byte-for-byte in their keyed coordinates. Across 896 original trunk and main-arm rings, the largest change in a ring centre before smoothing and wind was 0.00016 mm. All three profile camera settings matched the previous file.
 
Across 20 sampled mature frames, the evaluated surfaces intersected in 160 of 160 main-arm checks and 240 of 240 outer-fan checks. The western tip moved by as much as 294.9 mm between these sampled poses. The full growth and seasonal readback includes 28,981 checks of smaller fan-axis attachments. Their maximum measured ring-centre difference after bending was 0.103 mm.
 
At frame 440 the scene evaluated 71,867 flowers across 24,310 clusters. Summer frame 514 evaluated 44,493 leaf instances. At frame 625 neither open blossoms nor leaves were present. The next bloom and green canopy returned to their earlier counts at frames 681 and 760.

**Readback.json** records the saved-project comparison, measured fork contacts, fan centres, season counts and frame bounds. **Motion-readback.json** records the decoded movie. **Frame-check.json** records measured differences between successive decoded frames and a check for the studio edge during the camera pullback. These measurements are not a guarantee of fluidity. The SHA-256 manifest covers the files in this folder.

These are sample-based checks. A parent-surface intersection or embedded tip is not proof of a single welded mesh, and a ring-centre test is not a full collision test. Counts include hidden or overlapping instances. The lattice bends organ origins with their supporting wood, while individual instanced blades and flowers keep their own local shape. The accelerated calendar and wind are authored motion, not a prediction for a particular climate. The project does not change any app or claim a live-device check.

## Provenance and optional reproduction

This continues **assets/tree-birds/tree/archive/2026-12-13/05-natural-profile/Blossom** at main revision **a1aeabaf81e05645d8fa3157839e8dd11fdf00db**. It starts from that archive’s **Yoshino-Botanical-Closeup.blend**, SHA-256 **004b1c07ce57e13ad6dd2749d70b097470d181b39cbac68bb4bce317fc3473fe**. That file is the near-lens version of **Yoshino-Under-the-Eaves.blend**, SHA-256 **825fe002978782420addd59d5aa50546b7ecb2d52089aa5a60ebe9c6ac8b6696**. The profile script uses the unchanged foreground from **04-grass-front/Anuxeve-Verge-Front.blend**, SHA-256 **741ae7d4d8f336740bfbd1ce8442fc59bf507e190b59c1630452d63d73ac9476**.

Use a fresh output directory. The earlier master and the Verge are needed only to reproduce their respective derivation steps. The optional profile editor command assembles a standalone native 390 × 844 study, with the example lettering converted to outlines and the grass appended locally. The optional native portrait includes one extra layer named **Reading light**. This feathered paper backing sits behind the text to keep falling leaves out of the reading area during animation. Hide the layer to compare with the unobstructed renders in Portraits/. The original foreground and tree files are not overwritten. Use Blender 4.3.2 with CPU OpenImageDenoise, FFmpeg and Python with NumPy. For profile reproduction supply a local folder with DMSans_400Regular.ttf and DMSans_700Bold.ttf.

    blender -b Yoshino-Botanical-Closeup.blend --disable-autoexec -t 3 --python-exit-code 7 -P Source/continue.py -- Before-tracking-trim.blend
    blender -b Before-tracking-trim.blend --disable-autoexec -t 3 --python-exit-code 7 -P Source/framing.py -- Yoshino-Wind-in-the-Branches.blend
    blender -b Yoshino-Wind-in-the-Branches.blend --disable-autoexec -t 4 --python-exit-code 7 -P Source/audit.py -- Yoshino-Botanical-Closeup.blend Readback.json
    blender -b Yoshino-Wind-in-the-Branches.blend --disable-autoexec -t 4 --python-exit-code 7 -P Source/stills.py -- Studies
    blender -b Yoshino-Wind-in-the-Branches.blend --disable-autoexec -t 4 --python-exit-code 7 -P Source/profile.py -- Anuxeve-Verge-Front.blend /path/to/dm-sans Portraits
    blender -b Yoshino-Wind-in-the-Branches.blend --disable-autoexec -t 4 --python-exit-code 7 -P Source/profile.py -- Anuxeve-Verge-Front.blend /path/to/dm-sans In-Profile editor
    blender -b In-Profile/Yoshino-Wind-Profile.blend --disable-autoexec -t 4 --python-exit-code 7 -P Source/portrait_check.py -- In-Profile
    blender -b Yoshino-Wind-in-the-Branches.blend --disable-autoexec -t 4 --python-exit-code 7 -P Source/motion.py -- frames
    ffmpeg -framerate 20 -i frames/%04d.png -vf setsar=1 -c:v libx264 -crf 14 -pix_fmt yuv420p -threads 2 -movflags +faststart Yoshino-Motion.mp4
    python Source/decode.py Yoshino-Motion.mp4 Motion-readback.json frames
    python Source/framecheck.py Yoshino-Motion.mp4 Frame-check.json

The still and motion scripts can render independently from the delivered native file. Use an empty frames folder for a new movie, as the script intentionally resumes an interrupted sequence. File bytes can vary across saves or Blender builds.
