# Recreating First Light

The delivered scene opens by itself. For a separate build, copy `source/` and `renders/Verge-Front.png` to an empty working directory. Use the official Blender 4.3.2 Linux package, Node.js with Sharp, Inter and Cormorant Garamond, and FFmpeg with libx264. Commands assume this working directory. On a shared machine run **one** render process at a time. The packed images stay inside the original master.

## Native authoring and independent verification

Read the original **Magnolia-Almanac.blend** from GitHub commit **3f5d78c907c66c0b7a4d6830b2bf0eca940a1c2b**, in `assets/tree-birds/tree/archive/2026-12-13/09-seasonal-detail/Magnolia/`. Both editing and verification reject any other file digest. The script adds the juvenile season detail and the new clocks, motion and cameras to both existing forms of the same tree where applicable. It never writes back to that file. No auto-run or driver scripts are required when opening the delivered file.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 MKL_NUM_THREADS=1 OIDN_NUM_THREADS=2 MALLOC_ARENA_MAX=2
sourcefile=/path/to/Magnolia-Almanac.blend
blender -b -t 2 --disable-autoexec "$sourcefile" --python-exit-code 1 -P source/firstlight.py -- .
blender -b -t 2 --disable-autoexec "$sourcefile" --python-exit-code 1 -P source/lineage.py -- .
blender -b -t 2 --disable-autoexec Magnolia-First-Light.blend --python-exit-code 1 -P source/verify.py -- .
~~~

The lineage check opens the original then opens the continuation and compares keyed cage coordinates. The final command separately loads the result and measures its spring buds, blades, leaf drop, wind and yearly samples. A repeat build may serialize to a different file hash. The component checks in continuity.json and samples in verification.json are more useful for comparison.

## Stills and editorial sheets

~~~sh
render() { blender -b -t 2 --disable-autoexec Magnolia-First-Light.blend --python-exit-code 1 -P source/render.py -- renders "$@"; }
render 7 '01:First summer:1222:576:576:Winter' '01:First summer:1268:576:576:Flush' '01:First summer:1281:576:576:Bronze' '01:First summer:1326:576:576:Green' '01:First summer:1426:576:576:Ochre' '01:First summer:1449:576:576:Drop' '01:First summer:1477:576:576:Settle' '01:First summer:1509:576:576:Rest' '01:Whip:1326:576:576:Two' '01:Whip:1691:576:576:Three' '01:Whip:2056:576:576:Four' '01:Grove:2786:576:576:Six' '01:Grove:3516:576:576:Eight' '01:Grove:4246:576:576:Ten' '01:Years:2682:576:576:Early' '01:Years:5602:576:576:Young' '01:Years:9617:576:576:Mature'
render 9 '01:Scale 04:1256:584:584:Sheath' '01:Scale 04:1262:584:584:Parting' '01:A leaf 04:1278:584:584:Open' '01:A leaf 04:1319:584:584:Leaf' '01:Above the meadow:1436:584:584:Colour' '01:Above the meadow:1450:584:584:Tumble' '01:Above the meadow:1460:584:584:Drift' '01:Above the meadow:1477:584:584:Litter'
render 4 04:Mirror:1326:752:1482:1326-Trained 04:Mirror:2786:752:1482:2786-Trained 04:Mirror:5602:752:1482:5602-Trained 04:Mirror:9617:752:1482:9617-Trained 04:Mirror:9721:752:1482:9721-Trained 04:Mirror:9826:752:1482:9826-Trained
node source/profile.cjs
node source/plates.cjs
~~~

The optional **optics.py** creates two additional fixed cameras, **Scale 04** and **Above the meadow**, on the original tree. The scripts automatically create them in memory during review renders. To inspect the same view manually, run optics.py with Scene 01 active. It adds only these lenses and never saves the scene. No geometry, lighting or timing changes. The first two commands render the live orchard and attached organs directly. The third renders only the trained tree on transparent film from its original locked camera. The native plates in `renders/` have no drawn controls. The profile script checks the original foreground's hash and the tree alpha against seven rectangles before composing the sample UI. The illustrated controls have an opaque background sampled from the mockup sky and paper, in front of the tree. The check separately counts any tree pixels visible after that backing. **profile-safe-areas.json** reports these checks, which do not cover other frames, screen sizes or the actual running application.

The editorial sheets only lay out these renders and their captions. Motion, exposure, growth and focus are native to the Blender scene; no separately generated tree, fruit or foliage is inserted. The master defaults to more samples than these reviews. Render at full settings for the finest down, twigs and veins.

## Motion

~~~sh
blender -b -t 2 --disable-autoexec Magnolia-First-Light.blend --python-exit-code 1 -P source/movie.py -- movie
cp movie/shots.json shots.json
node source/film.cjs movie
ffmpeg -framerate 12 -i movie/labelled/%03d.png -c:v libx264 -threads 2 -crf 15 -pix_fmt yuv420p -movflags +faststart Magnolia-First-Light.mp4
~~~

Start with a new movie directory when the master changes. The renderer resumes completed frames in an existing one. The 376 × 376 image area is Cycles, with 50 pixels of separately added caption underneath. The cut starts on the sapling, follows one leaf node through bud break, then holds the lens still through young shoot growth. It changes lenses to cover the next six summers. The final section returns to the moving Years rig for the flowering sequence and final autumn. See shots.json for every cut with the exact native frame, lens, caption and playback hold. No optical flow, tissue simulation or animation synthesized between the rendered images. This is a short review, not all 9,904 frames.
