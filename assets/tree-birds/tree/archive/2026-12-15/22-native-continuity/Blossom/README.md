# Yoshino cherry · A Bud Becomes a Branch

[Watch the whole tree](Proof/Yoshino-At-the-Garden-Wall.mp4) · [Follow a single bud](Proof/Yoshino-A-Bud-Becomes-a-Branch.mp4) · [Watch the annotated cut](Proof/Yoshino-Through-the-Years.mp4)

A copper bud rests against a young stem. As a side shoot lengthens through the scales, they bend back to reveal two folded green points. What remains after they fade is a widening collar, not a ball stuck to the bark. [See the same patch of wood before and after](Proof/Difference.jpg).

The [studio](Yoshino-A-Bud-Becomes-a-Branch.blend) is the exact editable from the [recovered checkpoint](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/bcf4f673cb6f2e997a272b809626d8796750693d/assets/tree-birds/tree/archive/2026-12-15/21-recovery-checkpoints/Blossom). Its missing [portrait companion](Yoshino-A-Bud-Becomes-a-Branch-Profile.blend) was made from the original [Petals in Flight](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/a7d6eda4f1647b82d38507cc7c0ced56223a5131/assets/tree-birds/tree/archive/2026-12-14/18-living-detail/Blossom) portrait with the same fork authoring source. The two files open independently in Blender 4.3.2 with no startup scripts.

## What to look for

* [At the garden wall](Proof/One-Tree.jpg), stay with one tree as it gains height and then spreads. It starts as a small sapling with two side shoots, already in leaf. The first thirteen growth windows are shortened; the last two allow a slower look at mature seasons. The final window ends in summer. The garden lens follows the growing tree, so the tree's height on screen is not a fixed scale.
* [The first fork](Proof/First-Spring.jpg) follows lateral 3 on branch 2. In the studio, choose **Yoshino | from a single bud**. Compare 173 with 199. Scrub through 201–211 in quarter frames and then jump to 234. [The other side](Proof/Opening.jpg) shows the scales folding away. [A wider lens](Proof/New-Wood.jpg) shows the extension, [older bark](Proof/Wood.jpg) shows the shoulder and [two other buds](Proof/Another-Fork.jpg) open at different times.
* [One mature tip](Proof/One-Branch.jpg) shows the separate flowering and vegetative growth that follows. The flowers open before the main wave of leaves. Look at 1393.35 and 1397.5 through **Yoshino | last white petals**. Scrub **Yoshino | two summers** through 1456 in leaf, 1522 turning gold, 1567 bare and 1623 back in flower. The early nursery shoots are temporary. The mature tip is not the small branch from the first close-up.
* [The portrait](Proof/Portrait.jpg) uses the original 390 × 844 Blender layout. Grass remains beneath the feet of the trunk; the adult crown intentionally extends beyond the upper and right edges. These are native renders, not app or phone screenshots.

