# Yoshino cherry · Opening Canopy

[The whole tree](Proof/Yoshino-Opening-Canopy.mp4) · [The same young twig](Proof/Yoshino-The-First-Green.mp4) · [The phone view](Proof/Yoshino-Opening-Canopy-Profile.mp4)

New leaves are not finished leaves in miniature. In the earlier view the little stem already wore broad green blades as soon as they became visible. Here the two margins come out folded towards the midrib, then spread on the same stem. Their warm olive-bronze fades back to the green already present in the tree. The change follows the narrow young tree, the growing crown and the later spring return; it is not a different crown between seasons.

The [studio](Yoshino-Opening-Canopy.blend) and [portrait](Yoshino-Opening-Canopy-Profile.blend) continue the exact [Living Forks publication](https://github.com/GrapseeAgency/the-mystrious-chat-app/commit/9375e793e63374d1f21918620391f65692b41cc9). The same wood, nursery branches, root shoulders, scaffold seats, flowers, dates, and autumn sequence remain. Nothing in the app changed. The first pose is an already planted grafted Yoshino in leaf, not a germinating seed.

## What to look at

* [The new blade](Proof/The-new-blade.jpg) registers the same camera and twig at 212, 216 and 224. The margins draw closer to the midrib at first. The stalk and its glands stay seated as the blade opens.
* [The crown fills](Proof/The-crown-fills.jpg) shows the first leaves and narrow branching, then the upper canopy taking shape, mature bloom, summer, autumn, winter and the second mature spring. [An older spring](Proof/An-older-spring.jpg) stays close at the later branch.
* [Portrait](Proof/Portrait.jpg) keeps the original 390 × 844 Blender composition. [Phone comparison](Proof/Phone-comparison.jpg) matches the old and new exposures exactly in that layout. The portrait is a Blender mockup, not a live-app or device capture.

[National Arboretum Canberra](https://www.nationalarboretum.act.gov.au/living-collections/forests-and-trees/forest-17) describes Yoshino's sometimes bronze new leaves, dark green summer foliage and pale bloom ahead of leaves. [USA National Phenology Network](https://mynpn.usanpn.org/npnapps/species/Prunus/yedoensis) differentiates a visible green tip from a fully unfolded leaf. [Xu et al. in PeerJ](https://pmc.ncbi.nlm.nih.gov/articles/PMC9997188/) separately observed leaf-bud swell, exposed tips, unfolding and expansion. The existing calendar is compressed; none of those field dates are presumed universal.

## What stayed editable

The optional layer works on the 22 original serrate blade templates. It bends the existing mesh, rather than substituting another leaf or changing the underlying cage. The native frame supplies 12 short leaf-out windows after the planted stage and two longer mature windows. Cohort offsets limit identical timing. The fold follows the live leaf contour; its contribution diminishes when the original animated blade is already narrow. The original shape and material return after each window. All 783 protected stalk and nectary vertices per template retain their original motion. The original leaf and flower fields still determine where and when the leaves and blooms appear. The specially authored close renewal details which use other templates are unchanged.

## What the readback found

The [studio](Proof/Audit-Studio.json) and [portrait](Proof/Audit-Profile.json) native readbacks compare the archived control vertices and shape keys, as well as the original leaf and flower instance transforms and the evaluated roots, leading scaffolds, retained nursery wood and cameras at selected poses. Both scenes passed at 34 dates. The comparison retains all 3,127,882 inherited stored mesh vertices and 11,872 shape controls in the studio, and 4,314,881 vertices and 11,266 shape controls in the portrait. The protected petiole and nectary points report zero displacement at every tested date.

At frame 203 the existing young foliage already contains closed blades. In the corrected pass none of the 22 sampled shapes is wider than its earlier counterpart. At frames 843 and 949 the active templates expose 65% and 63% of their former summed local projected area respectively. This weights the leaf template areas by native instance scale; it does not measure the fraction of a phone screen or claim real canopy coverage. The mature adjustment is deliberately smaller on blades already narrow in the prior result. At summer 1456 and 1702 and autumn 1522, studio blade geometry and summed projected area match exactly; the sampled winter at 1567 remains bare. [Optics](Proof/Optics.json) records the camera-registered comparisons separately.

A narrow blade is an authored spring posture, not measured cell growth. Neighbouring blades may still intersect, particularly at close range. This study does not re-simulate the previous autumn release, cambium, flower fertilization or fruit. The films sample native animation, not the full number of editable frames. The garden cut reuses a higher-resolution view of the same scene date where one is already in the proof plates; only spatial resizing is applied. No in-between frames are synthesized.

## Reproduce

From this folder, run the checksum and offline verifiers. These use Python 3, NumPy, Pillow, FFmpeg and ffprobe. To render new shots use Blender 4.3.2 with OpenImageDenoise. Use a fresh scratch directory; don't overwrite the sealed proof files. ImageMagick 7 with Playfair Display and DM Sans reproduces the boards.

~~~bash
sha256sum -c SHA256SUMS
python3 Source/verify.py
bash Source/native.sh /path/to/Living-Forks/Blossom "$PWD/new-proof" all
~~~

To create new editable variants from the exact earlier source, use the two corresponding Living Forks editables. Freshly saved Blender bytes may be different from the distributed files.

~~~bash
old=/path/to/Living-Forks/Blossom
blender -b "$old/Yoshino-Living-Forks.blend" --disable-autoexec -t 4 \
  --python-exit-code 7 -P Source/open_canopy.py -- New-Studio.blend New-Studio-Source.json
blender -b "$old/Yoshino-Living-Forks-Profile.blend" --disable-autoexec -t 4 \
  --python-exit-code 7 -P Source/open_canopy.py -- New-Profile.blend New-Profile-Source.json
~~~
