# A Flower Opens · Yoshino cherry

[Watch a blossom open](Proof/Yoshino-A-Flower-Opens.mp4) · [Same flower, before and after](Proof/Difference.jpg) · [Opening](Proof/A-Flower-Opens.jpg) · [Under the petals](Proof/Underneath.jpg) · [At the centre](Proof/Pollen.jpg) · [One branch](Proof/One-Branch.jpg) · [Whole tree](Proof/One-Tree.jpg) · [Portrait](Proof/Portrait.jpg)

The first two shots follow one blossom, first from the front and then from beneath its petals. Look for the narrow red sepals bending back as the petals open. Then watch a second flower: the gold tips sit on curved filaments that move apart around a single green style. The other heads on the cluster move at slightly different times.

These are flowers on the actual branches. The close cameras follow the original attachment points on the tree. No flower was moved out of the crown or replaced by a separate prop for these pictures. [Another cluster](Proof/Studio/whorl-1382.png) and a [late view of the first flower](Proof/Studio/cup-1390.png) show the same tree.

## How the tree reaches this bloom

The [whole-tree sequence](Proof/One-Tree.jpg) and [one branch across two summers](Proof/One-Branch.jpg) use the same studio file as the close-ups. The garden-wall lens reframes the growing tree. The **Yoshino | two summers** lens follows the base and tip of one real extension in the outer crown, widening as it lengthens. Neither view uses fixed image scale, so read physical growth from the model, not the size on screen.

At frame 1 the main stem is 10.0 mm across just above the collar, with two early laterals. At frame 49 it has six. These temporary branches thin out as the permanent scaffold takes over. The scaffold grows from 6 active wood members including the trunk at frame 442 to 803 at 1072 and 1,503 at 1382. Those counts exclude the temporary shoots and the later extensions. Stem diameter reaches 370.5 mm at adult bloom and 395.9 mm the next summer.

| Frame | What to watch on the branch |
| --- | --- |
| [1327](Proof/Studio/tip-1327.png) | Closed buds on last year's wood. The new shoot has yet to extend. |
| [1391](Proof/Studio/tip-1391.png) | Flowers spread ahead of the leaves. The shoot is just 2.3 mm long. |
| [1403](Proof/Studio/tip-1403.png) | Loose petals among the first leaves. The same shoot has reached 40.4 mm. |
| [1456](Proof/Studio/tip-1456.png) | No attached flowers remain. The shoot now measures 193.5 mm along its centre line. |
| [1522](Proof/Studio/tip-1522.png) | The leaf blades turn gold. |
| [1567](Proof/Studio/tip-1567.png) | The extension remains through winter. All 282 new long shoots are present and no leaves remain. |
| [1623](Proof/Studio/tip-1623.png) | The tree blooms again, including 187 clusters on the new wood across the crown. |
| [1702](Proof/Studio/tip-1702.png) | The next extension adds 179.2 mm. The first year's wood stays attached. |

The [reopened model measurements](Proof/Readback.json) are under `nursery`, `contact`, `season` and `renewal.timeline`. Tip measurements follow rings deformed by wind and load. Small changes in measured length can occur after growth stops. Flower counts include partially open heads, and loose petals are separate instances. The tracked close-up flower is on the same tree, not necessarily this shoot. The two views together show the seasonal sequence, not an identity trace for every shed petal.

## Editable files

- **[Yoshino-A-Flower-Opens.blend](Yoshino-A-Flower-Opens.blend)** opens in bloom at frame 1382. The garden-wall camera shows the full tree at 5:6. Use 4:3 for the flower lenses; start at frame 1358 and step forward toward 1396.
- **[Yoshino-A-Flower-Opens-Profile.blend](Yoshino-A-Flower-Opens-Profile.blend)** has the same tree in the original 390 × 844 Blender portrait. The mature crown extends past the edges by design. This is not app footage or a performance test.

In the hidden organ library, **C** contains the working cluster templates. **I** preserves the former editable flower controls from Bark and Wood. The stalks, the individual pedicels, the sites that produce flowers and the earlier annual clock all come from the parent. Each of the 62 heads in the 21 active templates now has its own opening and reflex curves. Editing a head changes every instance of that template; these are not thousands of independent simulations.

Each flower keeps its five petal shapes as the starting surface, with denser controls for the ridges, notches, edges and the way the bases disappear into the tube. The 13 original stamen directions form the inner group, with 19 more around them. Each one has a continuous filament and grooved anther. The filaments enter the cup within the petal bases and the tips draw closer to the style while the petals are folded. A separate set of five sepals folds behind the petals. The central style and stigma grow out of the same mesh as the floral tube. The face attribute `floral_zone` identifies the structures: the hundreds digit is the flower number, 00 the tube and central style, 01–05 petals, 06–10 sepals and 11–42 stamens. Zone zero is the original supporting stalk system.

