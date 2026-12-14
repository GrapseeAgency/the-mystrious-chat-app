# Petals in Flight · Yoshino cherry

[Watch the flower and the petal](Proof/Yoshino-Petals-in-Flight.mp4) · [Earlier and current versions](Proof/Difference.jpg) · [Inspect a native frame](Proof/Studio/face-1393.35.png)

Five petals open around a pale centre. The pink at their narrow bases deepens, the pollen darkens and one petal lifts away. The other four follow at different moments. The cup and stamens stay on the stem. The second shot follows that first petal from the edge of the flower down to the height of the litter.

Open the [studio](Yoshino-Petals-in-Flight.blend) in Blender 4.3.2. It starts at frame 1394 during the first release sequence. On **Yoshino | last white petals**, go back to 1362 to see the flower opening. Scrub in fifths of a frame from 1393 to 1398. On **Yoshino | one petal in the breeze**, start at 1393.1151 and follow petal five to 1419.1094. This tracking camera is for the first mature spring only. The [portrait](Yoshino-Petals-in-Flight-Profile.blend) retains the 390 × 844 layout and prior grass. Both files open on their own without scripts.

## A flower on the existing tree

* [Five petals](Proof/On-the-Stalk.jpg) follows the first flower at station 450. [One petal](Proof/In-the-Air.jpg) follows its first release. The petal retains the same notched edge, surface chart and attachment end. It has no replacement card in the air.
* [After flowering](Proof/On-the-Twig.jpg) shows three flowers at different stages. Each remaining cup leaves with its own stalk before their shared stalk lets go. [The second spring](Proof/Next-Spring.jpg) returns to the same station. Petal three goes first this time, not five.
* [The same station](Proof/At-the-Same-Fork.jpg) returns to the original fork through the seasons. Unlike the isolated petal lens, the camera stays with the wood, even when a leaf is in front of it.
* [Two summers](Proof/One-Branch.jpg) follows a shoot from buds through bloom, foliage, autumn colour, bare wood and a new flush. [One growing trunk](Proof/One-Tree.jpg) and [the profile](Proof/Portrait.jpg) show the wider tree. These are Blender renders, not screenshots from a device.

The three existing non-fruiting clusters are points 450, 464 and 513 of **Fan | clustered flowers**. They contain three, two and four flowers respectively. The nearby close-up lenses are aimed at 450; the other two locations are checked in geometry. In each mature spring the field resolves just those clusters into separate moving surfaces. The old single airborne proxy switches off only there. Their 45 petals, nine cups on stalks and three common stalks move independently. The fine veins fork as the petal widens. They are shaded relief anchored to the blade, not extra strands painted onto a camera view. The colour response is shared more widely across the 62 flower heads in all 21 templates. Other sites retain the canopy-scale release effect and the existing fruit field. This does not give every flower in the whole tree an independent trajectory.

The order draws on [observations of Yoshino flower colour](https://www1.ous.ac.jp/garden/hada/plantsdic/angiospermae/dicotyledoneae/choripetalae/rosaceae/someiyosino/someiyosino2.htm), [work on petal shedding in cherry](https://link.springer.com/article/10.1007/s00425-007-0566-3) and [the sequence of separation in flowering cherry](https://academic.oup.com/hr/article/13/2/uhaf317/8323362). A petal can still be plump as it falls. The colours, timings and gusts here are authored, not measurements of a particular tree.

## What was checked

[Independent studio readback](Proof/Readback.json) covers 48 frames and subframes in two springs. For the six pre-release comparisons it reads 191,580 evaluated points against the prior scene’s actual flower instances. The largest difference was 0.000291 mm. In 214 sampled attached petal checks and 90 cup-to-stalk checks the test found triangle contact. In 193 later checks the released petals no longer touched their own cups. The measured geometry includes 2,034 part-and-time samples, with each of the 57 parts seen in flight and at rest in each spring.

The camera follows the flower station even after its visible position in the instance list changes. For [the matched images](Proof/Before/before.json), its evaluated position and lens settings were applied in memory to the prior master without saving that file. The [portrait readback](Proof/Portrait-readback.json) compares the two editable scenes and the earlier portrait: the existing 1,557 field members, original leaf and flower controls, foliage sockets and the ground layout were retained. [Motion records](Proof/Motion-readback.json) cover 88 distinct native Cycles exposures at 448 × 336, played over 8.8 seconds. In the 45 tracking frames at least 100.0% of the petal’s measured vertices projected inside the camera field. This checks framing rather than occlusion by other objects. The two shots use selected subframes, not image interpolation or a real-time clock. The folder also contains 57 original PNGs.

This is an authored study of separation, not a particle, collision or pollination simulation. Air paths interpolate from the moving attachment into a free pose. The petal settles at an authored litter height; it can touch or pass through a grass blade. The existing grass was made for a wider shot, so some blades look angular here. Neighbouring foliage can cross a close view, and the high magnification makes thin edges and noise visible. The contact checks are sampled at viewport subdivision. The camera and timeline are editable in Blender; there is no app deployment here.

## Reproduce

Parent: [After the Leaf, d1ab9f2](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/d1ab9f290fb7532cb394b61cb466499e16b25972/assets/tree-birds/tree/archive/2026-12-14/17-close-up/Blossom). The parent files are needed only for comparisons and reauthoring. Use a fresh directory containing a copy of this folder’s Source directory. Run each Blender step separately with sufficient free memory. Generated animation and topology are in the Blend files. The scripts do not run on opening.

~~~sh
old=/path/to/17-close-up/Blossom
before="$old/Yoshino-After-the-Leaf.blend"
previous="$old/Yoshino-After-the-Leaf-Profile.blend"
studio=Yoshino-Petals-in-Flight.blend
portrait=Yoshino-Petals-in-Flight-Profile.blend
mkdir -p Proof
run() { blender -b "$1" --disable-autoexec -t 1 --python-exit-code 7 -P "$2" -- "${@:3}"; }
run "$before" Source/flight.py "$studio"
run "$previous" Source/flight.py "$portrait"
run "$portrait" Source/check_profile.py "$previous" "$studio" Proof/Portrait-readback.json
run "$studio" Source/readback.py "$before" Proof/Readback.json
bash Source/proof.sh all scratch "$old"
bash Source/boards.sh
python3 Source/verify.py
~~~

Movie tools: FFmpeg and ffprobe. The optional comparison sheets use ImageMagick 7 with Playfair Display and DM Sans; the script accepts TITLE_FONT, CAPTION_FONT and CAPTION_FONT_BOLD. To verify the archived files without rendering or reauthoring, run `sha256sum -c SHA256SUMS` and `python3 Source/verify.py` here. A new Blender save or render may differ in bytes.
