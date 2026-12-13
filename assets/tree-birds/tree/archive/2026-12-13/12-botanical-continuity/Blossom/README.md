# A Single Leaf · Yoshino cherry

[Watch the leaf change](Proof/Yoshino-A-Single-Leaf.mp4) · [Before and after](Proof/Difference.jpg) · [Eight moments](Proof/A-Single-Leaf.jpg) · [Two leaves](Proof/Anatomy.jpg) · [On the ground](Proof/Settling.jpg) · [Growth](Proof/One-Tree.jpg) · [Seasons](Proof/Seasons.jpg) · [Portrait](Proof/Portrait.jpg)

Follow the third leaf from the fork. In [summer](Proof/Studio/fan-1456.png) its vein runs from the upper left toward the lower right. The stalk appears first. A folded blade opens out, with a smaller tooth beside the larger ones on each edge. The centres of the leaves and their edges take on colour at different rates. The blade curls, leaves the branch and comes to rest in the grass.

At the earliest tip the emerging stalk tapers below a pixel in places. The lower leaf briefly overlaps the seventh in summer. Neither leaf has been extracted from its neighbours for the close-ups.

The [matching views](Proof/Difference.jpg) compare the same branch at the same instant. **Two Summers** is on the left. **A Single Leaf** is on the right. The [second leaf study](Proof/Anatomy.jpg) follows a later leaf farther up the very same shoot.

## One tree, two editable files

Open either file in **Blender 4.3.2**. Native objects, geometry nodes, materials, shape keys and animation curves drive the tree. The files require no external asset library or startup code. Both open at 1456.

- **[Yoshino-A-Single-Leaf.blend](Yoshino-A-Single-Leaf.blend)** contains the studio and close cameras. Start at frame 1 to see the whole tree grow. Use **Yoshino | at the garden wall** at 5:6 for the whole tree and the new cameras at 4:3 for details.
- **[Yoshino-A-Single-Leaf-Profile.blend](Yoshino-A-Single-Leaf-Profile.blend)** places the same tree in the existing 390 × 844 Blender portrait. The crown continues off the top and sides of the layout by design. It is a portrait study, not a deployed app or live device recording.

| Where to look | Frames | What changes |
| --- | ---: | --- |
| At the garden wall | 1–1382 | The first stem puts out two low shoots. The trunk thickens and the boughs build a crown. |
| Third leaf from the fork | 1403–1456 | The lower blade grows and opens while the last tip is still forming. |
| Last leaf on the shoot | 1428–1518 | The seventh blade grows later, with its own fold and exposure. |
| Third leaf from the fork | 1499–1531 | Amber spreads unevenly, the edges roll and the leaf lets go. |
| Settling on grass | 1542 | The lens points at the third leaf’s resting place. Fallen leaves overlap one another and the grass. |
| Under the autumn crown | 1542 | A wider view of the leaf litter. |
| At the garden wall | 1567–1702 | The wood stays through winter. The next spring flowers open on last year’s growth. |

The 1,702-frame scene still contains thirteen early growing periods and two detailed adult springs. The near-root diameter grows from 10.0 mm at frame 1 to 370.5 mm at 1382, rests near 383.7 mm in winter and reaches 395.9 mm at 1702. All 282 recent shoots and 472 short spurs remain. The tree carries 46,450 leaf instances in the first detailed summer, none at 1567 and 48,883 the next summer. This is an authored time-lapse, not a physiological forecast.

## What changed on the living blade

Each of the **22** existing blade forms still uses its own stalk, midrib, apex and four inherited poses. Collection **H | Source blades from Two Summers** preserves the previous editable mesh controls. Collection **D | Serrate blades with petiole** carries the working forms. Each blade now has a finely pleated surface, pairs of large and small teeth, rounded glands just below the blade, curved secondary veins, a paler underside and a fifth shape key for drying edges. Its colour pattern travels with the surface, even when the blade turns over. The shoot’s own age, the shared growing season, wind and leaf exposure still work together.

At frame 1432 the third blade spans 33.9 mm, but the seventh on that shoot spans just 1.8 mm. By 1445 the upper one spans 40.2 mm. As the third blade curls in autumn its span narrows from 35.3 mm at 1456 to 29.2 mm at 1518. The stills show projected views. These measurements use the deformed 3D mesh.

