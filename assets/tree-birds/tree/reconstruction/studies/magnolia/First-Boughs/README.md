# Magnolia Orchard: First Boughs, frame 3770

**A native geometry proof, not a render or an editable standalone tree.**

The original trunk meets its original Meadow ground, with 226 measured evaluated
edge-to-triangle crossings. The three original child boughs meet the original
trunk at 37 (trunk-0), 32 (trunk-lateBasal) and 38 (trunk-lateSkirtLeft)
evaluated edge crossings. The latter extends about 1.64 m horizontally from its
native heel. Emitted mesh counts are counts of parts, not whole leaves or blooms,
and do not prove their attachment to a particular branch.

The JSON is a public-safe projection of the actual Blender 4.3.2 run; it omits
runtime paths and the unneeded prototype list. The Python source contains the
same geometry-first check with prior pose inputs and camera orientation embedded,
removing private diagnostic files. This derivative passed a syntax check but has
not performed a second Blender run. JSON hashes identify the original observed
script and log, not the portable derivative.

## Reproduce read-only

Use the pinned R10 native source and the same signed Blender 4.3.2 executable.
The checker stops if either SHA differs.

    blender -b --factory-startup --disable-autoexec /path/to/Magnolia-R10.blend -t 2 --python-exit-code 17 --python verify_first_boughs.py

This selects only f3770 in memory: no saves, mesh copies or rendering. The
expected result includes an observed report followed by exit 17, because the
original render settings differ and the compact estimate exceeded the cap.
An earlier exit that lacks the report is a failure, not verification.

## Separate visual route (not performed)

The exact f3770 viewport closure includes 155 prototype meshes and 2,665 live
organ parts. Its measured-inventory model projects 148,211,804 bytes, above the
110,100,480-byte cap. All four named wood axes also have different authored
viewport and render subdivision levels. A viewport bake is not an exact render.

The strongest focal detail is the low trunk-lateSkirtLeft junction near z=1.91 m.
The authentic option is a single untouched-original render-evaluation pass at
f3770 with original geometry nodes, render-level subdivisions, material textures,
terrain, lighting and surrounding context preserved. Compare this branch with the
trunk in one close view. If a separate camera is necessary, identify it as a new
camera, not the original Orchard camera. A render border can reduce sampled
pixels but not the required evaluated scene; dropping background or out-of-frame
plant geometry would not certify light or appearance parity. Never save the master.
No full or isolated render has been benchmarked on f3770. This route requires
separate host resource admission and approval. No cropped or finished image is
represented here.
