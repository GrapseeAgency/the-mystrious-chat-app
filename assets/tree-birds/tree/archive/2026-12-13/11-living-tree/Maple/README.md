# Japanese maple | Keys in the wind

The small flowers under a Japanese maple’s leaves are easy to miss. Open **Maple-Keys-in-the-Wind.blend** in Blender 4.3.2, select camera **O**, and move the playhead from **2478** to **2486**. Stay with that stem at **2500**, **2561** and **2615**. The flowers have given way to winged fruit, then to an empty spray of slender stalks. At **2666** a fresh cluster opens.

This edit continues [Summer wood on main](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/22c6ef53c25bd2e09839965d70ef2c9fefe1e512/assets/tree-birds/tree/archive/2026-12-13/10-growth-continuity/Maple). The original folder stays intact. All 65 inputs were checked against the pinned revision. The new, editable master has 2,772 frames and no external asset, add-on, script execution or simulation-cache requirement.

## Direct visual checks

- **Maple-Keys-in-the-Wind.png** follows the slender seedling, its spreading branches and the return of leaves after winter. **Maple-Fixed-Scale.png** shows six ages at one unchanging scale in the same clearing. In this view, the seedling just clears the grass.
- **Maple-Comparison.png** compares three matched exposures against the original files. At frame **2592** look along the bottom of the close-up. The horizontal shoots under the leaves were already in the earlier scene. The same wood now curves up toward light and carries small leaf fans. The new stills are in **proof/** alongside unmodified copies of the earlier renders.
- **Maple-Flower-Study.png** follows a single flowering stem. **H**, **I**, **J** and **K** are four independent moving close views of the old fruit sites. **L** through **P** look around site 07 from different directions. **Q** follows a single wing between frames 2602 and 2619. **C** still looks under the leaves, **D** at the lower fork, and **F** follows the tree as it grows.
- **Maple-Keys-in-the-Wind.mp4** is a sampled 5.33-second study at 18 fps. It cuts between growing seasons, follows one small cluster, then one of its seeds, and comes back out to the garden. All 96 frames are direct Cycles renders. **Maple-One-Wing.png** shows four of those original frames at native size. This is not the entire 154-second master.
- **Maple-Profile-Keys.png** keeps the inherited 390 × 844 grass and UI template. This side view is intentionally cropped through the older tree; it is a Blender placement study, not a running app or device screenshot.

## Development in the same wood

The same basal ring measures 5.05 mm across the seedling, 35.67 mm at frame 760, 75.62 mm at 1260 and 286.31 mm beneath the mature bark at 2596. The outer collar is then 370.71 mm across. These are mesh dimensions, not estimates of a cultivar’s growth rate. The young shoot leans into a gap and alters its heading as the crown spreads. Changes in light around neighboring branches affect the pitch, opening, exposure and release of the leaves. The leaf plates relax from cupped tissue and start to curl again in autumn. The oldest bark carries fine pale flecks tied to the moving wood.

The straight branch under camera C is the source axis **4573d88e6921806c6e4a13e6**. It first extends in frame 766. The later bend starts after the old renewal on those sockets has finished. Eight connected wood segments, four attached lateral shoots, 26 blade stations and their small markers follow the same change. Ring spacing along this parent was nonuniform: each child follows the measured nearest segment, not the ordinal number of a ring. The old rest mesh is retained, and the late arc is editable in **Light gap | a bending arm**. See **Keys | shaded branch map** in the Text Editor. The earlier shared lattice gained three channels, **17–19**, for reaching, recovery and a moving breeze across the crown.

## From flower to fruit

All 15 spots come from **Kaede | paired samaras** in collection 13. The earlier timeline made whole pairs shrink back into their branches. Its first crop remains in place. For the next spring, the same stems have been separated into individually editable structures under **18 | Under the leaves**. The former combined action is still stored under the name recorded on the original object. The wing surfaces were extracted directly: every flying half retains the source vertex index and the raised outer edge of its own original pair.

There are 177 small flowers across those 15 sites. Each has a dark calyx, five pale petals, a ring around the centre and eight stamens. The fruit-bearing flowers have shorter filaments and two spreading styles. Three flowers per cluster set a pair. Each half unfolds, changes colour as it matures, spins away on its own release date and settles low among the grass. Use **Keys | bloom and release ledger** to trace any flower, socket and seed. Two neighboring pairs of leaves opened into the path of the developing fruit in the initial edit. I adjusted their spread and tilt, keeping the earlier values in **before_spacing** attributes. Camera placement follows the moving attachment, so the close-up does not enlarge the actual flowers in the model.

The arrangement and scale of the flower and paired samara draw on [Royal Botanic Gardens Victoria’s VicFlora account](https://vicflora.rbg.vic.gov.au/flora/taxon/283b2e3a-db31-4db1-a845-d732610df06e) and [Flora of China](https://efloras.org/florataxon.aspx?flora_id=2&taxon_id=200013064). The timing of fruit ripening before leaf fall and the splitting of the paired wings follow the genus account in the [USDA Woody Plant Seed Manual](https://mapleresearch.org/wp-content/uploads/wo_ah727.pdf#page=219). Seasons are compressed and the number of fertile flowers is an artistic choice. The animated paths do not simulate pollination, seed viability, meteorology or collisions. There are no new live care controls.

## Evidence

- **checks/provenance.json** lists the pinned source tree and both master hashes. **checks/identity.json** compares 19,593 prior mesh objects at frame 1 by name, source IDs, parent IDs, mesh coordinates, topology indices and transforms. It also compares the B camera anchors, F motion and the original juvenile leaf timing. This is a test of inherited structure, not equality of the edited animation.
- **checks/growth.json** records 59 sampled poses. It checks 22,230 original young blade bases and 34,340 unreleased lateral blade bases against their sockets. Across 7,033 lateral attachments, the largest distance outside a parent’s local mean radius was below 0.011 mm. The largest measured socket-to-ring distance was below 0.015 mm. The generated canopy goes from 33,721 blades above 10 cm at frame 2596 to none at 2645 and 31,874 at 2669. These counts include generated drifting leaves above that height, not the earlier separate leaf objects. **checks/forks.json** checks 22,733 parent joins against bent woody centre lines at 14 poses. No measured gap exceeded the two combined mean radii. This does not prove watertight intersections. **checks/spent.json** follows the old low twig releases.
- **checks/flight.json** measures each stalk’s seat, the geometry copied from its earlier paired wings, the number of open floral structures, the release points and the height of the 90 landed nutlet origins (4.12–10.89 mm). Across all 90 release events each moving nutlet started at the same point as its stalk to the recorded precision. It does not assume that every vertex touches the ground.
- **checks/comparison.json**, **fixed.json** and **movie.json** identify sources, fixed camera and render times. The video was decoded again and all 96 frames were distinct. **checks/profile.json** and **labels.json** cover the old placement template and six rectangles at one phone size only.

The fixed garden views use the full scene. In the tracking, detail, profile and movie processes only, a tiny scar layer and the earlier individual leaf cohort are temporarily released for memory. Both remain editable in the master. The tracking camera gets much closer to the old garden than its intended profile framing. At that distance some of the inherited grass and wing surfaces still look angular. Low-sample, denoised motion can shimmer on fine twigs.

## Reproduce in a working copy

Use Blender 4.3.2 with Cycles and OpenImageDenoise, Python 3, Inkscape and FFmpeg. Set **PREVIOUS** to **10-growth-continuity/Maple** at the pinned commit and **PROFILE** to **07-species-realism/Maple/Profiles/Maple-390x844.svg** at that same commit. The first four commands are optional. They make separate editable files and refuse to overwrite an earlier one. For fresh renders, use empty proof and frames directories: the render script resumes past existing frames. Run the identity comparison in a fresh process because hidden objects can retain different world matrices after scrubbing.

```sh
blender -b -t 1 --disable-autoexec "$PREVIOUS/Maple-Summer-Wood.blend" --python-exit-code 2 -P source/keys_in_the_wind.py -- stage.blend
blender -b -t 2 --disable-autoexec stage.blend --python-exit-code 2 -P source/between_the_leaves.py -- open.blend
blender -b -t 2 --disable-autoexec open.blend --python-exit-code 2 -P source/follow_the_key.py -- tracked.blend
blender -b -t 2 --disable-autoexec tracked.blend --python-exit-code 2 -P source/ring_contacts.py -- fresh.blend
M=Maple-Keys-in-the-Wind.blend
blender -b -t 2 --disable-autoexec "$M" --python-exit-code 2 -P source/identity.py -- "$PREVIOUS/Maple-Summer-Wood.blend" checks
for step in flight verify spent forks; do
  blender -b -t 2 --disable-autoexec "$M" --python-exit-code 2 -P source/$step.py -- checks
done
for mode in photos fixed; do
  blender -b -t 5 --disable-autoexec "$M" --python-exit-code 2 -P source/render.py -- "$mode" proof
done
python3 source/studies.py "$PREVIOUS"
python3 source/fixed.py
blender -b -t 5 --disable-autoexec "$M" --python-exit-code 2 -P source/portrait.py -- proof
python3 source/profile_plate.py "$PROFILE"
python3 source/labels.py proof checks/labels.json
blender -b -t 5 --disable-autoexec "$M" --python-exit-code 2 -P source/render.py -- film frames
bash source/encode.sh frames study.mp4
python3 source/verify_movie.py frames study.mp4 checks/movie.json
python3 source/tracking.py frames 52 62 70 74
```

