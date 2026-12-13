# Japanese maple | Rootward

Open **Maple-Rootward.blend** in Blender 4.3.2. With the view through **R**, compare frames **1260, 1801, 2190 and 2546**. The grass moves away from the base as the trunk puts on wood. Each of the low ridges at the soil line spreads on its own schedule.

For a close look at the end of a growing season, switch to **Q**. At **2602** a wing separates from a pair under the leaves. Step through **2619–2625** one frame at a time to watch the first contact, a short rebound and the last turn on the moss before a leaf covers it.

This file continues [Keys in the wind on main](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/aadab3d1b7ec2a958b0c8c0285389def3d85f08a/assets/tree-birds/tree/archive/2026-12-13/11-living-tree/Maple). All 81 files in that snapshot were checked against the pinned Git objects. The earlier archive stays untouched. No online asset, add-on, script execution or simulation cache is required to view or edit the new 2,772-frame scene.

## Visual guide

- **Maple-Rootward.png** follows the tree from the first shoots through the return of spring. The inherited **F** camera follows the tree, adjusting the framing as it grows. For an honest scale comparison, **Maple-Fixed-Scale.png** shows six ages without moving camera **A** or changing its field of view.
- **Maple-Root-Study.png** holds the lower view steady. Its measurements follow the same 16-vertex ring beneath the bark, not the changing outer edge. On the first frame the original wood is about 5 mm across with two early side starts. At **2596** it is about 286 mm across. The model compresses time. These are mesh measurements, not a cultivar’s growth rates.
- **Maple-Comparison.png** compares the same frames under **O** (fruit), **D** (trunk) and **F** (whole tree). Earlier exposures come directly from the pinned folder. **Maple-One-Wing.png** compares the same wing at the same subframe in the middle row. The earlier film followed the centre of the seed but left it above the ground.
- **Maple-Rootward.mp4** is a 5.33-second study cut from 96 direct Cycles renders at 18 fps. It samples successive growth periods and slows down to follow the last part of the flight. It does not play the full 154-second timeline.
- **Maple-Profile-Rootward.png** uses the existing 390 × 844 framing, grass and masks. The tree is cropped deliberately in that side view. This is a Blender placement study at one size, not a screenshot of a deployed app.

## The changes in the master

**The root flare.** In collection 10, select **Cambium | fluted collar · occluded scars**. Eight new shape keys deform the existing surface. One spreads the foot and seven raise individual shoulders. Their ages derive from the base of the same 2,889-axis woody structure. The first responds when the wood is 35 mm across, the last shoulder begins at 95 mm. The starts and stops of the old growth curves survive in the new animation. **Rootward | seven shoulders** in the Text Editor lists the curves and thresholds.

