# Japanese maple | Summer wood

Open **Maple-Summer-Wood.blend** in Blender 4.3.2. Watch **704–768** through camera **F**. A leader rises, its leaves open, the tip slows and smaller side shoots begin to spread. For a true size comparison, use **A** instead: the framing stays fixed from the first fork into old wood.

The starting file was [The turning edge, on main](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/2e162a54bc3330a9ad9715634eeebb4b3f2eb4b8/assets/tree-birds/tree/archive/2026-12-13/09-seasonal-detail/Maple). The same tree, root, garden and portrait cameras remain. All 45 input files matched the pinned Git tree and the original files are unchanged. The new master is self-contained. It does not need script auto-execution, an add-on, external textures or a simulation cache.

## See the differences

- **Maple-Comparison.png** pairs three original renders from the previous edit with the same frames here. Look at the base of the long young shoot, the lower fork, and the space between the trunk and the hanging autumn branches. **F** retains its original camera motion.
- **Maple-Fixed-Scale.png** uses the same **A** camera, rotation, position and 7.94 m field for all six ages. Frame **1801** includes the retained individual leaf objects. These six views were rendered from the complete scene, without unloading any objects.
- **Maple-Summer-Wood.png** follows the growing tree through summer, autumn, release, bare wood and a fresh canopy. The close views in **proof/** use **C** for the leaf fans and **D** for the fork.
- **Maple-Summer-Wood.mp4** samples 96 individually rendered Blender Cycles frames over 5.33 seconds. The camera follows the tree, spending a little longer on the young leader. The film cuts between years; it is not all 2,772 frames. No image morphs or generated in-between frames were used.
- **Maple-Profile-Wood.png** shows four native placements in the inherited 390 × 844 layout. The portrait camera looks into the growing tree from the side, intentionally cropping the mature canopy. This is a placement study, not a live app or device screenshot.

## Wood below the leaves

Instead of scaling the tree up, each working branch now carries a record of the leaves above it. For each of ten growing seasons the script accumulates the squared chords of the active young blades, passes their demand down the saved parent tree and smooths the response across successive years. Under a new fork the supporting branch gains wood. A branch across the tree does not gain the same increment just because its neighbour did. The original annual growth takes over as the tree matures.

| Frame | Earlier inner ring | New inner ring | First low branch | New laterals visible |
|---:|---:|---:|---:|---:|
| 1 | 5.05 mm | 5.05 mm | 2.95 mm | 0 |
| 365 | 10.49 mm | 18.80 mm | 10.98 mm | 4 |
| 760 | 17.62 mm | 35.66 mm | 23.29 mm | 22 |
| 1260 | 31.41 mm | 75.61 mm | 42.76 mm | 180 |
| 1620 | 54.60 mm | 121.18 mm | 55.87 mm | 492 |
| 1801 | 65.19 mm | 132.91 mm | 58.98 mm | 492 |
| 2596 | 286.26 mm | 286.27 mm | 83.19 mm | 492 |

The two ring columns compare the same base of the same woody mesh within the later bark. At **2596** the outer mantle measures about **370.66 mm**. The dimensions are model-space measurements. These are authored stages, not measured cultivar ages or a biological growth-rate prediction.

## What to edit

- **Source woody axes** and collections **10** and **13**: look for **Wood under a living crown**. There are 932 new keyed channels, including the outer bark and three older arms. The embedded **Summer wood · recorded demand** is the underlying per-branch record. The effect is baked into editable curves; editing a blade later does not recompute its parent's growth.
- **15** and **17**: 349 of the inherited long shoots now accelerate and settle with their own paired leaf sockets. An additional 492 small lateral shoots emerge at old node positions. Their 3,214 blade stations open in opposed pairs. **Summer wood · shoot ledger** maps each new pair back to its shoot, ring and parent. The earlier shoots, buds, blade variants and leaf records were not replaced.
- **13**: the common lattice has three more shape channels for the young leader, the opening under the fork and the layered mature crown. The branch wood, buds and blades share that deformation. Young twigs stay copper longer than the older bark; the sheltered fans turn later.
- **Summer wood · short-lived spurs** records eight low, downward groups. After their final leaf season their 28 fine internodes drop into the litter instead of leaving permanent spikes across the trunk. Try **2090–2102** or **2449–2487** near the base. Their old wood is still editable in the file. Other branches are not removed to make the crown appear fuller.

The species' opposite, lobed leaves and spreading, layered growth are informed by [NC State Extension](https://plants.ces.ncsu.edu/plants/acer-palmatum/) and [Purdue Arboretum](https://www.arboretum.purdue.edu/explorer/plants/23/). The seasonal timing and twig release are artistic choices. There are no live weather, care or user-activity controls in this study.

## Verification

- **checks/provenance.json** lists the pinned Git blobs and SHA-256 digests of the two Blender files. **checks/identity.json** compares 19,100 inherited mesh objects at a fresh opening of frame 1: names, source and parent IDs, basis coordinates, vertex indices and world matrices. It also compares the three profile registrations and camera F's transform and focus tracks. Inherited shape animation, point data and material changes are not part of that equality test.
- **checks/growth.json** measures 57 saved poses. All 22,230 sampled blade origins from the original young leaf field landed within 0.01 mm of their moving sockets. In 29 poses the new laterals supplied 6,049 branch checks and 38,862 socket-to-ring checks. The largest sample distances were below 0.007 mm beyond a parent's mean radius and 0.014 mm to a lateral ring centre. The 29,046 tested, unreleased new blade bases matched a socket within 0.01 mm. Released leaves are measured separately so drift during autumn is not mistaken for a broken link.
- **checks/forks.json** measures 22,733 inherited joins against their bent parent centrelines. No tested gap exceeded the combined mean radii. Chord distances in **growth.json** can look much larger on curved wood. Neither measurement guarantees a watertight mesh or continuous collision detection. **checks/spent.json** records the eight low groups before, during and after their final descent, and confirms no dependent later wood was disconnected.
- **checks/comparison.json**, **fixed.json** and **movie.json** identify the old and new stills, the locked garden camera and the native source frame times of the film. **checks/profile.json** preserves the grass and layout masks. In **checks/labels.json** six sampled UI regions remain identical across the four placements. This does not assess every screen size or mobile performance.

For the tracking, detail and profile studies the render script temporarily releases the tiny scar collection and an earlier leaf cohort that is not open in those selected shots. Both are retained in the master and in the fixed garden views. The short film uses reduced samples and denoising: fine twigs can shimmer. See the native stills and the editable timeline for detail.

## Reproduce

Use the official Blender 4.3.2 build with OpenImageDenoise, plus Python 3, FFmpeg and Inkscape. Run in a copy of this directory. Set `PREVIOUS` to the pinned **09-seasonal-detail/Maple** folder and `PROFILE` to **07-species-realism/Maple/Profiles/Maple-390x844.svg** at the same commit. The first command is optional: it authors a separate file and refuses to overwrite anything. Run identity in its own fresh process; hidden objects can retain different world matrices after scrubbing. For fresh renders, start with empty **proof/** and **frames/** folders. The render scripts skip files already present so work can resume.

```sh
blender -b -t 2 --disable-autoexec "$PREVIOUS/Maple-Turning-Edge.blend" --python-exit-code 2 -P source/summer_wood.py -- fresh.blend
blender -b -t 2 --disable-autoexec Maple-Summer-Wood.blend --python-exit-code 2 -P source/identity.py -- "$PREVIOUS/Maple-Turning-Edge.blend" checks
for step in verify spent forks; do
  blender -b -t 2 --disable-autoexec Maple-Summer-Wood.blend --python-exit-code 2 -P source/$step.py -- checks
done
for mode in photos fixed; do
  blender -b -t 3 --disable-autoexec Maple-Summer-Wood.blend --python-exit-code 2 -P source/render.py -- "$mode" proof
done
python3 source/board.py
python3 source/compare.py "$PREVIOUS"
python3 source/fixed.py
blender -b -t 3 --disable-autoexec Maple-Summer-Wood.blend --python-exit-code 2 -P source/portrait.py -- proof
python3 source/profile_plate.py "$PROFILE"
python3 source/labels.py proof checks/labels.json
blender -b -t 5 --disable-autoexec Maple-Summer-Wood.blend --python-exit-code 2 -P source/render.py -- film frames
bash source/encode.sh frames study.mp4
python3 source/verify_movie.py frames study.mp4 checks/movie.json
```

