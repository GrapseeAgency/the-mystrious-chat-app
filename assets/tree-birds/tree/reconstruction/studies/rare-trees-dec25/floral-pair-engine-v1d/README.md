# Two evergreen flowering trees — native Blender v1 authoring engine

This is new independent procedural native scene authoring, not a modification to any of the four prior masters or to the app. It is deterministic from the same species key. The two plant forms are *Rhododendron arboreum* (crimson trusses, tree form) and *Camellia japonica* (pink, simple-flowered upright garden tree). Primary botanical ledgers are under their species directories. The user's supplied photo comparison is the visual target but is not embedded, replicated, or redistributed.

## Source components

- `plant_graph.py`: deterministic metric rooted graph / branch architecture and temporal attachment proof. 803 axes (547 distal/juvenile sites plus 472 pioneer leaf seats) for Rhododendron; 997 axes (682 distal/juvenile sites plus 591 pioneer leaf seats) for Camellia. Each woody axis has a fixed parent arc-length seat. Later branches cannot appear until the seat has appeared. The trunk adds length through native reveal and changes thickness independently.
- `organs.py`: different native mesh geometry for persistent leathery leaf shells (including petioles, veins, leaf edge), species-specific flower reproductive organs, protective buds, and fruit. Rhododendron terminal 19-flower trusses with a five-lobed fused bell; Camellia solitary axillary/subterminal rose-pink 6–7 petal cup with numerous stamens and a joined pale filament tube. These are linked editable meshes; no leaf image cards or generic flower spheres.
- `author.py`: creates one new compressed editable .blend, no rendering. Fixed root portrait camera, independent macro anatomy camera, unchanging physical plant dimensions, true root grade, daylight, tiny leafy juvenile stage, persistent wood growth, evergreen leaf retention, flower emergence / renewal / capsule / resting buds and return. Wind curves rotate distal organs locally about woody shoot seats; the woody axes themselves do not sway. The young-to-adult compression is a review timescale, not measured age or a production animation clock.
- `verify_native.py`: reopens a specified source hash without writing it, enumerates organ meshes and animation state at different source frames. No images are rendered by the verifier.
- `render_native.py`: exact-hash, bounded frames only. Up to six frames per new output directory. Native render receipt per successful chunk. Portrait or separate detail camera. Use only within an authorized single native renderer slot. Source scene is rehashed before and after.

## Build / review

Source syntax and Python graph validation are prerequisite, not native evidence. Run on a supported Blender 4.3.x CPU worker, one task at a time. The caller picks fresh output directories and records exact source SHA and outputs. These examples are standalone developer commands; no automatic remote workflow, credential, or push.
```bash
python3 plant_graph.py rhododendron-arboreum
python3 plant_graph.py camellia-japonica
blender -b -t 1 --factory-startup --python-exit-code 5 --python author.py -- --species rhododendron-arboreum --output NEW_SOURCE_DIRECTORY
blender -b -t 1 --factory-startup --python-exit-code 5 --python verify_native.py -- --input EXACT_BLEND --sha256 SHA256
blender -b -t 2 --factory-startup --python-exit-code 5 --python render_native.py -- --input EXACT_BLEND --sha256 SHA256 --output NEW_FRAME_DIRECTORY --frames 1,180,407,533,648 --camera portrait --samples 16
```
For a 22.5-second 16 fps film, actual odd source frames 1,3,...,719 in order are required; no interpolation or frame repetition. Native source frame timeline is 32 fps, 720 frames. Capture through exact source, preserve original PNG frame receipts and only assemble after all 360 unique intended frame files are present and hash-verified. Caption/garden camera is fixed so increasing wood height is real. For closeups, use the separate macro review camera and label accordingly.

## Honest scope

Evergreen leaf turnover is approximate, season timing is illustrative and relative (spring timing varies by climate and cultivar), not a phenology scheduler for the app. The model represents selected garden/Himalayan specimens, not a height cap for either taxon, a precise photographic tree, or a named cultivar. Source validation cannot certify aesthetic production readiness, photorealism, whole-tree wind, or runtime activity/season integration. No prior trees or application code are changed. Every release must be separately saved and read back on GitHub before declaring source preservation complete.

### v1b geometry correction
The independent pure-Python vector audit identified zero-width bud/sepal surface endpoints in v1. v1b preserves every authored organ dimension and makes endpoint widths finite (45 micrometres minimum half-width); no fan-triangle degeneracy remains in the independent input audit. This is an additive source revision, not a claimed Blender build.

### v1c portrait fit correction
The fixed camera now uses offset (0.82H, -2.68H, 0.68H) and target height 0.51H. The independent conservative envelope check (wood radii and distal organs) confirms complete scene fit with portrait margin, not a raster/device proof. v1b organ geometry remains byte-identical.

### v1d evergreen early-growth correction
Initial early-growth test exposed the v1c young scaffold as too bare until final branchlets formed. v1d adds real pioneer leaf cohorts on exact already-revealed parent-axis stations (472 Rhododendron, 591 Camellia). At f180 the pioneer cohorts in established growth number 66 and 93 respectively before the mature canopy is fully developed. Only the leaves subsequently retire; original wood persists. 96 independent organ-mesh input cases, zero degenerate fan triangles; fixed camera bounds still pass. This is the designated native authoring revision.
