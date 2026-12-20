# Maple R10 · Where the Toes Hold

A separate editable continuation of the published R9 Maple. Summer and autumn
white-eye toes and claws now follow the pre-existing live bark through their
full authored standing intervals. No new bird, flight, tree, release, or app
integration is included. Keep R9 immutable.

## Native reproduction

Use stock Blender 4.3.2 in background mode with scripts disabled except the
named author/auditor, the exact Maple R9 master from
`85df5b96c36e0072167e2ac1609f196f45cdef91` (SHA-256
`858adeffb63c18721584be1f9569d7d6adbe0cea0ec96d7b89852c14d6d71406`),
and the original `fit_whiteeye_grip.py` from `9fba465b6d8e267e04595a1768ffabfaa06f926d`.
The latter verifies as Git blob `4fe8b82a1d05a73c005fd5a5c6dc105a0c36a816`.

```sh
blender -b --factory-startup --disable-autoexec R9.blend -t 1 --python-exit-code 17 \
  --python author_grip_r10.py -- R9.blend fit_whiteeye_grip.py R10.blend native-author.json
blender -b --factory-startup --disable-autoexec R9.blend -t 1 --python-exit-code 17 \
  --python audit_grip_r10.py -- baseline fit_whiteeye_grip.py unused |
  sed -n 's/^MAPLE_R10_AUDIT //p' > native-baseline.json
blender -b --factory-startup --disable-autoexec R10.blend -t 1 --python-exit-code 17 \
  --python audit_grip_r10.py -- candidate fit_whiteeye_grip.py native-baseline.json native-author.json |
  sed -n 's/^MAPLE_R10_AUDIT //p' > native-reopen.json
```

Capture pipeline exit status and require populated receipts. In the authoring
stage, a temporary scene references, rather than duplicates, the actual
original animated wood, seats, lattice, geometry-node object input, and toe
objects. It is discarded before saving; the original file is never a save
target. The old digit/claw meshes remain editable in the R10 file. The full
active spans are measured at every integer and half frame: summer 2874–2922
and autumn 2950–2997, with four off-season boundary checks.

A compressed master can be losslessly reblocked with the existing R9
`archive_wide.py` and `validate_portable.py` tools before its fresh reopen
if ordinary Git requires it. This asset is not a verdict on artistic
naturalism or end-to-end app/device readiness.
