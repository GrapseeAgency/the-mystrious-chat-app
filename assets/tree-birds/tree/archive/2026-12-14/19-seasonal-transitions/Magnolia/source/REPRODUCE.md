# Unfurl · authoring and evidence

Unfurl is a separate save of [Axil on main](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/1d9a1bc35289f5f812ea303c86b7384e4dc4c934/assets/tree-birds/tree/archive/2026-12-14/18-living-detail/Magnolia). It needs that exact earlier release only to reproduce or compare, not to play the saved project.

* Source master: **Magnolia-Axil.blend**, SHA-256 `3b5242b57f40bccc33481a0ace0a8bf016d6ad92dc4c1cdfb28e8954bbfc2a7f`.
* Source manifest SHA-256: `27c7ac9913c04ee0acf070eb439e8062be718e507f231c2a68104c35cbbf8d94`.
* Blender 4.3.2, official Linux x64 build `32f5fdce0a0a`, CPU Cycles with Open Image Denoise. No playback script, handler, download or generator is required by the saved .blend.
* The comparison utilities use Python 3.11+, zstandard, NumPy, Pillow, Node with sharp, Inter and Cormorant Garamond, FFmpeg and FFprobe. The full proof is CPU and memory intensive. Run the stages sequentially. A fresh save may differ in block order, identifiers, compression and hashes even when the scene is equivalent.

## Recreate in a clean folder

Start in an empty folder containing a copy of the supplied `source/`. Point `BASE_DIR` to the **absolute path** of the entire published Axil folder. The input and output must be separate. Use fresh output directories, particularly for movie frames. Native rendering scripts continue from existing files if a run is interrupted.

~~~sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4 MKL_NUM_THREADS=1 LP_NUM_THREADS=1 OIDN_NUM_THREADS=4 MALLOC_ARENA_MAX=2
base=$BASE_DIR/Magnolia-Axil.blend
master=Magnolia-Unfurl.blend
(cd "$BASE_DIR"; sha256sum --quiet -c SHA256SUMS.txt)
mkdir -p renders baseline optics scratch
cp "$BASE_DIR"/renders/Verge-Front.png renders/
cp "$BASE_DIR"/output-blades.json input-blades.json
for f in Network Twig Hem14; do
  cp "$BASE_DIR"/renders/"$f".png baseline/
done
run() {
  model="$1"; script="$2"; shift 2
  blender -b -t 4 --disable-autoexec "$model" --python-exit-code 1 -P "source/$script.py" -- "$@"
}
# Optional read-only survey of the previous master.
run "$base" inspect_master scratch
# Omit both authoring calls when checking the published Unfurl binary.
run "$base" unfurl scratch/first
run scratch/first/Magnolia-Unfurl.blend resettle scratch/first .
run "$base" lineage .
python3 source/cages.py "$base"
run "$master" internodes . spot
run "$master" fibres .
run "$master" journey .
run "$master" blades . output path
python3 source/contacts.py
run "$master" review . check internodes refine unions profilemeter
run "$master" review . verify flowerproof abscission
for g in node shoot vein down air journey wood floral field phone; do
  run "$master" studio renders "$g"
done
run "$base" baseline .
run "$master" loupe . Unfurl
run "$base" loupe . Axil
run "$master" movie scratch/movie
bash source/finish.sh scratch/movie
~~~

To check a published copy instead of regenerating it, start in an empty folder containing only the supplied source, a copy of Magnolia-Unfurl.blend and the supplied unfurl.json and edge-fit.json. Omit both authoring calls. Leave the originals alone. All comparison programs run on copies. Use `sha256sum -c SHA256SUMS.txt` before changing anything in an existing release. The optional grouped checks can also be called individually by passing just one name after the dot. Run `refine` after `internodes`.

## How to inspect the changes

1. Scene 01 opens on the underside of a leaf. Look up at the backlit blade with **Underside** at 1319, then switch to **Pinnate** at the same frame. For the finest details, inspect **Lightwell** and **Nap**. A short focal plane may leave an edge out of focus. The original top view **Network** and these new reverse views all show the same organ, identified as station 06 of the first nursery flush.
2. To follow it, start at **Sprig** 1285 and **Reach** 1294. Inspect **Pinnate** above and **Underside** below on frame 1434. **Drift** follows the blade through 1450–1463 with a constant viewing direction. **Passage** stays fixed to show a different falling leaf (08). On another station, **Amber** and **Silvery** show the bud and the sealing scar next to it. Frame 1509 closes year two. Frame 1610 is the next spring.
3. In scene 03 choose a numbered blade. Its original vascular modifier ends with a **Reverse of the leaf** graph. The relief and down come after subdivision, seasonal folds and midrib adjustment. A hidden mesh called **Unfurl • edge anchors, not a separate plant** stores the two vertex IDs and fraction along an edge supporting each fibre root, and the local offsets of five tapered points. Do not remove this mesh or change subdivision order without updating that map. **Unfurl response** on each nursery emitter controls the first-spring angle in radians and the short lateral correction to the fall in local metres. These are editable fields, not a baked video.
4. Choose **Heel**, then **Hem**, at 3334, 5889 and 9904. These track **trunk-lateSkirtLeft**, not trunk-0. The insertion P₀ is at 1.8908 m on the annual control cage. The branch label measurements are the diameters of its first control ring. The parent shoulder is separately measured on the deformed surface. Two hidden wireframe objects named `Axil / 01 / linked pre-contact stem` and `Axil / 04 / linked pre-contact stem` are calculation references. They use the same trunk meshes and controls as their respective visible stems. They let the bough read the incoming stem, and the visible stem read the bough, without a dependency cycle. Leave both in place. The rise only needs a nearest-surface search once its bough has emerged. The parent bypasses the whole shoulder calculation on the juvenile tree before the first permanent arm.
5. **Ledger** stays at one distance for the first three summers. **Years** withdraws as the whole crown grows. Scene 04 has the narrower trained form. **Nurse** varies its scale; **Mirror** is the original fixed view. Years 2 to 25 use `frame = 1144 + (year − 2) × 365 + day`, days 1 to 365. The earlier timeline segment contains the original adult flower study.

