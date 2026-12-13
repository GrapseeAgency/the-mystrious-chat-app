# Late Light · Yoshino cherry

[Watch the same tree grow](Proof/Yoshino-Late-Light.mp4) · [Young shoots](Proof/Growing-up.jpg) · [Full year](Proof/Late-Light.jpg) · [Inside the crown](Proof/Detail.jpg) · [Portrait study](Proof/Portrait.jpg) · [Before and after](Proof/Continuation.jpg)

Open **Yoshino-Late-Light.blend** to follow a cherry from a whip with just two side shoots to a spreading, flowering tree. The scene opens in spring at frame 440. Start at frame 1 for the young tree. The active camera follows its height. Switch to **Yoshino | whole specimen** to see the height difference without reframing. All animation is editable on the 760-frame, 24 fps timeline. No script is required for playback.

**Yoshino-Late-Light-Profile.blend** is the same tree in the existing 390 × 844 Blender profile study. Its crown intentionally runs off the top of the portrait. The embedded grass, label meshes and profile optics are retained. This file is independent of the studio save, not a deployed phone UI.

## What to look for

- **1, 15, 49:** the upper leader of a young tree gives in the breeze before the main stem stiffens. Newly opened leaves twist around their midribs, with the petioles still rooted. Previous growth length and diameter keys are preserved. Near the collar the stem measures about 10 mm at frame 1, 20.5 mm at frame 49, 42.6 mm at frame 128, 145.6 mm at frame 228 and 370.5 mm by frame 440. These are evaluated diameters near the base, not trunk circumferences or predictions of real growth rates.
- **129, 195, 232, 307:** main forks rise as the lower shoots gradually retire. The early bloom is light. Openings between the tree’s boughs reflect different reach and weight. The same deformation reaches both the branches and the sites they carry. It keeps a distinct, recognizable tree from one year to the next.
- **420, 440, 451, 461:** flower cups open at different rates, passing from rose to pale ivory while the throats retain their blush. Free edges curl back, then petals drift. The close camera reveals the little notch in each petal. The flower stalk junctions have reinforced rims so subdivision does not pull the branches of a cluster away from their common stalk.
- **481, 514, 557:** a fraction of the established flowering sites develop small hanging fruit. The drupes ripen from green to near-black and thin out, leaving a leafy canopy. A leaf can obscure a fruit from one camera but not another.
- **580, 625, 681:** leaves twist and turn gold. Falling blades settle over the grass. Winter exposes the structure and warm twigs, then bloom returns. Studio light, distant foliage and the grass tint change with the season; the independent profile grass is not recoloured.

### Three close cameras in the studio project

At frame 440, try **Yoshino | ivory and rose**. Compare with 420 and 451. Switch to **Yoshino | under the fruit** around 481 and 514 for the same site from a different angle. **Yoshino | outer spray** follows a neighboring cluster. The three native 135 mm cameras follow actual moving flower stations in the right-hand fans during frames 385–760. Use a landscape 4:3 frame. The lenses interpolate between measured positions and do not target the nursery years. No extra macro tree or painted flowers are substituted.

### Editing the living parts

- The 1,503 named wood members in **01**, 12 laterals in **06**, and 94 temporary nursery axes in **10** remain the basis of the tree. Age and changing seasons are still separate. The embedded guide and timeline markers are available in both saves.
- In **09**, unhide the wind lattice. The new keys **07–10** control asymmetrical extension, a supple juvenile tip, a passing crosswind and the delayed response of the outer sprays. The earlier weight and bent-stem controls remain available.
- In library **C** the 21 existing cluster templates keep their opening keys, with an extra reflex key at the margins. Library **D** adds torsion and aging to 22 different leaves. The materials keep the petal charts, with changing blush, a network of fine leaf veins, warmer stippling on young wood and more distinct bark pores.
- Library **F** contains five editable fruit sprigs, with approximately 12 mm fruits before local variation. The **03 · Axillary clusters** Geometry Nodes group draws a stable minority of existing sites using their saved salt. The fruit state is an artistic study of a pollinated tree, not a guaranteed yield. The host point comes from the flowering cluster, not a simulation of an individual ovary. Dispersal is represented by a short withdrawal from view, not an animated bird.

