# Maple R11 · Light at the Lateral

An additive local continuation of the exact [published Maple R10](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/c18a4c6a02b887535bb15e695cc252eaa9f68a58/assets/tree-birds/tree/reconstruction/r10/maple/Master).
This is **not** a real Profile export, a newly published R11 asset, or full visual sign-off.

The 492 actual meshes in `17 | Laterals in the light` used the same authored
Cortex shader as the tree's original wood, but lacked its geometry fields for
birth and attachment light. The native proof measured the original radial
topology and parent mapping rather than substituting a proxy tree or a tint.
Maple's technical naturalism cue is that a slender lateral's fresh cortex
ages into its existing wood lineage instead of inheriting the shader's
numeric-zero fallback. Its parent's authored light cue is sampled once at
the actual attachment ring, not inferred from the season or a real sun.

The author:
- proves the original +100 authored frame coordinate convention independently
  at both ends of all 2,889 donor profiles, and uses each lateral's existing
  extension/tip clocks, not a new schedule;
- transfers the existing normalized base-to-tip donor age profile and
  attachment ring light from the exact linked parent;
- adds exactly two point floats to each uniquely owned lateral mesh (984
  fields / 94,464 individual point values); does not change its position,
  edges, surface, shape keys, existing animation, attachments, or visibility;
- preserves the exact existing 157-node Cortex graph and its action lane,
  including the late hold in the recorded Calendar of the shoot;
- compares six genuinely visible authored laterals before and after at
  twelve whole/subframe witnesses through their original Lattice and crown
  modifiers. Old birth/light are absent; new point values survive, with
  identical geometry, transform and visibility fingerprints.

## Reproduce from the exact source

Use stock Blender 4.3.2. The original R10 file digest is
`6f0cb704f9a9e36c4ec14cfac36fa57bee022b578bcfd5ada8077f1d9c0304c3`.
The dependency closure helper is the [immutable R10 source](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/4a7cc18dbb4a63c6a539048d6a8fbfc94660dda1/assets/tree-birds/tree/reconstruction/r10/maple/Source/author_grip_r10.py),
Git blob `9369a1440d7557cee7c247f83bd813a1f8c87582`. Keep it alongside your
local copy as `author_grip_r10.py`; this exact helper is pin-checked on import.

```sh
python3 -m unittest -v test_maple_r11_ring_codec
blender -b --factory-startup --disable-autoexec R10.blend -t 1 --python-exit-code 17 \
  --python maple_r11_lateral_cortex.py -- author_grip_r10.py author-receipt.json R11-new.blend
blender -b --factory-startup --disable-autoexec R11-new.blend -t 1 --python-exit-code 17 \
  --python reopen_maple_r11_lateral_cortex.py -- author-receipt.json author_grip_r10.py reopen-receipt.json
```

Only the nominated new native file and receipts are written. The author will
not replace R10, an existing output, or bypass an unknown topology/clock.
The follow-up verifier checks the cold native mesh point values and exact
12 original frame witnesses, not a mobile performance or image benchmark.
See `PROFILE-REAL-CONTRACT.md` for the actual current native UI and why this
source work is purposefully not a runtime export.