The low swelling follows the form [Penn State Extension describes at the root flare](https://extension.psu.edu/mulching-landscape-trees). The finer bark and shallow ridges reflect [Marshall University Arboretum’s account of Japanese maple](https://www.marshall.edu/arboretum/trees/japanese-maple/). The number, size and timing of the shoulders are authored choices. Only the visible foot is modeled, not an underground root system.

**Bark, leaves and ground.** Pale, fine-grained skin follows the old arms. Flecks of moss and darker bark sit low on the flutes. Original leaf shapes fold along their veins, flatten in summer and curl at the tips before dropping. The **From a fold to paper** key and the new leaf material nodes can be edited independently. There are 19 leaf variants. Their new keys displace 3,240 vertices in total without changing the first point of any blade. The old grass meshes retain their basis coordinates. Their **Rootward** modifiers give way to the expanding wood. The early close grass stays in the garden after the tree grows up. The profile still uses its own unmodified grass artwork.

**A seed coming to rest.** The original 15 sites carry 177 small flowers, 45 pairs of fruit and 90 released wings. Each wing keeps the original surface in its Basis key. A curled edge, fine veins and a softer rim sit above that geometry. The tree keeps its existing release dates and approach to the ground. The last movement now follows the low side of each folded and subdivided wing. The tip rocks and the seed slides a short distance, then lies still. A former end-of-slide control was replaced rather than left to snap the wing back up. Its original action remains in the file, named in **before_rest_action** on each wing. The Text Editor ledger **Rootward | last turn to rest** records the placements.

The moss and its shoots emerge between frames 1260 and 1710. This keeps bright landing patches out of the darker nursery while preserving every mature contact. Collection 19 adds the four low cameras **R–U**, an uneven moss bed and 18,432 small grass blades beneath the paths. This belongs to the maple clearing. It does not replace the separate lawn or gardener project. Landings and seasonal changes are animated, not a simulation of rainfall, wind, seed viability or soil physics.

## Evidence and limits

- **checks/provenance.json** records both master hashes and the pinned Git objects. **checks/identity.json** compares 19,891 inherited mesh IDs, original vertices, loop indices and placements at frame 1, the B anchors, F camera and juvenile calendar. It checks the underlying model, not equality of the new animation, shading or modifiers.
- **checks/ground.json** reads the saved root geometry at 21 ages, including four rest intervals. It compares the lowest evaluated vertex of each wing to the actual moss mesh at contact and six and nine frames later. The next frame checks rebound. Across all 90 wings, the largest measured gap or penetration at these three contact samples was below 0.001 mm. The measured lift a frame after touchdown ranged from 1.82 to 1.88 mm. On three of the earliest seeds the wing is still folding. Their object centres adjust vertically by up to 0.0082 mm at rest, exceeding the original 0.005 mm rigid-centre check. The check retains the raw readings, then measures the change in the actual contact height separately from that in the wing’s thickness. Across all seeds no sideways movement was detected at the origins, and the largest residual after measuring the changing wing thickness was below 0.000001 mm. This samples specific times. It does not check every subframe or collisions between wings, grass and litter.
- **checks/flight.json** traces each flying wing to the original pair, with a separate readback of the stalk seats and release positions. **checks/growth.json**, **forks.json** and **spent.json** cover sampled leaf bases, laterals, inherited forks and old twig releases. Across 59 sampled poses, the readback checks 22,230 blade origins on the original young shoots and 34,340 unreleased lateral blade bases. A separate check measures 22,733 inherited branch joins at 14 ages. The generated canopy goes from 33,721 blades above 10 cm at **2596**, to none at **2645**, to 31,874 at **2669**. That count includes drifting generated leaves and excludes the individual earlier cohort. These are geometric checks, not guarantees of watertight joints.
- **checks/fixed.json**, **comparison.json**, **tracking.json** and **movie.json** record the camera lock, source hashes, frame numbers and decoded video checks. **checks/profile.json** and **labels.json** cover the inherited template and six representative patches at one size.
- The fixed garden frames use the full scene. The first edit supplied the stills from 1801 onward and the profile views (which omit collection 19). The final edit moves only the moss and grass in collection 19 up to frame 1709. The affected early stills, the whole film and the saved-file checks use the final edit. Both stages are reproducible from the scripts below. In the tracking, profile, detail and film processes only, a small scar layer and the old individual leaf cohort are temporarily released for memory. Both remain editable in the saved scene. Low-sample motion can shimmer on fine twigs. The low camera exposes an unfinished join at **1801**: olive wood sections show through the silver bark where the trunk forks. Some inherited larger grass blades also remain angular in close views.

## Reproduce in a working copy

Use Blender 4.3.2 with Cycles and OpenImageDenoise, Python 3, Inkscape and FFmpeg. Set **PREVIOUS** to **11-living-tree/Maple** at the linked commit and **PROFILE** to **07-species-realism/Maple/Profiles/Maple-390x844.svg** at that revision. The first two commands are optional: they save separate editable copies from the earlier master and refuse to overwrite existing files. Run identity in a fresh Blender session: scrubbing can affect the stored matrices of hidden objects. Use empty proof and frames folders for fresh exposures. Existing render frames are skipped.

```sh
blender -b -t 1 --disable-autoexec "$PREVIOUS/Maple-Keys-in-the-Wind.blend" --python-exit-code 2 -P source/rootward.py -- first.blend
blender -b -t 1 --disable-autoexec first.blend --python-exit-code 2 -P source/shade_bank.py -- fresh.blend
M=Maple-Rootward.blend
blender -b -t 1 --disable-autoexec "$M" --python-exit-code 2 -P source/identity.py -- "$PREVIOUS/Maple-Keys-in-the-Wind.blend" checks
for step in ground flight verify spent forks; do
  blender -b -t 1 --disable-autoexec "$M" --python-exit-code 2 -P source/$step.py -- checks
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
python3 source/tracking.py frames "$PREVIOUS" 50 59 69 71 80
```