## Checks and limits

- **lineage.py** opens input and output separately. It compares age controls and supports on 1,016 named axes in each form, additional shoot and seasonal cages, the inherited organ controls, exposure histories, the fixed camera, and seven packed maps. It checks the hidden reference points at the same data as the visible trunk, and that all ten arms read the reference.
- **cages.py** independently compares every original mesh-object/key name, element count and raw XYZ hash from the compressed 4.3.2 files, in native key order. The two inherited aliases are verified against their original trunks and not counted twice. Surface modifiers and shading are intentionally outside that binary equality test.
- **blades.py** measures evaluated nursery blades, including small and airborne blades, against the trunk and temporary feather shoots. **contacts.py** matches nursery indices and donor names. It compares each change in early growth scale and displacement against a separate computation from the original station dates and local controls. The field_study section of output-blades.json checks the fixed optics in world coordinates and projects 625 sample rays per view against wood and the first-year leaf sheets, including the same station 06 through summer and autumn. It omits fine-scale details, other objects and lens blur; see the actual renders as well. Counts are observations at the stated dates, not permanent collision guarantees. The rib tests use the donor's own coordinate system, before instance scaling; they measure ribbon vertices, not the whole area between vertices. The original nine dates are reported separately from the wider sample. No contact solver for neighbouring leaves, petals, hands, or the rest of the app is implied.
- **fibres.py** checks the real triangular ribbon strips on both sides of the folded lamina after evaluation. For the lower down it checks actual edge membership, offsets and triangle intersections, not just each root coordinate. The open strips are not closed hairs or volumetric fuzz. **resettle.py** uses that check to locate attachments which sit on a valid edge but do not show a crossing on every donor. Only those anchors move to nearby internal edges, with the same variation in length and direction, followed by a repeat of the same measurement. Lower and upper ribbon offsets are not intended to be identical.
- **journey.py** follows the native and interpolated instancer states and measures the moving camera over the falling leaf. It inspects 35 × 35 first-hit rays per field, omitting other vegetation, lens blur and fine details. Sampling is separate from animation. The camera uses earlier Axil poses to set some waypoints, but no input table or external link is needed to play the saved file.
- **check.py** inspects the two inherited protective scale donors and their fibres. **internodes.py** checks the 19 first-year collars, their living bark positions and the measured depth of each sampled live leaf seat. The radial target is 0.34 mm under the moving face of the outer tissue. It is not the old centreline, which remains inside the twig and continues to support the bud. `cap_contacts` also checks actual smoothed petiole triangles against their own station geometry, with a trunk test if no patch hit is found. A specified depth alone does not guarantee a capped, smoothed mesh touches wood. **refine.py** recomputes broad-phase surface outliers with float64.
- **unions.py** compares the branch side of the contact with the pre-roll stem and measures the parent-side displacement. It also queries the final visible meshes for triangle contact. Neither those intersections nor plausible appearance imply one watertight manifold.
- **verify.py**, **flowerproof.py** and **abscission.py** inspect growth at both scales, seasonal bodies, receptacles, tepal loss, ageing and leaf flight. The additional annual survey uses five dates in each of the 24 years per form. These are sampled readbacks, not a claim that every possible state or frame has been tested.
- **baseline.py**, **render.py**, **evidence.py**, **playback.py** compare four native camera/time pairs. The Twig, Network and Hem14 images on the left come from the original Axil proof. The remaining pair uses **Nap**, a new fixed lens. For its comparison, only this camera is temporarily brought into Axil without saving. No new geometry, materials or lights are used for that comparison exposure. The film is an edited timeline of distinct native views with varying holds. No flow interpolation or generated in-between images are used. A decoded RGB comparison checks every displayed image against its declared native source above the caption.
- **loupe.py**, **beneath.cjs** and **playback.py** separately compare the same piece of the underside in the two projects. This temporary inspection camera is not one of the saved optics. It seeks a grazing view on the already deformed Blade 11 at 1319, scores projected strip area and pinhole visibility, then uses the same unmodified matrix on Axil. The field at the chosen point is 5.2 mm across. Depth of field is off for this one study. The standalone comparison pictures are outside the film and separate from its 64 stills.
- **profilemeter.py** checks 104 control-curve projections and eight native poses. **profile.cjs** lays a small illustrative profile over actual transparent tree plates and the original supplied foreground. The overlap counts refer to the raw plates before opaque illustration controls. This is a Blender study, not an app build or a phone benchmark.

The botanical observations inform the design; the numerical offsets, calendar, strength curves, dimensions and lighting of this authored specimen are not experimental species measurements.




