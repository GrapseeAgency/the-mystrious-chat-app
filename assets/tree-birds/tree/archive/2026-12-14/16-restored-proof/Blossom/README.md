# Winter Wood · Yoshino cherry

[A single bud through spring](Proof/Yoshino-Winter-Wood.mp4) · [Full-size still](Proof/Studio/terminal-1627.png) · [Same lens, before and after](Proof/Difference.jpg)

In the first winter the shoot is already there. Its tip has a small, pointed **vegetative** bud. In spring the chestnut scales loosen and the first folded leaves become visible. The old tip becomes a junction as fresh wood grows past it. The neighbouring flower clusters open separately. The bud in the film does not turn into a cherry blossom.

The [studio](Yoshino-Winter-Wood.blend) opens in Blender 4.3.2 on frame 1627. For the close view use **Yoshino | winter terminal** at 4:3 and scrub from frame 1567 to 1702. The camera tracks the same six vertices on the first long shoot and pulls away to show its extension. For context, switch to **Yoshino | two summers** at 4:3, or **Yoshino | at the garden wall** at 5:6. The [portrait](Yoshino-Winter-Wood-Profile.blend) preserves the editable 390 × 844 profile and planted verge; it is a Blender composition, not a phone capture or a live app.

## Look closely

* [Under the scales](Proof/Winter-Wood.jpg) follows the winter tip. [A new season](Proof/Wood-Year.jpg) looks at a side bud and the transition to the new growth. The ridge is easiest to see at 1645; a leaf partly covers it by 1702.
* [Where a leaf was](Proof/Leaf-Scar.jpg) follows one patch of bark. At 1522 an orange leaf obscures the socket. By 1542 the crescent and its three dark marks are exposed. The scar darkens as the canopy drops away.
* [One branch](Proof/One-Branch.jpg) shows the first flowers, petal fall, summer leaves, leaf colour, winter and the following summer. [One tree](Proof/One-Tree.jpg) shows the sapling and mature tree through the original garden lens. The camera reframes during growth, so compare the labelled trunk measurements rather than heights in pixels. [Portrait](Proof/Portrait.jpg) shows the same plant in the profile scene.

## What changed on this tree

This is a restoration of the missing winter study from surviving design records, **not the original unreleased draft file**. Both inputs are the exact published [A Flower Opens projects on main](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/1478f3051fab09f2ac8391cddd7599f10ede77ed/assets/tree-birds/tree/archive/2026-12-13/14-roots-and-flowers/Blossom). The studio input Git blob is `4c50b975c75dae698c1ea34d7b702acc9bd8bbc1`; the portrait input is `78f0dcf498f31ca68e3eae9797ef23cc09515d49`. Neither input was resaved.

Collection **13** carries the old shoots and existing bud sites. The two resting-tip carriers use **J** in the hidden editable organ library. The eight forms each contain a cushion, ten overlapping scales and two folded blades. The four keys after Closed are Swelling, Edges lift, First folds and Spent scales. Each form serves many sites. Local growth times choose among four overlapping schedules per spring. This is an authored seasonal clock, not an independent weather simulation for every bud.

The [paired native optics](Proof/Tip-Study.jpg) compare small 352 × 264 test frames from the restored checkpoint with the surface correction. Use the full-sized frames above for judging finished detail. At close range the first restored pass showed a bare, blunt tip at budbreak. **K** now holds an extra folded growing point. It follows the last six-vertex section of each extending long shoot, overlapping the scales left behind on that year's wood. Those temporary folds fade as the normal leaf canopy takes over. The surface pass breaks up the papery edges of the scales and adds variation and tiny vascular marks to the twig.

The cambial layer on **Renewal | wood retained over winter** fills the hair-thin neck under each terminal bud and supports the next shoot as it starts to grow. It can be disabled separately from the wind. New bark fields run along each twig. Colour and fine relief give the bare wood small lenticels, traces left by bud scales and crescents just under old leaf positions. The scar shading uses the first-year leaf sites and an autumn interval rather than a separate shedding event per leaf.

