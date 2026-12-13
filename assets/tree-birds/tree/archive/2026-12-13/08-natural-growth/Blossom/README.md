# First Branches · Yoshino cherry

A continuation of the two **Wind in the Branches** projects, not a replacement tree. Both new Blender files are independently editable. The studio project opens on the young shoot; the portrait project opens at full bloom. No script is needed for playback.

[Follow the tree](Proof/Yoshino-First-Branches.mp4) · [Earlier and now](Proof/Earlier-and-now.jpg) · [Growth detail](Proof/First-Branches.jpg) · [One fixed camera](Proof/Fixed-Scale.jpg) · [Seasons](Proof/Seasons.jpg) · [Portrait stills](Proof/Portrait)

## Where to look

- **Yoshino-First-Branches.blend** — scrub frames 1–760. The default camera follows the tree so the early leaves are readable. Switch to **Yoshino | whole specimen** for an unchanging field of view. Compare frames 1, 32, 109, 129, 149, 232, 307 and 440 from that camera; the young tree really is small.
- **Yoshino-First-Branches-Profile.blend** — the same growth and seasonal animation in the existing 390 × 844 portrait composition, with the original Verge, placement and mesh labels. Its close framing deliberately extends the crown beyond the screen. This is a Blender layout study, not a connected app.
- The short, silent film uses **138 directly rendered Cycles frames**, played at 14 fps. It samples every fourth frame during the earliest growth, every fifth as the crown develops and every eighth during the slower mature cycle, with the final pose added. The source animation is 760 frames at 24 fps. The video is accelerated, not a real-time recording.

## Same tree, different ages

The original bent stem now tapers to a finer new extension. Its smooth brown young surface gives way to the inherited mature bark as radial wood develops. Two early laterals are already emerging at the opening. Additional lower shoots arise along the actual stem, extend by internode, then branch in later flushes. The low tier is progressively removed in dormant intervals, as in a crown-raised garden specimen. Developing trunk and scaffold foliage uses the same serrated blades, petioles, seasonal graphs and shared wind field as the established crown.

| Frame | What changes | Trunk diameter near collar |
|---:|---|---:|
| 1 | Two lateral shoots, no secondary forks | 10.0 mm |
| 49 | Six low laterals before the first rest | 20.5 mm |
| 128 | Ten low laterals, 20 subsidiary axes, two permanent upper scaffolds | 42.6 mm |
| 199 | Early bloom period, after the lower tier begins thinning | 67.4 mm |
| 228 | The permanent upper crown branches out | 145.6 mm |
| 301 | The nursery tier has been lifted | 227.2 mm |
| 440 | Mature flowering crown | 370.5 mm |

These are approximate **diameters of the evaluated trunk ring near the collar**, not circumference, breast-height diameter, or the dimensions of a real specimen. Wind and bark can move the measurement slightly. A single scene clock compresses many growing years; stages are not evenly spaced calendar years or a biological forecast.

Other useful markers: 195 first sparse blossom, 385 dormant shoulders, 421 unfolding, 440 full blossom, 461 petal drift, 514 leafy summer, 580 amber and fall, 625 bare winter wood, 681 return of flower, 760 new green. Bloom abundance follows the age of the available wood; a young shoot does not begin with a full adult canopy.

## Editing

1. **01 Woody organs** retains all 1,503 named original members and their topology. The initial TRUNK and B01–B08 rings are revised, including seating the young B01 shoulder inside the smoother trunk. The other 1,494 members retain their exact shape-key coordinates. Their growth *times* now follow the same extension and rest clock.
2. **10 | Transient nurse branches** contains 94 authored temporary axes over the full nursery sequence, not 94 simultaneous branches at frame 1. Its wood, leaves, buds, flowers, petal drift and short-shoot foliage are editable separately. The wood object's site table records ring offset, ring count, parent, slot, attachment height, release frame, birth frame and growth pulses. Retired axes remain in the key bank, without visible adult geometry.
3. **02 | Nursery leaves**, **06 | Sweeping lateral fans**, **08 | Root collar**, the inherited organs and their age attributes follow the wood. Seasonal motion and the **09** wind lattice run separately from extension. Dormant intervals hold structural age rather than freezing the entire scene. Timeline markers refer to current display frames; inherited Station labels and the lateral fan tables still reference the source-age clock. The scene's `source_clock` stores the piecewise conversion as [display frames, source frames].
4. **80** is the detachable studio ground. The portrait uses the independent embedded Verge instead. Changing one saved project does not silently mutate the other.