[University of Florida's Yoshino account](https://hort.ifas.ufl.edu/database/documents/pdf/tree_fact_sheets/pruyeda.pdf) describes the upright-to-spreading habit, lenticels and pale bloom ahead of the foliage. [Virginia Tech's sweet cherry guide](https://www.pubs.ext.vt.edu/content/dam/pubs_ext_vt_edu/422/422-018/SPES-258.pdf#page=12) is a comparison for the distinction between shoot and flower buds, not a source of exact Yoshino dimensions. Scale counts, motion, proportions and developmental timing are authored choices, not observations of one measured plant.

## What was measured

The [studio comparison](Proof/Readback.json) matched all 5,313 original nursery wood vertices at each of 17 poses after wind deformation. The largest difference at the studied hubs was below 0.00052 mm. The 59 new sites use a moving parent ring and the existing shoot to carry a cuff and ten scale or folded-point surfaces each. The bark chart travels with its shoot. In 138 sampled fork checks, no tested component was isolated from its own wood: it touched directly or through a neighbouring surface. The readback covers 109 dates and fractions of dates, not every site at every frame.

| Lateral 3 | Rest · 173 | Opening · 203 | Clearing · 207 | In leaf · 234 | Older wood · 391 |
| --- | ---: | ---: | ---: | ---: | ---: |
| First segment, mm | 2.20 | 5.12 | 19.40 | 56.51 | 56.37 |
| Radius, mm | 0.040 | 0.093 | 0.356 | 1.848 | 2.180 |

These lengths measure the first segment, including the portion beneath the surface, not the whole visible shoot. At 391 the base is wider even though the moving segment is much the same length.

The [portrait comparison](Proof/Portrait-readback.json) checked the shared field of 1,557 objects, all 202 nursery poses, the matching 80,594 added vertices and 67,496 faces, the original leaf and flower controls and the earlier portrait layout. The existing 1,957 leaf seats and nine individually tracked flowers with 45 petals are retained. The close-up behaviour is not simulated separately for every blossom in the crown.

The [whole-tree readback](Proof/Annual.json) samples 78 dates. In each of the first thirteen growth windows, seven foliage fields together had active instances in leaf and none at the following rest sample. Trunk span increased along both measured directions at every successive summer sample. The permanent frame of the tree built up from just the trunk to all 1,503 axes. They remain present over the mature winter.

| Frame | Stage | Trunk X × Y, mm | Highest permanent wood, m | Expanded permanent axes |
| ---: | --- | ---: | ---: | ---: |
| 1 | Sapling | 9.1 × 9.2 | 0.55 | 1 |
| 442 | Fifth leaf crown | 64.0 × 64.4 | 5.05 | 5 |
| 547 | After the first small bloom | 95.2 × 96.3 | 6.43 | 23 |
| 862 | Scaffolds spreading | 219.9 × 225.0 | 7.50 | 388 |
| 1282 | Older crown | 366.1 × 374.5 | 7.51 | 1,503 |
| 1567 | Bare winter | 379.4 × 387.8 | 7.55 | 1,503 |
| 1702 | New summer | 391.8 × 400.2 | 7.61 | 1,503 |

The trunk spans are horizontal cuts through the moving mesh 20 cm above ground, not breast-height diameters. The wood column omits collapsed placeholders, temporary branches, fan meshes and leaves. At 489 there were 49 nurse bud instances and 11 short-shoot tips; at 510 the corresponding flower fields carried 49 and 11 instances. At 1567 there were 187 basal flower bud instances on retained wood, followed by 187 flower instances at 1623. These are field counts, not a claim that each instance is one flower.

The [whole-tree time-lapse](Proof/At-the-Garden-Wall.json) uses 63 different Cycles exposures at 500 × 600, played at 6 fps without holds or interpolation. The [bud take](Proof/Motion-readback.json) is a separate 90-frame, 9-second shot at 448 × 336. The [annotated cut](Proof/Through-the-Years.json) combines that shot with 16 labelled still holds. The archive also includes 78 native PNGs, including [six optical comparisons](Proof/Before/before.json) rendered with matching lenses, camera transforms and focus in the earlier studio.

The original reverse shot at 234 and the high fork at 653 and 655 looked straight into leaves. Those captures remain in the archive. The [supplementary views](Proof/Studio/angles.json) move closer to the reverse shot and around the high fork without moving foliage. The subject points stay fixed to the same animated branches; only the in-memory cameras change. The review sheets use these eight clearer exposures.

The model does not simulate tissue growth, weather or collisions. High magnification can reveal angular edges at narrow folds and where the collar meets the stem. Scales, neighbouring foliage and loose petals can intersect. Calendar compression and close camera movement make some steps more obvious than others. Contact was checked on sampled viewport meshes, not at every subframe or render subdivision.

## Reproduce

For an offline check, run `sha256sum -c SHA256SUMS` and `python3 Source/verify.py` in this folder. Python 3, FFmpeg and ffprobe are required. For new renders, use a **fresh copy** of the Source folder and the two editables, without existing proof files. The scripts reuse already rendered shots. The comparison needs the earlier Petals in Flight editables. Use the official Blender 4.3.2 build with OpenImageDenoise, and ImageMagick 7, Playfair Display and DM Sans for the review sheets. Set TITLE_FONT, CAPTION_FONT and CAPTION_FONT_BOLD to change font locations.

~~~bash
old=/path/to/18-living-detail/Blossom
before="$old/Yoshino-Petals-in-Flight.blend"
previous="$old/Yoshino-Petals-in-Flight-Profile.blend"
studio=Yoshino-A-Bud-Becomes-a-Branch.blend
portrait=Yoshino-A-Bud-Becomes-a-Branch-Profile.blend
mkdir -p Proof
run() { blender -b "$1" --disable-autoexec -t 4 --python-exit-code 7 -P "$2" -- "${@:3}"; }
# Optional authoring only: instead of copying the editables, start in an empty
# folder with Source and uncomment one or both lines for missing files.
# run "$before" Source/break.py "$studio"
# run "$previous" Source/break.py "$portrait"
run "$portrait" Source/check_profile.py "$previous" "$studio" Proof/Portrait-readback.json
run "$studio" Source/readback.py "$before" Proof/Readback.json
run "$studio" Source/annual.py Proof/Annual.json
bash Source/proof.sh all scratch "$old"
bash Source/boards.sh
python3 Source/season_cut.py
python3 Source/verify.py
~~~

A new save can change the file bytes. The distributed portrait omits a local author-directory field and was reopened for checks after compression. Re-rendered pixels can vary with hardware and denoising. Do not replace the original releases.
