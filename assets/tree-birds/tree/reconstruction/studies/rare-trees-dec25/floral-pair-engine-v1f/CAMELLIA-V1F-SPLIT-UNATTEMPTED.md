# Winter Rose V1f — unattempted remaining native jobs

The original Camellia clean source, identical stock Blender runtime, render entry, camera, 24 samples, and 360×640 portrait timeline remain fixed. Legacy chunks00–36 have valid independent six-frame receipts (222 actual native frames). Logical chunk37 stopped on its existing 420-second cap. Five raw PNG files remain structurally valid; the complete marker, native-complete receipt and successful guard receipt are absent. The sixth PNG f455 is absent. The failed attempt is **not** a complete chunk and none of its five files has been promoted as a certified complete native frame. Original files and private log remain unchanged; the separate census contains only safe hashes and dimensions.

`render_native.py` already accepts one to six distinct source frame IDs, so a future unattempted section can be produced with shorter three-frame jobs without changing the scene or render semantics. The additive guard has the exact unchanged native supervisor body, pre/post source/reopen/scout hash gates, 2 CPUs, 6 GiB AS, 2,800 MiB RSS, 4,608 MiB host floor, 96 MiB/file, 420 s wall, and existing network denial. Half aggregate is narrowed to 60 MiB so a paired logical chunk cannot exceed the original 120 MiB. Smaller native jobs may still fail; never retry a failure or alter caps. Native job outputs are actual renders at their explicit timeline positions, not a claim of pixel identity with a hypothetical six-frame job.

Only new logical chunks 38–59 are accepted, each A then B, three frames each. Their exact f457–719 odd source sequence adds 132 native samples if all succeed. Chunk37 remains explicitly refused, including f445–455. No generated filler, substitutions, held-frame duplication, interpolation, edited geometry, or promotion of partial receipts. Even with all unattempted frames completed, the maximum certified total is 354/360; the user must not be told the full lifecycle film is finished until the six held positions are separately resolved with actual proof.

## Coordinated run only, after review and exact lane grant

Use fresh `native-v1f-film-split/{native,states,safe,archives}` paths, leaving all original legacy paths and failed37 untouched. For example, `chunk-38-a` is f457,459,461; `chunk-38-b` is f463,465,467. The old six-frame guard, sealer, assembler and receipts remain intact. No launch was performed in preparing this plan.

```sh
D="${STUDY_WORKSPACE:?set exact restored study workspace}/floral-pair-engine-v1f"
P="$STUDY_WORKSPACE/camellia-japonica"
R="$P/native-v1f-film-split"
mkdir -p "$R"/{native,states,safe,archives}
N=38; H=0; NAME=chunk-38-a
/usr/bin/python3 -I -B "$D/guard_camellia_film_v1f_split.py" \
 --permit ROOT_COORDINATED_FLORAL_V1F_CAMELLIA_UNATTEMPTED_THREE_FRAME_ONLY \
 --species camellia-japonica --mode film_split --chunk "$N" --half "$H" --camera portrait \
 --input "$P/native-v1f-clean/Camellia-Japonica-Winter-Rose-v1f.blend" \
 --reopen-receipt "$P/native-v1f-clean-reopen-fix/native-reopen-receipt.json" \
 --reopen-sha256 1f73c3796f87a34d8602e13777fa96d18d5002cd9f48cd615779af4e6c29b4a4 \
 --scout-receipt "$P/native-v1f-scout-early-peak/complete.json" \
 --scout-guard-receipt "$P/native-v1f-scout-early-peak-state/render-guard-receipt.json" \
 --output "$R/native/$NAME" --state "$R/states/$NAME"
# Only after successful actual completion, seal and send archive SHA for GitHub save:
/usr/bin/python3 -I -B "$D/seal_camellia_film_half.py" --chunk "$N" --half "$H" \
 --native "$R/native/$NAME" --state "$R/states/$NAME" \
 --output "$R/safe/$NAME" --archive "$R/archives/$NAME.zip"
```

Each individual genuine native-complete and guard receipt is retained, not combined to masquerade as the old six-frame schema. The lossless metadata-safe half archive contains three original rendered PNG pixel streams and its own three receipts. An explicit SHA-pin restore script validates each member and does not invoke Blender. After each successful half the mixed coverage verifier may audit old and new receipts and calculate exact missing source IDs; it cannot assemble a full film while held chunk37 is excluded. A later separately reviewed full assembler can consume the true ordered frame union of independent six-/three-frame receipts only after every source position has its genuine proof. The original assembler is intentionally not changed to permit gaps.
