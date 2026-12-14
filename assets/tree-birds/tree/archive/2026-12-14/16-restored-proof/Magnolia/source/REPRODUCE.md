# Circlet · reproduce the restored edition

**Blender 4.3.2**, official Linux x64 build 32f5fdce0a0a, CPU Cycles / Open Image Denoise. The evidence check requires Python with Pillow and FFprobe. Control sheets and the captions require Node with sharp, Inter and Cormorant Garamond. H.264 encoding uses FFmpeg. Review the saved tree with automatic script execution disabled. All shadings, shape keys, surfaces, camera constraints, packed sources and calendar effects run natively. The Python scripts author the changes or inspect and render the saved data. There are no runtime Python handlers.

## Exact input

[Anthesis archive](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/707eef6f364e79fc896e316bc7cdea7d78be4c55/assets/tree-birds/tree/archive/2026-12-13/14-roots-and-flowers/Magnolia)

- Magnolia-Anthesis.blend · SHA-256 ea1d767cc315953d346a68600853d1778547c4e9d37617abfa7d16da0398327b
- SHA256SUMS.txt · SHA-256 f14115ebceb34c0b51e7b63968bc1443a0a1f3e9fa20b110380610efcbbb366d

Set BASE_DIR to the exact input folder above and work in a separate, empty directory. Copy only this edition's source directory into the empty directory. The file check in circlet.py rejects a different source or an existing output master. The restoration reapplies the Circlet-only surface and camera work to the exact published Anthesis, using the retained authoring and geometry records; it is **not** a binary copy of the previously interrupted draft. Changes to the input nursery sockets or stem topology require regenerating their markings. Blender file compression, internal IDs, Open Image Denoise and platform differences can affect binary or pixel checksums.

~~~sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 LP_NUM_THREADS=1 OIDN_NUM_THREADS=1 MALLOC_ARENA_MAX=2
base=$BASE_DIR/Magnolia-Anthesis.blend
master=Magnolia-Circlet.blend
(cd "$BASE_DIR"; sha256sum --quiet -c SHA256SUMS.txt)
mkdir -p baseline renders
cp "$BASE_DIR"/renders/Verge-Front.png renders/
for f in 1326 2786 9617; do cp "$BASE_DIR"/renders/"$f"-Trained.png baseline/; done
for k in Seedling Youth Bloom; do cp "$BASE_DIR"/Magnolia-Profile-"$k".png baseline/; done
readback() { blender -b -t 1 --disable-autoexec "$1" --python-exit-code 1 -P "source/$2.py" -- .; }
readback "$base" circlet
readback "$base" lineage
for q in internodes refine unions profilemeter verify flowerproof abscission; do readback "$master" "$q"; done
~~~

review.py is an optional batch entry. For example, run the following from the output folder with the base file. The first script opens the exact new file after reading the base. Subsequent measurements run on that file. Blender is never asked to save it.

~~~sh
blender -b -t 1 --disable-autoexec "$base" --python-exit-code 1 -P source/review.py -- . lineage internodes refine unions profilemeter
~~~

### Reading the evidence

- **lineage.py** compares names, keyed cage positions, branch identity and age, organ carriers, flower sculpts, all 176 cup components and polygon-loop vertex references, seven packed maps, and the fixed Mirror camera. It compares the published source and restored file, not their rendered outputs.
- **internodes.py** takes named attributes directly off the evaluated scar surfaces. A temporary object retains only the earlier shoot emergence modifier to check where the source socket lies. The new geometry also takes the wind pass, so this comparison is *not* a measurement of a petiole mesh endpoint. The check of retained bark contact points tests local triangle planes, edges and vertices in float64; a bounded nearest-vertex neighbourhood gives an upper bound on the shortest surface distance. **refine.py** rechecks all samples on every date with a broad error above 0.0001 mm using every triangle whose bounding box intersects the nearest-vertex search box. Long, narrow faces can have vertices farther away than those of nearby unrelated faces. Use scar-contact.json for the tightened upper bounds. For the active dates, the actual emitted Blade origins (nearest_nursery_blade_to_socket) are checked separately against the post-wind socket. original_socket_delta is the displacement from the unwound probe; it is **not** the contact error. Lens alignment compares the optical centre at focus with the actual surface vertex. The vertex and dark-dot counts are authored, not botanical measurements.
- **unions.py** measures the distance from unmodified branch points to the live stem, compares the displacement against the requested collar field and reads the first ring width on the original annual schedule. Scripted widths are ring diameters, not silhouette measurements.
- **profilemeter.py** examines the animated Nurse root alignment relative to Mirror and spot-checks the evaluated view. profile.cjs measures the raw tree opacity over reserved UI rectangles and over the opaque background layer. The controls and sky are illustrative. The grass layer comes from the unchanged Verge front; the underlying tree plates remain unmodified.
- **verify.py, flowerproof.py and abscission.py** re-evaluate the growth calendar, reproductive origins and leaf flights of the inherited specimen. Calendar frames run 1145 through 9904. Convert an annual date by adding the day number (1–365) to 1144 + 365 × (year − 2). The mature survey at frames 415–779 is a different time range. Do not mistake a count of receptacles for a count of open flowers.

## Images and film

~~~sh
export OMP_NUM_THREADS=4 OIDN_NUM_THREADS=4
shoot() { blender -b -t 4 --disable-autoexec "$master" --python-exit-code 1 -P source/studio.py -- renders "$1"; }
for group in macro petal field phone; do shoot "$group"; done
blender -b -t 4 --disable-autoexec "$base" --python-exit-code 1 -P source/reprise.py -- .
node source/profile.cjs
node source/plates.cjs
blender -b -t 4 --disable-autoexec "$master" --python-exit-code 1 -P source/movie.py -- movie
cp movie/shots.json shots.json
node source/film.cjs movie
ffmpeg -v error -framerate 12 -i movie/labelled/%03d.png -c:v libx264 -threads 2 -crf 15 -pix_fmt yuv420p -movflags +faststart Magnolia-Circlet.mp4
python3 source/evidence.py
python3 source/playback.py movie
~~~

The restored scene renders the macro study first. The **reprise** uses the untouched Anthesis with a temporary camera set from the restored camera's world matrix, lens, aperture, focus and exact frame. No old camera is saved. The profile comparison uses three existing phone layouts from Anthesis.

All image content in the film comes from the Blender scene. The shot list distinguishes reused higher-resolution images from separately rendered views. The edit adds text below the image and timing holds; it does not morph a tree, generate missing frames, or retouch surfaces. Start with an empty movie directory between edits because the scripts resume existing native PNGs.

