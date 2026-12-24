# Native film v1 — source-only, no render launched

One native frame is one actual Cycles evaluation of the exact clean public
derivative, not a synthesized image or an archival still. The scene runs
at 24 fps through f1–f672; 448 distinct native samples at 16 fps preserve
the entire 28 s authored interval. Sample i uses frame 1+(3*i+1)//2.

1. First obtain a successful stock stratified-v2 native readback of this
   exact scene, and separately review actual spring and foliage beauty
   pixels. Record the source hash and actual timing and memory. This plan
   cannot establish artistic approval.
2. Under a separate root-granted slot, run at most four exact samples:
   ```sh
   /usr/bin/python3 -I -B film-source-v1/run_native_film.py \
     --blender /absolute/pinned/stock/blender \
     --inspect-receipt-sha256 EXACT_INSPECT_RECEIPT_SHA256 \
     --start 0 --count 4 \
     --permit ROOT_SEPARATELY_GRANTED_RARE_TREE_NATIVE_FILM_CHUNK
   ```
   The existing hard 2.5 GiB address limit, two-CPU affinity, offline
   seccomp and single serial lock are retained. Each operation is
   limited to 80+65*count seconds; 16 native samples per render, no GPU.
   After actual timing, schedule remaining untouched indices in approved
   small batches. Never rerun existing frames or silently skip a failed
   shard. Worst PNG storage ≤448 MiB per species, plus MP4 and receipts.
3. Every sample is an exact native 360x640 RGB PNG with author-time
   metadata removed in scratch. Only critical chunks are preserved;
   exact filtered IDAT and raster SHA are recorded with the actual
   Blender source frame, source scene, and sanitized PNG hash.
4. Complete assembly only after every index is actually present. Bind
   the entire pinned source of the assembler and the sample receipts:
   ```sh
   /usr/bin/python3 -I -B film-source-v1/assemble_native_film.py \
     --permit ROOT_SEPARATELY_GRANTED_RARE_TREE_NATIVE_FILM_ASSEMBLY
   ```
   The assembler checks all 448 identities, PNG checksums and raster
   agreement independently before encoding H.264 16 fps BT.709 without
   sound, interpolated images, subtitles or chapters; it rejects
   unexpected descriptive metadata and decodes the entire final film.
   The authorization strings do not themselves grant permission.
   No automatic dispatch, Git write, app/device change, or publication.

Do not project a full-film wall time from the earlier 2–3 second native
readback. Rendering is different work. Estimate total serial cost using
actual beauty frame and first small chunk receipts.