The [KPU species account](https://plantdatabase.kpu.ca/Plant/prxy) informed the pointed bud, short spurs, scale scars and crescent leaf marks. [Virginia Tech’s Yoshino cherry account](https://dendro.cnre.vt.edu/dendrology/carddetail.cfm?ID=312) informed the contrast between young wood and darker buds. The sizes, timing and colour here are interpretations, not field measurements.

## Verification

In the mature sequence the first extension measures **193.5 mm** at frame 1456. In winter it carries a narrow terminal neck roughly **1.2 mm** across rather than the former 0.06 mm. As the following spring advances, the next extension lengthens from about **0.14 mm** at frame 1629 to **5 mm** at 1634, **47 mm** at 1645, and **179 mm** at 1702. These are lengths along the moving centreline, so wind and canopy load change them slightly even after extension stops.

The stills use the saved 110 mm winter macro. In the rapid extension at frame 1654 the new stem crosses the upper frame edge. For the film, [this extra lens curve](Source/film_gate.py) widens the field briefly, then returns to 110 mm. Run that file in the Blender text editor on a working copy of the studio to inspect its camera keys. The motion record includes the projected centres of the old tip and the new shoot tip in frame coordinates (0 to 1, origin at lower left), not a promise that all surrounding leaves fit the shot.

The [trunk measurements](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/1478f3051fab09f2ac8391cddd7599f10ede77ed/assets/tree-birds/tree/archive/2026-12-13/14-roots-and-flowers/Blossom/Proof/Readback.json) on the whole-tree sheet come from the `nursery` table for the unchanged parent trunk, not a new measurement of these buds. See frames 22, 442, 1072, 1382, 1522 and 1702.

The [studio readback](Proof/Readback.json) and [independent portrait readback](Proof/Portrait-readback.json) record checks against the two parent files. Counts cover the evaluated tree, not just what is inside a close camera. Sampled contact and attachment checks do not guarantee every surface is collision-free. At the scale of a single bud, some surrounding leaf edges and stalks still show faceting. [Motion record](Proof/Motion-readback.json) lists the native frame numbers, source PNG hashes and decoded frame hashes. The movie PNGs are temporary during rendering; the playable film and the larger stills are included here. The film samples time at different intervals to hold the opening, then let the shoot lengthen. No generated inserts or optical in-between frames are used.

To check the delivered files from this directory, run `sha256sum -c SHA256SUMS` then `python3 Source/verify.py`. To reproduce the scenes and evidence, copy only Source into a clean folder, set OLD to the published parent directory, then run the following with Blender 4.3.2 (Cycles and OpenImageDenoise), Python 3, FFmpeg, ImageMagick 7, Playfair Display and DM Sans. The three font paths are overridable with TITLE_FONT, CAPTION_FONT and CAPTION_FONT_BOLD. Saving the scenes again can change file hashes, so generate fresh measurement records too.

```bash
set -eu
mkdir -p Proof scratch
studio=Yoshino-Winter-Wood.blend
profile=Yoshino-Winter-Wood-Profile.blend
run(){ blender -b "$1" --disable-autoexec -t 1 --python-exit-code 7 -P "${@:2}"; }
run "$OLD/Yoshino-A-Flower-Opens.blend" Source/winter.py -- "scratch/$studio"
run "$OLD/Yoshino-A-Flower-Opens-Profile.blend" Source/winter.py -- "scratch/$profile"
run "scratch/$studio" Source/finish_buds.py -- "$studio"
run "scratch/$profile" Source/finish_buds.py -- "$profile"
run "$profile" Source/check_profile.py -- "$OLD/Yoshino-A-Flower-Opens-Profile.blend" "$studio" Proof/Portrait-readback.json
run "$studio" Source/readback.py -- "$OLD/Yoshino-A-Flower-Opens.blend" Proof/Readback.json
bash Source/proof.sh all scratch/movie "$OLD"
run "scratch/$studio" Source/optics.py -- Proof/Optics-Draft
run "$studio" Source/optics.py -- Proof/Optics-Refined
bash Source/boards.sh
python3 Source/verify.py
```

