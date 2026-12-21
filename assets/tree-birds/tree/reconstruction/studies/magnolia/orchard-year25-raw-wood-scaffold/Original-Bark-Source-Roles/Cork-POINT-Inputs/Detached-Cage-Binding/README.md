# Magnolia Orchard: bind original cork inputs to the exact adult cage

The default tool is **read-only**. It proves that the [published original cork POINT sidecar](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/d59c0d2ea4d8e5686dfa26e234a11bf8ffe8e7a6/assets/tree-birds/tree/reconstruction/studies/magnolia/orchard-year25-raw-wood-scaffold/Original-Bark-Source-Roles/Cork-POINT-Inputs/) has a unique source row on every wood mesh in the pinned detached adult candidate. It does not publish the held candidate, edit an original archive, create materials, or render.

The binding uses the original integer owner ID, original wood object/Mesh/Key/parent provenance, actual parent pointer, and exact original Float32 XYZ, corner order and polygon-offset digests. It does not use Blender datablock names or scene/collection enumeration order to pick meshes. Shared mesh IDs, ambiguous owners, a different input file, mesh reordering, or an existing cork field fail closed. The sidecar's per-owner channel hashes and original cage-row join are independently verified before reading the detached candidate.

The recorded static proof covers **1,025 owners, 63,777 vertices and 446,439 original component values**. It says the three column intervals are attachable to those exact mesh vertices. It does not say they are already on the meshes, nor that any native shader result was reproduced.

```sh
python bind_orchard_year25_cork.py EXACT_DETACHED_CANDIDATE.blend \
  Orchard-Year25-Raw-Wood.provenance.json \
  Orchard-Year25-Original-Cork-POINT.provenance.json Orchard-Year25-Original-Cork-POINT.bin.gz
```

Use the [published SDNA verifier](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/57284d50d7e779c05193db08b5ce321f374f8e87/assets/tree-birds/tree/reconstruction/studies/magnolia/orchard-cup-source-review/verify_orchard_station_ledger.py) on the Python import path with zstandard available. Only the exact pinned detached candidate is accepted; it remains held and is not included. The optional `--apply-in-memory` branch is for an independently authorized future Blender 4.3.2 session with that exact detached candidate **already open**, the same Python dependencies, and all four input paths. It adds only the three original POINT attributes, verifies each assigned float32 buffer, and removes inserted fields on failure. It has no load, save, renderer or material code. This optional branch has not been run; it is not part of the static evidence.

Original material node graphs, evaluated `Velvet crease` and Forkline fields, Imprint data, and a matching original render remain separate dependencies.
