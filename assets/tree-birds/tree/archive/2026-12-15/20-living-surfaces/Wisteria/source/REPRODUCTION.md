# Sprig | the first leaves on Japanese wisteria

Open **Wisteria-Sprig.blend** with Blender 4.3.2. No auto-run, handler, simulation cache, add-on or network is needed. The text block **00 · Sprig | down in spring** identifies two leaves and their lenses. The native 1,092-frame calendar is unchanged. This is a compressed sequence of ages and seasons, not an unbroken single year or a day-by-day weather model.

## Inspecting or editing

* Find **Leaf • young lateral 01.03** and **Bud retained • Leaf • young lateral 01.03**. The original stalk drops at 119. Use camera **70** across 115–125, 151 and 179. **71** looks back toward the same joint; **74** rides the first leaflet from 181 to 205. The two older growth lenses are still **36** and **37** at 151 and 186.
* The mature pair is **Unfurling pinna • 13.02** with **Axillary bud • 13.02**. Camera **55** shows the cane it grows from. Inspect **72** across 579–582, then at 620, 672 and 978. **73** is a second angle. Lens **75** follows the first leaflet over 678–731 and 1036–1089 in the two late springs.
* Select the **leaf**, not the overlapping bud. In the modifier tab, **Sprig · Growing down** has sockets for three emergence dates, a duration, a fine root offset, density, reach and curvature. Unused starts are parked beyond the timeline. The shared Geometry Nodes network **Sprig · A brief coat of down** uses the leaf's own unfolded, moving vertices and normals. It makes small curved tapered shafts with stable, indexed variation. They lean to either face and are more likely on the margins. After the first part of each flush the exposed lengths and widths ease down to zero. The dormant and summer path returns the original blade. This is a procedural visual approximation of transient hair, not a model of hair-by-hair abscission.
* For responsiveness the coat is **enabled for render only**. To inspect interactively, turn on its monitor icon on the desired leaf and, where present, enable the preceding subdivision at its render level. Keep the modifier after subdivision. Shading, relief, scattered light and silhouette are easiest to read in a Cycles render.
* On the **bud**, the relative shape keys are still **Winter • vacated leaf seat**, **Petiole • old cushion** and **Spring • scales part**. The same three marks become exposed when the stalk goes. All three shapes, including the folded centre and individual overlapping scales, were reworked together. These are intersecting botanical parts, not a welded solid.
* **34** shows the early cutting. **43** at 93 and 527 is a fixed wood comparison. **64** follows the flowering spray. **20** sees the full vine. The native **21** lens has no interface applied; profile ground and controls are loaded only by the proof script.

## Inputs and environment

Check the frozen package with `sha256sum -c SHA256SUMS`. Work in a **separate empty directory** with a copy of this **source/** directory. Use the [complete pinned Fuyume package](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/e5c20760e6708b2ffa4e16416862b55e3a6df735/assets/tree-birds/tree/archive/2026-12-14/19-seasonal-transitions/Wisteria) as PREVIOUS. The editing pass reads only its verified master. Comparative checks also use previous measurements, proof images and the manifest. The optional profile render alone needs the original Verge Front scene (SHA-256 741ae7d4d8f336740bfbd1ce8442fc59bf507e190b59c1630452d63d73ac9476) and Liberation Sans, regular and bold. Use an explicit PROFILE_FONTS directory if different from /usr/share/fonts/truetype/liberation.

The saved study and proof renders use Blender 4.3.2, build 32f5fdce0a0a, CPU Cycles with OpenImageDenoise. The scripts use Bash, sha256sum, Python 3.11+, zstandard, NumPy, Pillow, ffprobe and FFmpeg with libx264. Make the Blender binary available on PATH. Replace the input paths below with absolute paths.

```sh
export PREVIOUS=/path/to/19-seasonal-transitions/Wisteria
export TARGET="$PWD/Wisteria-Sprig.blend"
export GROUND=/path/to/04-grass-front/Anuxeve-Verge-Front.blend
export FRAMES="$PWD/frames"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 THREADS=4
(cd "$PREVIOUS" && sha256sum --quiet -c SHA256SUMS)
```

To validate the distributed scene itself, copy the released **Wisteria-Sprig.blend** and **repack-check.json** into the working directory, skip authoring and continue with the proof steps. To make a separate native save instead, start with no TARGET present:

```sh
blender -t 1 -b --factory-startup --disable-autoexec \
  "$PREVIOUS/Wisteria-Fuyume.blend" --python-exit-code 1 -P source/sprig.py
mv "$TARGET" native.blend
python3 source/pack.py native.blend "$TARGET" block-cache
mv Wisteria-Sprig.json repack-check.json
```

**sprig.py** refuses an existing destination or an input differing from the pinned Fuyume master. **edges.py** operates on the existing vertex indices of all three states at each bud, in a local basis before the branch rake is reapplied. **down.py** authors a shared native network with the individual leaf clocks as inputs. **windlight.py** reads original shape and transform curves to key the two close lenses from blade positions. The four editing scripts are also embedded as Blender texts. **pack.py** recompresses adjacent seekable Zstandard frames, maintaining a seek index and checking the hash of the **entire decompressed stream** before and after. No Blender geometry or animation data is reduced. A new Blender save will not have the release byte hash.

## Verification and proofs

Run sequentially; the heavier frames can consume several GiB of memory. Use a fresh, empty FRAMES directory. All render and verification pruning is transient and the scripts never save those changes to the native scene.

```sh
bash source/proofs.sh audit
bash source/proofs.sh baseline
bash source/proofs.sh detail
bash source/proofs.sh close
python3 source/stillcheck.py
```

* **audit** compares the original shape and animation signatures outside the edited surfaces, checks each leaf calendar and the evaluated coat on two named leaves, inspects all distinct visible whole-frame bud morphs, measures shoot contact and coverage at the sampled dates, and repeats the inherited stem, branch, foliage and flower checks. **lineage.py** compares those outputs with Fuyume. Physical structure checks use the underlying control and subdivided surfaces, not decorative down. **bristles.py** separately evaluates the native Geometry Nodes result at render subdivision on the two tracked leaves.
* **baseline** copies only the matching control renders from the verified previous package. **detail** produces the new Cycles stills in six phases: youth, older, spring, later, adult and profile. **compact.py** is only for 726. **context.py** loads the earlier Verge ground into a temporary profile shot, not the master.
* **close** reads **close.txt** in order, one line per camera range (camera ID : first : last : step : samples). **close.py** writes native Cycles PNGs, **encode.py** checks the source photos, encodes them directly at 12 fps, decodes the result and compares every frame. No morphing, AI enhancement, crossfades, frame generation or screen-space hair is added. The PNGs for the film are temporary; their hashes, scene dates and per-frame decode errors are logged in **close-check.json**. Separate still PNGs preserve the native camera, frame and sample metadata.
* **stillcheck.py** verifies provenance, schedules and matched optical settings. Native hashes identify this run, not a promise that Cycles will produce bit-for-bit identical noise on a different platform.
