# Maple | In the clearing

Open **Maple-Clearing.blend** in Blender 4.3.2. **F12** renders the full autumn crown. **Frame 1** shows the original young tree. The file continues the [Maple-Heritage scene on main](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/a1aeabaf81e05645d8fa3157839e8dd11fdf00db/assets/tree-birds/tree/archive/2026-12-13/05-natural-profile/Maple). You do not need that scene, external textures, add-ons, automatic scripts or a simulation cache to open this edit.

## What to look for

- **Maple-In-Context.png** puts the open garden beside the supplied profile shape at the same point in autumn. The tree does not stretch. The profile camera turns around the trunk and crops into the branches.
- **Maple-Year.mp4** starts with spring extension, slows near autumn colour and leaf release, passes through dormancy and ends with a new crown. This six-second excerpt is not a loop. The native timeline still spans **972 frames**.
- **Maple-Profile.mp4** shows the foliage turning in the approved 390 × 844 layout for two seconds. The camera, grass and labels hold still. Blender evaluates 48 native poses, 0.75 of an authored frame apart, so the branch movement plays at the original speed.
- **figures/Maple-Keys.png** looks between two branches at the little paired wings beneath the leaves. The camera focuses on this actual twig, with the rest of the tree present. **Maple-Fork.png** shows the lower wood. **Maple-Detail.png** looks into the autumn foliage.
- **Profiles/Maple-Reference.png** follows the supplied **752 × 1482** interior. The exact same grass plates, contact offset, panel masks, labels and camera registration as the previous edit are used. Three other autumn profiles correspond to 360 × 640, 390 × 844 and 430 × 932 at 2×. A green summer study is included. These are layout studies, not screenshots of a deployed app.

## Inside the tree

Two low arms follow the actual growth axes of the young tree. One reaches out to the left, while the other bends away behind the trunk. A third continuous outer sleeve follows the upper leader. Their radii change with the original cambium track. The older bark has raised shoulders, grey and warm brown patches, green lichen and short pale marks across the grain. The same forks remain in place when the leaves fall.

In **13 | Scaffold**, five finer shoots open on existing axes in the third flush. Their **332 new mounts** are in opposite pairs. Small paired fruits are mesh, including a stalk, nutlets and papery wings. Their seasonal track grows and contracts them. It does not simulate seed flight. The original 19 blade variants keep their existing shape keys. Two more controls adjust the irregular teeth, taper and curl. **palmate_ray** stores the secondary-vein coordinates on the blade, so this detail follows it in motion.

The new **higher resolution sway** lattice refines the original cubic field from 6 × 6 × 12 to 11 × 11 × 23. The five inherited channels are still there. **06** shapes the asymmetric mature crown. **07** and **08** carry a gust across the outer fans and a delayed return. The older field is retained as a hidden reference. All attachment points move before instancing, and falling leaves roll away from the moving branch and settle at fixed destinations. The floor in **14 | Clearing** belongs to the garden camera only. The phone presentations use the separately approved Anuxeve Verge Front grass.

