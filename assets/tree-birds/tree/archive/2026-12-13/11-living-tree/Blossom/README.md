# Two Summers · Yoshino cherry

[Follow a single shoot](Proof/Yoshino-Two-Summers.mp4) · [What changed](Proof/Two-Summers.jpg) · [Whole tree](Proof/One-Tree.jpg) · [Two seasons of growth](Proof/One-Shoot.jpg) · [Canopy](Proof/Seasons.jpg) · [Profile](Proof/Portrait.jpg)

Watch the bud just right of centre at the start of the film. A shoot grows out from that spot. It carries leaves, sheds them in autumn and **keeps its wood through winter**. The next spring, flowers open near its base, leaves emerge on short side shoots and the tip extends a second time.

The clearest comparison is [winter followed by spring](Proof/Two-Summers.jpg). Both columns look into the same part of the same tree. The left column uses the unchanged **Orchard Years** file. Look for the new fork near the middle of the winter view on the right. It opens into flower in the next row. [The longer comparison](Proof/Continuation.jpg) includes both summers, when the leaves partly hide that twig.

## Open the editable scene

- **[Yoshino-Two-Summers.blend](Yoshino-Two-Summers.blend)** opens on the full tree in bloom, at 1382. The complete animation spans frames 1–1702 at 24 fps. Scrub from frame 1 for the sapling, or jump to 1327 for the new work. Blender 4.3.2, no external asset files, add-ons or startup scripts.
- **[Yoshino-Two-Summers-Profile.blend](Yoshino-Two-Summers-Profile.blend)** places the same tree in the existing 390 × 844 Blender portrait. The top and sides of the mature crown intentionally continue beyond the portrait. This is a composition study, not a running application.
- **[Native film](Proof/Yoshino-Two-Summers.mp4)** uses the studio lens `Yoshino | two summers` at 4:3. It samples every fourth frame from 1327 to 1699 and ends at 1702. The silent 9.5-second film contains 95 distinct direct Cycles frames at 416 × 312, 10 fps. The [original PNGs](Proof/Studio) use higher samples. The edit contains no painted layers, frame interpolation or simulated camera movement in post.

## Where to look

| Frame | What to follow | Diameter just above the roots |
| ---: | --- | ---: |
| 1 | A narrow stem with two low shoots | 10.0 mm |
| 442 | The first forks spread above the temporary lower branches | 64.4 mm |
| 1072 | The upper boughs begin to fill out | 281.3 mm |
| 1382 | Spring bloom, before the new extension | 370.5 mm |
| 1456 | First summer, 282 extension shoots carrying 1,957 new blades | 381.7 mm |
| 1567 | No leaves. The now-woody shoots carry 754 vegetative buds | 383.7 mm |
| 1623 | Next spring, 187 additional clusters on the previous summer’s wood | 383.7 mm |
| 1702 | 472 short side shoots and a second extension carry 4,390 new blades | 395.9 mm |

The counts in the table describe the **new** shoots, not all organs on the tree. The early sapling retains thirteen growing periods. By the first adult bloom the whole tree carries 71,867 flowers. The second bloom reaches 72,404. The tree holds 46,450 leaf instances at 1456, zero at 1567 and 48,883 at 1702. Counts come from Blender’s evaluated scene, not from visible pixels.

At frame 1456 the first section of the shoot on camera measures about 194 mm along the deformed centre line. It is still about 201 mm at 1567. At 1702 the first section measures 200 mm and carries a second section about 179 mm long. Small changes in measured length include wind deformation and the weight of foliage. The two sections have separate growth curves.

## How it is attached

Open collection **13 | Shoots across two summers**. The extension shoots grow from existing rings on twelve outer branch fans. The short spurs grow from the first season’s nodes, not from an unrelated replacement crown. The new wood, buds, blades, petals and flower stations share 75 keyed poses and deform in the same wind field. The bud template lives under **G | Vegetative winter bud**. Its nested scales part around a folded green tip.

The new `Annual wood` modifiers on the trunk and eight main boughs apply two radial increments and pause between them. Twelve former branch junctions leave [marks on the bark](Proof/Stem.jpg) as the lower branches retire. They are surface colour and relief cues, not a model of tissue healing.

