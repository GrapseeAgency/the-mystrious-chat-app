# Recreating Budbreak

The delivered scene opens by itself. For a separate build, copy `source/`, `renders/Verge-Front.png` and the three original `baseline/` comparison stills to an empty working directory. Use the official Blender 4.3.2 Linux package, Node.js with Sharp, Inter and Cormorant Garamond, and FFmpeg with libx264. Commands assume this working directory. On a shared machine run **one** render process at a time. The packed images stay inside the original master.

## Native authoring and independent verification

Read the original **Magnolia-First-Light.blend** from GitHub commit **e65d3828a2ef5c0cac7d3132c1ae973ba7b3055c**, in `assets/tree-birds/tree/archive/2026-12-13/10-growth-continuity/Magnolia/`. Both editing and verification reject any other file digest. The script adds internode extension, lagging stem growth, two new wound closures, distinct summer bud histories and fixed lenses to both existing forms of the same tree where applicable. It never writes back to that file. No auto-run or driver scripts are required when opening the delivered file.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 MKL_NUM_THREADS=1 OIDN_NUM_THREADS=2 MALLOC_ARENA_MAX=2
sourcefile=/path/to/Magnolia-First-Light.blend
blender -b -t 2 --disable-autoexec "$sourcefile" --python-exit-code 1 -P source/budbreak.py -- .
blender -b -t 2 --disable-autoexec "$sourcefile" --python-exit-code 1 -P source/lineage.py -- .
blender -b -t 2 --disable-autoexec Magnolia-Budbreak.blend --python-exit-code 1 -P source/verify.py -- .
blender -b -t 2 --disable-autoexec Magnolia-Budbreak.blend --python-exit-code 1 -P source/insertions.py -- .
blender -b -t 2 --disable-autoexec Magnolia-Budbreak.blend --python-exit-code 1 -P source/stations.py -- .
~~~

The lineage check opens the original then opens the continuation and compares keyed cage coordinates. The third command separately loads the result and measures its spring buds, blades, leaf drop, wind and yearly samples. The fourth measures insertion gaps against the young wood. The fifth records four candidate flowering sites for the photographic studies in terminals.json. It uses a temporary hidden copy of the original point carrier with the original wind field, matches the resulting positions to the actual bud and cup instances, then discards the measurement object without saving over the master. A repeat build may serialize to a different file hash. The component checks in continuity.json and samples in verification.json are more useful for comparison.

## Stills and editorial sheets

~~~sh
render() { blender -b -t 2 --disable-autoexec Magnolia-Budbreak.blend --python-exit-code 1 -P source/render.py -- renders "$@"; }
render 6 '01:First light • low portrait:1222:536:536:Dormant' '01:First light • low portrait:1250:536:536:Flush' '01:First light • low portrait:1268:536:536:New' '01:First light • low portrait:1278:536:536:Extend' '01:First light • low portrait:1288:536:536:Bough' '01:First light • low portrait:1326:536:536:Summer' '01:First light • low portrait:1449:536:536:Ochre' '01:First light • low portrait:1509:536:536:Rest' '01:Ledger:1326:536:536:Two' '01:Ledger:1691:536:536:Three' '01:Ledger:2056:536:536:Four' '01:Years:2682:536:536:Early' '01:Years:5602:536:536:Young' '01:Years:9617:536:536:Mature' '01:Years:9721:536:536:Leaf' '01:Years:9826:536:536:Amber' '01:Years:9904:536:536:Winter'
render 7 '01:Spur:1268:536:536:Before' '01:Spur:1274:536:536:Branch' '01:Spur:1278:536:536:Lateral' '01:Spur:1288:536:536:Developed' '01:Watch 0-0 |:7388:536:536:Site-0' '01:Watch 0-1 |:7427:536:536:Site-1' '01:Watch 0-2 |:7753:536:536:Site-2' '01:Watch 0-3 |:7792:536:536:Site-3' '01:Watch 0-4 |:8118:536:536:Site-4' '01:Watch 0-5 |:8157:536:536:Site-5' '01:First summer:1222:576:576:Renewed' '01:First summer:1281:576:576:Copper' '01:First summer:1326:576:576:Crown'
render 4 04:Mirror:1326:752:1482:1326-Trained 04:Mirror:2786:752:1482:2786-Trained 04:Mirror:5602:752:1482:5602-Trained 04:Mirror:9617:752:1482:9617-Trained 04:Mirror:9721:752:1482:9721-Trained 04:Mirror:9826:752:1482:9826-Trained
node source/profile.cjs
node source/plates.cjs
~~~

The original **First Light** comparison images for `baseline/{Winter,Bronze,Green}.png` are its `renders/` frames from the commit named above. Baseline hashes can be checked against that archive. The clock file `timings.json` and the original front verge PNG also come from that folder. Only the comparison sheet uses old renders.

The study cameras added by **lenses.py** are temporary and do not move the photographed specimen. Camera names starting with **Watch** follow the corresponding station and frame in **terminals.json**. The macro views change field width to show a small bud or a broader flower. All other new cameras, including the juvenile main lens and the second lateral close-up, are saved inside the delivered file. The first two render commands above photograph scene 01. The third renders only the trained tree on transparent film from the original locked scene 04 camera. The native plates have no drawn controls. The profile script checks the original foreground hash, calculates the alpha coverage of the seven layout rectangles and records any tree pixels visible through the illustrated control backing. These are six mockups, not app or hardware tests. The editorial sheets only lay out the native frames, with captions in their margins. The master uses more samples by default; use those settings for detailed close-ups.

## Motion

~~~sh
blender -b -t 2 --disable-autoexec Magnolia-Budbreak.blend --python-exit-code 1 -P source/movie.py -- movie
cp movie/shots.json shots.json
node source/film.cjs movie
ffmpeg -framerate 12 -i movie/labelled/%03d.png -c:v libx264 -threads 2 -crf 15 -pix_fmt yuv420p -movflags +faststart Magnolia-Budbreak.mp4
~~~

Start with a new movie directory when the master changes. The renderer resumes completed frames in an existing one. The 376 × 376 image area is Cycles, with 50 pixels of separately added caption underneath. The camera is fixed for the sapling and moves closer to its second lateral. It cuts to the firmer wood and three more summers, then the Years rig follows the crown. Six shots return to the same site over three springs. The closing section revisits the final summer, leaf fall and winter. The review movie is rendered with two Cycles samples per pixel and denoising. See **shots.json** for every native frame, camera, caption and hold. There is no interpolation between shots. This is an edited sample of the 9,904-frame timeline.