The broad habit, deeply cut toothed lobes, paired wings, variation in twig colour and grey-green bark were informed by the [International Dendrology Society account](https://www.treesandshrubsonline.org/articles/acer/acer-palmatum/), [Royal Botanic Gardens Victoria](https://hortflora.rbg.vic.gov.au/taxon/ad9c508e-5340-11e7-b82b-005056b0018f) and [Yale Nature Walk](https://naturewalk.yale.edu/trees/aceraceae/acer-palmatum/japanese-maple-42). This is an authored garden study of Acer palmatum, not a scan or a claim to replicate a particular cultivar.

## Useful frames and cameras

| Frame | What changes |
| ---: | --- |
| 1, 203, 390 | Young day-1800 crown and the first two extensions |
| 489–557 | Smaller fans grow from the older wood |
| 579, 756 | Paired fruit and summer foliage |
| 792, 796 | Close branch detail and full autumn colour |
| 813, 837 | Release, flutter and litter |
| 845, 869, 941 | Bare structure, renewed leaves and summer |

Use A at 1520 × 1152 for the garden, B at the named portrait ratio, C at 1280 × 856 for the autumn spray, D at 940 × 1175 for the fork and E at 1104 × 828 for close focus at frame 792. The exact 752 × 1482 reference camera is a shifted copy of B made by the render script. The **Tree-** images are unmasked transparent renders. Each profile SVG contains those pixels and the grass; its labels and paper masks are editable.

## Verification

The starting commit, Git blob and source and output hashes are in **checks/provenance.json**. **checks/identity.json** compares object IDs, parents, day-one matrices, base mesh coordinates, loop indices and B-camera optics. It intentionally excludes edited animation, modifiers, point attributes and shaders. **checks/motion-and-framing.json** records the evaluated wood, blade attachment and garden-camera readings. **Profiles/layout-checks.json** records the input hashes and root placement for all five compositions.

Across **18,224 inherited objects** and all three B cameras the identity checks matched. In each of the five legacy SVG layouts the only bytes changed were in the embedded tree image. Both grass layers and every interface instruction matched the previous archive. The test in **checks/registration.json** excludes only the new tree image before comparing the SVGs.

The geometry review sampled **49 positions**. The existing wood measures **3.45 cm** across at the root in frame 1 and **28.63 cm** at frame 796. The new outer bark averages **37.07 cm** across the root at the latter frame. At 752, 796, 869 and 941 the crown and wood kept at least **80.0 pixels** inside the 1520 × 1152 view. Each of the **120,870 sampled live blade bases** lay within **0.01 mm** of a mounting point. Over frames 772–812, the largest measured separation between sampled positions of one top shoot was **75.8 mm**, compared with **40.5 mm** at a terminal fan and at most **0.092 mm** of centre offset at the root. These figures are in model units, not a biological growth forecast.

A separate check on the moving **390 × 844** proof took lossless pixel hashes over the system strip, avatar centre, name, tabs, profile text and home indicator. Each of these six rectangles had **one** pixel hash across all 48 presentations before compression. See **checks/label-stability.json** for exact coordinates. This does not measure contrast, adaptive text sizes or touch targets.

These checks are sampled, not a swept collision test. The bark follows and overlaps the original axes; it is not a single watertight union. Litter may leave the garden framing. The profile intentionally crops the upper crown and sides. Growth and seasons are artist-compressed, not calibrated to a site, age or climate. No phone runtime, performance or app integration is implied.

## Reproduce

The full-size stills use CPU Cycles in the official Blender 4.3.2 build with OpenImageDenoise. The 548 × 416 motion excerpt uses 144 distinct render evaluations at 24 fps. Its time map changes speed, with no interpolated images, cross-fades or repeated holds. The low sample count can leave some grain and shimmer in fine twigs. For these proofs, the buried scar collection is unloaded in memory only. Frame 1 keeps all 3,678 initial leaves; later renders unload the retired leaves too. Those objects stay in the master.

Use empty output folders to regenerate. The motion encoder and decoder need FFmpeg and ffprobe.

```sh
blender -b -t 2 --disable-autoexec Maple-Clearing.blend --python-exit-code 2 -P source/verify.py -- fresh-checks
blender -b -t 3 --disable-autoexec Maple-Clearing.blend --python-exit-code 2 -P source/render.py -- young fresh-stills
blender -b -t 3 --disable-autoexec Maple-Clearing.blend --python-exit-code 2 -P source/render.py -- proof fresh-stills
blender -b -t 3 --disable-autoexec Maple-Clearing.blend --python-exit-code 2 -P source/render.py -- profile fresh-stills
blender -b -t 4 --disable-autoexec Maple-Clearing.blend --python-exit-code 2 -P source/render.py -- motion fresh-frames
bash source/encode.sh fresh-frames year.mp4
python3 source/verify_movie.py fresh-frames year.mp4 fresh-checks/decoded.json
blender -b -t 3 --disable-autoexec Maple-Clearing.blend --python-exit-code 2 -P source/render.py -- portrait_motion raw-phone
python3 source/portrait_motion.py Profiles/Maple-390x844.svg raw-phone layout-frames
python3 source/verify_labels.py layout-frames fresh-checks/label-stability.json
bash source/encode.sh layout-frames phone.mp4 48
python3 source/verify_movie.py layout-frames phone.mp4 fresh-checks/portrait-decoded.json
```

The delivered SVGs require no linked assets except the overview, which references adjacent figures and Profiles. To recreate the phone studies use Inkscape, Liberation Sans and the four prior **Verge Front** plates: `python3 source/layout.py fresh-stills ../Verge-Front/Profiles fresh-layouts`. The overview script reads its own parent directory's figures and Profiles folders and uses DejaVu fonts.

To repeat the original authoring and comparison, supply the exact earlier **Maple-Heritage.blend**. The script checks its SHA-256 and will not overwrite it.

```sh
blender -b -t 2 --disable-autoexec ../previous/Maple-Heritage.blend --python-exit-code 2 -P source/grove.py -- new-edit.blend
blender -b -t 2 --disable-autoexec Maple-Clearing.blend --python-exit-code 2 -P source/identity.py -- ../previous/Maple-Heritage.blend fresh-checks
python3 source/registration.py ../previous/Profiles Profiles fresh-checks/registration.json
```
