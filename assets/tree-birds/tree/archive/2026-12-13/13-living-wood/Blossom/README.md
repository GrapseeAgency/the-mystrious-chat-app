# Bark and Wood · Yoshino cherry

[Watch two branches leave their marks](Proof/Yoshino-Bark-and-Wood.mp4) · [The same stem before and after](Proof/Difference.jpg) · [A low branch](Proof/Bark-and-Wood.jpg) · [The higher branch](Proof/Larger.jpg) · [A young stem](Proof/First.jpg) · [Whole tree](Proof/One-Tree.jpg) · [Portrait](Proof/Portrait.jpg)

Watch where a side shoot joins the young stem. When the shoot comes off, a small area of wood shows through. A raised lip grows inward from the edges. The exposed centre gets narrower, but the old junction still changes the way the light falls on the bark years later.

The first scene in the film follows the low shoot near 86 cm. The second follows a larger branch near 2 m. These are the tree’s existing nursery cuts, not new branches added for the close-up. The original release is quick: the low branch leaves the frame between 488 and 489, and the higher one between 907 and 908. The new geometry follows what happens on the stem afterwards. There is no cutting tool or gardener in this study.

## Editable files

- **[Yoshino-Bark-and-Wood.blend](Yoshino-Bark-and-Wood.blend)** opens in full bloom at frame 1382. Use the garden-wall camera at 5:6 for the whole tree. Look at the three new close cameras in 4:3.
- **[Yoshino-Bark-and-Wood-Profile.blend](Yoshino-Bark-and-Wood-Profile.blend)** holds the same tree in the original 390 × 844 Blender portrait. The mature crown extends beyond the upper and side boundaries by design. This is a layout study, not a live application.

Both files use native objects, animation curves, shape keys, materials and Geometry Nodes. They open in Blender 4.3.2 without external assets or a startup script. The 1,702-frame timeline runs at 24 fps. Scrub from frame 1 to see the two early shoots on the 10 mm stem. The third ring above the roots measures 370.5 mm at full bloom, 383.7 mm the next winter and 395.9 mm the following summer. These diameters describe an authored time-lapse, not a growth forecast.

| Camera | Frames | Where to look |
| --- | --- | --- |
| Yoshino &#124; the first cut | 84, 121, 238 | The second of the first two nursery shoots, low on the stem. |
| Yoshino &#124; a low branch | 480, 494, 540, 642, 836 | The stem thickens around a small cut. The opening narrows to a crease. |
| Yoshino &#124; a larger shoulder | 904, 914, 970, 1084, 1189, 1382 | The larger opening takes several more flushes to close over. |
| Yoshino &#124; at the garden wall | 22, 442, 1072, 1382, 1522, 1702 | Follow the same stem into the mature crown. |

## What changed

The earlier material already suggested twelve marks on the adult stem. Those marks used the resting coordinates of the grown trunk. Here the old shader nodes remain available, but their painted marks are disconnected. Each new collar starts where the centreline of its own bent shoot actually exits the bark at the last intact sample. The same wind field moves it. It sits against the original trunk surface as that surface displaces and grows.

Collection **14 | Where the branches were** contains one editable mesh for the twelve sites. Its keys encode the shoulder, exposed face, dark seam and outer edge. The first node group records the relief. The lattice transfers the original breeze. The last group projects each point onto the current trunk, returns its signed height and brings the bark texture across the join. The outer skin and the stem share their grain. Look at the object with its modifiers on. The raw coordinates are control points, not a second trunk.

The opening responds to the increase in radius at its own height after release. Small openings narrow sooner. The oldest ridges settle lower as new wood accumulates. The uppermost two still have a narrow opening in the last frame. The living stem also acquires uneven horizontal lenticels, broken fibres and patches of grey as it matures.

On the lower branch the exposed face spans **10.14 mm** through its centre at frame 491 and **0.25 mm** at frame 559. The larger one spans **24.48 mm** at frame 910, **5.82 mm** at 1072 and **0.57 mm** at 1189. These widths come from the fifth ring of the model at the height of the cut, after wind and growth, not from the size of the image.

