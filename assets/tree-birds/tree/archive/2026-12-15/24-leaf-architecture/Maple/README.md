# Japanese maple | Between the Lobes

The same Japanese maple, observed through the bend in a leaf stalk. At very close range, the two attachments stay exactly on their inherited surfaces while the tissue between them curves more continuously. The first shoot, mature trunk and seasonal transitions remain part of the same editable scene.

[Watch the native study](Maple-Between-the-Lobes.mp4) · [See the first shoot and mature branch](Maple-Between-the-Lobes.png) · [Compare the exact same shots](Maple-Matched-Leaf-Study.png) · [Ages in the existing profile](Maple-Profile-at-Each-Age.png) · [The whole tree in portrait](Maple-Whole-Tree-in-Portrait.png)

## Open the native master

[Maple-Between-the-Lobes.blend](Maple-Between-the-Lobes.blend) continues the exact 3,120-frame [Under Silver Wood editable published in f479c742](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/f479c7428bfb33fb89425e2a4dfc85285cdbfa8c/assets/tree-birds/tree/archive/2026-12-15/23-living-surfaces/Maple/Maple-Under-Silver-Wood.blend). It opens locally in Blender 4.3.2 with automatic Python execution disabled and no external images. The original frame range, wood, bud and seed schedules, and original cameras remain intact.

- **F** is the original whole-tree study. Look at frames **1**, **760**, **1801**, **2972**, **3004**, **3026**, **3064** and **3120** for first leaves, young stems, older forks, autumn, bare winter, returning flowers, paired wings and the next turn of colour.
- **BE**, frame **1**, looks at a leaf of the actual seedling. **BF**, frame **3039**, anchors a close view on a new leaf from the mature branch. The inherited **BA**, **BB**, and **BC** shots can be compared directly across the old and new edit.
- **B** remains the registered 390 × 844 layout camera: the same guides, same foreground grass and the same trunk crop. The separate **BD** camera keeps the framing width and aim of F for the taller canvas. It shows the whole tree rather than changing the fixed profile crop. The portrait board adds a dark title matte only in the unused upper margin, where the finite studio backdrop would otherwise show. The raw BD frames remain in Proof/tall. These views are not live app captures.

## What changes

Each of the 19 living and 19 fallen forms still reads its original deformed blade and attachment controls. A continuous loft inserts twelve rows along the seven-row petiole. The same eight vertices on each end are carried through exactly; the join against the blade and the tube foot on the wood do not slide. Cuticle grain softens its sheen. The old lobe and tooth positions remain readable, but their smallest spikes ease. A light seasonal edge roll works on the living blades without making the fallen profile rehydrate or moving either attachment.

This is primarily a leaf and portrait study, not a rebuild and not new floral or seed anatomy. The original [native lifecycle evidence](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/f479c7428bfb33fb89425e2a4dfc85285cdbfa8c/assets/tree-birds/tree/archive/2026-12-15/23-living-surfaces/Maple/checks) still describes the unchanged wing flights and branch lineage. Seasonal cues are based on [Virginia Tech Dendrology](https://dendro.cnre.vt.edu/dendrology/syllabus/factsheet.cfm?ID=272), [NC State Extension](https://plants.ces.ncsu.edu/plants/acer-palmatum/), and [University of Florida IFAS](https://ask.ifas.ufl.edu/publication/fp009). The cuticle, timing, easing and pleats are modeling choices, not measurements or a claim about exact plant tissue mechanics.

## Evidence

The [identity comparison](checks/identity.json) reopened both files and matched 19,964 inherited base meshes. The [leaf survey](checks/survey.json) inspected 684 evaluated template/pose combinations, covering all 38 templates at 18 dates and 10,944 tested petiole-end vertices. Largest tip-ring error in template units: 0. The lamina's point of attachment has maximum error 0. The median peak change of direction between adjoining ring segments is 20.17° in the parent and 7.39° here; the refined tube has finer segments, so this is an angular-step comparison rather than a tissue stiffness measurement. All three [matched lens comparisons](checks/matched.json) use the same camera world matrix, focus, dimensions, samples and exposure before and after. Some foreground leaves still overlap, and there is no full collision or plant-physiology solver.

The timeline audit still finds 10 leaf instances at frame 1, true leafless winter at frame 3004, 177 open or opening flowers at 3026, 90 attached wing halves at 3064, and 26,638 leaf instances at the last frame. The [film ledger](checks/film.json) verifies 23 distinct decoded poses: 12 direct native motion renders, plus eleven full native stills resized intact. It compresses the visible growth and seasons into 3.83 seconds; it is not interpolated footage or a full sequence export. The [profile ledger](checks/registered-profile.json) checks the unchanged layout and grass.

## Reproduce

Use the pinned [Under Silver Wood archive](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/f479c7428bfb33fb89425e2a4dfc85285cdbfa8c/assets/tree-birds/tree/archive/2026-12-15/23-living-surfaces/Maple) and [the fixed reference phone overlay](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/bcf4f673cb6f2e997a272b809626d8796750693d/assets/tree-birds/tree/archive/2026-12-13/07-species-realism/Maple/Profiles/Maple-390x844.svg). The editable file is already built. This only documents reproducibility.

```bash
mkdir -p working checks
native() { blender -b -t 7 --disable-autoexec "$1" --python-exit-code 4 -P "Source/$2" -- "${@:3}"; }
prior="$PARENT/Maple-Under-Silver-Wood.blend"
native "$prior" between.py working/native.blend
python3 Source/archive_wide.py working/native.blend Maple-Between-the-Lobes.blend checks/archive.json
scene=Maple-Between-the-Lobes.blend
native "$scene" identity.py "$prior" checks
native "$scene" measure.py checks
native "$prior" proofs.py before Proof/before
for m in after still motion profile tall; do native "$scene" proofs.py "$m" "Proof/$m"; done
python3 Source/plates.py "$PROFILE"
python3 Source/film.py
```
