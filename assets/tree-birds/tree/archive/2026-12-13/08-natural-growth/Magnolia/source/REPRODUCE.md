# Reproduce Annual Rings

Open the delivered .blend directly to inspect the result. These commands are for a separate working copy. Run them from its root with Blender 4.3.2, Node.js with sharp, Cormorant Garamond and Inter. In particular, do not use the new file as input to the first command. Read the *unchanged* Orchard master from the pinned commit named in README.md.

## Authoring and native checks

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=3 OIDN_NUM_THREADS=2
blender -b -t 3 --disable-autoexec /path/to/Magnolia-Orchard.blend --python-exit-code 1 -P source/rings.py -- .
blender -b -t 3 --disable-autoexec Magnolia-Rings.blend --python-exit-code 1 -P source/verify.py -- .
~~~

The first command checks the source hash, adjusts the existing axes and attachments in memory, adds the juvenile phase and travelling Years camera, then saves a different file. Random sequences use fixed seeds. Blender may vary the byte layout across saves. The second command opens the result afresh, records actual dependency-graph instances, checks attachment and diameter data and writes verification.json.

## Cycles proofs and layouts

Keep the original renders/Verge-Front.png; its SHA-256 is checked in source/profile.cjs. Each frame uses the scene's packed textures, lighting and geometry. These lower-sample review renders use a 256-pixel importance map and optional tile subdivision. No new tree or externally generated foliage is composited. The Years view follows the tree, while all Mirror frames keep identical scale and registration. The trained tree is rendered on transparent film, then the unchanged verge, sky and example controls are layered separately.

~~~sh
blender -b -t 3 --disable-autoexec Magnolia-Rings.blend --python-exit-code 1 -P source/render.py -- renders 7 01:Years:001:780:780:001-Orchard 01:Years:031:780:780:031-Orchard 01:Years:071:780:780:071-Orchard 01:Years:111:780:780:111-Orchard
blender -b -t 3 --disable-autoexec Magnolia-Rings.blend --python-exit-code 1 -P source/render.py -- renders 7 01:Years:151:780:780:151-Orchard 01:Years:231:780:780:231-Orchard 01:Years:485:780:780:485-Orchard
blender -b -t 3 --disable-autoexec Magnolia-Rings.blend --python-exit-code 1 -P source/render.py -- renders 7 04:Mirror:031:752:1482:031-Trained 04:Mirror:091:752:1482:091-Trained 04:Mirror:151:752:1482:151-Trained 04:Mirror:485:752:1482:485-Trained 04:Mirror:596:752:1482:596-Trained
node source/profile.cjs
node source/plates.cjs
~~~

To evaluate the profile, inspect profile-safe-areas.json. It records seven occupied control rectangles against the original, unmasked tree alpha at 752 × 1482. The UI examples are overlays, not device screenshots. Native render positions are not moved to pass the check.

## Short motion proof

~~~sh
blender -b -t 3 --disable-autoexec Magnolia-Rings.blend --python-exit-code 1 -P source/movie.py -- movie
node source/film.cjs movie
ffmpeg -framerate 10 -i movie/labelled/%03d.png -c:v libx264 -threads 2 -crf 15 -pix_fmt yuv420p -movflags +faststart Magnolia-Rings.mp4
~~~

Use an empty movie directory for a new master. The renderer can resume missing native frames in that directory. Each square is the actual travelling Years camera at its sampled timeline position. The separate caption strip is added after rendering. The first and last frames and three seasonal landmarks hold briefly. No shape morphing between images, optical flow or generated in-between frames are used.
