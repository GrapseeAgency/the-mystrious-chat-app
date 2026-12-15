# Japanese maple | Under Silver Wood

The same Japanese maple, one bare winter farther on. The last leaves on the branch grown in *After the Rain* fall away to show the old leaf cushions. Selected buds above those cushions stir at different times. New paired leaves appear on the next set of twigs, while earlier wood keeps the layered shape of the tree.

[Watch the native seasonal study](Maple-Under-Silver-Wood.mp4) · [Follow the close branch](Maple-Under-Silver-Wood.png) · [See the crown through the seasons](Maple-A-Season-of-Change.png) · [Phone seasons](Maple-Profile-Seasons.png) · [From young shoot to phone-sized crown](Maple-Growing-in-Profile.png)

## Open the same tree

[Maple-Under-Silver-Wood.blend](Maple-Under-Silver-Wood.blend) is a native 3,120-frame Blender 4.3.2 scene. The starting artifact is [the exact archived After the Rain editable](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/e18afecf45ba2d1b6316fa46c2ca86cf4346e76d/assets/tree-birds/tree/archive/2026-12-15/22-native-continuity/Maple/Maple-After-the-Rain.blend), not a rebuilt maple. Use the **Under Silver Wood | Start here** text in Blender. It already plays offline with auto-execution disabled.

- **F** follows the whole tree from frame 1, its earlier single shoot, through the widening crown. The first and final stem gauges are 5.04568673 mm and 288.49232461 mm at the first trunk ring, excluding the overlying fluted bark. The old branch order is still there in winter.
- **BA** frames one new dormant leaf scar before the new spring. It has a concave surface and three small darker bundle marks in the skin, instead of raised dark pegs. They are geometry and a native pigment mask. **BB** holds the bud and the new extending leaf pair; **BC** shows the same junction in context. The colours distinguish the reddish new twigs from older, more grey-brown wood.
- **AG** at 3026 shows the established flower sprays returning; **O** at 3064 shows the paired wings. Returning spring is simultaneous with the first leaf flush, not a separate flowering tree.
- **B** is the inherited 390 × 844 orthographic phone camera. The boards use the same root marker, masks and images for grass; only a native RGBA render of the tree changes. That approved profile deliberately crops the older crown to leave the controls legible; camera F shows the whole tree. These are not app screenshots.

## New cycle, not a reset

The earlier edit ended at 2940. The same 90 wing halves leave their original 45 paired fruits after that boundary, land on the same moss beds by fresh paths, then return after the next spring flowers. At frame 3004 there are no living or airborne leaf instances; the young branch still carries 3,030 visible old leaf scars. This time 388 selected axils go on to lengthen (three waves: 249, 107, 32); 2,642 remain closed. Two or three opposite leaf pairs per shoot produce 1,824 new leaves and then their own future buds. The geometry begins at actual evaluated points in the inherited wood under wind, not at saved world coordinates. At frame 3120 the crown has 26,638 leaf instances, versus 30,499 at the earlier frame 2940. It does not refill every vacated position: most of the latest buds stay dormant, while the permanent fork and branch order remain.

Botanical references: [Virginia Tech Dendrology](https://dendro.cnre.vt.edu/dendrology/syllabus/factsheet.cfm?ID=272) for opposite leaves, incised lobes, reddish/green twigs, conical buds, hanging spring flowers and grey bark; [Purdue Arboretum](https://www.arboretum.purdue.edu/explorer/plants/23/) for lateral buds below the petiole and occasional paired terminal buds; [University of Florida IFAS Extension](https://ask.ifas.ufl.edu/publication/fp009) for flower-to-samara progression; [NC State Extension](https://plants.ces.ncsu.edu/plants/acer-palmatum/) for seasonal leaf colour and variation. The simulated date intervals, how many branch tips activate and scar microtopography are modeled choices, not field measurements.

## What was actually verified

The [identity check](checks/identity.json) reopens both files in Blender and compares 19,953 base meshes across the inherited collections. It hashes coordinates, face-loop indices, object/parent IDs and world transforms after the same early frame history. It also compares original leaf/floret shape information and the old F and B-camera controls. The check intentionally allows new material and growth controls that act after the previous endpoint.

The [reopened native check](checks/native.json) measures 3,492 evaluated root observations, 16,416 new growing leaf mounts and 9,938 instantiated leaf origins. Worst separations, respectively: 0.000179, 0.00038 and 0 mm. All 90 third release flights were checked at detachment and at the lowest wing point at touchdown. Worst detachment offset: 0.000001 mm; worst absolute gap from that point to the moss: 0.014608 mm. The common acceptance tolerance for position checks is 0.02 mm and the measured offsets are reported, not rounded to zero. These checks do not imply full surface-wide collision avoidance.

The [film ledger](checks/film.json) lists all 29 distinct Cycles poses and their decoded hashes: 25 direct motion renders plus four full-frame native stills resized from the same scene. Its 4.83-second sequence compresses time with selected native renders, not interpolated video. The frames were rendered from the native save whose complete decompressed content matches the delivered archive. The [profile ledger](checks/profile.json) identifies the exact original layout and unchanged grass/mask. This is a Blender study: no app integration, environmental simulation, physical collision solver, pollen, germination or root-development simulation. Some surfaces and abscission details are still stylized close up.

## Reproduce or extend

Use the pinned [After the Rain archive](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/e18afecf45ba2d1b6316fa46c2ca86cf4346e76d/assets/tree-birds/tree/archive/2026-12-15/22-native-continuity/Maple) and the [unchanged 390 × 844 placement template](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/bcf4f673cb6f2e997a272b809626d8796750693d/assets/tree-birds/tree/archive/2026-12-13/07-species-realism/Maple/Profiles/Maple-390x844.svg). The saved master doesn't depend on Python execution; source is supplied for inspection, repeatability and further editing.

```bash
mkdir -p working checks Proof
native() { blender -b -t 7 --disable-autoexec "$1" --python-exit-code 4 -P "Source/$2" -- "${@:3}"; }
native "$PARENT/Maple-After-the-Rain.blend" tea.py working/native.blend
python3 Source/archive_wide.py working/native.blend Maple-Under-Silver-Wood.blend checks/archive.json
master=Maple-Under-Silver-Wood.blend
native "$master" native_check.py checks
native "$master" identity.py "$PARENT/Maple-After-the-Rain.blend" checks
native "$master" proofs.py still Proof/still
native "$master" proofs.py motion Proof/motion
native "$master" proofs.py profile Proof/profile
python3 Source/boards.py "$PROFILE"
python3 Source/film.py
```

## Portable archive

The archive omits Blender’s local File metadata stamp from 48 PNG proof images. Their image data and transparency are unchanged. The editable master, film, and native readback receipts are unchanged. The release manifest covers the portable files.
