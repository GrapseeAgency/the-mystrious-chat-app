# Japanese maple | The turning edge

Open **Maple-Turning-Edge.blend** with Blender 4.3.2. At frame **760**, watch the long shoot on the right. Its leaves start unfurling **before the stem finishes extending**. Move between **744**, **752**, **760** and **768** to see the leaf stalks ride the growing wood. In the previous edit those fans waited at the ends of bare shoots.

This is a direct continuation of [Maple-First-Forks on main](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/13fe43e468a02f878b3b6c1e486ab0d1660fdeb8/assets/tree-birds/tree/archive/2026-12-13/08-natural-growth/Maple). The original tree, its leaf palette, its garden and its profile cameras are in the scene. No second adult specimen replaces the sapling. No linked projects, external textures, runtime scripts, caches or add-ons are required to open the master.

## Visual proof

- **Maple-Turning-Edge.png** shows eight Cycles renders, from two low side shoots through the renewed crown. Camera F backs away as the tree grows. The measured widths refer to the same basal wood ring, not the apparent size on screen.
- **Maple-Turning-Edge.mp4** is a 5.56-second study, not the entire 2,772-frame timeline. It starts with the young plant, cuts between growing seasons, then slows down for colour, release, dormancy and spring. All 100 frames are individual Cycles evaluations of this file. There is no image morph or optical interpolation.
- **Maple-Profile-Edge.png** uses the original B camera and 390 × 844 layout. The grass, labels and masks are unchanged. This is a Blender placement study, not a device screenshot or an app build.
- In **proof/**, **Study-G-0001** shows the early bud scales and young bark, **Study-C-2592** looks through the turning leaves, and **Study-D-2605** shows the old fork under falling foliage. The other stills use the moving garden lens and the fixed profile view.

## What changed in the model

**Leaves travel with growing wood.** Across 349 longer shoots, 3,388 existing leaf stalks now open at staggered times along the elongating internodes. Earlier pairs nearest the branch base can unfurl while the tip is still moving. Their positions follow the original wood's linear extension before wind deformation. The original timing is retained in the point attributes **previous_opening** and **previous_bud_birth**. No blade was duplicated to fill the silhouette.

**New and old wood have different surfaces.** Collection **16** holds 866 young terminal buds with folded scales. These are individual objects with a shared editable bract mesh. They arrive and retire at their own shoots; they are not all visible at once. Small pale marks cross the younger bark. The developing outer trunk and three main limbs store local grain coordinates for raised grey-brown bark and patches of pale lichen.

**The branches take the weight of the leaves.** The existing shared lattice in **13** has five more editable channels. The first curves the young arms toward the opening. Another bends the outer limbs with the seasonal leaf load, then lifts them as the crown empties. Two wind channels delay the response across the canopy; the last separates the layers of the older crown. Individual leaf angles follow a travelling wave in addition to the original wind, spin and settling tracks.

**The edge of a leaf changes before its centre.** The 19 inherited blades have flexible margins; the existing raised veins move with the new folds. Colour now varies across each fan and across the crown. The tips turn first while sheltered areas stay green and amber longer. The light shifts from summer to low autumn sun and cooler bare branches.

| Frame | Source wood segments visible | Basal wood | Generated blades above 10 cm |
| ---: | ---: | ---: | ---: |
| 1 | 7 | 5.05 mm | 10 |
| 760 | 724 | 17.62 mm | 484 |
| 1260 | 1,847 | 31.41 mm | 2,158 |
| 2552 | 2,889 | 278.62 mm | 31,113 |
| 2596 | 2,889 | 286.26 mm | 31,113 |
| 2645 | 2,889 | 286.26 mm | 0 |
| 2669 | 2,889 | 286.26 mm | 29,305 |

The first column after frame counts the inherited woody objects, including internodes, not whole branches or the later extensions. The last column excludes any of the original 3,678 separate leaf objects, and during fall it can include drifting leaves. The mature external collar measures about 370.65 mm across at frame 2596. The developmental timing is authored, not a measured growth rate. This is a native Blender study, not a weather, care or calendar simulation.

## Checks on the saved scene

- **checks/provenance.json** records the pinned parent and output hashes. **checks/identity.json** compares 18,234 inherited mesh objects at frame 1 by names, source IDs, parent IDs, base coordinates, loop indices and world matrices. It also compares the three original B camera locks and the retained young-leaf calendar. This does not mean the edited shape channels, materials or rendered images are identical.
- **checks/growth.json** samples 57 poses. Across 24 young poses all 22,222 sampled above-ground blade origins were within 0.01 mm of a moving leaf socket. This includes 1,114 samples while the supporting shoot was still elongating. For that subset the largest distance outside the parent’s interpolated mean radius was under 0.001 mm. The 1,010 sampled bud-scale bases were within 2.05 mm of their respective shoot tips.
- **checks/forks.json** tests 22,799 parent-to-shoot joins across 14 frames. The earlier straight-chord statistic in **growth.json** can report a large offset when wood curves. Here each first ring was tested against the nearest polyline section of the **bent** parent instead. No sampled distance exceeded the two combined mean radii. This is a contact estimate, not a watertight mesh or continuous collision guarantee.
- **checks/movie.json** gives each original frame time, source image digest and decoded frame digest. **checks/profile.json** verifies the same profile mask with only the tree image changed. **checks/labels.json** shows that the six sampled rectangles covering the system strip, avatar centre, name, tabs, profile text and home indicator were pixel-identical in all four phone studies. Some fine lower branches still cross the open right margin. The small renders use denoising and reduced samples; individual twigs may shimmer. The profile study intentionally crops the sides of the crown. Device performance and responsive runtime behaviour were not tested.

## Reproduce

Use the official Blender 4.3.2 build with OpenImageDenoise, Python 3, Inkscape and FFmpeg. Run from this directory. Set `PREVIOUS` to the pinned **08-natural-growth/Maple** directory and `PROFILE` to the **07-species-realism/Maple/Profiles/Maple-390x844.svg** under the same commit. The optional first command writes a new file and refuses to overwrite an existing one. The master is self-contained for editing and animation.

```sh
blender -b -t 2 --disable-autoexec "$PREVIOUS/Maple-First-Forks.blend" --python-exit-code 2 -P source/turning_edge.py -- fresh.blend
blender -b -t 2 --disable-autoexec Maple-Turning-Edge.blend --python-exit-code 2 -P source/identity.py -- "$PREVIOUS/Maple-First-Forks.blend" fresh-checks
blender -b -t 2 --disable-autoexec Maple-Turning-Edge.blend --python-exit-code 2 -P source/verify.py -- fresh-checks
blender -b -t 1 --disable-autoexec Maple-Turning-Edge.blend --python-exit-code 2 -P source/forks.py -- fresh-checks
blender -b -t 3 --disable-autoexec Maple-Turning-Edge.blend --python-exit-code 2 -P source/render.py -- photos proof
python3 source/board.py
blender -b -t 3 --disable-autoexec Maple-Turning-Edge.blend --python-exit-code 2 -P source/portrait.py -- proof
python3 source/profile_plate.py "$PROFILE"
python3 source/labels.py proof fresh-checks/labels.json
blender -b -t 3 --disable-autoexec Maple-Turning-Edge.blend --python-exit-code 2 -P source/render.py -- film frames
bash source/encode.sh frames study.mp4
python3 source/verify_movie.py frames study.mp4 fresh-checks/movie.json
```

For fresh boards, use a copy of the delivery folder with an empty **proof/** directory. Rendering skips existing PNGs so an interrupted run can resume. The render scripts release the tiny scar collection and unused older leaf cohort from memory for the chosen shots, without saving those temporary changes. Both collections remain editable in the master.

