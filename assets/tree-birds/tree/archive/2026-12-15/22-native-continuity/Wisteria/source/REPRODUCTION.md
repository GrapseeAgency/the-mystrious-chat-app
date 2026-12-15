# Grain | Japanese wisteria, one living calendar

Open **Wisteria-Grain.blend** with Blender 4.3.2. No add-ons, auto-run, other .blend files or simulations are needed to inspect, animate or render the plant. The scene opens at full flower (726). The scene text **00 · Grain | After the flowers** identifies the paths; older texts document earlier edits. All ages and the return of spring use the same 1,092-frame timeline. Frames are art-directed dates, not a daily calendar.

## Where to look

* Camera **34** starts at the cutting. **43** at 93 and 527 shows the same lower wood thickening. The twining young stem is part of the existing plant, not a separate tendril.
* **70** watches *Leaf • young lateral 01.03* through shedding at 119, the covered seat at 151 and bud opening near 179. **74** follows the down on the new leaflet at 188. **55** at 570 shows changing foliage; **72** looks into an older runner around 620, 672 and 978. **75** follows the new blade at 691 and again at 1050. **64** around 706 looks into a spray.
* **20** frames the whole specimen and **21** uses the established portrait registration. The editable is a specimen on a sweep. The mockup and separate grass master appear only in the temporary profile render.
* **76** follows *A · arm5.side2__n4__pod__9*. At 793 it is young; by 838 it has filled out. Inspect **80** for the broad face at 911, **76** at 942 for the intact dry pod, **77** at 947 down the opening and **76** at 951 for recoil. **78** follows *Grain · 66 / 3* from its launch at 947 through rest at 973; **79** at 978 looks across its coat.
* The same lens can be selected in the Outliner and made active using the scene camera picker. A camera proof can crop tightly by design. Use **20** for a completeness check.

## Native controls

**Wood, blade and petal.** In the Shader Editor, follow the nodes labelled *Grain ·* from the two existing silvered-grain materials, the juvenile and adult leaf materials and the flower tissue. The cork relief uses local pith coordinates and each station's age. As a leaf changes colour, the animated owner colour controls the strength of a second pigment field. This field follows the leaflet's own surface, with a different phase at the tips, edges and either side of the midrib. The pale flower lip uses the existing Lamina and silk_age fields. None of these controls grows or replaces a branch. The previous leaf hairs remain render-only.

**Fruit.** The plant's *06  /  Pods* collection still has the 68 original objects, cages, parents and opening/exit scales. Each original fruit has the new *Grain · Velour, split and curl* modifier. The recipe suspends that object's prior smoothing in both display paths. The new geometry matches the stalk origin, angle, native dimensions and three swells read from the cage at authoring time. Change these together if reshaping the basis. Displaying only the old cage is not a preview of the final shell.

* In *Grain · Two valves from one seam*, **Form** points to one of three pose tables inside **05** at scene root. Keep the tables hidden: they supply coordinates, not a second plant. Their attributes store up to eight positions per vertex, including the thin inner walls and ties. **Fill**, **Dry**, **Split**, **Speed**, **Transfer** and **Pile** govern the individual fruit clock and its velvet.
* Scene-root **03** holds the three separately keyed seeds for each pod. Each has a parent constraint until cast and world-space keys thereafter. **04** holds detached husks with the same control mesh and selected fold table, pose, timing and density. Each appears just as its living counterpart ends. If changing a split or handover, adjust affected visibility tracks and flights together, or change the recipe and author a new revision from Sprig. Flight, spin, rebound, wind and floor contacts are modelled trajectories, not a collision simulation. The 18 mm sweep is not the grass surface.

## Source and prerequisites

