# Reproduce the original seat refinement

Use Blender 4.3.2 (official Cycles bundle with OIDN) and the pinned Bearing Wood master identified in the README. Use a fresh output directory; never overwrite the parent.

```sh
BEARING='path/to/pinned/Magnolia-Bearing-Wood.blend'
OUT=check-budwood
mkdir -p "$OUT"
blender -b -t 6 --disable-autoexec "$BEARING" --python-exit-code 1 -P source/seats.py -- "$OUT" proof/seat-source-register.json
MASTER="$OUT/Magnolia-Budwood.blend"
blender -b -t 6 --disable-autoexec "$BEARING" --python-exit-code 1 -P source/seatproof.py -- "$OUT/proof" "$MASTER" "$OUT/budwood-authoring.json"
blender -b -t 6 --disable-autoexec "$BEARING" --python-exit-code 1 -P source/lineage.py -- "$OUT/proof" "$MASTER"
blender -b -t 6 --disable-autoexec "$MASTER" --python-exit-code 1 -P source/photograph.py -- "$OUT/renders" close Winter-Bud Bearing-Cup Spent-Cup
blender -b -t 6 --disable-autoexec "$MASTER" --python-exit-code 1 -P source/photograph.py -- "$OUT/renders" story Year2 Early-Flower Opening-Cup Flower-Fruit Bloom Summer Autumn Winter
blender -b -t 6 --disable-autoexec "$MASTER" --python-exit-code 1 -P source/photograph.py -- "$OUT/renders" portrait Phone-Form Phone-Bloom Phone-Winter
sha256sum -c SHA256SUMS
```

The smaller pinned seat register describes the original components. For an independent full register, run the included `anatomy.py` on the exact parent with a fresh output directory argument, then use its `terminal-anatomy.json` instead of the portable register. The original collar shader is still in the master. The appended **continuity** variant reads a local color attribute; revert the one seat material slot and remove the removable modifier to see the former unmodified casing/flower supports.

All texture data is packed. Boards/film assembly also uses Python, NumPy, Pillow, Fontconfig, Inter and Cormorant Garamond, FFmpeg, Node.js and Sharp. Byte manifests apply to the supplied saved version, not a separate Blender process's serialization.
