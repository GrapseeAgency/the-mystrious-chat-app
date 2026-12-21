# Magnolia Orchard: original leaf station index

Look up a saved Orchard foliage point by its original **zero-based source index**. This is an independent, unevaluated 23,643-point mesh, not 23,643 visible leaves. It shares the exact pre-modifier specimen coordinate basis of the published [wood/habitat reference](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/062cd7c0e37093988d3f31113d06e0b57a6b8a92/assets/tree-birds/tree/reconstruction/studies/magnolia/orchard-year25-raw-wood-scaffold/Wood-Habitat-Composition/). The original parent is the specimen root (not any individual branch). The leaf carrier's saved object action only animates render and viewport visibility. The lookup reads the original float32 row and applies the existing common root matrix once to report its raw point for comparable reference coordinates. It emits no geometry, modifies no asset, and makes no frame claim.

The immutable address is the exact archive + Orchard scene + carrier + mesh + raw index. E.g., **5344** has form 10; the saved graph uses that index for a dedicated Year 25 donor route documented in the [original donor study](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/2b5d3e67b30f44366a1594b4580b281ced8e169e/assets/tree-birds/tree/reconstruction/studies/magnolia/orchard-rank5344-leaf-endpoints/). `Example-Raw-Index-5344.json` is one actual source lookup, not an evaluated leaf instance. `axis` is the unmodified three-component saved field, not a direction or a rotation encoding asserted by this recipe. The source has 23,596 distinct XYZ positions for 23,643 rows, so coordinate equality cannot stand in for source identity.

## What does not join

No per-point twig ID is stored in the carrier. The POINT `Parent knot` field is a scalar, not an object ID: against all 1,016 authored wood-axis `Parent knot` object properties, zero leaf rows match the original double-precision values. Forcing those wood values down to float32 yields twelve scalar equalities, with no authored relationship validating them; the tool does not use them for a join. The dedicated donor template name is not proof of the mounting twig. The live graph supplies its own `Bend with branch` position, `Turn on the petiole` rotation, Spring Span scale and original visibility; the Orchard collar follows. No raw station is claimed to touch the raw Year 25 scaffold or to identify any visible foliage, frames, branch, or leaf motion.

Use Python 3.11+, zstandard, and the [published station verifier](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/57284d50d7e779c05193db08b5ce321f374f8e87/assets/tree-birds/tree/reconstruction/studies/magnolia/orchard-cup-source-review/verify_orchard_station_ledger.py) on the Python import path:

```sh
python read_orchard_leaf_index.py ORIGINAL_R10.blend Orchard-Wood-Habitat.composition.json 5344
```
