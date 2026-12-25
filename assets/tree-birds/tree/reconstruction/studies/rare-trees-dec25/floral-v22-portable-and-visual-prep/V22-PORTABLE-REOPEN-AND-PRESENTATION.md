# V2.2 exact portable preservation and actual anatomy review

**Source-only preparation, not a claimed authored/reopened V2.2 scene or rendered new preview.** The root/bark/soil V2.2 sources are already sealed separately. Preserve both V2.1 masters, their independent receipts and native scout evidence. Do not launch anything or acquire the native lane here.

## Exact portable preservation after real author success

Per species, the guarded V2.2 author must first produce an actual editable `.blend`, native source and guard receipts. Expected names: `Camellia-Japonica-Winter-Rose-v2.2-Root-Bark.blend` or `Rhododendron-Arboreum-Crimson-Corymb-v2.2-Root-Bark.blend`, each in the species `native-v22-root-bark` directory. Original guard SHA `e2c80b1cddbd5fc0e249167e8a36e55453a08bf6bb3ff4663e07008670c098a2`; stock binary unchanged. Review actual author receipt and hashes; no unknown/native output SHA is invented. The following commands are preparation for the authorized next stage, not execution grants.

1. Supply actual verified native author `.blend`, source-receipt and guard-receipt SHA values to pure `package_v22_native.py`, using the species workspace `$P`, species slug `$S` and this prep source directory `$D`.

```bash
python3 -I -B "$D/package_v22_native.py" --species "$S" --workspace "$P" \
  --actual-author-sha "$AUTHORED_SHA" --author-receipt-sha "$AUTHOR_RECEIPT_SHA" \
  --author-guard-receipt-sha "$AUTHOR_GUARD_RECEIPT_SHA"
```

This validates actual successful author under the unchanged supervisor/source pins; performs strict exact `FileSelectParams.dir` factory UI-only neutralization; preserves original native source; checks decompressed equality outside that verified field; creates ordered raw source parts ≤6MiB in `native-v22-root-bark-clean-parts` and full local byte + decoded reassembly. Keep original unclean master and logs private; publish only safe exact manifests, neutralization/author/guard receipts and immutable parts to main. No direct whole `.blend` blob claim. Never delete original, ignored files or any historical version.

2. Download each exact published part from GitHub main, plus its parts manifest, into fresh disjoint `$DOWNLOAD_PARTS`. Use the actual manifest and clean master SHA printed by the packer.

```bash
python3 -I -B "$D/reassemble_v22_native.py" --parts-dir "$DOWNLOAD_PARTS" \
  --parts-manifest-sha "$PARTS_MANIFEST_SHA" --clean-sha "$CLEAN_SHA" \
  --output-dir "$P/native-v22-root-bark-readback"
```

This verifies all ordered bytes and full reassembled decoded Zstandard payload; no native execution, uploads or source edits. The exact restored basename and reassembly receipt are the input to independently granted native reopen. No lossless compression shortcut, no LFS-pointer-only proof, no merging mismatched source parts.

3. After real readback and separate sole reopen lane grant, exact V2.2 source guard uses original 150s/2 CPU/6GiB AS/2800MiB RSS/4.5GiB host floor, 96MiB file cap, 21 network-denial syscall rules and three socket denial proofs. No author/save/render included. `$E` is the sealed V2.2 engine directory.

```bash
flock -n /tmp/anuxeve-native.lock /usr/bin/python3 -I -B "$E/guard_native_author.py" \
 --permit ROOT_COORDINATED_FLORAL_V22_ROOT_BARK_NATIVE_ONLY --mode reopen --species "$S" \
 --input "$P/native-v22-root-bark-readback/$EXACT_BLEND_BASENAME" --sha256 "$CLEAN_SHA" \
 --output "$P/native-v22-root-bark-clean-reopen" --state "$P/native-v22-root-bark-clean-reopen-state"
```

This independent verifier checks actual complete canonical graph Text, native topology, shape states, true petal morph, exact source terrain grid, native root ray/soil clearance and buried distal surfaces, bark age keyframes, evergreen progression and corrected Camellia winter unfolding/closed-bud cohorts. A successful reopened receipt is required for the next stage; no retry or loosening caps after any failure.

## Focused actual native visual review — Camellia first

