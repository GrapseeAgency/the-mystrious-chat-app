# Reproduce the Orchard study

Open the delivered Blender file directly to view or edit it. No scripts or external textures are needed for playback. The following commands are only for source reproduction and evidence. Run them from the folder containing the delivered file in a **working copy**. Use Blender 4.3.2 with CPU Cycles and OpenImageDenoise.

## Native tree and calendar

Use the pinned Saucer file named in the main README. The first command extracts seven textures from the delivered master to a new directory. The subsequent commands rework the previous file in three separate Blender sessions. They do not save over the previous version.

~~~sh
blender -b --disable-autoexec Magnolia-Orchard.blend --python-exit-code 1 -P source/extract_maps.py -- textures
blender -b --disable-autoexec /path/to/Magnolia-Saucer.blend --python-exit-code 1 -P source/scaffold.py -- rebuilt
blender -b --disable-autoexec rebuilt/scaffold.blend --python-exit-code 1 -P source/spurs.py -- rebuilt
blender -b --disable-autoexec rebuilt/spurs.blend --python-exit-code 1 -P source/finish.py -- rebuilt textures
~~~

The blend file layout can vary between saves. The previous-file hash is asserted before any reshaping. The mesh and carrier edits use fixed random seeds; the parent IDs and native keyed timings are preserved.

## Evidence from the delivered master

The proof scripts write images and reports into the working copy. Keep the included Verge-Front.png. Install Node.js with sharp for the illustrative screen overlay and print sheets. The presentation fonts are Inter and Cormorant Garamond.

~~~sh
blender -b -t 5 --disable-autoexec Magnolia-Orchard.blend --python-exit-code 1 -P source/render.py -- renders 18 01:Field:485:1200:1142:485-Orchard
blender -b -t 5 --disable-autoexec Magnolia-Orchard.blend --python-exit-code 1 -P source/render.py -- renders 16 04:Mirror:485:752:1482:485-Trained 04:Mirror:596:752:1482:596-Trained
blender -b -t 5 --disable-autoexec Magnolia-Orchard.blend --python-exit-code 1 -P source/render.py -- renders 10 01:Field:596:820:780:596-Orchard 01:Field:764:820:780:764-Orchard 01:Field:704:820:780:704-Orchard 01:Cup:492:680:590:492-Cup 01:Obovate:596:680:590:596-Blade
blender -b -t 5 --disable-autoexec Magnolia-Orchard.blend --python-exit-code 1 -P source/verify.py
node source/profile.cjs
node source/plates.cjs
~~~

The verifier changes modifier visibility in RAM to measure control cages. It does not save the file. Close Blender without saving after that diagnostic. The profile script rejects any grass plate other than the one already approved. Neither presentation script alters pixels in the raw Cycles files.
