# Saucer magnolia source kit

Original editable *Magnolia × soulangeana*, a deciduous pink-and-white saucer magnolia reference, not an evergreen southern magnolia model. The same persistent parent/child framework broadens and thickens as it ages, and each selected year has one seasonal cycle. Dormant buds sit on bare wood, flowering leads full leaf-out, green summer foliage gives way to autumn colour and leaf loss, and bare winter wood retains closed bud casings. Appearance is authored for a representative temperate year; day-of-year is not a climate prediction or a literal calendar for every region. View age as asset stage, not a horticultural growth forecast.

## Regenerate and edit

The default authored specimen uses seed `92381`; the exact fit and motion evidence applies to that single seed. Other seeds can be generated to explore a different specimen but are not acceptance-checked. Requires Node.js (ES modules) to export and Blender to reopen or refine; no external model, texture or photo asset is needed. Source geometry is in metres and uses +Z up. All exports must use new paths and keep OBJ and MTL together.

```sh
mkdir -p /tmp/anuxeve-magnolia
node magnolia.mjs scene /tmp/anuxeve-magnolia/spring 25 78
blender -b --disable-autoexec --python-exit-code 2 --python inspect_blender.py -- /tmp/anuxeve-magnolia/spring /tmp/anuxeve-magnolia/reopen
node magnolia-editable-hierarchy.mjs /tmp/anuxeve-magnolia/organs.json 25 78
blender -b --disable-autoexec --python-exit-code 2 --python magnolia-editable-hierarchy.py -- /tmp/anuxeve-magnolia/reopen/magnolia.blend /tmp/anuxeve-magnolia/organs.json /tmp/anuxeve-magnolia/editable.blend /tmp/anuxeve-magnolia/hierarchy.json
blender -b --disable-autoexec --python-exit-code 2 --python magnolia-natural-surface-finish.py -- /tmp/anuxeve-magnolia/editable.blend /tmp/anuxeve-magnolia/finished.blend /tmp/anuxeve-magnolia/materials.json
blender -b --disable-autoexec --python-exit-code 2 --python render-magnolia-fidelity.py -- /tmp/anuxeve-magnolia/finished.blend /tmp/anuxeve-magnolia/spring.png --transparent
```

For consistent framing, keep the fixed 245° review camera and 8.8 m orthographic scale across mature phases. For real geometry close-ups add `--macro cup`, `--macro blade` or `--macro trunk`. Optional `--organ EXACT_ID`, `--focus X Y Z` and `--macro-scale METRES` keep a named cup at the same optical scale and framing across source edits. At age 2 use `render-magnolia-sapling.py --macro trunk`, which reframes the same viewpoint at a 0.75 m scale. Change stage and day independently: examples `2 182` (sapling), `5 182` (young framework), `25 73` (opening bloom), `25 78` (spring cups), `25 140` (leaf expansion), `25 182` (summer), `25 290` (autumn), `25 350` (dormant). Editable Blender collections and stable names distinguish wood, petioles, attached leaf blades, floral supports, receptacles, blooms and cased buds. Use the sidecar to connect each edit to its real attachment, and keep names stable when editing exported geometry. Change authored branch ratios, wood dimensions, seasonal timing, blade and tepal shapes in `magnolia.mjs`; change shading independently using Blender materials or the optional shader script. `magnolia-leaf-uv-sidecar.mjs` and `magnolia-leaf-venation.py` generate and apply the leaf's own UV chart without changing geometry.

## Mature bloom artist controls

`magnolia-floral-width.mjs` contains per-organ aperture gains for this canonical specimen. Mature outer tepals slowly broaden after opening where there is verified room, then taper out toward their own end of bloom. Many interior, smaller and in-process cups remain distinct. The vascular insertion, receptacle and pedicel do not move. This is an original open-crowned saucer magnolia interpretation with an observed blossom-size band, not a traced or exact clone of the reference photo.

NC State Extension reports mature saucer magnolia flowers about 119–254 mm wide; Virginia Cooperative Extension describes about 203 mm typical and cultivar differences. For the authored age-25, day-78 sample, the 650 concurrently opening/open flowers have 135 mm median maximum horizontal width, 171 mm at the 90th percentile and 211 mm maximum. The younger and interior cups intentionally include smaller widths. The reference image itself has no reliable ruler or cultivar identification. To rerun the measurement, run `node --expose-gc verify-floral-scale.mjs`.

## Motion and inspection

```sh
node magnolia-breeze-branch-study.mjs /tmp/anuxeve-magnolia/breeze 25 182 1.36
node magnolia-autumn-detachment-refined.mjs /tmp/anuxeve-magnolia/fall 25 297 1.05
node verify-phenology.mjs
node --expose-gc verify-fixed-leaf-roots.mjs 25
node verify-growth-lineage.mjs
```

Breeze is a reproducible bounded authored pose; its shared invertible affine component preserves pair relations, and conservative bounds only admit known-safe extra local articulation. Autumn fall animates a selected subset of actual shed IDs with individually bounded swept paths. No guarantee for unsampled time, weather strength, updated art, all possible silhouettes or mixed breeze/detachment. Explicit organ attachments and fine support meshes are separately tracked from nonattachment pair observations. Calendar metadata checks are not a geometric cross-check on all 365 dates. Materials have no displacement so optional smoothing does not change collision geometry. A later Profile integration, native performance, physical wind/load simulation and bird attachment are outside this source asset.

## Botanical references

- [NC State Extension, Magnolia × soulangeana](https://plants.ces.ncsu.edu/plants/magnolia-x-soulangeana/): deciduous habit, broad branching, tepal colour, emergence, leaf form and fruit morphology.
- [Smithsonian Gardens, Saucer Magnolia](https://gardens.si.edu/collections/explore/object/ofeo-sg_2011-0490A): flowering character, spring presentation and branching habit.
- [Virginia Cooperative Extension, Saucer Magnolia](https://www.pubs.ext.vt.edu/content/pubs_ext_vt_edu/en/HORT/HORT-24/HORT-24.html): a rounded to oval broad tree and reported flower scale.
- [Purdue Arboretum Explorer, Magnolia × soulangeana](https://arboretum.purdue.edu/explorer/plants/537/): dormant bud scale and woody character, used as a morphological cross-check rather than a growth formula.
- [Kwantlen Polytechnic University plant database, Magnolia × soulangeana](https://plantdatabase.kpu.ca/Plant/mags): the approximate dormant flower-bud scale and observed phenology.

Photographic references inform silhouette and form only; no photographic source image ships with this model.

## Acceptance scope

`verification.json` binds the canonical generator and individual fixture OBJ/MTL bytes to the reopened geometry, editable relationships, and measured motion coverage. The pure Node audits can also be rerun individually. Generate `FIXTURE.graph.json` with the hierarchy script if rerunning `node verify-metadata-against-export.mjs FIXTURE` on an existing fixture. For another edit, regenerate the archive and run the exterior scan on the reopened model and exact hierarchy sidecar; moving an organ or modifying its material displacement invalidates the corresponding old checks.

This is the editable authoring source, not optimized mobile runtime geometry. Keep this detailed hierarchy as the master. A future app render port should batch or authored-bake the relevant phases without losing stable organ bindings, then repeat native profiling and visual validation before enabling Profile.
