# Yoshino cherry · Living Forks

[See one scaffold shoulder grow](Proof/Yoshino-Living-Forks.mp4) · [Follow the same tree](Proof/Yoshino-One-Tree.mp4) · [Review matched close-ups](Proof/Branch-shoulder.jpg)

A branch should look as if it grew out of the trunk, not as if it was fitted into a hole. With age the eight existing first-order scaffolds gain a broader underside and a smaller upper ridge at their seats. The original buried first rings remain editable; the exposed mature cap seats deeper inside the same trunk, where it meets a shallow rise in the parent bark. No replacement branch, extra shell, cut trunk or second tree.

The [studio](Yoshino-Living-Forks.blend) and [phone composition](Yoshino-Living-Forks-Profile.blend) continue the exact [Grounded Rootflare parent](https://github.com/GrapseeAgency/the-mystrious-chat-app/commit/7c5eff79817848ebec3f6b01451dea31e7901f28). The authored root grounding, previous Cork Lines shading, lower nursery bud study, branches, flowers and leaves are retained. The optional **Living Forks** modifiers act on the eight original branches and at their eight sockets on the parent trunk. The same original cage and controls remain editable. Both scenes open independently in Blender 4.3.2 without running any scripts.

## Where to look

* [The scaffold comparison](Proof/Branch-shoulder.jpg) compares one low scaffold across two ages and a higher seat in an unchanged lens. [Around the fork](Proof/Around-the-fork.jpg) uses exact old and new views from different sides. Some vegetation is naturally in front of the wood. Nothing was hidden to get it out of the way.
* [One crown](Proof/One-crown.jpg) follows the planted sapling from first leaves to a taller, wider tree, then from bloom to green, gold, bare wood and a new bloom. The tree begins as an already grafted sapling, not a germinating seed.
* [Bloom and foliage](Proof/Bloom-and-foliage.jpg) holds one mature tip during petal release, summer and autumn. The original nursery bud views remain available. [Portrait](Proof/Portrait.jpg) uses the existing 390 × 844 mockup; it is not a live-device screenshot.

[Purdue Extension’s Tree Pruning Essentials](https://extension.purdue.edu/extmedia/FNR/FNR-506-W.pdf#page=9) describes the branch collar and the ridge above a branch union. [University of Florida’s Yoshino account](https://hort.ifas.ufl.edu/database/documents/pdf/tree_fact_sheets/pruyeda.pdf) describes the cherry’s broader habit, pale early bloom and bark lenticels. The geometry in this study is artist-authored and approximate. It does not simulate force, microscopic cambium processes or cell-level anatomy.

## What changed, what stayed

The shoulder is derived independently for each original axis from its moving cage, local length and thickness. It affects the root ring and first two exposed rings, with the most visible change near the first exposed ring. Eight non-rendering control guides carry each original seat and wind course to the local parent swell. The two adjoining surfaces share a restrained bark layer at attachment that disappears before the rest of the branch. The work keeps the underlying control mesh, ordered shapes, original attachment ring, existing material data and distal source positions. The resulting surface eases toward the trunk and expands more beneath the fork, leaving a narrower ridge on its upper side.

[Studio audit](Proof/Audit.json) and [portrait audit](Proof/Audit-Profile.json) compare every original stored control mesh and shape key to the parent. That covers 3,127,858 original studio vertices and 4,314,857 original portrait vertices, with 11,795 and 11,189 saved shape keys respectively. Eight non-rendering guide meshes carry only position samples from existing shapes. Across the 25 dates, 150 previously connected branch/date pairs remain connected; 150 pairs show boundary overlap or contained branch points in the new study. All 96 sampled mature pairs show touching native triangles. The maximum sampled parent lift is 30.468 mm and the largest local scaffold adjustment is 116.789 mm; the evaluated Rootflare trunk base below 0.82 m remains within 0.001 mm of the parent. The 55 native PNGs include eight matched comparisons. The same editable crown is shown through 34 full-tree exposures at 5 fps and 26 scaffold exposures at 6 fps. Matching cameras and root/leaf/flower controls are checked independently.

[Distal endpoint audit](Proof/Endpoints.json): transient labels marked only the last three original cage rings on each branch. Every evaluated position supported entirely by those rings matched exactly at all 128 studio branch/date combinations. The labels were not saved into the models.

The two proof films are direct Cycles sequences with unique exposures and no synthesized in-betweens. The years and seasons are deliberately compressed. Nearby meshes and blades can still overlap, high-magnification joins can remain angular, and the branches remain individual authored surfaces rather than one tissue simulation. The source and result are native Blender and not app integration.

## Reproduce

Run `sha256sum -c SHA256SUMS` and `python3 Source/verify.py` to check the archive. For new exposures, use Blender 4.3.2 with OpenImageDenoise, Python 3, FFmpeg/ffprobe and ImageMagick 7. Use a fresh proof folder and run Blender steps separately with sufficient memory. The proof sheet uses Playfair Display and DM Sans; the script accepts `TITLE_FONT`, `CAPTION_FONT` and `CAPTION_FONT_BOLD`.

~~~bash
old=/path/to/published/Rootflare/Blossom
bash Source/proof.sh all "$old" scratch
python3 Source/portable_png.py Proof
bash Source/boards.sh
python3 Source/verify.py
~~~

To author from the original two Rootflare editables, use the same source before rendering. Blender saves can differ in bytes.

~~~bash
mkdir -p Proof
blender -b "$old/Yoshino-Rootflare.blend" --disable-autoexec -t 3 \
  --python-exit-code 7 -P Source/union.py -- Yoshino-Living-Forks.blend Proof/Studio-Source.json
blender -b "$old/Yoshino-Rootflare-Profile.blend" --disable-autoexec -t 3 \
  --python-exit-code 7 -P Source/union.py -- Yoshino-Living-Forks-Profile.blend Proof/Profile-Source.json
~~~
