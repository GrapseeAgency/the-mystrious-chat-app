# Reopen the same fork and its proof

Use official Blender 4.3.2 with Cycles/OIDN. The input must be the exact Budwood master named in the README. Keep it unchanged and use a fresh output directory.

```sh
BUD='path/to/pinned/Magnolia-Budwood.blend'
OUT=check-forkline
mkdir -p "$OUT"
blender -b -t 6 --disable-autoexec "$BUD" --python-exit-code 1 -P source/fairing.py -- "$OUT"
MASTER="$OUT/Magnolia-Forkline.blend"
blender -b -t 6 --disable-autoexec "$BUD" --python-exit-code 1 -P source/forkproof.py -- "$OUT/proof" "$MASTER" "$OUT/forkline-authoring.json"
blender -b -t 6 --disable-autoexec "$BUD" --python-exit-code 1 -P source/lineage.py -- "$OUT/proof" "$MASTER"
blender -b -t 6 --disable-autoexec "$BUD" --python-exit-code 1 -P source/fork-lenses.py match proof/pinned-lenses.json "$OUT/baseline" Young-Join Old-Join Grove-Join
blender -b -t 6 --disable-autoexec "$MASTER" --python-exit-code 1 -P source/fork-lenses.py match proof/pinned-lenses.json "$OUT/renders" Young-Join Established-Join Old-Join Grove-Join
blender -b -t 6 --disable-autoexec "$MASTER" --python-exit-code 1 -P source/photograph.py -- "$OUT/renders" story Year2 Early-Flower Bloom Summer Autumn Winter
blender -b -t 6 --disable-autoexec "$MASTER" --python-exit-code 1 -P source/photograph.py -- "$OUT/renders" portrait Phone-Form Phone-Bloom Phone-Winter
sha256sum -c SHA256SUMS
```

The original Circlet and Axil node groups are retained under their previous names. The refined groups are labelled **Forkline**. The variant bark surface is confined to the two traced branch objects; stock Silver Skin stays present. Return the two group sockets and the one branch material per form to their previous datablocks to inspect an exact stock view. Whole-tree controllers, pole orientation and scene timing remain editable. Relative geometry of the small branch widths uses the existing shape and wind, not a separately drawn copy.

The included lens register was authored from the exact Budwood input. Its locations/angles are held fixed for before and after shots so the collar cannot move the camera. The optionally composited board and film depend on Python, NumPy, Pillow, Fontconfig, Inter, Cormorant Garamond, FFmpeg, Node.js and Sharp. All project textures are packed; no render environment path is needed to use the master.
