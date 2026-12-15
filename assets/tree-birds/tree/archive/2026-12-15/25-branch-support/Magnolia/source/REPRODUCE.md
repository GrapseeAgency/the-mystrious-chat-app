# Reproduction

Use official Blender 4.3.2 and the pinned self-contained Ivory Rims template. Keep the template unmodified. Run from the Magnolia packet's directory, with a separate working/output directory and Blender on PATH. Example:

```sh
IVORY='path/to/pinned/Magnolia-Ivory-Rims.blend'
mkdir -p work-check
blender -b -t 6 --disable-autoexec "$IVORY" --python-exit-code 1 -P source/stations.py -- work-check
blender -b -t 6 --disable-autoexec "$IVORY" --python-exit-code 1 -P source/support.py -- work-check work-check/stations.json
NEW=work-check/Magnolia-Bearing-Wood.blend
blender -b -t 6 --disable-autoexec "$IVORY" --python-exit-code 1 -P source/woodproof.py -- work-check/proof "$NEW" work-check/support-authoring.json
blender -b -t 6 --disable-autoexec "$IVORY" --python-exit-code 1 -P source/lineage.py -- work-check/proof "$NEW"
blender -b -t 6 --disable-autoexec "$NEW" --python-exit-code 1 -P source/prelude.py -- work-check/support-authoring.json work-check/proof/prelude-render-exclusion.json
blender -b -t 6 --disable-autoexec "$IVORY" --python-exit-code 1 -P source/photograph.py -- work-check/baseline close Winter-Bud Bearing-Cup Spent-Cup
blender -b -t 6 --disable-autoexec "$NEW" --python-exit-code 1 -P source/photograph.py -- work-check/renders close Winter-Bud Bearing-Cup Spent-Cup
blender -b -t 6 --disable-autoexec "$NEW" --python-exit-code 1 -P source/photograph.py -- work-check/renders story Opening-Cup Flower-Fruit Bloom Summer Autumn Winter
blender -b -t 6 --disable-autoexec "$NEW" --python-exit-code 1 -P source/photograph.py -- work-check/renders portrait Phone-Bloom Phone-Winter
sha256sum -c SHA256SUMS
```

The packed master uses a removable Geometry Nodes modifier named **Bearing Wood • same axis, stronger support** on the accepted original twigs. It reads original ring membership, built-in time, and authored radial targets; original mesh formations remain independently editable. A new material variant adds a restrained gray-brown tint to treated shoot ends. The original Silver Skin surface remains on the parent shoulder and other branches. Removing the modifier and restoring the master's original bark material on the small set of treated twigs returns this pass to the unchanged stock timber. The recorded SHA-256s apply to the exact files delivered, not to independently serialized Blender replays.

Native Cycles examples use OpenImageDenoise. For optional board/film rebuilding, the delivered source references Pillow, NumPy, Fontconfig, FFmpeg and Node/Sharp for the offline mock phone compositor. Representations may differ with render/compiler/font versions. Externally rendered and authored proof files are shipped with the packet; no web requests or asset downloads are required to open the Blender scenes. Inline editable content, render evidence and selected media are not app/device or biomechanical integration.
