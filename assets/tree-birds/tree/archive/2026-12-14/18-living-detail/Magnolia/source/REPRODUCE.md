# Axil · authoring and evidence

Axil is a separate save of [Velvet on main](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/8f9954071c6716d60038d6118181a935063e72f0/assets/tree-birds/tree/archive/2026-12-14/17-close-up/Magnolia). It needs that exact earlier release only to reproduce or compare, not to play the saved project.

* Source master: **Magnolia-Velvet.blend**, SHA-256 `1aac5d46ebd414b8762145b3e58e8f1998d450fa6f89b6e91810f4c481e6a5ae`.
* Source manifest SHA-256: `f75df3ccf6f4013583c58cfc085db39203c7a862e392f6736b02f238ad904257`.
* Blender 4.3.2, official Linux x64 build `32f5fdce0a0a`, CPU Cycles with Open Image Denoise. No playback script, handler, download or generator is required by the saved .blend.
* The comparison utilities use Python 3.11+, zstandard, NumPy, Pillow, Node with sharp, Inter and Cormorant Garamond, FFmpeg and FFprobe. The full proof is CPU and memory intensive. Run the stages sequentially. A fresh save may differ in block order, identifiers, compression and hashes even when the scene is equivalent.

## Recreate in a clean folder

Start in an empty folder containing a copy of the supplied `source/`. Point `BASE_DIR` to the **absolute path** of the entire published Velvet folder. The input and output must be separate. Use fresh output directories, particularly for movie frames. Native rendering scripts continue from existing files if a run is interrupted.

~~~sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4 MKL_NUM_THREADS=1 LP_NUM_THREADS=1 OIDN_NUM_THREADS=4 MALLOC_ARENA_MAX=2
base=$BASE_DIR/Magnolia-Velvet.blend
master=Magnolia-Axil.blend
(cd "$BASE_DIR"; sha256sum --quiet -c SHA256SUMS.txt)
mkdir -p renders baseline optics scratch
cp "$BASE_DIR"/renders/Verge-Front.png renders/
for f in NewLeaf Twig Blade Fork14; do
  cp "$BASE_DIR"/renders/"$f".png baseline/
done
run() {
  model="$1"; script="$2"; shift 2
  blender -b -t 4 --disable-autoexec "$model" --python-exit-code 1 -P "source/$script.py" -- "$@"
}
# Optional read-only survey of the previous master.
run "$base" inspect_master scratch
# Omit this one call when checking the published Axil binary.
run "$base" axil .
run "$base" lineage .
python3 source/cages.py "$base"
run "$master" internodes . spot
run "$base" baseline .
run "$base" blades . input path
run "$master" blades . output path
python3 source/contacts.py
run "$master" review . check internodes refine unions profilemeter
run "$master" review . verify flowerproof abscission
for g in node shoot vein wood floral field phone; do
  run "$master" studio renders "$g"
done
run "$master" movie scratch/movie
bash source/finish.sh scratch/movie
~~~

To check a published copy instead of regenerating it, duplicate both release folders first, omit the authoring step and never write into the original. All comparison programs run on copies. Use `sha256sum -c SHA256SUMS.txt` before changing anything in an existing release. The optional grouped checks can also be called individually by passing just one name after the dot. Run `refine` after `internodes`.

## How to inspect the changes

