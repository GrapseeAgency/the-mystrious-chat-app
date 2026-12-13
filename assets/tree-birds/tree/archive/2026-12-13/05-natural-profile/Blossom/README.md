# Blossom | Yoshino under the eaves

**Open Yoshino-Under-the-Eaves.blend in Blender 4.3.2.** It starts in full bloom at frame 440. Shift + Left Arrow returns to the young graft. Space plays the native 760-frame timeline at 24 fps. F12 gives the saved Cycles materials. No network, add-on, linked tree, font, external texture or script auto-execution is needed to open and edit it.

## What to look for

- **The silhouette.** Twelve new lateral sprays extend from rings on the existing scaffold. They spread outward, fork and turn down at the ends. The original 6.78 m leader, growing trunk and eight main arms are unchanged. Six tapering roots broaden at the original collar.
- **The bark.** Warm reddish-brown wood carries scattered pale horizontal lenticels over the earlier shader. The scars are a material treatment; they do not add thousands of small mesh cuts.
- **The blossom.** Each of the five inherited petal surfaces now has its own shallow notch, flare and curl, in both open and folded positions. Cream-white petals surround deeper blush centres and amber anthers. The young wood blooms less densely than the mature tree.
- **The leaves.** Each blade template retains its petiole, centre fold and raised midrib, with finer forward teeth along the rim and a pair of glands near the base. A small spatially coherent gust overlays the previous flutter.
- **The year.** The same wood carries the sequence from flowering into leaf-out, yellow foliage, shedding, winter buds and another spring. Frames 440 and 681 are comparable bloom views, 514 and 760 are green, and 625 shows the exposed branches.

| Frame | Stage |
| ---: | --- |
| 1, 37, 111 | Graft, first forks and young canopy |
| 195, 222, 373 | Early bloom, leafing crown and mature wood |
| 385, 409, 440 | Rest, opening buds and full blossom |
| 461, 481, 514 | Falling petals, unfolding leaves and summer |
| 557, 580, 598 | Colour change and leaf release |
| 625, 645, 681 | Winter, new buds, renewed bloom |
| 703, 727, 760 | Petal drift, unfolding and fresh green |

## Two ways to see the same tree

