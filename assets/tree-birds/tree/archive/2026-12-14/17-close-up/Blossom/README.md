# After the Leaf · Yoshino cherry

[Watch the release](Proof/Yoshino-After-the-Leaf.mp4) · [Same lens, before and after](Proof/Difference.jpg) · [Native frame](Proof/Studio/stalk-1528.png)

Follow the third leaf on a single growing shoot. It turns in the breeze, changes colour and separates from the branch. A small patch of cork stays on the twig through winter, with three darker traces where the stalk met the wood. When flowers return the next spring, the old leaf stays gone.

The [studio](Yoshino-After-the-Leaf.blend) opens on frame 1528, just before release. In Blender 4.3.2, use **Yoshino | a petiole parts** at 4:3 and scrub from 1456 to 1567. To inspect the break itself, step in fractions of a frame from 1528.464 onward. The [profile](Yoshino-After-the-Leaf-Profile.blend) retains the 390 × 844 layout and the existing grass.

## Look closer

* [The release](Proof/The-Release.jpg) follows the petiole, the short stalk between blade and branch. It curves through the leaf base and meets the midrib. [Under the leaf](Proof/Under-the-Leaf.jpg) studies the glands near that junction and the lower vein.
* [A trace](Proof/A-Trace.jpg) follows the bark at the attachment. The cork stays on the tree. [At ground level](Proof/Landing.jpg) looks at the grass around the time the blade comes to rest.
* [One branch](Proof/One-Branch.jpg) follows the shoot through bloom, petal fall, two summers of growth and the intervening winter. [One tree](Proof/One-Tree.jpg) returns to the original garden lens from sapling to mature tree. That camera reframes during growth, so image height is not a scale measurement. [Profile](Proof/Portrait.jpg) shows the Blender mockup, not a phone or browser test.

## Why this changed

Winter Wood used one calendar to withdraw a whole group of leaves, even though individual leaves fell at different times. On the first mature autumn, **65 of the 1,957 first-season leaves on the new shoots** were due to start falling after that fade had already begun. 5 were still scheduled to descend after the old visibility window shut. The [reopened comparison](Proof/Readback.json) checks the actual old and new carrier outputs. At frame 1561 the latest leaf was absent in Winter Wood; in this revision it is still present, with landing scheduled at 1565.79. By winter at frame 1567 the crown is bare.

The updated stalk pulls free along its own axis before it rejoins the original path. The old schedule, resting targets and blade dimensions stay intact. Each new trace reads that same leaf’s own flight signal. Both sides of an internode use that signal, even where the scar crosses a ring. The previous mark sat below the ring. Here the third stalk meets the surface about 1.15 mm above its origin along the shoot in the model.

Each of the 22 old blade forms keeps all its original points and five keyed poses. A grooved stalk now passes through 21 sections. The underside has 459 small curved hairs across the templates, and each blade retains its two raised gland forms. The inherited folded pose is asymmetric: the average heel position can sit 0.403 mm away from the local axis in a full-size template. Its original position is preserved rather than reset to zero. At the blade end, the largest inherited centre-to-centre offset is 1.73 µm, 1.78% or less of the smaller end radius. The [independent file comparison](Proof/Portrait-readback.json) verifies the older controls inside both files, the current leaf forms, the original wood and flower controls, dormant buds, all 50,840 landing reference points and the profile ground.

The design takes its cues from the vein hairs and petiole glands in [Virginia Tech’s Yoshino description](https://dendro.cnre.vt.edu/dendrology/syllabus/factsheet.cfm?ID=312), [leaf separation and cork formation](https://www.open.edu/openlearn/mod/oucontent/view.php?id=2284&section=1.4.1) and [vascular traces on leaf scars](https://ask.ifas.ufl.edu/publication/fr296). Size, shape and timing are artistic interpretations, not experimental measurements.

## Evidence and limits

The 7-second movie uses 70 distinct native Cycles frames. [Motion record](Proof/Motion-readback.json) includes the timeline positions, lens state, source PNG digests and independent FFmpeg decode hashes. The movie slows down the instant of separation using native subframes, not interpolated images. A nearby leaf sweeps across the lens before separation. The camera stays at the twig, rather than following the blade’s entire flight. The [matched comparison](Proof/Before/before.json) applies the new evaluated lenses to the previous tree in memory. It never saves over the parent.

The [studio audit](Proof/Readback.json) sampled 58,710 release signals and 15,192 foliage attachments across 30 dates or subframes. It compares pith positions and the first-year renewal leaves, not every collision in the tree. The matched bark maps use a resting stem and a tapered approximation to the twig surface. Of 1,957 sites, 1,945 have a detected crossing in that approximation and 1,723 use their unconstrained longitudinal position. Near tips, short segments and unusually steep stalks, a local boundary or nearest available station limits the placement. The marks are material relief rather than cut-open wood. Thin edges can still facet, the hairs are subpixel from farther away, and surrounding leaves can obscure one another. The model does not simulate tissue fracture, weather or soil chemistry.

## Reproduce

Parent: [Winter Wood on main at 7d86b52](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/7d86b5246d840a8dcbb67797738ef160a0c6ca60/assets/tree-birds/tree/archive/2026-12-14/16-restored-proof/Blossom). The new files open independently. The two parent files are required only for reauthoring or repeating comparisons.

To verify the delivered files, run `sha256sum -c SHA256SUMS` and `python3 Source/verify.py` with FFmpeg and FFprobe installed. To reproduce from scratch, copy only `Source` to a fresh directory. Set `OLD` to the absolute path of the previous release and start in that fresh directory. Use Blender 4.3.2 with Cycles and OpenImageDenoise, Bash, Python 3, FFmpeg and ImageMagick 7. The board script accepts `TITLE_FONT`, `CAPTION_FONT` and `CAPTION_FONT_BOLD` paths. Fresh Blender saves need not have identical binary hashes.

```bash
set -eu
mkdir -p Proof scratch
studio=Yoshino-After-the-Leaf.blend
profile=Yoshino-After-the-Leaf-Profile.blend
run(){ blender -b "$1" --disable-autoexec -t 1 --python-exit-code 7 -P "${@:2}"; }
run "$OLD/Yoshino-Winter-Wood.blend" Source/after.py -- "$studio"
run "$OLD/Yoshino-Winter-Wood-Profile.blend" Source/after.py -- "$profile"
run "$profile" Source/check_profile.py -- "$OLD/Yoshino-Winter-Wood-Profile.blend" "$studio" Proof/Portrait-readback.json
run "$studio" Source/readback.py -- "$OLD/Yoshino-Winter-Wood.blend" Proof/Readback.json
bash Source/proof.sh all scratch "$OLD"
bash Source/boards.sh
python3 Source/verify.py
```
