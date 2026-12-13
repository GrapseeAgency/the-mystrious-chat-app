# Recreating the almanac

The delivered scene opens by itself. For a separate build, copy `source/` and `renders/Verge-Front.png` to an empty working directory. Use the official Blender 4.3.2 Linux package, Node.js with Sharp, Inter and Cormorant Garamond, and FFmpeg with libx264. Commands assume this working directory. On a shared machine run **one** render process at a time. The packed images stay inside the original master.

## Native authoring and independent verification

Read the original **Magnolia-Rings.blend** at GitHub commit 13fe43e468a02f878b3b6c1e486ab0d1660fdeb8, in `assets/tree-birds/tree/archive/2026-12-13/08-natural-growth/Magnolia/`. Its digest is checked before editing. This script adds age and day channels, native shape keys, material nodes, keyed point sites, an additional organ family in Scene 03 and the close cameras. The input file is never saved. There is no need to execute text inside a .blend or enable auto-run.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 MKL_NUM_THREADS=1 OIDN_NUM_THREADS=2 MALLOC_ARENA_MAX=2
sourcefile=/path/to/Magnolia-Rings.blend
blender -b -t 2 --disable-autoexec "$sourcefile" --python-exit-code 1 -P source/almanac.py -- .
blender -b -t 2 --disable-autoexec "$sourcefile" --python-exit-code 1 -P source/lineage.py -- .
blender -b -t 2 --disable-autoexec Magnolia-Almanac.blend --python-exit-code 1 -P source/verify.py -- .
~~~

The lineage check reopens the continuation and compares its raw control positions to the pinned source. The verifier reads both poses, samples the original summer and mature turns and the 24-year combined calendar, checks the mapped positions and measures a set of summer wind displacements. The native save digest may differ after a repeat build because of Blender serialization. Separate checksums for the inherited data are in continuity.json.

## Stills and editorial sheets

~~~sh
render() { blender -b -t 2 --disable-autoexec Magnolia-Almanac.blend --python-exit-code 1 -P source/render.py -- renders "$@"; }
render 8 01:Years:2682:650:650:Years-2682 01:Years:5602:650:650:Years-5602 01:Years:9617:650:650:Years-9617 01:Years:2786:650:650:Years-2786 01:Years:5706:650:650:Years-5706 01:Years:9721:650:650:Years-9721 01:Years:9826:650:650:Years-9826 01:Years:9904:650:650:Years-9904 01:Years:1326:650:650:Years-1326 01:Years:485:650:650:Years-485
render 11 01:First:479:692:692:First-479 01:Anthers:480:692:692:Anthers-480 01:Embers:670:692:692:Embers-670 01:Silk:452:692:692:Silk-452
render 6 04:Mirror:2682:752:1482:2682-Trained 04:Mirror:5602:752:1482:5602-Trained 04:Mirror:485:752:1482:485-Trained 04:Mirror:596:752:1482:596-Trained
node source/profile.cjs
node source/plates.cjs
~~~

The first two commands render the live orchard and attached organs directly. The third renders only the trained tree on transparent film from its original locked camera. The native plates in `renders/` have no drawn controls. The profile script checks the original foreground's hash and the tree alpha against seven rectangles before composing the sample UI. **profile-safe-areas.json** reports these checks, which do not cover other frames, screen sizes or the actual running application.

The editorial sheets only lay out these renders and their captions. Motion, exposure, growth and focus are native to the Blender scene; no separately generated tree, fruit or foliage is inserted. The master defaults to more samples than these reviews. Render at full settings for the finest down, twigs and veins.

## Motion

~~~sh
blender -b -t 2 --disable-autoexec Magnolia-Almanac.blend --python-exit-code 1 -P source/movie.py -- movie
cp movie/shots.json shots.json
node source/film.cjs movie
ffmpeg -framerate 12 -i movie/labelled/%03d.png -c:v libx264 -threads 2 -crf 15 -pix_fmt yuv420p -movflags +faststart Magnolia-Almanac.mp4
~~~

Start with a new movie directory when the master changes. The renderer resumes completed frames in an existing one. The 376 × 376 image area is Cycles, with 50 pixels of separately added caption underneath. The cut changes from yearly summer observations to a series of spring ages, then to one close-up flower and the mature survey's tepal fall, leaf-out, summer and fall. Frames are directly sampled and held; there is no optical flow, morph between stills or artificial replacement animation. The film is a short proof, not all 9,904 native frames.

