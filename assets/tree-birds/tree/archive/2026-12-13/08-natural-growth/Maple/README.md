# Japanese maple | The first forks

Open **Maple-First-Forks.blend** in Blender 4.3.2 and render **frame 1**. Ten leaves open on a small green and russet stem with just **two lateral starts**. The second is still unfolding. Step forward to **31** for the new low shoots, **82** for their first colour, **118** for bare wood and **172** for leaves returning to the same tree. **2596** is the mature autumn crown.

This is a direct edit of [Maple-Clearing on main](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/3fa80e41baf05438e63d9dae99458c1aba51af5e/assets/tree-birds/tree/archive/2026-12-13/07-species-realism/Maple). The previous scene opened with 2,889 wood segments already present. Now only seven are visible at the start: five along the main stem and two starting side branches. The tree grows from those same objects. There is no swap between sapling and adult models.

## What to open

- **Maple-First-Forks.png** presents eight direct Cycles renders. The new tracking camera F moves back as the tree grows; the figures below each image measure the same wood ring, not its apparent width in pixels.
- **Maple-Profile-Growth.png** shows four ages with one fixed portrait camera and the existing 390 × 844 grass, text and masks. The small tree starts low in the profile; it does not fill the screen by stretching. This is a layout study, not an app screenshot.
- **Maple-First-Forks.mp4** is a seven-second study: the first flush, summer cuts between successive years, autumn release, winter and another spring. Each frame is evaluated by Blender. The editable timeline has **2,772 frames at 18 fps**; it does not skip the intervening years.

## What physically changes

Each original segment has an individual emergence and extension window. A daughter shoot waits until its own supporting segment is in place. During extension its cross section starts thin; after extension it thickens over successive seasons. The first branch, for example, widens from **2.94 mm** to **80.86 mm** at its base. Older wood gains bark and raised grain. The trunk's outer sleeve begins inside the wood and grows into the existing fluted collar. In the mature autumn view the outer bark measures **370.65 mm** across on average, distinct from the interior ring below.

| Frame | Basal wood diameter | First low branch diameter | Original wood segments visible |
| ---: | ---: | ---: | ---: |
| 1 | 5.05 mm | 2.94 mm | 7 |
| 82 | 6.15 mm | 3.68 mm | 55 |
| 365 | 10.49 mm | 6.63 mm | 281 |
| 760 | 17.62 mm | 11.56 mm | 724 |
| 1260 | 31.41 mm | 18.63 mm | 1,847 |
| 1801 | 65.19 mm | 30.25 mm | 2,889 |
| 2190 | 141.48 mm | 47.67 mm | 2,889 |
| 2596 | 286.26 mm | 80.86 mm | 2,889 |

The final column counts the inherited early framework, including short internodes and buds that become wood, **not** whole branches. It excludes the later four annual extensions. The tallest measured early shoot tip reaches 0.41 m at frame 1, 1.06 m at 365, 2.16 m at 760 and 3.42 m at 1260.

An 800 mm upright shoot in the older model had only a 0.067 mm source radius at its base. In the small phone view its leaves appeared unsupported. The new wood follows the original centreline and widens in proportion to the length it supports. At frame 760 that shoot measures 5.68 mm across at the base and 1.52 mm at the tip. Across the tree, 728 segments have a supplementary shape channel for this support. As later wood takes over, that channel is offset to avoid counting the same thickness twice.

The new leaf field places 5,508 individual stations in opposite pairs on source nodes. The pairs expand only after their shoots have extended. They use the original maple blade shapes, wind, colour change, curl and release. Young leaves retire through dormancy before the original 3,678 individual leaf objects open in the following spring. The mature crown still reaches 31,113 generated blades above 10 cm in frame 2596, none above that height at 2645 and 29,305 at 2669. The garden retains its base meshes and adds a fine fringe for close views. The phone's separate grass plate has not changed.

## Editing

