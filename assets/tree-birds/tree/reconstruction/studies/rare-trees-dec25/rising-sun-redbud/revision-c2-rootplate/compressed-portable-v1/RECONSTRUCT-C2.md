# Exact C2 native Blender reconstruction

Five ordered raw byte ranges preserve one exact 29,760,102-byte stock Blender-format seekable ZSTD `.blend`. They are not five editable scenes, a ZIP or a new render. The original C2 native author completed on stock Blender 4.3.2; the neutral compact variant has verified full byte identity to the neutral decoded stream, but its native stock reopen is still pending.

From `revision-c2-rootplate`, with Python and `zstandard` 0.25.0 available:

```sh
python3 -B proof/split_exact_c2.py verify
mkdir -p "$HOME/Redbud-C2-Reconstructed"
python3 -B proof/split_exact_c2.py reconstruct --output "$HOME/Redbud-C2-Reconstructed/Rising-Sun-Redbud-Cambial-Rootplate-C2.portable.blend"
sha256sum "$HOME/Redbud-C2-Reconstructed/Rising-Sun-Redbud-Cambial-Rootplate-C2.portable.blend"
```

Expected compact SHA-256 `85c5493747c46a8d25e226f472c817892035e353c48eeb784b631b7b39f7ab21`, **29,760,102 bytes**. Expected complete decoded neutral SHA `1635d6f53bfe5959e70c788e096673175401cdc9ba437880874a4ce2127a5f3f`, **62,547,386 bytes**. Each exact raw part is at most 6 MiB and the split verifier checks exact order/offset/hash, packed reassembly and native seekable decoded equality. Use a new isolated output, never an existing source/part file. Do not open the part files directly. No direct complete `.blend` publication claim.

The original author report is intentionally preserved byte-for-byte. Its `runtimeSeconds` field is invalid due to a top-level source variable shadow; the independent native guard's measured actual elapsed wall time is 114.302 seconds. See `proof/C2-AUTHOR-RUNTIME-RECEIPT-NOTE.json`.