Check this frozen folder with `sha256sum -c SHA256SUMS`. Use a **new work directory** containing a copy of `source/`. Do not generate into either archive. The inputs for authoring and optical comparisons are the [complete, pinned Sprig folder](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/2ee86c83eb8f878611e3d20d4d5750b1cd033a8c/assets/tree-birds/tree/archive/2026-12-15/20-living-surfaces/Wisteria) and, only for the mockup, [Anuxeve-Verge-Front.blend](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/bcf4f673cb6f2e997a272b809626d8796750693d/assets/tree-birds/tree/archive/2026-12-13/04-grass-front/Anuxeve-Verge-Front.blend). The source-only [Grain checkpoint](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/bcf4f673cb6f2e997a272b809626d8796750693d/assets/tree-birds/tree/archive/2026-12-15/21-recovery-checkpoints/Wisteria) is historical context, not a runtime dependency.

Blender 4.3.2 (32f5fdce0a0a) with CPU Cycles and OpenImageDenoise, Bash, sha256sum, Python 3.11+, NumPy, Pillow, zstandard, FFmpeg with libx264, ffprobe and the Liberation Sans regular and bold TrueType fonts. For nonstandard locations set PROFILE_FONTS to the directory containing LiberationSans-Regular.ttf and LiberationSans-Bold.ttf.

```sh
export PREVIOUS=/path/to/20-living-surfaces/Wisteria
export GROUND=/path/to/04-grass-front/Anuxeve-Verge-Front.blend
export TARGET="$PWD/Wisteria-Grain.blend"
export FRAMES="$PWD/frames"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 OIDN_NUM_THREADS=7 THREADS=7
export PYTHONDONTWRITEBYTECODE=1
(cd "$PREVIOUS" && sha256sum --quiet -c SHA256SUMS)
```

To audit the **released** editable, copy `Wisteria-Grain.blend` and `repack-check.json` into this work directory and skip authoring. To **author a separate copy**, use the following instead:

```sh
TARGET="$PWD/native.blend" blender -b -t 4 --factory-startup --disable-autoexec \
  "$PREVIOUS/Wisteria-Sprig.blend" --python-exit-code 1 -P source/grain.py
python3 source/pack.py native.blend "$TARGET" block-cache
mv Wisteria-Grain.json repack-check.json
```

The recipe requires the pinned input hash and refuses an existing target. The packer groups the Blender zstd stream into larger seekable chunks, re-compresses them and checks that both decoded streams are byte-identical. It never resamples geometry or rewrites datablocks. File SHA values identify this save, not a promise of identical pointers or bytes across Blender sessions. Recheck the file size before republishing any re-save.

## Reopen and inspect

```sh
bash source/proofs.sh all
python3 source/stillcheck.py
for spec in '0 7' '7 4' '11 2' '13 1' '14 2' '16 2' '18 3' '21 2' '23 1'; do
    bash source/proofs.sh batch $spec
done
python3 source/encode.py "$FRAMES" close
```

* **inspect** verifies the pinned input manifest and runs the reopened physical checks. **flex** reads the stored shells rather than the authoring functions. **fruitcheck** samples native transforms, handovers and low points. **surfacecheck** traces material inputs and reads leaf clocks. **lineage** compares the signatures, gauge CSV, sampled profile and inherited measurements. These are partial probes, not a universal contact test.
* **all** includes **inspect**, the stills and the controls. **compare** uses **comparison.py** to append only camera 76 to an unsaved Sprig session. It checks that the added camera, optics and action are local and that no second object was appended. Use this wrapper, not the checkpoint renderer’s old MATCH environment switch: Blender can retain an unused library record even on a local append. The wrapper then runs the standard still renderer; **reference** copies the other six matched views. Render and readback scripts can discard dormant objects **in memory only**. No renders write back into the scene.
* **batch** takes a zero-based offset and count of lines of `close.txt` (camera : first : last : step : samples). Use a fresh FRAMES directory. **encode** validates each PNG's metadata and image, encodes in date order and decodes each H.264 frame against its lossless original. No time interpolation. A camera cut and changes of time scale are intentional. The release used four and seven CPU threads across batches. Peak memory and duration depend strongly on how many flowers are open.
