# Yoshino cherry · Rootflare

[Watch the base grow](Proof/Yoshino-Rootflare.mp4) · [Follow the whole tree](Proof/Yoshino-One-Tree.mp4) · [Inspect the same graft before and after](Proof/The-same-graft.jpg)

The old Yoshino could look like its trunk sat on top of its roots in a fixed black ring. It is still the same nursery graft. The visible line now eases into the lower bark, and six existing shoulders run farther into the trunk before their visible edges turn out toward the soil. The root footprint is unchanged. Younger tips reach the soil instead of hovering; already grounded mature tips stay put. The work is limited to the existing base; it does not add a second tree, replace a trunk, or move the garden or phone layout.

Open the [studio](Yoshino-Rootflare.blend) or the [portrait](Yoshino-Rootflare-Profile.blend) in Blender 4.3.2. The [Cork Lines parent](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/a07ab638ae0033548570f8ad7b4151ed712b773f/assets/tree-birds/tree/archive/2026-12-15/23-living-surfaces/Blossom) is unchanged. Both editables include the new correction and original grow keys, branch meshes, organ controls and bark charts. The two **Rootflare** modifiers can be switched off to see the untouched previous geometry.

## Follow the same wood

* [The same graft](Proof/The-same-graft.jpg) compares the exact same lens and view at the first visible sapling, a young trunk, two mature times and after new summer growth. [In the round](Proof/In-the-round.jpg) looks from the other sides as well. The first stage is already a graft with shoots and does not portray seed germination.
* [One crown](Proof/One-crown.jpg) follows the same plant to a high, spreading crown. The flower and leaf events retain their original sequence. [Flower and leaf](Proof/Flower-and-leaf.jpg) holds the mature tip through bloom, petal fall, summer leaves, gold, bare wood and the renewed bloom. The upper forks are not reauthored in this pass.
* [Portrait](Proof/Portrait.jpg) repeats the stages in the inherited 390 × 844 composition. It is a Blender render, not a live app screenshot. The crown still extends off the top and right edges.

[University of Maryland Extension](https://extension.umd.edu/resource/planting-tree-or-shrub) describes the root flare as the transition between the trunk and prominent structural roots and notes that its prominence often increases in older trees. [University of Florida’s Yoshino account](https://hort.ifas.ufl.edu/database/documents/pdf/tree_fact_sheets/pruyeda.pdf) describes the upright-to-spreading habit and early spring bloom ahead of the leaves. In this editable the base of the trunk and emergence of the roots are authored approximations, not measurements from an individual plant.

## Checks and limits

The original trunk is a single closed mesh at its base, including 264 control points on four permanent root supports. The new modifier adjusts existing radial positions around the graft so the old inward neck and the contour above it meet more gradually. It selectively softens the 22 old almost-hard edges at the approximately 0.11 m graft union, with modest unevenness, instead of removing the graft. The shoulder layer blends the higher root seats inward to meet the trunk. An additional vertical easing moves only the distal half of a developing root into the existing soil plane. The horizontal reach is unchanged and the easing turns off once the original root is already grounded. The growth clock, old Cork Lines shading and source topology remain. The trunk and shoulder crease correction stays off through frame 204 and fades in through frame 337. The distal correction starts at frame 127, as original tips begin growing toward the surrounding soil.

[The studio audit](Proof/Contacts.json) checks all 3,127,858 original stored mesh vertices and all 11,795 original shape keys, across 27 evaluated dates. [The portrait audit](Proof/Contacts-Profile.json) checks the corresponding 4,314,857 stored vertices and 11,189 shape keys. The root collar modifier is active at 20 measured dates. The old and new closed shapes retain 133 and 135 sampled tongue-to-trunk overlaps respectively, counting at most one contact per root and date. All previous physical contacts remain: [solid check](Proof/Solid.json) shows the one early root without a triangle intersection at frame 173 was entirely inside the trunk (242 of 242 evaluated vertices). From frame 234 on, all six are attached in every sample. At frame 442 the highest sampled young tip goes from 49.39 mm above grade to 10.32 mm below. No horizontal tip shift above 0.000000 mm was measured over the timeline, and the largest mature tip shift was 0.000000 mm. The median reversed widening across the bare-winter collar, measured as positive radial growth going upward through the neck in 96 directions, declines from 11.86 mm to 1.71 mm at frame 1567. Above 1.25 m the largest sampled trunk displacement is 0.00103 mm. The nearby wound-wood mesh follows the corrected base, moving by up to 1.501 mm. The remaining 13 sampled root-independent organ meshes and branch joints match their previous evaluated positions. These are geometric measurements, not a physical root solver.

The two movies decode to 41 different whole-tree poses and 30 different close-root poses. Both draw directly from the Cycles timeline, without image interpolation. Each runs at six frames per second for a short, compressed study. The proof plates cover matching camera transforms, focus, optics, exposure sampling and native file hashes.

The material and geometry still depict an authored tree. Some of the smaller root tips, tongue seams, grass silhouettes and bark contacts remain visible at high magnification. Newly forming or buried portions of roots are not treated as visible woody overlap diagnostics. There is no new tissue solver, physics, close-up pruning, real device check or live profile deployment.

## Reproduce

Run `sha256sum -c SHA256SUMS` and `python3 Source/verify.py` to check the delivered archive. The full proof uses Blender 4.3.2 with OpenImageDenoise, Python 3, FFmpeg, ffprobe and ImageMagick 7. Caption fonts can be overridden with `TITLE_FONT`, `CAPTION_FONT` and `CAPTION_FONT_BOLD`. Run each Blender step separately with sufficient memory and a fresh proof folder.

~~~bash
old=/path/to/23-living-surfaces/Blossom
bash Source/proof.sh all "$old" scratch
python3 Source/portable_png.py Proof
bash Source/boards.sh
python3 Source/verify.py
~~~

To reauthor from Cork Lines rather than copy the delivered editables, put `Source/` in an empty folder and create both native scenes first:

~~~bash
mkdir -p Proof
blender -b "$old/Yoshino-Cork-Lines.blend" --disable-autoexec -t 3 \
  --python-exit-code 7 -P Source/flare.py -- Yoshino-Rootflare.blend Proof/studio-Source.json
blender -b "$old/Yoshino-Cork-Lines-Profile.blend" --disable-autoexec -t 3 \
  --python-exit-code 7 -P Source/flare.py -- Yoshino-Rootflare-Profile.blend Proof/Profile-Source.json
~~~
