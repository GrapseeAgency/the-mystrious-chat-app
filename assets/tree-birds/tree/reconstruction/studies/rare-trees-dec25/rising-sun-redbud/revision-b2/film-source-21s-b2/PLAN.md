# Accepted Redbud B2 — exact native 21-second lifecycle

Source, author and portable parts are already sealed. The exact B2 real f347
spring scout has been visually accepted. The complementary actual f470
cultivar-color witness is **the first finished film sample**, not a separate
throwaway render. Once visually accepted it stays sample 234 of the final film.

From the species revision-b2 directory, on a separately coordinated native slot:

    /usr/bin/python3 -I -B film-source-21s-b2/run_native_film.py evidence --blender "$PINNED_STOCK_BLENDER" --start 234 --count 1 --permit ROOT_GRANTED_REDBUD_B2_FILM_EVIDENCE_F470

Actual evidence output: film-21s-b2/frames/native-0234.png and its .json.
Review that real foliage/color image; no further spring redesign. If the root
accepts actual f470, seal its exact sanitized PNG SHA:

    /usr/bin/python3 -I -B film-source-21s-b2/accept_film_evidence.py --evidence-png-sha256 "$ACTUAL_F470_PNG_SHA" --permit ROOT_ACCEPTED_ACTUAL_REDBUD_B2_F470_FOLIAGE_FOR_FILM

Use the actual resulting ART-ACCEPTANCE.json SHA in all remaining operations.
One coordinated native chunk at most six sample indices; every source frame
is genuinely rendered. First range 0..5, then 6..11, etc, skipping already
verified 234 exactly. For example:

    /usr/bin/python3 -I -B film-source-21s-b2/run_native_film.py film --blender "$PINNED_STOCK_BLENDER" --start 0 --count 6 --acceptance-sha256 "$ACCEPTED_ART_SHA" --permit ROOT_GRANTED_REDBUD_B2_FILM_CHUNK

Exact 336 distinct native frames at 16 fps, f(i)=1+(671*i+167)//335, original
Blender source f1–672 and 24fps clock presented over 21 seconds. Native
actual CPU Cycles/OIDN 16spp, 360x640, same pinned 4.3.2 Blender executable,
2.5 GiB AS, two CPUs, no network and sole lock. One evidence frame budget
150s, other chunks wall <=70+40*count seconds, at most six. Keep successful
frames immutable; do not blindly retry or duplicate sample 234. Estimate
total elapsed serial render cost from actual native film samples.

Assemble only when all exact 336 sample PNGs and independent per-frame
receipts exist. Source hash, spring proof, actual accepted f470 frame, all
remaining acceptance links, native filtered IDAT/raster and CRC are checked.

    /usr/bin/python3 -I -B film-source-21s-b2/assemble_native_film.py --acceptance-sha256 "$ACCEPTED_ART_SHA" --permit ROOT_GRANTED_REDBUD_B2_FILM_ASSEMBLY

The result is one actual 21-second silent portrait H.264 BT.709 film,
with full decode and exact frame/duration verification. No interpolation,
slideshow, app change, synthetic motion, unrelated audio, publication or
native source modification. All permissions remain separate and explicit.
