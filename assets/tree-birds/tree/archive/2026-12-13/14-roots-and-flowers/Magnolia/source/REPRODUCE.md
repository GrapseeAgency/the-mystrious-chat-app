# Reproduce Anthesis

Use the official Blender 4.3.2 Linux build. Captioning requires Node and
Sharp, with Inter and Cormorant Garamond installed. Encoding requires
FFmpeg with libx264. The delivered master is self-contained: no script
execution, remote file or Python handler is needed to play it.

## Inputs

The only tree input is **Magnolia-Understory.blend** from

- repository: GrapseeAgency/the-mystrious-chat-app
- commit: 8b856e2c1b5c39c35fd34c474627875f8a8c3686
- folder: assets/tree-birds/tree/archive/2026-12-13/12-botanical-continuity/Magnolia
- SHA-256: 72f2610fcd22ac4b02f0369742e9d9a357e56aff7ba8809e74693c8ff2c5e36c

Use an empty working directory. Copy this edition's source/ folder,
baseline/{FirstBloom,Young,Bloom}.png and renders/Verge-Front.png into
it. All four inherited PNGs are also under renders/ in the prior archive.
The old PNGs are used in comparison sheets and the separate mock profile,
not as textures for the flowers. Point the base variable below to an
unaltered copy of the input master, outside that working directory.

## Authoring and independent readback

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OIDN_NUM_THREADS=1 MALLOC_ARENA_MAX=2
base=/path/to/Magnolia-Understory.blend
master=Magnolia-Anthesis.blend
check() { blender -b -t 1 --disable-autoexec "$1" --python-exit-code 1 -P "$2" -- .; }
check "$base" source/anthesis.py
check "$base" source/lineage.py
check "$master" source/verify.py
check "$master" source/flowerproof.py
check "$master" source/lenses.py
check "$master" source/abscission.py
~~~

Only the first step saves a .blend. It verifies the exact input checksum,
extracts each tepal from the earlier sculpt, retains all nine double surfaces
and the old seam UVs, assigns one local hinge to each, and partitions the
reproductive centre into a receptacle and a ring of 37 stamens. The
positions used for settling come from a frozen table of that same plant's
annual branch ends. If the underlying branch cages are edited later,
regenerate the table from that edit before evaluating landing destinations.
Time-compression, exposure, opening, loss and retention are visual design
controls. Neither collisions nor weather forecasts are solved.

**lineage.py** compares named trunk and branch cages, reproductive carriers,
retained shape-key arrays of the 16 whole flower prototypes, vegetative
rest-year bitfields and seven packed source maps across separate opens.
Binary file serialization can change between runs. Use its component hashes
to compare a rebuild.

**verify.py** reads the stored annual and seasonal records from the actual
reopened scene. In this edition Cup is a receptacle, Stamen a ring and Tepal
an individual piece anywhere on its trajectory. A Cup count is not a count
of fully open flowers. The old flying-tepal carriers are hidden and retained
only for comparison.

**flowerproof.py** opens temporary point probes at the input to the native
tepal instancer. It compares actual Blender instance origins by prototype,
checks all attached pieces against an independent transform of their source
receptacle at a selected date, checks reproduction gates and records the
release of nine pieces from mature survey terminal 558. **abscission.py**
checks the earlier leaf-flight, shade and branch-load features anew.
These are selective observations, not an evaluation at every subframe.

## Native proof

~~~sh
export OMP_NUM_THREADS=2 OIDN_NUM_THREADS=2
render() { blender -b -t 2 --disable-autoexec "$master" --python-exit-code 1 -P source/render.py -- renders "$@"; }
render 5 '01:Silk:450:512:512:Case' '01:April:468:512:512:First' '01:April:471:512:512:Shell' '01:April:475:512:512:Opening' '01:April:481:512:512:Cup' '01:Honey:482:512:512:Heart' '01:April:485:512:512:Full' '01:April:487:512:512:Part' '01:April:489:512:512:Few' '01:April:491:512:512:Gone' '01:Pearl:500:512:512:Ovary' '01:Embers:601:512:512:Set' '01:Embers:687:512:512:Fruit' '01:Trace drop00 |:486.0868068:512:512:Loose' '01:Trace drop02 |:486.2210099:512:512:Over' '01:Trace drop05 |:486.4223146:512:512:Air' '01:Trace drop09 |:486.6907208:512:512:Near' '01:Trace drop12 |:486.8920255:512:512:Resting' '01:Trace 493 |:493:512:512:Dry'
render 5 '01:Years:9594:536:536:Early' '01:Years:9604:536:536:Budding' '01:Years:9617:536:536:Bloom' '01:Years:9627:536:536:Fire' '01:Years:9642:536:536:Spent' '01:Years:9669:536:536:New' '01:Hearth:9633:536:536:Ground' '01:Years:9721:536:536:Summer' '01:Years:9830:536:536:Fall' '01:Years:9904:536:536:Winter'
render 5 '01:Ledger:1326:536:536:Age2' '01:Ledger:1691:536:536:Age3' '01:Ledger:2056:536:536:Age4' '01:Years:2682:536:536:FirstBloom' '01:Years:5602:536:536:Young' '01:New cups:2681:536:536:Branch'
render 4 '04:Mirror:1326:752:1482:1326-Trained' '04:Mirror:2786:752:1482:2786-Trained' '04:Mirror:5602:752:1482:5602-Trained' '04:Mirror:9617:752:1482:9617-Trained' '04:Mirror:9721:752:1482:9721-Trained' '04:Mirror:9826:752:1482:9826-Trained'
node source/profile.cjs
node source/plates.cjs
blender -b -t 2 --disable-autoexec "$master" --python-exit-code 1 -P source/movie.py -- movie
cp movie/shots.json shots.json
node source/film.cjs movie
ffmpeg -framerate 12 -i movie/labelled/%03d.png -c:v libx264 -threads 2 -crf 15 -pix_fmt yuv420p -movflags +faststart Magnolia-Anthesis.mp4
~~~

The six Trace stills and the descent sequence use temporary inspection
cameras. The separate lenses.py readback selects the unique native mesh
at each observed point and records its instance matrix, tip and midrib.
Inspection lenses follow the midrib. They are never saved into the master.
At Pearl frames 524 and later and for Embers, the review lens tracks
the evaluated fruit centre under the new seasonal leaf load. This avoids
cropping the fruit when summer growth pulls the tip below the earlier
lens. The function fruit() in lenses.py performs the tracking on the exact
source specimen and fails unless there is one fruit at the measured site.
Other views use the existing cameras, including the original Mirror lens.
The movie follows one bud and its flower through the older mature survey
and returns to the orchard calendar. This is an edited sequence, not a
real-time simulation. Each source view is a native 376 × 376 Cycles frame.
The separate 50-pixel strip carries editorial captions. The 12 fps edit
holds some frames longer than others. The numerical captions during fall
use native release times from the independent readback. No interpolation
between images, replacement tree or alternate player is involved.

Use a new movie directory between edits. The renderer can resume existing
numbered frames. The 752 × 1482 trained profile examples use the prior
foreground Verge and a separate illustrative opaque backing over the
controls, not a real app layout.

