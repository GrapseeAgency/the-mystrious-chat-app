# The Orchard Years · Yoshino cherry

[Watch the tree grow](Proof/Yoshino-Orchard-Years.mp4) · [Trunk growth](Proof/One-Tree.jpg) · [Eight stages](Proof/Orchard-Years.jpg) · [The first boughs](Proof/First-Boughs.jpg) · [An adult year](Proof/Return.jpg) · [Portrait study](Proof/Portrait.jpg) · [Compared with Late Light](Proof/Continuation.jpg)

The easiest way to follow this tree is to watch the bend just above its first fork. At first the little side shoots sit low on a narrow stem. The stem thickens, the lower twigs give way to a framework of permanent boughs, and the high branches spread and bend. The same bend is still there when the tree flowers.

Open **Yoshino-Orchard-Years.blend** in Blender 4.3.2 and start at frame 1. The file opens at full flower (1382). The editable scene runs for 1,702 frames at 24 fps. It plays with native animation data, not a sequence of pre-rendered cards. No add-on, external library or Python execution is needed to open it.

**Yoshino-Orchard-Years-Profile.blend** is the same tree embedded in the previous 390 × 844 Blender portrait study. The mature crown reaches beyond the top of the portrait by design. This is not a deployed app or physical-device recording.

## Growth and rest

The former 760-frame tree used only a few seasonal passages. The young tree now has thirteen distinct growing periods, starting partway through the first, followed by a slower adult year and another spring and summer. Buds and foliage follow the season. The wood grows in pulses between periods of rest. Wind continues in winter. This is an authored time-lapse, not a year-by-year prediction of the size of a real cherry.

| Frame | Diameter near collar, mm | Active permanent wood objects | Young axes |
| ---: | ---: | ---: | ---: |
| 1 | 10.0 | 1 | 2 |
| 49 | 20.5 | 1 | 6 |
| 139 | 30.2 | 1 | 28 |
| 244 | 39.5 | 3 | 57 |
| 349 | 49.1 | 5 | 87 |
| 454 | 67.8 | 6 | 105 |
| 559 | 102.3 | 23 | 83 |
| 664 | 138.3 | 84 | 116 |
| 769 | 185.8 | 167 | 126 |
| 874 | 227.9 | 389 | 131 |
| 979 | 255.3 | 639 | 0 |
| 1084 | 287.1 | 803 | 0 |
| 1189 | 315.7 | 1,214 | 0 |
| 1294 | 370.5 | 1,503 | 0 |

Diameters come from the third ring of the evaluated trunk. The permanent count includes the trunk; it excludes the 12 separate sprays of lateral branches. Young axes are live nursery laterals, their forks and the new short shoots. They drop out as the lower crown clears. These are different parts of one continuously animated tree, not additive estimates of how many branches would be visible in a photograph.

- **22 → 127 → 232 → 337 → 442.** Watch the early leaf crowns gain branches. The new short shoots grow from real internodes, retain their own lengths and directions, and carry alternating leaves. Their order depends on when the parent wood reaches each node.
- **488 → 510 → 547.** The first buds produce a small display of flowers, then leaves. Retired lower wood no longer carries flower or fruit stations at the root.
- **652 → 757 → 862 → 967 → 1072 → 1177 → 1282.** The crown takes shape. The growing ends of the large outer boughs now carry their own early leaves before the permanent sprays fill in.
- **1362 → 1382 → 1403 → 1456.** Cupped flowers open pale pink and ivory, petals drift, then leaves and small summer cherries take over. At full bloom the evaluated tree carries 24,310 flower clusters comprising 71,867 flowers. At 1456 it carries 44,493 leaf instances. These counts are in the scene, not distinct visible pixels.
- **1522 → 1567 → 1623 → 1702.** Gold leaves fall to the grass, winter exposes the wood, and flower returns. A final small extension in the outer crown makes the second summer different from the first.

## Cameras and editing

**Yoshino | at the garden wall** is the new default in the studio. It eases back more slowly than the tree grows, so the crown gradually occupies more of the frame. Use **Yoshino | whole specimen** for an entirely fixed view. **Yoshino | growing leader** follows close for the smallest stages. The three 135 mm macro cameras are meant for the adult interval, frames 1327–1702, in a 4:3 landscape view. Try **Yoshino | ivory and rose** at 1382 or **Yoshino | under the fruit** at 1456.

The timeline has markers for the new periods. In collection **09**, the shared wind lattice keeps the previous ten poses and adds **11 | Juvenile reach** and **12 | After the adult winter**. The latter is a small change of posture and reach, not a second complete adult skeleton. Collection **10** keeps the old 94 temporary axes. Collection **11** adds 128 short shoots, 751 leaf sites and 11 flower sites. Collection **12** adds 5,991 temporary leaf sites on the twelve growing lateral fans. Their parent rings are recorded by fan axis and internode. The age and position keys are editable.