Do not spend compute on more broad stylized film frames before the essential close-ups. The existing V2.1 root image revealed overly pale, pointed spikes even though connectivity checks passed. V2.2 must be visually judged at direct anatomical scale. All views use real same native source and stock Blender CPU Cycles 24spp OIDN at 360×640, preserve exact meshes, material shading, lighting, grass/soil/litter, roots and age state; only a temporary camera and render settings. No props or fake screenshot. Each option is exactly one separate native frame.

| Priority | Shot | Camellia source frame | Rhododendron source frame | Actual point to inspect |
| ---: | --- | ---: | ---: | --- |
| 1 | `root-contact` | 365 | 365 | Low broad irregular flared tree base, root shoulders entering varying soil with no pointed exposed terminal tips; natural bark patching, actual grounded contact and grass untouched. Closer than previous root+union plate. |
| 2 | `branch-collar` | 365 | 365 | Attached lower primary branch ridge, gradual trunk/bark tissue and age relief, no disconnected torus/rounded socket. |
| 3 | `root-union` | 365 | 365 | Actual rooted trunk and lower primary union together, credible proportion and texture context. |
| 4 | `birth-1`, `birth-85`, `birth-180` | 1, 85, 180 | 1, 85, 180 | Genuine individual camera inspections of rooted seedling to growing scaffold; true world wood bounds and native material age recorded, not whole-tree scale or hidden future roots. |
| 5 | `flower-branch` | 390 | 407 | Physically neighboring flowers on common living woody secondary support, attached individual leaves, real bloom anatomy and natural branch taper rather than a stylized crown silhouette. |
| 6 | `portrait` | 390 | 407 | Original fixed-root optical context only after close-ups acceptable. |

The root-contact camera derives native shape-key root identities, actual evaluated subdivided woody skin, real changing terrain ray contacts and scene raycast occlusion. Require multiple visible root shoulders and actual soil-contact witnesses; branch-collar/root-union need visible native lower branch union witness. The existing root-contact geometry, not the lens, determines whether the artistic change worked. Each close-up is viewed directly at native resolution after genuine render; do not claim realism from numeric receipt alone.

4. Only after actual source reassembly/readback and independent succeeded native reopen, create a separate single-species, single-shot guard source using `bind_v22_scout_guard.py` and exact actual inputs. This binder writes source and exact shot binding only; it never renders or launches jobs. `$SHOT` first `root-contact`; `$Q` is exact clean readback `.blend`; `$G` is a fresh source directory directly in the rare-tree workspace. Actual readback and reopen receipt SHAs are required. The resulting guard pins exact approved clean master, successful reopen+guard receipt, original source guard and exact renderer. It has no other species or shot CLI acceptance. The unchanged previous bounded `run` function is byte-identical, original caps (420s, 24spp, CPU OIDN etc.) retained.

```bash
python3 -I -B "$D/bind_v22_scout_guard.py" --species "$S" --shot "$SHOT" --clean "$Q" --clean-sha "$CLEAN_SHA" \
 --readback-receipt "$P/native-v22-root-bark-readback/reassembly-readback-receipt.json" --readback-receipt-sha "$READBACK_RECEIPT_SHA" \
 --reopen-receipt "$P/native-v22-root-bark-clean-reopen/native-reopen-receipt.json" --reopen-sha "$REOPEN_SHA" \
 --reopen-guard-sha "$REOPEN_GUARD_SHA" --output-dir "$G"
```

Preserve the generated guard source and exact binding before review. Root reviews the exact guard and grants **one** native slot separately; then same original locked guard invocation with `--permit` and `--frames` from binding, `--species "$S" --mode scout --input "$Q" --reopen-receipt "$REOPEN_RECEIPT" --reopen-sha256 "$REOPEN_SHA" --output "$FRESH_SHOT_OUTPUT" --state "$FRESH_SHOT_STATE" --camera "$SHOT"`. Do not render another shot or retry without separate grant. After genuine success only, `seal_v22_scout.py` uses exact generated binding SHA and successful frame/guard receipts, produces a metadata-only safe PNG preserving byte-identical IDAT/filter pixel payload. Keep original raw native PNG/private log and all original scenes.

No native job, APK, film, app integration, or photorealistic acceptance is claimed by this preparation. All hashes of future actual artifacts remain to be derived from actual successful work, not guessed.