## Provenance and verification

Inputs are from GitHub main at `3fa80e41baf05438e63d9dae99458c1aba51af5e`, under `assets/tree-birds/tree/archive/2026-12-13/07-species-realism/Blossom`:

| Parent | Git blob |
|---|---|
| Yoshino-Wind-in-the-Branches.blend | `5b1705da587539f733f3e52ec511d3c3571d028e` |
| In-Profile/Yoshino-Wind-Profile.blend | `c2134508505d4a408938a858ee9eeb9c77bf2b93` |

The continuation script accepts only these two input SHA-256 digests. The portrait cleanup uses native Blender copies of 36 embedded ground datablocks to remove old authoring-machine references. The portrait PNGs were rendered before that metadata cleanup. Reopening the portable save verified the ground geometry, placement, material assignments, camera, tree keys and organ attributes. The proof scripts reopen the saved projects with script auto-execution disabled.

- [Studio readback](Proof/Readback.json) compares the baseline and current wood, checks the time-varying supports in 49 inherited-crown samples and 86 distinct nursery frames, and measures organ counts and camera margins in 44 seasonal samples. No tested mature or young attachment showed a gap; the minimum tested studio margin was 4.08% for the tracking view. The contact test combines mesh intersections and a nearest-normal embedding check. Retired cuttings are deliberately excluded from branch-contact tests. These are samples, not a watertight proof for all subframes.
- [Portrait readback](Proof/Portrait-readback.json) checks the camera and ground placement against the previous portrait and compares **4,587,580** keyed positions, key-time curves and principal organ attributes between the two new scenes. No linked project is required.
- [Movie readback](Proof/Motion-readback.json) records source frames, stream size, duration, decoded frame count and checksum. The direct PNGs are in [Leader](Proof/Leader), [Scale](Proof/Scale) and [Portrait](Proof/Portrait). The growth, scale and seasonal sheets only arrange and label those renders. The earlier-and-now comparison matches leader stages rather than dates. Its left column is extracted from the previous Wind movie (Git blob `1f841220d245a3980abb3a20f5b9a2d5ba804f36`); the right column comes from the new Cycles sequence. The season and follow-camera elevation can differ.
- This pass concerns the **editable Blender growth and seasonal model**. It does not implement a user-activity simulation, weather service, Three.js runtime, phone performance target or gardening character.

## Reproducing the pass

Use Blender 4.3.2 and a fresh output directory containing a copy of this Source directory. Set `OLD` to the parent Blossom folder above. The build writes new saves. Do not use a Wind input as a destination.

```bash
mkdir -p Proof/{Leader,Scale,Portrait} scratch
studio=Yoshino-First-Branches.blend
portrait=Yoshino-First-Branches-Profile.blend
wind="$OLD/Yoshino-Wind-in-the-Branches.blend"
windprofile="$OLD/In-Profile/Yoshino-Wind-Profile.blend"
run() { blender -b "$1" --disable-autoexec -t 3 --python-exit-code 7 -P "${@:2}"; }
run "$wind" Source/sapwood.py -- "$studio"
run "$windprofile" Source/sapwood.py -- scratch/portrait-pass.blend
run scratch/portrait-pass.blend Source/local_profile.py -- "$portrait"
run "$studio" Source/readback.py -- "$wind" Proof/Readback.json
run "$portrait" Source/check_profile.py -- "$windprofile" "$studio" Proof/Portrait-readback.json
run "$studio" Source/expose.py -- Proof/Leader follow 570 684 7 15 1 32 129 195 232 307 440 514 580 625 681
run "$studio" Source/expose.py -- Proof/Scale wide 440 528 5 1 32 109 129 149 232 307 440
run "$portrait" Source/expose.py -- Proof/Portrait profile 390 844 6 31 128 228 440
bash Source/timelapse.sh scratch/movie
bash Source/boards.sh
bash Source/comparison.sh "$OLD/Yoshino-Motion.mp4" scratch/movie
python3 Source/verify.py
```

The proof commands require FFmpeg/ffprobe, Python 3, ImageMagick 7 and fonts. For the boards, set TITLE_FONT, CAPTION_FONT and CAPTION_FONT_BOLD to local copies of Playfair Display Regular and DM Sans Regular/Bold. The packaged projects and renders need none of these tools beyond Blender or a viewer. Freshly saved Blender binaries may differ in serialization; compare geometry and timing through the readback reports. Run `sha256sum -c SHA256SUMS` to check the distributed files.
