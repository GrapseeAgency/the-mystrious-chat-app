# Japanese maple | One Bark

In **Maple-One-Bark.blend**, select camera **R** and look at **1801**. The main trunk bends toward the right and a lower limb runs out to the left. The earlier scene had greenish, segmented wood showing through the outer bark on both. They now share a continuous-looking surface. Compare **1260**, **2190** and **2546** in the same view. Camera **X** sits above this fork. **V** and **W** show its two sides.

Open in Blender 4.3.2 without enabling scripts. The 2,772-frame file contains the full 154-second timeline, shape keys, rig, materials and sources. It requires no downloaded assets or add-ons. This is a continuation of [Rootward on main](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/b789642c589e4a047a21df6cd878f24f302c9862/assets/tree-birds/tree/archive/2026-12-13/12-botanical-continuity/Maple), not a new tree. All 83 files in that edition match the Git tree at the pinned commit.

## What changed

The small tree has a thin stem with two early side starts. As the wood below the crown thickened, some growing rings in the earlier version pushed through the bark. On the inside of the elbow this exposed a series of hard edges. The new displacement curves on **Cambium | fluted collar · occluded scars** and the three **Silver branch** objects respond to the same 114 woody elements underneath. Each year the curves spread the bark a different distance around the stem. The earlier grain coordinates are preserved separately and the original growth keys remain in place. The **Undercurrent** channels are the new editable offsets. The clock comes from measured wood growth, not the lens or the number of visible leaves.

Where the low bough comes out, a shallow narrow ridge grows above the fork and a wider swell develops below. The parent’s increasing waist moves the visible crease out along the arm. [Purdue Extension’s branch union diagrams](https://extension.purdue.edu/extmedia/fnr/fnr-506-w.pdf#page=9) informed this asymmetry.

An opening twig’s upper side turns redder than its sheltered face. Each of 2,889 original shoots has a local clock beginning at the emergence of that shoot, so a young tip and its older parent no longer carry the same colour. The main limbs progressively grey. Pale horizontal pores catch the light on older wood. [UConn’s Japanese maple profile](https://plantdatabase.uconn.edu/detail.php?pid=19) and [Yale’s account of bark and twigs](https://naturewalk.yale.edu/trees/aceraceae/acer-palmatum/japanese-maple-42) informed the colours. The shape of this tree and the timing of its changes are authored, not a physical growth forecast.

## What to look at

- **Maple-At-the-Bend.png** stacks the untouched before and after exposures of frame 1801 for a phone screen.
- **Maple-Fork-Comparison.png** shows where the surface used to break and where the new bark now meets. Rootward is on the left. Camera, light and settings for each pair match. The original frames are copied intact.
- **Maple-Lower-Bough.png** holds camera R still as the same first branches and flare thicken. **Maple-Fixed-Scale.png** holds the whole tree in view with camera A, so the difference in size is visible. The diameter labels refer to the first ring under the bark, not the outer flares.
- **Maple-One-Bark.png** follows the young stem into old wood, autumn, winter and returning leaves. F is a tracking camera and adjusts its distance. See **proof/Study-V-2546.png** for the third close view.
- **Maple-One-Bark.mp4** is a 5.33-second study. It samples growing periods, cuts in for the wood and then returns to the whole canopy. Its 96 exposures are individual Cycles renders at 512 × 384, encoded at 18 fps without generated intermediate frames. This is not a playback of all 154 seconds.
- **Maple-Profile-One-Bark.png** places the tree under the earlier 390 × 844 masks and grass artwork. This is a single-size Blender mockup, not a live device test or Three.js export.

## Saved-file inspection

- **checks/identity.json** compares the position data, vertex-loop indices, object names and recorded parents of 19,893 existing mesh objects in 16 collections. It also compares the tracking camera curves, profile camera settings and original leaf dates. This is an identity check, not a hash of materials and modifiers that were intended to change. **checks/provenance.json** lists the exact prior Git objects and new master digest.
- **checks/coverage.json** samples the actual deformed meshes after reopening the file. A ray runs from the centre of each tested wood ring through each of its 16 vertices to the assigned skin. The control is the same sleeve with only the new corrective offsets muted on a temporary copy. The trunk is sampled between 75 and 1,325 mm world height on 25 dates. Each arm contributes eight sections at 16 later dates. Among 146,368 individual rays, the control had 52,750 points beyond the first hit by more than 0.05 mm, plus 264 misses. The fitted sleeves had zero such points and zero misses. At **1801** the lower trunk alone went from 2,468 breakthroughs to none across 3,136 samples. These are point samples, not 52,750 separate defects. The smallest measured clearance after the change is 1.42 mm.
- **checks/weights.json** evaluates the time curves of all four sleeves and their shared material clock at every integer frame. This is separate from the sampled mesh checks.
- **checks/growth.json**, **forks.json** and **spent.json** cover the original schedules, blade bases, young shoots and branch shedding. **ground.json** and **flight.json** cover the root ridges, changes in the grass, spring flowers and all 90 seed wings. **fixed.json**, **profile.json** and **labels.json** record the unchanged large camera and six patches on the four phone views. **movie.json** lists native frame numbers and individual render hashes and verifies the decoded H.264 frames.

The trunk and branches are still separate overlapping surfaces. A few early joints can still read as horizontal seams before the protective layer has closed, for example at **760**. The coverage study does not cover every joint, distal tip or age, and does not imply watertight bark. The original grass still has angular blades at very close range. The full tree is intentionally cropped at the profile edge. In the tracking, profile, detail and motion render processes, a small scar layer and an older individual leaf cohort are temporarily released to reduce memory. All remain in the master. Fixed full-tree views retain both. Fine twigs can shimmer in the sampled clip.

## Reproduce from the pinned master

Use a working copy. Set **PREVIOUS** to the Rootward directory linked above and **PROFILE** to **07-species-realism/Maple/Profiles/Maple-390x844.svg** from the same archive at that commit. Use Blender 4.3.2 with Cycles and OpenImageDenoise, Python 3, FFmpeg and Inkscape. The first command is optional. It recreates the edit in **fresh.blend**, leaving the existing files untouched. Use empty proof and frames folders for fresh renders because the scripts skip existing frames. Fresh renders can differ slightly by machine.

```sh
P="$PREVIOUS/Maple-Rootward.blend"
blender -b -t 1 --disable-autoexec "$P" --python-exit-code 2 -P source/one_bark.py -- fresh.blend
M=Maple-One-Bark.blend
blender -b -t 1 --disable-autoexec "$M" --python-exit-code 2 -P source/identity.py -- "$P" checks
for check in coverage inherited; do
  blender -b -t 1 --disable-autoexec "$M" --python-exit-code 2 -P "source/$check.py" -- checks
done
for mode in fixed photos; do
  blender -b -t 5 --disable-autoexec "$M" --python-exit-code 2 -P source/render.py -- "$mode" proof
done
blender -b -t 5 --disable-autoexec "$M" --python-exit-code 2 -P source/portrait.py -- proof
python3 source/studies.py "$PREVIOUS"
python3 source/phone_pair.py "$PREVIOUS"
python3 source/fixed.py
python3 source/profile_plate.py "$PROFILE"
python3 source/labels.py proof checks/labels.json
blender -b -t 5 --disable-autoexec "$M" --python-exit-code 2 -P source/render.py -- film frames
bash source/encode.sh frames study.mp4
python3 source/verify_movie.py frames study.mp4 checks/movie.json
```