Set the studio to landscape 4:3 for the two close cameras. Both follow real vertices of the first shoot. [The second camera](Proof/Fork.jpg), `Yoshino | spur at the fork`, stays close to the basal node. `Yoshino | carrying the old rings` is fixed on the lower trunk. The whole-tree cameras retain the old 5:6 framing. In particular, `Yoshino | at the garden wall` eases back as the tree grows.

This is an authored growth study. The [NC State Yoshino profile](https://plants.ces.ncsu.edu/plants/prunus-x-yedoensis/) and [UF/IFAS description](https://ask.ifas.ufl.edu/publication/ST523) inform the tree's habit and bark. The distinction between basal flower sites and new vegetative spurs takes inspiration from [Oregon State’s cherry training guide](https://extension.oregonstate.edu/catalog/pub/pnw-667-cherry-training-systems). The guide describes sweet cherries. The timing, shoot counts, fruit set, dimensions and yearly growth here are artistic choices, not measurements of a particular Yoshino cultivar. No external assets were taken from those references. This release does not add a Three.js runtime, account activity, calendar sync or device tests.

## Parent and checks

Continue from [Orchard Years, main at c63437e3](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/c63437e31f7863de7fc8cdbc82f38324b8c98b43/assets/tree-birds/tree/archive/2026-12-13/10-growth-continuity/Blossom). The build checks the SHA-256 of each input and saves to a new path.

| Input | Git blob |
| --- | --- |
| Yoshino-Orchard-Years.blend | `413e8caa04d5595f80bb5231c7bc736b9a461c0f` |
| Yoshino-Orchard-Years-Profile.blend | `c988156ec21068b162352597bc266b867f234b2c` |

- [Studio readback](Proof/Readback.json): 1,503 original woody members, 6,286 keys, 896 unchanged pith centres. All 595,800 measured station-to-ring matches at the new keyed poses are within 0.001 mm before wind. At 19 evaluated poses, the maximum new shoot attachment offset is 0.045828 mm. The three whole-tree lenses keep at least 5.08% margin across 58 sampled poses. These are contact and framing samples, not a guarantee about every in-between frame. Leaves can overlap and hide a branch.
- [Portrait readback](Proof/Portrait-readback.json): the new pair shares 8,511,468 keyed positions, retaining 5,788,518 previous positions. The portrait’s ground geometry, material assignments, framing, placement and label count match the earlier save.
- [Shoot lens](Proof/Before/Lens.json) and [fork lens](Proof/Before/Fork-lens.json): six new comparison renders of the old tree use the matching world transform, focus and aperture from each new frame. Nothing is saved to the parent files. Labels sit outside the renders.
- [Film readback](Proof/Motion-readback.json): verifies the native frame list, dimensions, file digest and all 95 decoded frames.

## Reproduce

For the supplied files, use `sha256sum -c SHA256SUMS` and `python3 Source/verify.py`. To rebuild, copy only this Source directory into a fresh working directory and set OLD to the parent directory above. Use Blender 4.3.2 with Cycles and OpenImageDenoise.

```bash
mkdir -p Proof
studio=Yoshino-Two-Summers.blend
portrait=Yoshino-Two-Summers-Profile.blend
run() { blender -b "$1" --disable-autoexec -t 1 --python-exit-code 7 -P "${@:2}"; }
run "$OLD/Yoshino-Orchard-Years.blend" Source/shoots.py -- "$studio"
run "$OLD/Yoshino-Orchard-Years-Profile.blend" Source/shoots.py -- "$portrait"
run "$portrait" Source/check_profile.py -- "$OLD/Yoshino-Orchard-Years-Profile.blend" "$studio" Proof/Portrait-readback.json
run "$studio" Source/readback.py -- "$OLD/Yoshino-Orchard-Years.blend" Proof/Readback.json
bash Source/proof.sh all scratch/movie "$OLD"
bash Source/boards.sh
python3 Source/verify.py
```

Start with empty outputs because the renderer skips existing frames. Proofs use Python 3, FFmpeg, ffprobe and ImageMagick 7. Point TITLE_FONT at Playfair Display Regular and CAPTION_FONT and CAPTION_FONT_BOLD at DM Sans Regular and Bold if needed. Compression, internal Blender IDs and sampling can differ across runs.
