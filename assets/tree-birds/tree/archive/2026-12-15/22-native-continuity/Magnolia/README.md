# First Wood · Magnolia × soulangeana

A first season for the existing saucer magnolia. The tiny spring shoot grows taller, begins to thicken and sends out a side branch. Eight alternate leaves unfold in sequence. Late in the season they turn, lose their grip and settle near the base. The woody stem and its two tips persist into the original second spring.

[Watch the time-lapse](Magnolia-First-Wood.mp4) · [First year](First-Wood.png) · [Crown growth](Crown.png) · [Four seasons](Four-Seasons.png) · [Details](The-Smallest-Changes.png)

## Open the plant

Open [Magnolia-First-Wood.blend](Magnolia-First-Wood.blend) in Blender 4.3.2. It opens on the first summer in scene **01 · Orchard**. No background Python handler, autorun permission or linked library is needed. The text block `00  READ ME` keeps the earlier camera and plant notes below the new chapter.

| Frames | What to look for |
|---|---|
| 962–1070 | **First Wood** camera. First flush, then a side shoot and two later leaves carried on it. The growing tip sways more than the collar. |
| 1087–1144 | Individual departures, a winter pause and the two bud tips. |
| 1145–1509 | **Years** camera or the new tracking camera. A second shoot emerges. Inspect the spring node through **Sprig** at 1285 and under the blade through **Underside** at 1319 and 1434. |
| 1510–9904 | Years 3–25. For any year starting at two, use frame `1144 + 365 × (year − 2) + day`, with day 1–365. |
| 9617, 9721, 9826, 9904 | Flowering, full leaf, autumn and winter in year 25. |
| 1–961 | Earlier survey, separate from the long calendar. **Silk** at 458 and **April** at 472–491 follow a mature bud and flower. The film cuts here for a closer view. |

Scene **04 · Light-trained form** holds the second, trained pose. Look through **Seedbed** at 752 × 1482. The new lens steps back as the crown fills out. The original **Nurse** and **Mirror** cameras are still available. For the four final full-grown plates, the [optional output lens](source/seating.py) uses a slightly wider orthographic view (15.16 m instead of 14.44 m) to protect the outermost twigs. To match those stills in Blender, choose the appropriate frame in scene 04 and run that script in the text editor. It adds a static camera without changing the tree or the saved lens. The reproduction script applies this framing automatically. The default saved view is closer and may touch the right edge. The [first summer](Magnolia-Profile-First.png), [second summer](Magnolia-Profile-Second.png), [flowering](Magnolia-Profile-Bloom.png), [full leaf](Magnolia-Profile-Summer.png), [autumn](Magnolia-Profile-Autumn.png) and [winter](Magnolia-Profile-Winter.png) portraits use raw Cycles art, the inherited Verge grass plate and illustrated controls. These are compositions, not screenshots of a running app. No code, assets or state in the app changed.

## How the seasons connect

The input is the [published Silk recovery checkpoint](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/bcf4f673cb6f2e997a272b809626d8796750693d/assets/tree-birds/tree/archive/2026-12-15/21-recovery-checkpoints/Magnolia). Its exact editable has SHA-256 `a84839750832c0a838dcc5e4fa55c8f53611d936df642a0f48c89ee3ed0e79b2`.

The new 183-frame prelude fills the gap between the earlier survey and its calendar. It uses a separate set of keyed surfaces taken directly from the evaluated first dormant leader and branch at 1145 in each planting. The old lower stem stays rooted while a growth front advances toward the tip. The side shoot follows its own arc. The new canopy uses eight different Silk blade forms, each with the tissue, rib, petiole and surface detail of its original. Each is folded from the midrib when new and changes posture, pigment and exposure as it opens. Its orchard and trained versions share leaf geometry, not their placement. Three pairs of sheaths and both terminal buds come from the actual dormant pose.

At the winter boundary the new first-year geometry hands back to the established plant, without shifting the longer calendar. A common visibility track hides the original plant mesh objects only from 962 through 1144. Original annual controls, branch identities, reproductive registers and the established crown remain in the file. The two forms are artistically different plantings, not two camera views of identical geometry.

