# Recreate the Understory proof

The delivered scene is self-contained. It does not require scripts or a network
connection to play its calendar. Use the following steps in a **separate empty**
working directory to build the derivative again or inspect the recorded work.
Use Blender 4.3.2 (official Linux distribution), Node with Sharp, Inter and
Cormorant Garamond for captions, and FFmpeg with libx264. Use one Blender process
at a time.

## Source and rebuild

The input is Magnolia-Budbreak.blend at GitHub main commit
6ad1c41a275f4e4474eeca135bfb3d1aea0fd980, folder
assets/tree-birds/tree/archive/2026-12-13/11-living-tree/Magnolia/. Download that
binary without converting it. Copy this folder's source/ into the new directory;
retain baseline/{Dormant,Summer,Amber}.png and renders/Verge-Front.png. These
four inherited PNGs also exist in the earlier commit's renders/ directory.
The baseline stills are comparison-only; the verge is a separate profile
foreground, never used to texture the orchard.

~~~sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OIDN_NUM_THREADS=1 MALLOC_ARENA_MAX=2
base=/path/to/Magnolia-Budbreak.blend
readback() { blender -b -t 1 --disable-autoexec "$1" --python-exit-code 1 -P "$2" -- .; }
readback "$base" source/understory.py
readback "$base" source/lineage.py
readback Magnolia-Understory.blend source/verify.py
readback Magnolia-Understory.blend source/abscission.py
readback Magnolia-Understory.blend source/follow.py
~~~

The first command rejects a different input hash and writes a separate
Magnolia-Understory.blend and understory.json. It does not edit the input.
Lineage opens both saved files and hashes the unchanged annual control rings,
support metadata, leaf/flower carriers and packed images. File serialization
can differ between machines; use the component hashes for continuity.

The other checks use a new Blender process with auto-execution disabled.
Verification measures the annual growth keys, relative tip movement, seasonal
organs, flower eligibility and first spring. Abscission exposes the original
point geometry entering the leaf instancer through temporary survey copies.
It compares those bases with actual leaf instances, inspects settled heights
and toggles Leaf load • strength in memory at the same frame to measure
canopy flex. Follow chooses a visible outer leaf and records subframes
against the live instance; its camera targets go in flight.json. These
measurement processes never save the scene.

## Stills

Use the provided flight.json if rendering the delivered file. The extra
study cameras created by lenses.py in memory follow this real leaf without
moving or replacing it. Their frame numbers include fractional frames; on
a different rebuild retain the station and use the frame numbers emitted
in that run's flight.json for Close shots. The six trained passes use the
unaltered Mirror lens. Profile and plates read PNGs, not a flattened movie.

~~~sh
export OMP_NUM_THREADS=2 OIDN_NUM_THREADS=2
render() { blender -b -t 2 --disable-autoexec Magnolia-Understory.blend --python-exit-code 1 -P source/render.py -- renders "$@"; }
render 5 '01:First light • low portrait:1222:536:536:Dormant' '01:First light • low portrait:1326:536:536:Summer' '01:First light • low portrait:1449:536:536:FirstAmber' '01:Rim:1466:536:536:Rim' '01:Ledger:1326:536:536:Age2' '01:Ledger:1691:536:536:Age3' '01:Ledger:2056:536:536:Age4' '01:Years:2682:536:536:FirstBloom' '01:Years:5602:536:536:Young' '01:Years:9617:536:536:Bloom' '01:Years:9721:536:536:Green' '01:Years:9826:536:536:Amber' '01:Years:9839:536:536:Shed' '01:Years:9851:536:536:Bare' '01:Years:9904:536:536:Rest'
render 6 '01:Close green |:9721:512:512:BladeGreen' '01:Close late |:9806.4736328125:512:512:BladeLate' '01:Close turn |:9817.4736328125:512:512:BladeTurn' '01:Close ochre |:9827.4736328125:512:512:BladeOchre' '01:Close f00 |:9836.4736328125:512:512:BladeHeld' '01:Close f06 |:9836.673828125:512:512:BladeTip' '01:Close f12 |:9836.875:512:512:BladeHalf' '01:Close f18 |:9837.0751953125:512:512:BladeSpin' '01:Close down |:9837.4560546875:512:512:BladeDown' '01:Close dry |:9841.4736328125:512:512:BladeDry'
render 5 '01:Hearth:9721:512:512:Deep' '01:Hearth:9832:512:512:Gold' '01:Hearth:9843:512:512:Floor' '01:Hearth:9857:512:512:Wood' '01:Hearth:9874:512:512:Thin' '01:Hearth:9904:512:512:Cold' '01:Litter:9847:512:512:Litter'
render 4 '04:Mirror:1326:752:1482:1326-Trained' '04:Mirror:2786:752:1482:2786-Trained' '04:Mirror:5602:752:1482:5602-Trained' '04:Mirror:9617:752:1482:9617-Trained' '04:Mirror:9721:752:1482:9721-Trained' '04:Mirror:9826:752:1482:9826-Trained'
node source/profile.cjs
node source/plates.cjs
~~~

## Motion

~~~sh
blender -b -t 2 --disable-autoexec Magnolia-Understory.blend --python-exit-code 1 -P source/movie.py -- movie
cp movie/shots.json shots.json
node source/film.cjs movie
ffmpeg -framerate 12 -i movie/labelled/%03d.png -c:v libx264 -threads 2 -crf 15 -pix_fmt yuv420p -movflags +faststart Magnolia-Understory.mp4
~~~

Clear or rename the movie directory before changing the model. The renderer
resumes pre-existing images by number. Shots are native Cycles renders at
376 × 376 and two samples per pixel with denoising. The separate 50 px strip
below the image is editorial. Frame holds are documented in shots.json. The
close-up changes camera position and aperture as the leaf approaches the
floor. The moving lens stays closer to the blade than the wide stills, to keep the leaf visible at small screen sizes. Subframe reads evaluate the original timeline directly; no image
interpolation, generative replacement, or alternate specimen is used.

