# Yoshino cherry · editable authoring release
An editable, fixed-view grafted Somei-yoshino grown from rooted juvenile to mature, asymmetrical flowering crown. All input meshes, attachment lineage, Blender programs, verified source-age receipts, three mature seasonal scenes and four local editable motion scenes are included. No build, live renderer, profile mounting, paid trees or birds are changed.

## Restore and run
From this folder in a checkout, with Python 3.11+ and Blender 4.3.2:

```sh
python unpack_yoshino.py ./yoshino-assets
python yoshino-assets/structural/sample_yoshino.py 2.8 ./juvenile.blend
python yoshino-assets/structural/sample_yoshino.py 11.55 ./early-connected.blend
python yoshino-assets/structural/sample_yoshino.py 57.4 ./mature-structure.blend
```

The unpacker verifies chunks, archive digests, and native Blender files before creating the new destination; it does not overwrite an existing destination. See `MANIFEST.json` for exact file metadata. The prefixed artifact hashes differ from the authoring originals only where local provenance/output metadata was sanitized for release; actual geometry, materials, timeline and render setup are unchanged, except render output folder metadata. No external file is needed.

## Mature scene files and editable scripts
In `yoshino-assets/mature/`, open the three `*final-editable.blend` scenes for dormant, flowering, and leaf-out. Open `62p6-actual-mature-new-bough-bloom-opening.blend`, `62p6-actual-rooted-bough-twig-breeze.blend`, `62p6-actual-rooted-bough-fall.blend`, or `62p6-actual-autumn-pigment-then-release.blend` to edit actual motion keys. Use distinct outputs when rebuilding from these checked native inputs:

```sh
cd yoshino-assets
blender -b mature/broad-boughs-masses-bloom-final-editable.blend -t 2 --python-exit-code 7 -P motion/verify-motion-fail-fast-same-certificate.py -- bloom B03.YC1.YG1:F03:Y62.1 OPENING
blender -b mature/broad-boughs-masses-leaf-out-final-editable.blend -t 2 --python-exit-code 7 -P motion/author-62p6-bough-coupled-breeze.py -- BREEZE
blender -b mature/broad-boughs-masses-leaf-out-final-editable.blend -t 2 --python-exit-code 7 -P motion/author-62p6-actual-bough-autumn-release.py -- RELEASE
blender -b RELEASE.blend -t 2 --python-exit-code 7 -P motion/assemble-one-real-yoshino-autumn-color-to-shed-per-phase.py -- AUTUMN RELEASE.json
```

The six older dormant growth windows from synthetic 12.1–62.6 were independently interval-checked. The younger growth uses real material-station births, exact age-12.1 handoff, and sampled contact checks, not continuous proof. Bloom, breeze and autumn apply only to the stated editable local organ tracks, not all canopy, arbitrary wind, or every season and possible scene. Time values describe the authored model rather than empirical growth years or a real-time calendar.

## Exact early seasonal stage data
Open the matched `bloom.blend` and `leaf-out.blend` files in `yoshino-assets/early-season/{10.9,12.1,15.8}/`. Their exact same-age dormant wood is already present in `structural/older-structural/assets/`. The six early asset scenes preserve the same checked woody IDs and separate organically attached petals and leaves; prior early V4-only contact studies are not included as substitutes. These are early matched scenes and not a claim of universal intermediate season dynamics.