For the botanical reading, [UF/IFAS](https://ask.ifas.ufl.edu/publication/ST386) describes changing crown habit and the early display of flowers, and [Smithsonian Gardens](https://gardens.si.edu/collections/explore/object/ofeo-sg_2011-0490A) describes the foliage, buds and bloom of this hybrid. The model is an interpretation of that habit. The year-one timing, eight leaves and dimensions are authored backwards from Silk's winter, not observations of a germinating seed. Later years use the existing simulated calendar rather than recorded weather or measurements of a photographed tree.

The grass around the orchard shoot starts short enough to see it emerge and returns to the inherited height by winter. The front grass in the illustrated profile is the established fixed Verge plate. The seven packed environment and bark maps are the inherited Poly Haven CC0 assets (Meadow 2, Japanese Camphor Bark, Japanese Hackberry Bark and Grass Ground). These surfaces suggest texture, not botanical scans of this specimen.

## Readback from the saved file

| What changed | Orchard | Trained form |
|---|---:|---:|
| First leader, 962 → 1144 | 29.92 → 265.03 mm | 30.94 → 274.05 mm |
| First lateral, arc at 1144 | 63.72 mm | 66.27 mm |
| Live leaf/bearer contacts | 221 of 221 | 221 of 221 |
| First-lateral joins | 55 of 55 | 55 of 55 |
| Winter leader + side-shoot positions | 5,434 | 5,434 |
| Winter surface maximum shift at the join | < 0.000005 mm | < 0.000005 mm |
| Unchanged annual control positions on the 1,016 named wood axes | 823,275 | 796,401 |

- [First-year readback](first-year-control.json) samples 66 dates per pose. Leaf contact means that some triangles on the live leaf assembly and bearer intersect. The 1 mm emerging lateral is inside the wood at 1026: each of four rays from its heel crossed the supporting stem once. The other 54 sampled lateral poses in each form directly intersect the bark. The eight remaining sheaths and buds also agree at the winter join, with a maximum transform-entry difference under 0.00000006. Settled leaves are keyed to a local plane near the grass, not a terrain solver.
- [Terminal bud](terminal.json) records a later correction on the same prelude, not a change to Silk. The first close render showed a hair-thin taper under the terminal bud. The bud now overlaps living tissue farther down that taper as the leader extends. The authoring check registered intersections at 190 of 190 positions across the two forms, up from 94. A fresh Blender open confirmed 34 of 34 of those poses on evaluated geometry. The winter bud seat did not move.
- [Parent comparison](continuity.json) checks the inherited annual wood controls, carriers, reproductive data, 16 flower shapes, 176 individual flower parts, blade and bud cages, linked pre-contact stems, Mirror camera and all seven packed maps. It is not a comparison of every final rendered pixel or a guarantee against overlaps.
- [Seasonal readback](verification.json) checks five dates per year across the 24 original annual cycles in both poses, plus the previous survey and nursery growth. The key named `first_year` inside that inherited report refers to its earliest year **2**. The newly added first season has its own report above.
- [Calendar comparison](comparison.json) confirms that both parsed inherited reports agree, except for the editable file hash. In the orchard, 18 leaves in the second summer become 45,624 in the twenty-fifth. The ten permanent main arms stay at their original heights on the trunk. At day 78 of year 25 the orchard contains 6,225 flower cups and no leaves. By the summer sample it bears ten fruits. In winter only the buds remain on the crown. Cup counts include receptacles and are not a count of fully open flowers.
- The year-25 orchard framework measures 9.485 m high. This is the highest **woody mesh** in the earlier survey, not a leaf-inclusive height, and the illustrated profile is a separately trained version.

## What the proof shows

The native PNGs omit Blender’s optional local filename stamp. Their encoded image data and the other capture notes are unchanged.

The [movie](Magnolia-First-Wood.mp4) is a sampled time-lapse with holds, not continuous real-time playback. It uses 57 distinct native Cycles images and 323 H.264 frames at 12 fps (26.92 s). No generated in-betweens were added. [Storyboard](storyboard.json) maps each camera, frame and hold. [Evidence](evidence.json) compares every decoded image above the caption to its corresponding PNG. The 560-pixel frame includes more visual detail than the profile-size tree alone can show.

All frames affected by the terminal-bud correction were rendered again. Twenty-six unchanged film views, covering the later first autumn and winter (1058–1144) and the second year, were retained from the immediate pre-correction save, SHA-256 `736a674e2bc85f4ad412567b9f3ef09e1deb323ab28f4b1d959cc1111bffb073`. Its only subsequent plant edit changes the two young terminal transforms at 962–1055. That earlier save can be made by running `spindle.py` on the pinned Silk source; `tip.py` is the final adjustment. The annual readback and parent checks use the delivered editable.

The [profile readback](profile-safe-areas.json) checks an avatar disc and the text and controls against each raw portrait. The opaque illustrated controls cover these reserved areas. All eight raw 752 × 1482 portraits have zero pixels over 16/255 alpha on the left, right and top edges. That includes the released petals and leaves; it does not imply face-to-face collision clearance. The eight PNGs named `renders/*-Trained.png` retain the original transparent plates, including ground contacts and any falling material. Portraits are proof illustrations, not a performance test. The grass, thin stems and edges can still read as angular or soft under heavy enlargement; the inherited crown still has some interpenetrating leaves. The saved movements are art-directed, with no claim of an all-frame collision pass.

## Reproduction

From this folder, verify the archived bytes with `sha256sum -c SHA256SUMS`. To repeat the measurements and make the proof from the archived editable, run:

```bash
PARENT=/path/to/21-recovery-checkpoints/Magnolia \
OUTPUT=/path/to/a-new-empty-name \
B=/path/to/blender REOPEN=1 bash source/replay.sh
```

The script creates the output directory, so its path must not exist yet. For the authoring pass from the exact Silk source instead, omit `REOPEN=1`. Software: official Blender 4.3.2 with Cycles CPU and Open Image Denoise, Python 3 with NumPy and Pillow, Node with sharp, fontconfig, Inter, Cormorant Garamond and FFmpeg with x264 and ffprobe. Blender compression and packing, CPU scheduling, graphics libraries and installed fonts can change bytes between machines. The archived SHA-256 values refer to the delivered files, not future saves.