The margins, lighter underside and petiole details draw on [Oregon State’s Yoshino profile](https://landscapeplants.oregonstate.edu/plants/prunus-yedoensis), the [University of Illinois leaf description](https://woodyplants.nres.uiuc.edu/plant/pruye16) and [NC State’s plant profile](https://plants.ces.ncsu.edu/plants/prunus-x-yedoensis/). Tooth counts, pigment patterns, wind and moisture cues are authored choices. The references supplied no assets.

## What changed after release

Two Summers let a fallen blade stand on its edge. Its foot also kept moving sideways with the branch several metres above it. In the new save the broad face settles across the grass, sometimes face up and sometimes face down. The adult leaf banks use a stored position on each branch to ease the leaf out of that motion during flight. The position reference has no influence before release.

The clearest measurement is the third leaf’s stalk. At 1525 it is still attached, 6.35 m above ground. At 1533 it is 4.64 m high. At 1540 it is 37 cm high. By 1542 it lies 31 mm above the studio ground plane. Between frames 1542 and 1547, the old attachment point travelled **25.81 mm** sideways across three grounded samples. The new one travelled **0.00 mm**. The blade can still flex. This is a check of the resting end of one identified leaf, not a collision simulation. At 1542, 21,297 of 21,297 sampled low leaves had their reference plane close to horizontal. The filter selects expanded blades (a cross-axis scale above 0.1) with a stalk below 47 mm. “Close to horizontal” means the reference normal has |Z| above 0.97. The curled edges may still rise off that plane. A height filter is not proof of ground contact. Nearby leaves can overlap.

## Provenance and verification

This edition continues [Two Summers on main at f1bfa298](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/f1bfa2980d957c1f5ef6322f0b489488c4522b92/assets/tree-birds/tree/archive/2026-12-13/11-living-tree/Blossom). The source checks each parent’s exact SHA-256 and writes to a different path.

| Input | Git blob |
| --- | --- |
| Yoshino-Two-Summers.blend | `573fda0dffe616d9be46ef3a06f84f41fc030b8a` |
| Yoshino-Two-Summers-Profile.blend | `d150d7c97f1cf91608651e16545001f82c9f4ca2` |

- [Studio readback](Proof/Readback.json) compares 1,503 original wood members and 896 pith centres. Each new gland face is confined to one ringed gland, with no more than nine corners and a bounding-box diagonal below 1.30 mm in the open pose. The readback records leaf dimensions, ground samples, attachment tests, 19 poses on the renewal shoots and 58 whole-tree framing checks. These are sampled checks rather than guarantees for all subframes.
- [Portrait readback](Proof/Portrait-readback.json) confirms that both files retain the previous 8,511,468 keyed wood and station positions, preserve all 13,024 keyed positions of the original blade controls and agree on 50,840 adult-season reference positions. These are different checks, not counts of visible leaves. Portrait ground, label count, camera and framing are unchanged.
- [Blade lens](Proof/Before/fan-lens.json) and [ground lens](Proof/Before/grass-lens.json) record the matching optics and transforms used to render the parent without changing it. The original [studio](Proof/Studio) and [portrait](Proof/Portrait) PNGs are native Cycles renders. The boards resize and label the stills without painting on them.
- [Motion check](Proof/Motion-readback.json) verifies 81 distinct H.264 frames, 416 × 312, 10 fps, 8.1 seconds. From 1403 to 1531 the silent film samples every second native frame. The cut to grass uses every frame from 1532 through 1547. It is not a continuous tracking shot of a single falling object or the entire 1,702-frame timeline. There is no tweening or generated imagery.

## Reproduce

For the supplied files run `sha256sum -c SHA256SUMS` and `python3 Source/verify.py`. To regenerate, put the Source folder in an empty directory. Set OLD to the **Two Summers** directory above. Do not mix fresh renders with earlier PNGs: the renderer skips existing frames.

```bash
mkdir -p Proof
studio=Yoshino-A-Single-Leaf.blend
portrait=Yoshino-A-Single-Leaf-Profile.blend
run() { blender -b "$1" --disable-autoexec -t 1 --python-exit-code 7 -P "${@:2}"; }
run "$OLD/Yoshino-Two-Summers.blend" Source/leaf.py -- "$studio"
run "$OLD/Yoshino-Two-Summers-Profile.blend" Source/leaf.py -- "$portrait"
run "$portrait" Source/check_profile.py -- "$OLD/Yoshino-Two-Summers-Profile.blend" "$studio" Proof/Portrait-readback.json
run "$studio" Source/readback.py -- "$OLD/Yoshino-Two-Summers.blend" Proof/Readback.json
bash Source/proof.sh all scratch/movie "$OLD"
bash Source/boards.sh
python3 Source/verify.py
```

Use Blender 4.3.2 with Cycles and OpenImageDenoise, Python 3, FFmpeg, ffprobe and ImageMagick 7. For the boards set TITLE_FONT, CAPTION_FONT and CAPTION_FONT_BOLD to Playfair Display Regular and DM Sans Regular/Bold if needed. Compression, Blender IDs and sampling may differ between runs.