- **Source woody axes**: select an axis and inspect its source ID, parent, original day, emergence and tip frames. Its shape-key action controls **In the bud**, **First-year wood** and **Annual cambium**. On the thinner load-bearing axes, **Wood behind the buds** and **Taken into the cambium** provide support along the original shoots. Visibility is keyed separately. The timing properties record what was authored; they are not live sliders.
- **15 | Nursery**: inspect the leaf station points before their Geometry Nodes modifier, and edit the colour, emergence and motion controls. The text **First forks · stem and leaf correspondence.json** relates each young blade to its original node and side.
- **F** follows the sapling at 4:3. **A** still shows the fixed garden at 1520 × 1152. **B** retains all three inherited portrait locks. **C–E** retain the mature detail views. Add **1,800** to frame numbers in the inherited notes: the previous first frame maps to 1801, the old 796 to 2596.
- All native animation is stored in the file. No external textures, script auto-execution, simulation cache or add-on is needed. Full-detail playback and Cycles rendering can be heavy; scrub individual frames first.

This is an authored developmental sequence, not a measured cultivar growth curve. The first ten seasonal cycles compress the saved organ chronology. The first visible pose is a rooted sapling, not germination. The structure and sizes are model-space values, not a timeline prediction. The opposed leaves, spring shoot colour and seasonal habit are informed by [NC State Extension](https://plants.ces.ncsu.edu/plants/acer-palmatum/) and the [Purdue Arboretum](https://www.arboretum.purdue.edu/explorer/plants/23/). The animation does not implement live care, weather or calendar inputs in a browser.

## Checks

- **checks/provenance.json** records the source commit, Git blobs and SHA-256 values. **source/whorls.json** is the extracted organ ledger. Reauthoring needs only that ledger, **source/awakening.py** and the pinned parent scene. The optional extractor **source/records.py** takes the dated 1800 pose and framework first-day records, whose hashes are recorded in the ledger.
- **checks/identity.json** compares 18,232 inherited mesh objects between old frame 1 and new frame 1801. The IDs, parents, base coordinates, loop indices and world matrices match, along with registration of all three B cameras. The check does not claim equality of animation, evaluated shape keys, shaders or pixels.
- **checks/growth.json** measures 43 saved poses with scripts disabled. Every source shoot's schedule follows its parent. Across 13 young poses, every one of 11,048 sampled blade origins was within 0.01 mm of a wind-deformed station. The largest distance beyond the corresponding parent’s interpolated mean radius was 0.0391 mm. Join offsets are measured to parent centrelines, not gaps between surfaces. The test does not certify all contacts at every subframe.
- **checks/profile.json** verifies the profile template with only the tree data changed. **checks/movie.json** records the native frame numbers and hashes, plus the decoded film verification. The small film and still renders use denoised Cycles with fewer bounces than the editable scene. The render jobs release minute scar objects and an unused later leaf cohort from memory in the wide studies; they never save the lighter copy.

## Reproduce

Run from this directory, using the official Blender 4.3.2 build with OpenImageDenoise for the proofs, plus Python 3, Inkscape and FFmpeg. Set `PREVIOUS` to the pinned **07-species-realism/Maple** folder. The first command is optional and writes a **new** filename only. The remaining commands check or render the included model.

```sh
blender -b -t 2 --disable-autoexec "$PREVIOUS/Maple-Clearing.blend" --python-exit-code 2 -P source/awakening.py -- reauthored.blend
blender -b -t 2 --disable-autoexec Maple-First-Forks.blend --python-exit-code 2 -P source/identity.py -- "$PREVIOUS/Maple-Clearing.blend" checks
blender -b -t 2 --disable-autoexec Maple-First-Forks.blend --python-exit-code 2 -P source/verify.py -- checks
blender -b -t 3 --disable-autoexec Maple-First-Forks.blend --python-exit-code 2 -P source/render.py -- photos proof
python3 source/board.py
blender -b -t 3 --disable-autoexec Maple-First-Forks.blend --python-exit-code 2 -P source/portrait.py -- proof
python3 source/profile_plate.py "$PREVIOUS/Profiles/Maple-390x844.svg"
blender -b -t 3 --disable-autoexec Maple-First-Forks.blend --python-exit-code 2 -P source/render.py -- film frames
bash source/encode.sh frames Maple-First-Forks.mp4
python3 source/verify_movie.py frames Maple-First-Forks.mp4 checks/movie.json
```

The rendering scripts skip existing frame files so an interrupted render can resume. Use an empty proof or frame folder to regenerate all images.
