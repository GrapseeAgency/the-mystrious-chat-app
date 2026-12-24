# Accepted Copper Beech B2 — native 21-second lifecycle

Root directly accepted actual f470 on this exact compact source as a
credible stylized copper-purple beech (not photoreal). No more crown
edits are part of this film.

The actual f470 scout is **already** sample 234, not a slideshow or
another render. The final native frame mapping is
f(i) = 1 + floor((671*i+167)/335), i=0..335:
336 distinct genuine native frames, source f1..672 across the authored
24fps clock, delivered at 16fps for 21 seconds. Index234 = source f470.

## Why this particular scout is reusable

Identical compact scene SHA 088c94255c441d4d52ece252ae30002aad4af42e3f09fe3beefe7e365925f893.
Identical stock Blender 4.3.2, whole portrait camera, source frame470,
360x640 RGB, CPU Cycles OIDN 16 samples. Renderer uses precisely the three
native setting override statements from the pinned original actual
scout, not any different denoise default, optical pose or render setup.
Independent critical-only RGB parser validated exact actual scout PNG
and raw native IDAT/raster; no remaining ancillary content. The copied
final native sample and its explicit reuse/acceptance receipt have been
staged without re-rendering. Original actual source receipt is retained.

Exact actual accepted native PNG SHA:
809fa29880fd41a8c396d3146e761eed25cdc866644dfe58883719b60e694d49

Exact movie acceptance SHA:
d420eb6baf53b2d6d0d3830c7caae24f3d9d42afff728b9a7dddade0f6fe901f

## Remaining actual native frames

From revision-b2, only on a separately coordinated lane:

    /usr/bin/python3 -I -B film-source-21s-b2/run_native_film.py       --blender /workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender       --start 0 --count 6       --acceptance-sha256 d420eb6baf53b2d6d0d3830c7caae24f3d9d42afff728b9a7dddade0f6fe901f       --permit ROOT_GRANTED_COPPER_B2_FILM_CHUNK

Each distinct approved native chunk takes 1–6 fresh indices with the
same exact 2.5GiB AS, two CPU, offline seccomp, nonblocking sole lock,
and 70+40*count wall seconds. No automatic retries. Complete ranges
0..233 and 235..335; never rerender 234. Real source poses only, no frame
interpolation. Each raw render lives in private per-operation scratch;
the exact actual PNG IDAT is preserved while all ancillary data,
including text/EXIF, is stripped. The final safe PNG is strict 360x640
8-bit RGB; CRC, filtered raster and receipt validated independently.
Preserve completed actual samples and proof incrementally.

After all 336 verified sample pairs are present:

    /usr/bin/python3 -I -B film-source-21s-b2/assemble_native_film.py       --acceptance-sha256 d420eb6baf53b2d6d0d3830c7caae24f3d9d42afff728b9a7dddade0f6fe901f       --permit ROOT_GRANTED_COPPER_B2_FILM_ASSEMBLY

Only actual 21s H.264 BT.709 silent portrait with complete decode, frame
and duration checks counts as the finished film. No app/device change
or publication is performed by this source. Each native operation
requires separate root coordination.