The [Flora of North America](https://www.efloras.org/florataxon.aspx?flora_id=1&taxon_id=242341757) description of Yoshino cherry informed the tube, spreading sepals and pale broad petals. The [Flora of China](https://www.efloras.org/florataxon.aspx?flora_id=2&taxon_id=200010692) describes about 32 stamens. This scene interprets those features, with size variation inherited from the tree. It does not simulate pollination, airborne pollen, or exact environmental timing.

## Continuity and evidence

The input is [13-living-wood/Blossom on main at 4b2fa64](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/4b2fa64d0ad5347555d22f3a0225af27e010f656/assets/tree-birds/tree/archive/2026-12-13/13-living-wood/Blossom).

| Input | Git blob |
| --- | --- |
| Yoshino-Bark-and-Wood.blend | `83bb19487e7e82e384b443fe9c5bead29f915160` |
| Yoshino-Bark-and-Wood-Profile.blend | `2063b68251d20f42928efecaf380cd0bf0ae608c` |

- [Studio readback](Proof/Readback.json): The 310 sampled tube-to-stalk and 13,020 organ-to-tube checks all found contact at frames 1358, 1362, 1370, 1382 and 1395. Each of 9,920 stamen-to-petal checks found the filament and its tip clear of the petals on that flower. These are sampled intersections of rendered-detail triangles, not a claim that the separate parts form a welded union, avoid every intersection, or were checked on every subframe. Across 12 sampled frames the original stem attachment and the moving flower instance agreed to within 0.001 mm. At socket 450, the widest chord between the five petal tip centres rose from 6.28 mm at frame 1358 to 17.27 mm at 1366 and 26.68 mm at 1382. These are dimensions in the model, not field measurements.
- [Portrait readback](Proof/Portrait-readback.json): The two scenes share 1,305,643 flower control positions and the same opening curves. All 8,511,468 inherited wood and organ positions, the former flower controls and 1,725,840 branch-collar positions remain available. The portrait retains the original verge, camera, placement and label count.
- The [before](Proof/Before), [studio](Proof/Studio) and [portrait](Proof/Portrait) PNGs are direct Cycles renders. For comparison the [front](Proof/Before/cup-lens.json), [reverse](Proof/Before/side-lens.json) and [centre](Proof/Before/heart-lens.json) lenses were sampled from the new studio, then applied to an unsaved view of the original. The JPEG sheets resize and caption these images.
- [Film verification](Proof/Motion-readback.json): The 9-second H.264 film has 90 distinct Cycles frames at 416 × 312 and 10 fps. The first lens follows the face of the flower at 1358–1396. At 3.9 seconds the second view revisits 1362–1391 from underneath. At 6.9 seconds the final shot shows the second flower at 1369–1389. The film is a close study, not the entire 1,702-frame lifetime at native 24 fps. No image generation, frame blending or motion interpolation was used.

## Reproduce

Run `sha256sum -c SHA256SUMS` and `python3 Source/verify.py` in this directory to check the supplied package. To rebuild, copy Source into a clean directory and set OLD to the Bark and Wood folder. Do not reuse an old frame cache: the renderer skips existing images.

```bash
mkdir -p Proof scratch/controls
studio=Yoshino-A-Flower-Opens.blend
portrait=Yoshino-A-Flower-Opens-Profile.blend
run() { blender -b "$1" --disable-autoexec -t 1 --python-exit-code 7 -P "${@:2}"; }
run "$OLD/Yoshino-Bark-and-Wood.blend" Source/cups.py -- "scratch/controls/$studio"
run "scratch/controls/$studio" Source/clearance.py -- "$studio"
run "$OLD/Yoshino-Bark-and-Wood-Profile.blend" Source/cups.py -- "scratch/controls/$portrait"
run "scratch/controls/$portrait" Source/clearance.py -- "$portrait"
run "$portrait" Source/check_profile.py -- "$OLD/Yoshino-Bark-and-Wood-Profile.blend" "$studio" Proof/Portrait-readback.json
run "$studio" Source/readback.py -- "$OLD/Yoshino-Bark-and-Wood.blend" Proof/Readback.json
bash Source/proof.sh all scratch/movie "$OLD"
blender -b "$studio" --disable-autoexec -t 3 --python-exit-code 7 -P Source/branch.py -- Proof/Studio
bash Source/boards.sh
python3 Source/verify.py
```

Use Blender 4.3.2 with Cycles and OpenImageDenoise, Python 3, FFmpeg, ffprobe and ImageMagick 7. If needed, set TITLE_FONT, CAPTION_FONT and CAPTION_FONT_BOLD to Playfair Display Regular and DM Sans Regular/Bold. Compression, Blender IDs and sampling may differ between runs.