References: [WashU Arboretum](https://trees.wustl.edu/items/04/) describes the grey bark and brown horizontal lenticels of a Yoshino. [NC State Extension](https://content.ces.ncsu.edu/extension-gardener-handbook/11-woody-ornamentals) and [Washington State University Extension](https://extension.wsu.edu/pnw-gardeners-handbook/chapter-23-pruning-woody-landscape-plants/) describe woundwood advancing from the edge of a branch collar. A visible seam does not imply internal repair. The timing, colours, shapes and remaining openings are artistic choices. No assets were taken from these sources.

## Provenance and checks

The parents are the exact [A Single Leaf projects on main at 18242fae](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/18242faec721ffe6f000a37cdbdf56e170c6befb/assets/tree-birds/tree/archive/2026-12-13/12-botanical-continuity/Blossom). The authoring script checks each input’s SHA-256 before creating a separate file.

| Parent | Git blob |
| --- | --- |
| Yoshino-A-Single-Leaf.blend | `45008208069d814d602d9a9889dd92772eeaf121` |
| Yoshino-A-Single-Leaf-Profile.blend | `623b2dbf0eb59866d6d31aded9fc3c63c5f14588` |

- [Studio readback](Proof/Readback.json): At 65 sampled frames all 201,670 active probe positions found the bark. All 430 active collar samples intersected the stem and the 385,710 triangles checked faced outward. Reverse rays on seven points per active patch agreed with the trunk within 0.0001 mm. The 896 original pith centres match the parent before deformation. Foliage, earlier blade controls, flowers, young forks and later shoots are retained. A surface intersection here means contact, not a welded union. These are sampled viewport checks, not a claim about every subframe.
- [Portrait readback](Proof/Portrait-readback.json): the 8,511,468 inherited wood and station key positions still match in both saves. The new collar meshes share 1,725,840 position keys. The portrait’s verge, camera, placement and label count remain unchanged.
- [Low branch optics](Proof/Before/lower-lens.json) and [higher branch optics](Proof/Before/larger-lens.json): the comparison uses moving cameras sampled from the new file and applied to an unsaved view of the previous one. The [old](Proof/Before), [new](Proof/Studio) and [portrait](Proof/Portrait) PNGs come directly from Cycles. Contact sheets resize and label those images.
- [Film verification](Proof/Motion-readback.json): the silent H.264 film has 100 distinct native Cycles frames at 416 × 312 and 10 fps. It uses more samples around branch release and longer intervals through slow growth. The camera changes at 5.8 seconds. The edit is an accelerated close-up, not a continuous 24 fps recording of the full timeline. No image generation, frame blending or interpolation was used.

## Reproduce

Run `sha256sum -c SHA256SUMS` and `python3 Source/verify.py` in this directory to check the supplied package. To rebuild, copy Source into a clean directory and set OLD to the A Single Leaf folder. Do not reuse an old frame cache: the renderer skips existing images.

```bash
mkdir -p Proof
studio=Yoshino-Bark-and-Wood.blend
portrait=Yoshino-Bark-and-Wood-Profile.blend
run() { blender -b "$1" --disable-autoexec -t 1 --python-exit-code 7 -P "${@:2}"; }
run "$OLD/Yoshino-A-Single-Leaf.blend" Source/collar.py -- "$studio"
run "$OLD/Yoshino-A-Single-Leaf-Profile.blend" Source/collar.py -- "$portrait"
run "$portrait" Source/check_profile.py -- "$OLD/Yoshino-A-Single-Leaf-Profile.blend" "$studio" Proof/Portrait-readback.json
run "$studio" Source/readback.py -- "$OLD/Yoshino-A-Single-Leaf.blend" Proof/Readback.json
bash Source/proof.sh all scratch/movie "$OLD"
bash Source/boards.sh
python3 Source/verify.py
```

Use Blender 4.3.2 with Cycles and OpenImageDenoise, Python 3, FFmpeg, ffprobe and ImageMagick 7. If needed, set TITLE_FONT, CAPTION_FONT and CAPTION_FONT_BOLD to Playfair Display Regular and DM Sans Regular/Bold. Compression, Blender IDs and sampling may differ between runs.
