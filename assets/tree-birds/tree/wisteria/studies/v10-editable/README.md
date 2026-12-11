# Five-site Wisteria rest + two editable wood shells

This adds an optional Wisteria floribunda Blender authoring study to the existing editable tree. It does not change the original browser view, species routing, season clock, native Profile, or app runtime. Importing an authoring sample does not make it a finished tree asset.

The exact versions are `model.js` from V10 folded emergence and `export-obj.cjs` with explicit native rest pivots. Keep the source and policy together. The policy is keyed by persistent plant site, not temporary yearly leaf IDs, and its source digests prevent accidentally applying a stale rest fit after hand edits.

```sh
node export-fitted-pose.cjs . wisteria-leaf-rest-five-verified.json ./wisteria-age-8b 8.6 159
blender -b -t 2 --factory-startup --python-exit-code 2 \
  --python author-owned-wood-shells-composed.py -- ./wisteria-age-8b/wisteria.obj ./wisteria-owned.blend
```

The optional .blend output uses a new filename. It has eight preserved editable wood originals in a hidden source collection and two visible shells with surface ownership IDs; all other organ objects remain individually editable and keep their IDs.

Independent Node exports reopened in Blender at 18 phases, with 47 fewer raw leaf contact memberships and 56 fewer directed blade memberships around the five rotated sites; no new relationships or altered stem-joint vertices there. Four source reopen combinations independently verified the two visible shells in flowering, late spring, and dormant samples: two closed genus-zero shells, no degenerate or nonmanifold face, unchanged neighboring contact IDs, original meshes unchanged, strict 15 µm exterior provenance tolerance (worst 10.26 µm).

The source provides reproducible original modeled stems, leaves, racemes and pods. Exact sample days and age are an authored progression, not calibrated horticulture. Existing blade, floral and woody contacts remain, continuous wind/full year clearance remains unverified, and bare renderer/mobile assembly is not included. The narrow closed-corolla trial is separate and not part of these verified bytes.

## Source and audit

Open `preview.html` beside `model.js` for original scaffolding, editable organ properties, age and seasonal controls. The browser deliberately displays the editable generator, not the optional five-site Blender fit. The fixed authoring timeline shows new woody nodes and buds, later racemes, compound foliage, autumn yellowing/abscission and winter pods; all flowering-spur leaves retain their IDs during folded emergence. Timing is synthetic. Biological references: [RHS wisteria pruning and standards](https://www.rhs.org.uk/plants/wisteria/pruning-guide), [NC State Extension](https://plants.ces.ncsu.edu/plants/wisteria-floribunda/) and [Purdue Arboretum](https://www.arboretum.purdue.edu/explorer/plants/752/). No photography is included.

```sh
node verify.cjs
node verify-obj.cjs
node stream-fitted-source.cjs | blender -b -t 2 --factory-startup --disable-autoexec \
  --python-exit-code 2 --python reopen-reduced-leaf-rest-source.py
```

The streamed audit uses Linux `memfd_create` for temporary OBJ/MTL importer inputs, parses actual Blender triangle meshes, and compares both blade-contact directions. The core exporter and source remain usable on other supported Node/Blender authoring environments. The receipt is a sample claim, not a continuously swept wind or production device claim. View full per-site rest proof in `leaf-rest-receipt.json` and source/shell coherence in `owned-wood-receipt.json`.