**Studies/** contains native whole-tree and close-focus Cycles views. **Yoshino-Motion.mp4** uses the growing-leader camera, following the young tree and holding once it reaches full size. The 12.7-second preview contains 254 native Cycles frames, one every three source frames, encoded at 20 fps and 360 × 432. It does not interpolate, crossfade or generate extra frames. Fine winter twigs are softer in this low-sample preview than in the full native file.

**Portraits/** shows the branch across the header, the trunk on the right and a grass-covered base. These are Blender layout studies inspired by the supplied profile reference, not app screenshots. The 360 × 640, 390 × 844 and 430 × 932 layouts render at twice those dimensions. The upper crown and right side deliberately continue offscreen. No part of the tree is resized separately. The separate Verge foreground sits at the same planting point, scaled uniformly by viewport width. The approved ground file and phone labels are used only in a temporary render scene, not embedded in the editable tree. The profile script accepts a local folder of DM Sans fonts for its illustrative text.

## Edit the native file

- **01 Woody organs** retains all 1,503 previous wood identities with their original growth shape keys. **02–05** retain nursery foliage, spurs and seasonal carriers. Use the source_wood_ids scene property to resolve parent_index attributes.
- **06** contains 12 independently selectable lateral fans with 966 growth axes in total. Each axis table records its first vertex, ring width, station count, supporting axis or original shoulder, attachment station, birth and extension time. A growing axis extends along the curve rather than expanding the whole tree like a balloon.
- **07** adds 4,486 flowering stations and 8,972 blade stations. Their Geometry Nodes modifiers use the same editable seasonal graphs and libraries as the previous tree. The fan_axis attribute identifies a direct support. These are baked attachments, not procedural constraints: if moving a branch by hand, move its carriers too.
- **08** contains the growing root collar. **80** is the removable studio ground. Hide 80 in renders and enable Film → Transparent for a cutout. The **90** library holds editable organ templates; leave the collection itself out of renders.
- Use the active whole-specimen camera at 1080 × 1296 or another 5:6 size. The profile cameras require the corresponding portrait dimensions. Earlier cameras are retained as detail studies and can crop the wider crown.

## Readback and limits

The input is the version under *assets/tree-birds/tree/archive/2026-12-13/02-portrait-refinements/Blossom* at commit **48bee8e8b6a6a9c1e9108cb5971489ad2f66e3ad**. Its Blender file SHA-256 is **40367e1eb1df075593209c5b3267e5f123ab061ccfb79569de3fd3242edce528**. The prior file was preserved separately. **Readback.json** compares the original wood keys and their coordinates, checks the new growth-axis contacts and samples seasonal instances after reopening. **Motion-readback.json** records the movie decode and **SHA256SUMS** identifies the delivered files.

The saved-file comparison matched all 6,286 original wood shape keys, including 455,898 vertex positions. The new fans had 124,309 sampled axis contacts across frames 130–374. The maximum measured distance between a basal ring centre and its target station was 0.00146 mm. At full bloom the dependency graph evaluated 71,867 flowers in 24,310 clusters. Summer carried 44,493 blades. Winter frame 625 had no expanded blossom or leaf instances; frame 681 returned to the bloom count.

Branch checks concern axis contacts, not a watertight union, proof of every subframe, or exhaustive collision detection. Organ counts describe instantiated templates, not necessarily visible pixels. Petals depart from clusters rather than representing an individual simulation of every petal. The compressed growth calendar is an authored interpretation, not a calibrated biological forecast. There is no shipping app change, live-device test or mobile renderer in this project.

Botanical cues: [NC State Extension, Yoshino cherry](https://plants.ces.ncsu.edu/plants/prunus-x-yedoensis/) and [University of Florida IFAS, Yoshino cherry](https://ask.ifas.ufl.edu/publication/ST523). The tall cultivated proportions are retained from the preceding artwork rather than generalized to every specimen.

## Optional reproduction

Only needed for rebuilding or rendering study images. Work in a fresh directory with the Source folder, the preceding native project and, for the profile study, the separate grass-front Verge file. Use the official Blender 4.3.2 build with CPU OpenImageDenoise. Different Blender builds may produce different file bytes.

    blender -b Yoshino-Ascending-Seasons.blend --disable-autoexec -t 3 --python-exit-code 7 -P Source/refine.py -- Yoshino-Under-the-Eaves.blend
    blender -b Yoshino-Under-the-Eaves.blend --disable-autoexec -t 3 --python-exit-code 7 -P Source/audit.py -- Yoshino-Ascending-Seasons.blend Readback.json
    blender -b Yoshino-Under-the-Eaves.blend --disable-autoexec -t 3 --python-exit-code 7 -P Source/stills.py -- Studies
    blender -b Yoshino-Under-the-Eaves.blend --disable-autoexec -t 3 --python-exit-code 7 -P Source/profile.py -- Anuxeve-Verge-Front.blend /path/to/dm-sans Portraits
    blender -b Yoshino-Under-the-Eaves.blend --disable-autoexec -t 4 --python-exit-code 7 -P Source/motion.py -- frames
    ffmpeg -framerate 20 -i frames/%04d.png -vf setsar=1 -c:v libx264 -crf 15 -pix_fmt yuv420p -threads 2 -movflags +faststart Yoshino-Motion.mp4
    python Source/decode.py Yoshino-Motion.mp4 Motion-readback.json frames

### Optional close-up preset

**Close-up/** contains the same two camera views as Studies 02 and 03 after adding render subdivision on the original petal templates, a continuous throat tint and a shader for lateral leaf veins. These are the alternate near-lens studies, not the settings used in the full-body movie or profile. The shader follows each original blade’s seasonal colour keys. The underlying site positions, wood, forms and timeline come from this same tree.

To create a separate, editable close-up project, give the first command a *new*, unused output name. It refuses to overwrite the master. The second command renders both detail views. No close-up settings are required for normal use.

    blender -b Yoshino-Under-the-Eaves.blend --disable-autoexec -t 3 --python-exit-code 7 -P Source/botanical.py -- Yoshino-Botanical-Closeup.blend
    blender -b Yoshino-Botanical-Closeup.blend --disable-autoexec -t 3 --python-exit-code 7 -P Source/stills.py -- Close-up 02-Petals 03-Serrated-leaves
