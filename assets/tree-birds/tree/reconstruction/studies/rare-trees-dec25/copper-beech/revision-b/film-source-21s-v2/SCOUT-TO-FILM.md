# Crown Continuity B — actual scout gate to 21-second native film

No native operation is authorized by this document or by a CLI token alone.
It is a reproducible source recipe for explicit root-coordinated slots.

## First artist review, not a repeat of the V1 count audit

Open only the V2 scene saved in `revision-b/deliver`. Confirm all original
V1 masters remain exact. Native B author and each scout are separate actions.

**First actual scout:**
- Redbud f347 whole: compare with sparse real V1 frame. The low uneven
  spreading crown should be naturally fuller, with actual curved old-node
  flowering twigs visible as pink fasciae; no unconnected clusters or false
  oversized petals. The rooted plant must dominate the portrait.
- Copper beech f470 whole: compare with bare-looking V1 summer. Its adult
  crown must read as a dense softly irregular real purple/copper beech,
  with ordinary-size elliptic laminae and dimensional internal negative space.
  Garden depth and believable canopy must be visibly better in both.

If the decisive image fails, stop there. If accepted, take one complementary
scout per species: Redbud f470 for the reference apricot/gold/lime canopy;
Copper beech f132 for actual intermediate growth. A f3 nursery or f651 winter
scout is useful only if the root explicitly wants a third visual witness
before the 21-second film. The entire film subsequently renders the same
plant continuously, including seedling, youth, mature wood and all seasons.

Run from the corresponding `revision-b` directory. Use the actual author SHA
from its new immutable `deliver/*.author.json`. The signed stock executable
is the same as earlier reviewed native jobs.

```bash
/usr/bin/python3 -I -B src/bounded_native_entry.py beauty \
  --blender "$PINNED_STOCK_BLENDER" --sha256 "$ACTUAL_V2_SHA" \
  --frame 347 --shot whole \
  --permit ROOT_GRANTED_RARE_TREE_CROWN_B_AUTHOR_OR_ONE_BEAUTY
```

For Copper substitute 470, and for the separately granted complementary
scouts 470 (Redbud) / 132 (Copper). No other frame is implicitly authorized.
Each render uses native 360x640 CPU Cycles OIDN at 16spp, with the two-CPU
2.5GiB guard. Review the actual sanitized image; do not infer visual
acceptance from botanical counts or timings.

## Exact image acceptance is required before first sample

The following command only writes the review gate for root's actual
approval. It validates real scout artifacts and native author receipt,
then binds their SHA-256 hashes and the exact new scene. Do not create
this receipt on the basis of mere completion or without image approval.

```bash
# Redbud, after root reviews both actual native images:
/usr/bin/python3 -I -B film-source-21s-v2/accept_art.py \
  --scene-sha256 "$ACTUAL_V2_SHA" --scout-frame 347 --scout-frame 470 \
  --permit ROOT_CONFIRMED_ACTUAL_CROWN_B_SCOUT_PIXELS_FOR_FILM
# Copper beech: --scout-frame 470 --scout-frame 132
```
Include --scout-frame 3 or 651 only if those native images really exist and
were accepted. Preserve the original receipt, and record its SHA in
`ACCEPTED_ART_SHA`. The source scripts verify the exact original B
source manifest and all its member pins independently.

## Native film

336 distinct native samples span original authored source f1–f672;
the source clock's 28 seconds are presented as a 21-second 16fps film.
The deterministic mapping is f(i)=1+(671*i+167)//335, i=0...335:
a two-frame step with one three-frame step, not frame interpolation.
Native CPU Cycles at the same 360x640, 16spp settings. The first reviewed
film batch should contain two actual samples. Schedule one to four
per coordinated slot, not a blind repeated queue. Retain strict existing
2.5 GiB process address bound, 2 CPUs, no network, nonblocking serial
flock, 80+65*count second wall cap, and at least 1GiB disk reserve.

```bash
/usr/bin/python3 -I -B film-source-21s-v2/run_native_film.py \
  --blender "$PINNED_STOCK_BLENDER" \
  --acceptance-sha256 "$ACCEPTED_ART_SHA" --start 0 --count 2 \
  --permit ROOT_SEPARATELY_GRANTED_CROWN_B_21S_NATIVE_FILM_CHUNK
```

Remaining samples 2..335 are fresh, not retried or substituted; adjust
small group length from actual observed memory/time. An incomplete run
does not authorize repairing or rerendering earlier samples automatically.
All original native sources and earlier V1 receipts stay unchanged.

The film source uses the exact privately saved art-reviewed author scene
on managed cloud. It emits only pixel-sanitized PNGs and receipts; private
machine-local FileSelectParams in the original source, if any, are not
published. The exact neutral portable V2 publication derivative can later
be associated through its separate full decoded-byte/metadata-only
equivalence receipt, without pretending the private hash is the public
compressed file hash.

After all 336 exact native PNGs and per-frame receipts are present:

```bash
/usr/bin/python3 -I -B film-source-21s-v2/assemble_native_film.py \
 --acceptance-sha256 "$ACCEPTED_ART_SHA" \
 --permit ROOT_SEPARATELY_GRANTED_CROWN_B_21S_FILM_ASSEMBLY
```

The offline assembler checks every unique source frame, acceptance and
image/IDAT/raster hash before H.264 BT.709 silent 16fps encode. Validate
the actual fully decoded result, exact 336 frames and 21s duration.
No publication, app integration, invented intermediate frames or audio.

**Exact source film pin:** `6f460220dfb35af3b194b54d319beda590240edda926e6fcdefa2f52ca2a3334`.
Guarded runner, acceptance and assembler hashes are provided in the
root handoff. Native timing comes from inspected actual B stills/first
batch rather than the earlier sparse V1 render or native readback.
