# Saucer magnolia | editable checkpoint

Independent, original procedural study of a deciduous saucer magnolia (`Magnolia × soulangeana`). The pink, upright cup concept follows the pink-flowered visual reference. This is a chosen art target, not a photo species identification. The glossy evergreen-looking reference informed only crown readability; the model does not borrow evergreen phenology. No reference photo or third-party texture is bundled.

- [Smithsonian Gardens living specimen](https://gardens.si.edu/collections/explore/object/ofeo-sg_2011-0490A): low branching or multiple trunks; pink flowers with white interiors before leaf-out.
- [NC State Extension plant account](https://plants.ces.ncsu.edu/plants/magnolia-x-soulangeana/): deciduous broad spreading tree habit, hairy buds and upright cup-like flowers; pale inside, pink to purple outside.
- [Virginia Cooperative Extension](https://www.pubs.ext.vt.edu/content/dam/pubs_ext_vt_edu/HORT/HORT-24/HORT-24.pdf): alternate deciduous leaves and commonly nine tepals. Flower dimensions and flowering time vary.

## Reproduce and edit

Use Node.js 18 or later, no packages or network:

```sh
node assets/tree-birds/tree/magnolia/magnolia.mjs verify
node assets/tree-birds/tree/magnolia/magnolia.mjs samples /path/to/unused-samples-directory
node assets/tree-birds/tree/magnolia/magnolia.mjs scene /path/to/unused-pose 13 78
```

Custom pose arguments are output directory, synthetic structural age (1–30), synthetic seasonal day (1–365), optional integer seed (default `92381`). Use a **new** output directory. All six sample folders contain `magnolia.obj`, `magnolia.mtl`, and `manifest.json`. These are actual meshes in metres centered at origin, Z up, with editable named OBJ objects: one per branch, individual leaf blade, petiole, flower stalk, bud or cup and flower receptacle. In Blender import Wavefront OBJ using source up **Z** and forward **-Y** to keep the author's Z-up orientation, with split by object enabled, then save as `.blend` to edit. Keep OBJ and MTL together. The MTL pink/pale values are original, flat starting materials. No external images, meshes, plugins, or fonts are required.

`magnolia.mjs` is the source of truth. Adjust `branch` parameters to sculpt the architecture; `blade` and `cup` define editable organ shapes; day ranges near the organ loop set phenology. The same seed preserves woody lineage and parent attachment stations as age progresses, with added branch orders, gradual extension and local radial growth rather than whole-tree scaling. At fixed age the wood is identical throughout the annual sample cycle. Floral site identities link buds and blooms; leaf-site IDs persist across the seasonal samples. Wood, leaf, and flower groups intentionally have independent IDs; positions of aging organ surfaces may move with woody radius, but their stations do not slide down the branch.

For a fixed-camera editable import and optional CPU preview with Blender 4.3:

```sh
blender -b -t 2 --disable-autoexec --python-exit-code 2 \
  --python assets/tree-birds/tree/magnolia/inspect_blender.py -- \
  /path/to/unused-samples-directory/spring-bloom /path/to/new-review --render
```

The inspector saves the exact imported organ meshes to `magnolia.blend`, a separate camera/light rig, an import receipt and, with `--render`, a 416px preview. It can run unchanged on every sample.

## Verified scope and next steps

The built-in deterministic assertions verify three small-to-large samples and four phase snapshots, wood identity/parent invariance, finite export geometry, valid face indices, pre-leaf bloom, partial autumn leaf retention and winter buds without leaves. Node successfully exported all six poses. Blender 4.3.2 imported the spring sample as 607 separate editable meshes, saved a scene and rendered it. Visual inspection confirms visible pink cups and forked wood, but the crown is still thin, upright and much sparser than the reference. See [verification receipt](verification.json). Days and ages are synthetic art parameters, not species-wide phenology, cultivar certification, location-derived timing, or time-to-maturity claims. The starter models individually staggered leaf emergence, color/defoliation stages and tepal opening through spring. It does not model detached leaf fall trajectories; extant organ cohort identifiers are reusable sites, not historical tissue tracking over successive years.

Continue with independently reviewed camera-matched crown form and taper, refined bark and vein materials, temporal silhouette checks, and geometric testing of flower/wood and leaf/wood contacts away from intended anatomical attachments. The exporter does not assert disjoint meshes, watertight cross-branch unions, wind clearance, a fully natural mature silhouette or native render readiness. This is a handoff checkpoint and does not mount or enable the app Profile.
