# Maple | Under the bough

Open **Maple-Heritage.blend** in Blender 4.3.2 and press **F12** to see the whole tree in autumn. Go to frame **1** for the familiar young crown. This is a continuation of the [saved main-branch Maple](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/48bee8e8b6a6a9c1e9108cb5971489ad2f66e3ad/assets/tree-birds/tree/archive/2026-12-13/02-portrait-refinements/Maple), not a replacement. The earlier file is not required to open the new one. There are no add-ons, texture downloads, linked scenes, automatic Python scripts or physics caches to load.

## Where to look

- **Maple-In-Context.png** compares the entire crown with the close profile view at the same point in time. The camera turns around the same bent leader. The tree is not stretched into phone proportions.
- **Maple-Year.mp4** shows a spring growth flush, the summer canopy, autumn colour travelling across the crown, leaf release, winter rest and the next spring. It is a seven-second excerpt, not a loop or the complete lifetime. The source animation remains editable across **972 frames**.
- **Profiles/Maple-Reference.png** follows the supplied **752 × 1482** phone interior. **Profiles/Maple-Summer.png** shows the green canopy. Three other studies use 360 × 640, 390 × 844 and 430 × 932 portrait layouts at 2×. Their SVG layouts embed the original Cycles render and the separately authored grass frontage.
- **figures/Maple-Garden.png**, **Maple-Detail.png** and **Maple-Fork.png** show the silhouette, the small seven-lobed leaves and the junction between early wood and later growth. The **Tree-** images contain transparent, unmasked tree renders without controls or grass.

The profile studies put the root at 86.6% of screen width. The canopy extends past the top and sides by design. A cream backing protects the profile labels from busy twigs. A small planting offset seats the roots behind grass from the **Anuxeve Verge Front** asset. These are editable placement studies, not captures of a shipping app or a device performance claim. The full garden view instead uses its own low bed of moss and grass.

## Edit the living tree

The original 2,889 woody axes, 3,678 first-cohort leaf objects, 8,764 extension shoots and 33,933 renewal stations are still in the file. The inherited **Annual cambium** action drives the original wood and a continuous bark mantle that follows 22 of the leader’s axes. The mantle uses narrowing living collars at the forks, not the interior end caps. It adds a fluted flare, rolled scars, grey-green lichen and fine lengthwise relief without flattening the old bend. To compare with the old stem, hide **Cambium | fluted collar** inside **10 | Bole and pendant bough**.

The same collection contains the low pendant limb and three smaller sprays. They open with the third flush and add 64 leaf sites in opposite pairs. Growth tracks drive both the wood and the attachment points. The common breeze field bends the sockets before instancing. Leaves then flex on their own stems. The fifth key on **Acer | breeze field** shapes the uneven mature crown. The other four control the changing wind.

On each of the 19 original variants in **07 | Inherited leaf palette**, adjust **Acer | taper to deep sinuses** to change the spaces between lobes. The petiole base and vein geometry remain available. The **chord_m**, **bud_break** and **abscission** point attributes affect individual leaves, not a uniform canopy fade. Shape keys, curves, materials, station meshes and Geometry Nodes are native Blender data.

| Frame | Moment |
| ---: | --- |
| 1 | Original day-1800 crown |
| 203, 390 | Earlier summers |
| 489–561 | New low extension and its opposite pairs |
| 577, 752 | Spreading branches and fuller summer foliage |
| 796 | Crimson and amber before the main fall |
| 815, 837 | Release and leaf litter |
| 845 | Dormancy |
| 869, 941 | Bud break and renewed summer |

**11 | Under the bough** holds the cameras. Choose A for 1520 × 1152, a B view at the aspect ratio named on the camera, C at 1280 × 856 or D at 940 × 1175. The exact reference view is a shifted copy of B created by the render script. Its height, optical axis and model proportions stay fixed.

## What the checks cover

**checks/identity.json** compares the six inherited object groups between the two saved files. It checks identifiers, day-one matrices, underlying mesh positions and loop indices. It intentionally excludes new layers and edited attributes, modifiers, materials and animation. **checks/motion-and-framing.json** records Blender evaluations of ring growth, seasonal boundaries, blade origins and garden framing. **Profiles/layout-checks.json** records the tree and grass inputs to each composition.

The six groups matched across **18,202** inherited objects. Across 36 sampled timeline positions, the original basal wood measures **3.45 cm** in diameter at frame 1 and **28.63 cm** at frame 796. The fluted outer skin averages **34.75 cm** across at the latter frame. At frames 752, 796, 869 and 941, all **119,570** sampled leaf bases coincided with a station within 0.01 mm. The entire crown fits the garden view at these frames. Some windblown litter extends beyond the composition at frames 837 and 845.

These are sampled geometry checks. They do not certify every in-between collision, falling-leaf trajectory, bird load, continuous surface union or real-world growth rate. The skin is layered over the original axes; it is not a watertight scan. The previous pass’s collision measurements should not be applied to this revision. No app integration, live behaviour or mobile rendering budget is implied.

## Reproduce

The image proofs were rendered with CPU Cycles using the official Blender 4.3.2 build with OpenImageDenoise. The small motion proof uses **126** distinct Blender evaluations at **480 × 364**, encoded at **18 fps**. The chronology slows during release. No still-image interpolation, optical flow or cross-fades were used. For this excerpt and the profile crops only, the retired initial leaves and buried scar collection are omitted in memory. The saved master retains them. Low-sample motion can show fine grain or shimmer.

From this folder, use empty output directories for a fresh render. The motion verifier needs FFmpeg and ffprobe.

```sh
blender -b -t 2 --disable-autoexec Maple-Heritage.blend --python-exit-code 2 -P source/verify.py -- fresh-checks
blender -b -t 3 --disable-autoexec Maple-Heritage.blend --python-exit-code 2 -P source/render.py -- proof fresh-stills
blender -b -t 3 --disable-autoexec Maple-Heritage.blend --python-exit-code 2 -P source/render.py -- profile fresh-stills
blender -b -t 3 --disable-autoexec Maple-Heritage.blend --python-exit-code 2 -P source/render.py -- motion fresh-frames
bash source/encode.sh fresh-frames year.mp4
python3 source/verify_movie.py fresh-frames year.mp4 fresh-checks/decoded.json
```

The delivered profile SVGs are self-contained. To regenerate them from scratch, use `python3 source/layout.py fresh-stills ../Verge-Front/Profiles fresh-layouts` with the four matching Verge Front RGBA plates. Inkscape and Liberation Sans are used for the phone guides. The optional overview SVG links to its adjacent figures and Profiles folders. The overview script uses Inkscape and DejaVu fonts.

For the authoring step alone, supply the exact previous **Maple-Living.blend** identified in **checks/provenance.json**. The script checks its SHA-256 before editing and refuses to save over it.

```sh
blender -b -t 2 --disable-autoexec Maple-Heritage.blend --python-exit-code 2 -P source/identity.py -- ../previous/Maple-Living.blend fresh-checks
blender -b -t 2 --disable-autoexec ../previous/Maple-Living.blend --python-exit-code 2 -P source/refine.py -- new-edit.blend
```