1. In scene 01, choose **Amber**. Inspect the leaf seat at 1326, 1424, 1466.32, 1473 and 1509. The last is the end of year two. Frame 1610 is the following spring. The smaller **Flax** field shows hairs on the vegetative casing. **Silvery** shows the attachment from the side. The first four fixed inspection lenses do not track the moving stem.
2. **Above**, **Pinnate** and **Network** frame the first upper flush. In scene 03 choose a numbered Blade donor. The source key blocks still carry summer spread, opening and drying. Each terminal `Axil • vascular contact` modifier fits the pre-existing eighteen ribbons to the same evaluated blade and holds the midrib at its centre. The outer rim, surface relief, petiole and original turning schedule follow this donor.
3. Choose **Heel**, then **Hem**, at 3334, 5889 and 9904. These track **trunk-lateSkirtLeft**, not trunk-0. The insertion P₀ is at 1.8908 m on the annual control cage. The branch label measurements are the diameters of its first control ring. The parent shoulder is separately measured on the deformed surface. Two hidden wireframe objects named `Axil / 01 / linked pre-contact stem` and `Axil / 04 / linked pre-contact stem` are calculation references. They use the same trunk meshes and controls as their respective visible stems. They let the bough read the incoming stem, and the visible stem read the bough, without a dependency cycle. Leave both in place. The rise only needs a nearest-surface search once its bough has emerged. The parent bypasses the whole shoulder calculation on the juvenile tree before the first permanent arm.
4. **Ledger** stays at one distance for the first three summers. **Years** withdraws as the whole crown grows. Scene 04 has the narrower trained form. **Nurse** varies its scale; **Mirror** is the original fixed view. Years 2 to 25 use `frame = 1144 + (year − 2) × 365 + day`, days 1 to 365. The earlier timeline segment contains the original adult flower study.

## Checks and limits

- **lineage.py** opens input and output separately. It compares age controls and supports on 1,016 named axes in each form, additional shoot and seasonal cages, the inherited organ controls, exposure histories, the fixed camera, and seven packed maps. It checks the hidden reference points at the same data as the visible trunk, and that all ten arms read the reference.
- **cages.py** independently compares every original mesh-object/key name, element count and raw XYZ hash from the compressed 4.3.2 files, in native key order. The two new aliases are verified against their original trunks and not counted twice. Surface modifiers and shading are intentionally outside that binary equality test.
- **blades.py** measures evaluated nursery blades, including small and airborne blades, against the trunk and temporary feather shoots. **contacts.py** matches nursery indices and donor names. The field_study section of output-blades.json checks the fixed optics in world coordinates and projects 625 sample rays per view against wood and the first-year leaf sheets, including the same station 06 through summer and autumn. It omits fine-scale details, other objects and lens blur; see the actual renders as well. Counts are observations at the stated dates, not permanent collision guarantees. The rib tests use the donor's own coordinate system, before instance scaling; they measure ribbon vertices, not the whole area between vertices. The original nine dates are reported separately from the wider sample. No contact solver for neighbouring leaves, petals, hands, or the rest of the app is implied.
- **check.py** inspects the two inherited protective scale donors and their fibres. **internodes.py** checks the 19 first-year collars, their living bark positions and the measured depth of each sampled live leaf seat. The radial target is 0.34 mm under the moving face of the outer tissue. It is not the old centreline, which remains inside the twig and continues to support the bud. `cap_contacts` also checks actual smoothed petiole triangles against their own station geometry, with a trunk test if no patch hit is found. A specified depth alone does not guarantee a capped, smoothed mesh touches wood. **refine.py** recomputes broad-phase surface outliers with float64.
- **unions.py** compares the branch side of the contact with the pre-roll stem and measures the new parent-side displacement. It also queries the final visible meshes for triangle contact. Neither those intersections nor plausible appearance imply one watertight manifold.
- **verify.py**, **flowerproof.py** and **abscission.py** inspect growth at both scales, seasonal bodies, receptacles, tepal loss, ageing and leaf flight. The additional annual survey uses five dates in each of the 24 years per form. These are sampled readbacks, not a claim that every possible state or frame has been tested.
- **baseline.py**, **render.py**, **evidence.py**, **playback.py** compare four native camera/time pairs. For the tracked live seat, **FixedSummer** temporarily reuses Velvet’s exact Amber position in memory. The ordinary NewLeaf exposure and the film keep the camera on Axil’s raised seat. The move changes no saved key. The film is an edited timeline of distinct native views with varying holds. No flow interpolation or generated in-between images are used. A decoded RGB comparison checks every displayed image against its declared native source above the caption.
- **profilemeter.py** checks 104 control-curve projections and eight native poses. **profile.cjs** lays a small illustrative profile over actual transparent tree plates and the original supplied foreground. The overlap counts refer to the raw plates before opaque illustration controls. This is a Blender study, not an app build or a phone benchmark.

The botanical observations inform the design; the numerical offsets, calendar, strength curves, dimensions and lighting of this authored specimen are not experimental species measurements.