`annual_clock` on the scene stores [current frames, Late Light growth time]. `source_clock` maps to the original permanent growth keys. Seasonal windows are in `annual_windows`. The **Wood age** value in each seasonal node group drives age separately from wind and seasonal time. If changing the calendar across the whole tree, edit the timing map in [rings.py](Source/rings.py) and generate new saves from the Late Light inputs, not from this release.

## Provenance and checks

This is a continuation of [Late Light on main at 2e162a54](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/2e162a54bc3330a9ad9715634eeebb4b3f2eb4b8/assets/tree-birds/tree/archive/2026-12-13/09-seasonal-detail/Blossom). The source checks exact parent SHA-256 digests before writing another file.

| Input | Git blob |
| --- | --- |
| Yoshino-Late-Light.blend | `5770f7f24d780f4e2dd2d1e0dc0b9e11155da204` |
| Yoshino-Late-Light-Profile.blend | `ffd50f0a498475bf139e5fb5ea7e8532d8e3291f` |

- [Studio inspection](Proof/Readback.json) compares the 1,503 named wood objects and 6,286 inherited wood keys with the parent. All 896 measured pith centres match exactly before deformation. Support checks sample 134 nursery poses, 49 permanent wood poses and 372 intersections on flower templates. The new leaf bank follows 284,060 measured ring positions before wind. The three whole-tree lenses were checked at 58 frames, with at least 6.5% margin around the sampled tree and airborne material. These are sampled or pre-deformation checks, not a guarantee against all intersections. Nearby leaves can overlap.
- [Portrait inspection](Proof/Portrait-readback.json) compares studio and portrait geometry and timing. Both keep the previous 4,587,580 keyed wood and station positions and now share 5,788,518. The profile retains the former ground geometry, material assignments, camera, placement and label count.
- [Film inspection](Proof/Motion-readback.json) verifies 212 distinct decoded frames, 350 × 420, 12 fps, 17.67 seconds. The silent preview takes every ninth frame early and every sixth frame later, plus the last frame. All are direct Cycles renders. There is no crossfade, image interpolation or invented motion. While reviewing the first cut, we found that the new lateral boughs stayed bare before their terminal leaves appeared. [The retake record](Proof/Retake-readback.json) covers the added young leaves. All film samples in that bank’s render window were rerendered. The eight controls outside it matched pixel for pixel, so other unaffected renders were retained. The reproduction command renders all frames from the final project.
- [Studio](Proof/Studio) and [portrait](Proof/Portrait) PNGs are the higher-sample native stills. The sheets only arrange, resize and label the PNGs. The left side of the comparison uses the approved Late Light renders. Development and seasonal time have separated, so the two editions show comparable, not identical, phases.

The scene is informed by [Washington State University’s account of stem growth](https://extension.wsu.edu/pnw-gardeners-handbook/basic-botany/), [NC State’s Yoshino cherry profile](https://plants.ces.ncsu.edu/plants/prunus-x-yedoensis/) and the [National Park Service blossom stages](https://www.nps.gov/subjects/cherryblossom/bloom-watch.htm). Timings, posture, bloom density and fruiting are authored choices. No assets were taken from these references. This pass does not add calendar sync, user activity, a Three.js runtime or a live device test. The studio lawn and backdrop are separate from the embedded portrait verge.

## Reproduce

Use official Blender 4.3.2 with Cycles and OpenImageDenoise. Start in an empty folder with this Source directory and set OLD to the parent Blossom directory. Do not overwrite the inputs.

```bash
mkdir -p Proof
studio=Yoshino-Orchard-Years.blend
portrait=Yoshino-Orchard-Years-Profile.blend
run() { blender -b "$1" --disable-autoexec -t 2 --python-exit-code 7 -P "${@:2}"; }
run "$OLD/Yoshino-Late-Light.blend" Source/rings.py -- "$studio"
run "$OLD/Yoshino-Late-Light-Profile.blend" Source/rings.py -- "$portrait"
run "$portrait" Source/check_profile.py -- "$OLD/Yoshino-Late-Light-Profile.blend" "$studio" Proof/Portrait-readback.json
run "$studio" Source/readback.py -- "$OLD/Yoshino-Late-Light.blend" Proof/Readback.json
bash Source/proof.sh all scratch/movie
bash Source/boards.sh "$OLD"
python3 Source/verify.py
```

Use a fresh output and scratch directory because the render helper skips existing frames. Proofs require Python 3, FFmpeg, ffprobe and ImageMagick 7. Set TITLE_FONT, CAPTION_FONT and CAPTION_FONT_BOLD to Playfair Display Regular and DM Sans Regular/Bold where needed. Blender files and sampling can differ across runs. To check the supplied files without rebuilding, use `sha256sum -c SHA256SUMS` from this folder.

