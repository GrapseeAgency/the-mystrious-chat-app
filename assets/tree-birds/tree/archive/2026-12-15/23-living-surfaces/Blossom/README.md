# Yoshino cherry · Cork Lines

[One tree through the seasons](Proof/Yoshino-One-Tree.mp4) · [Watch the bark age](Proof/Yoshino-Cork-Lines.mp4) · [See the portrait](Proof/Portrait.jpg)

New shoots and established wood don't have the same surface. The lower Yoshino holds fine, mostly horizontal pores as its twigs redden and the older skin grows duller. In larger wood some lines gather into shallow breaks. At the foot of the tree, the variation follows the wood into the existing flares instead of drawing repeated bands across them.

This is the same editable tree from [A Bud Becomes a Branch at 2d0cbd1](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/2d0cbd197951336533741adda5da3aac40e7c339/assets/tree-birds/tree/archive/2026-12-15/22-native-continuity/Blossom). The [studio](Yoshino-Cork-Lines.blend) and [portrait](Yoshino-Cork-Lines-Profile.blend) retain the saved timeline, leaf and flower controls, branches, ground and all original cameras. The new layer is texture and shading on the existing wood, not a different trunk, replacement geometry or app change.

## Look closely

- [Copper to grey](Proof/Copper-to-grey.jpg) is a matched before/after at four ages on the same ring of the low trunk. The age is estimated from when each old cage ring actually opens on the animated shape sequence, not from a universal colour change on one frame. For one irregular welded fork without the same ring grid, the chart uses its own neutral surface instead.
- [Root and scaffold](Proof/Root-and-scaffold.jpg) holds the view on the original lower flare and the shoulder of a permanent arm. The four six-ring root shoulders are already built into the stem. Six separate inherited root tongues are also shaded. New variation follows the original surface; it does not change how the earlier root pieces fit together.
- [One tree](Proof/One-tree.jpg) follows the small planted sapling to the older crown. [Carried through winter](Proof/Carried-through-winter.jpg) holds the mature tip while pale spring flowers open, petals leave, leaves turn and fall, and new flowers come back on retained wood. The named garden and close-up cameras in the master can still be edited.
- [The portrait](Proof/Portrait.jpg) shows the same repeat in the existing 390 × 844 Blender mockup. The adult still fills the upper and right edges and sits in the original grass. This is not a live app or device view.

The [North Carolina Extension account of Yoshino cherry](https://plants.ces.ncsu.edu/plants/prunus-x-yedoensis/common-name/yoshino-cherry/) and [University of Florida fact sheet](https://hort.ifas.ufl.edu/database/documents/pdf/tree_fact_sheets/pruyeda.pdf) describe its conspicuous lenticels, growth habit and pale early bloom. The mesh's grain, mottling, pore locations and developmental timing are artist-authored approximations. This pass does not model cambium physiology, add living tissue or produce growth by simulation.

## What is preserved, what is new

The chart follows 1,503 original permanent members and six root tongue meshes in both files. For 1,508 surfaces the original ring lattice provides the reference. B01.3 is a welded shoulder partition and has a stable local chart instead. The ten actual bole rings are charted along the centerline. The 264 points on the four attached six-ring shoulders have their own continuous collar chart, derived in the plane of the first trunk ring.

Both files bind the cork to the tree's existing shape keys and stem coordinates. Its appearance shifts gradually on the existing developmental clock. Broad, cool mottling and fine recesses increase more on thick, older wood than on shoots. The parent colour, roughness and normal inputs remain, with the new texture blended above them in the node editor. There is no texture projected from the camera, no external imagery and no new displacement mesh.

[Studio readback](Proof/Numeric.json) and [portrait readback](Proof/Numeric-Profile.json) reopen both the new and original Blender files. They compare 3,127,858 and 4,314,857 stored mesh vertices respectively, including all 11,795 and 11,189 saved shape keys. The original mesh, action-evaluated organ fields, camera and seasonal leaf/blossom counts agree at all 27 sampled dates. Every tracked live bark chart stayed attached to its original control vertices. The packages include 67 original PNGs, including [seven matched comparisons](Proof/Before/before.json), and two decoded native films: 63 whole-tree exposures at 6 fps and 38 close trunk poses at 8 fps.

[Registered pixel check](Proof/Matched-Pixels.json): the first stem picture differs almost imperceptibly. Of its 380,208 pixels, 379,936 are exact matches and none shifts by 12 or more in any RGB channel. At bare winter frame 1567, 112,725 pixels shift by that amount in the matched bole view and 68,590 in the root-flare picture. These counts include all pixels, not just the wood, and do not measure biological accuracy.

The selected close and phone views are each real Blender Cycles renders. The two films use selected dates without duplicated holds, interpolation or image motion. The original scene's 13 shortened early windows and two closer mature ones are intentionally time-compressed. Flare joins and leaf edges can still appear angular at very close range, neighbours can overlap, and independent wind and collisions are not simulated. These studies address visual bark and tissue continuity, not a claim of whole-tree biological completion or production readiness.

## Reproduce

From this archive, run `sha256sum -c SHA256SUMS` and `python3 Source/verify.py` for the offline checks. Python 3, FFmpeg, ffprobe and ImageMagick 7 are needed. For new renders, use a fresh copy of both editable files and `Source/`. Use Blender 4.3.2 with OpenImageDenoise and run each mode separately with sufficient memory. `Source/boards.sh` uses ImageMagick 7, Playfair Display and DM Sans; `TITLE_FONT`, `CAPTION_FONT` and `CAPTION_FONT_BOLD` can override font paths.

~~~bash
old=/path/to/22-native-continuity/Blossom
bash Source/proof.sh all "$old" scratch
bash Source/boards.sh
python3 Source/pixel_check.py
python3 Source/verify.py
~~~

To reauthor from the archived inputs rather than copy the two new editables, start in an empty folder containing `Source/` and use these two steps first. Blender saves may differ in byte structure from the archive. The released files do not contain any host directory paths.

~~~bash
mkdir -p Proof
blender -b "$old/Yoshino-A-Bud-Becomes-a-Branch.blend" --disable-autoexec -t 3 \
  --python-exit-code 7 -P Source/cork.py -- Yoshino-Cork-Lines.blend Proof/Studio-surface.json
blender -b "$old/Yoshino-A-Bud-Becomes-a-Branch-Profile.blend" --disable-autoexec -t 3 \
  --python-exit-code 7 -P Source/cork.py -- Yoshino-Cork-Lines-Profile.blend Proof/Profile-surface.json
~~~

## Portable archive

The archive omits Blender’s local File metadata stamp from 67 PNG proof images. Their image data and transparency are unchanged. The editable masters, films, and native readback receipts are unchanged. The release manifest covers the portable files.