The species cues are informed by [NC State Extension’s Yoshino cherry account](https://plants.ces.ncsu.edu/plants/prunus-x-yedoensis/) and the [National Park Service’s blossom stages](https://www.nps.gov/subjects/cherryblossom/bloom-watch.htm). The scene compresses years and seasons. Its light, age, scale, wind, flower timing and density are authored rather than climate forecasts. These references supply no external project assets.

## Provenance and checks

Input: [First Branches on main, 13fe43e4](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/13fe43e468a02f878b3b6c1e486ab0d1660fdeb8/assets/tree-birds/tree/archive/2026-12-13/08-natural-growth/Blossom). The continuation script verifies both exact inputs by SHA-256.

| Source file | Git blob |
|---|---|
| Yoshino-First-Branches.blend | `6a2b4145cd3518846edae0e64fec9231a61dff2c` |
| Yoshino-First-Branches-Profile.blend | `9956d472f894765b51de691a1b52e315b2fffef8` |

- [Native studio readback](Proof/Readback.json) compares 896 stored ring centres and the remaining wood keys against the predecessor. It measures sampled support contacts on 49 frames and the nursery on 86 distinct frames. All 372 sampled branching-stalk contacts on the 21 flowering templates passed at frames 420, 440 and 451, with subdivision at both levels 1 and 2. These are sampled contacts, not a guarantee about every subframe or collision; in the tight views, leaf surfaces can intersect neighboring shoots. Counts are instances in the scene, not necessarily distinct visible pixels.
- [Portrait readback](Proof/Portrait-readback.json) verifies that both saves share 4,587,580 keyed wood and station positions, key-time tracks and principal point attributes, as well as the leaf, petal and wind-lattice keys. It compares the embedded ground, label count, placements and camera with First Branches. The material and animation refinements are in both scenes; only the studio has the additional meadow treatment and inspection cameras.
- [Film readback](Proof/Motion-readback.json) lists the 125 source frames in the silent, accelerated 350 × 420 preview at 12 fps. The film uses direct Cycles renders with no synthesized in-betweens. The 43 frames containing flower heads were rendered again after the stalk seam repair. Rerenders of eight no-flower controls (1, 13, 241, 361, 537, 577, 625, 753) matched the first cut pixel-for-pixel. Unchanged shots without flowers were retained. The inspection stills use more samples, and the close lenses use level 2 petal subdivision rather than level 1. [Studio](Proof/Studio), [Detail](Proof/Detail) and [Portrait](Proof/Portrait) contain the direct PNGs. The sheets only arrange and label renders; the left column of the comparison uses First Branches at matching frames.

This pass does not implement calendar sync, user-activity logic, a Three.js export, or device performance tests. The studio floor and procedural diffuse woodland background are photographic presentation aids, not the profile’s live environment.

## Reproduce

Use the official Blender 4.3.2 build with Cycles and OpenImageDenoise. From a fresh folder containing the supplied Source directory, set OLD to the parent Blossom folder above. Do not use either original as a destination.

```bash
mkdir -p Proof
studio=Yoshino-Late-Light.blend
portrait=Yoshino-Late-Light-Profile.blend
run() { blender -b "$1" --disable-autoexec -t 2 --python-exit-code 7 -P "${@:2}"; }
run "$OLD/Yoshino-First-Branches.blend" Source/spring.py -- "$studio"
run "$OLD/Yoshino-First-Branches-Profile.blend" Source/spring.py -- "$portrait"
run "$portrait" Source/check_profile.py -- "$OLD/Yoshino-First-Branches-Profile.blend" "$studio" Proof/Portrait-readback.json
run "$studio" Source/readback.py -- "$OLD/Yoshino-First-Branches.blend" Proof/Readback.json
bash Source/proof.sh all scratch/movie
bash Source/boards.sh "$OLD"
python3 Source/verify.py
```

Proofs also need Python 3, FFmpeg, ffprobe and ImageMagick 7. Set TITLE_FONT, CAPTION_FONT and CAPTION_FONT_BOLD to Playfair Display Regular and DM Sans Regular/Bold on other systems. For a fresh run use empty output and movie folders: the rendering helper skips existing PNGs. Blender serialization and sampling can differ across systems. For this distribution, use `sha256sum -c SHA256SUMS` from the Blossom folder.
