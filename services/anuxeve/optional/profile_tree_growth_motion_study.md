# Synthetic whole-tree motion study

A real server model can establish **what grew and what detached**, but a one-day model step is not an animation frame. This study gives artists a single reproducible juvenile trajectory, not an image or permission to render anyone’s profile. Nothing mounts in the app, changes the historical v1/v2 outputs, enables a service, or stores new personal information.

## What is source, what is presentation?

The Go exporter is a `_test.go` file, absent from the service executable. It accepts no account, database, seed parameter, recorded events, socket, HTTP input or frame import. Its only input is a fixed invented calendar and schedule. It advances the original v1 woody reducer and private v3 leaf reducer over 156 days. Only an allowlisted geometric representation leaves the test. It contains no personal timestamps, audience grants, user IDs, text, Story or friendship objects, care status, receipt counters, or release **reasons**. The sampler additionally requires the SHA-256 of that single approved fictional fixture. Never splice this fixture into a real user’s scene.

Daily array index `i` means `firstDay + i`. Branch `metres[i]` is projected length, base radius and tip radius in **metres**, in that order. Rest coordinates use right-handed glTF Y-up, root collar at the origin. Each child’s `parentAlong` is a fraction of its parent’s current length; `localDirection` points up the new shoot in its parent’s basis. Compose the shortest rotation taking local +Y to that direction with the parent's orientation. Wood ID, parent, bearing, and attachment do not change when wood elongates or thickens. A new leaf on an old node receives a new ID.

Leaf `areaPigmentCurlQ[i]` is **three normalized source cues**: modeled area (0–64), pigmentation (0–100) and curl (0–100). Its `mount.along` and `mount.azimuthRad` refer to the leaf’s own supporting shoot. The actual rotated lateral bearing, including site/jitter, matters; the parent's phyllotaxis alone is not sufficient. The file provides **no measured blade length, petiole length, wind, species mechanics or biologically calibrated time**. Do not treat normalized area as metres or curl as an angle. The artist chooses blade geometry and local bend response. If scaling a flat reference blade isotropically, its area scales with the *square* of the scale, not linearly.

The Node sampler interpolates the daily scalar measurements with a shape-preserving cubic: no overshoot, no drift on plateaus, nonzero velocity through a steadily growing interior knot. Every sample gives both source-interpolated dimensions and a separate `entryGain`. A nonroot shoot's first actual source size is 7.5 mm; displaying that as an instantaneous jump is an art discontinuity. New wood and blades in the study therefore start at zero displayed size **only after they are known to exist**, then ease in over half a changing model day. If the entire source geometry remains unchanged, even a pending reveal freezes. This reveal is a presentation choice, **not** an additional model observation. All warm, unobserved hold intervals in this specific fixture retain their actual frozen geometry. The already present seedling is not faded in at the initial frame.

A scene can be sampled at any fractional day in [0,156]. In a leaf pose, `centerlineMountM` follows the fraction on the actual current stem. The additional `taperedSurfaceMountM` places a suggested petiole pivot on a **round, linearly tapered visual surface**; it is not surveyed bark. The `releases` command gives only explicit per-cohort model receipts in `(after, through]`, with stable event ID and last-mounted pose at the current branch transform. The blade retains its physical display area until separation and is absent from the attached set **at** that day. A new cohort never borrows it. Re-querying an interval repeats its same event IDs; deduplicate when scrubbing. No missing identifier, denied/expired authorization or import failure is a fall. No fall trajectory, wind, leaf collision or visual-realism score is inferred.

## Use the pack

With Node 18.12+ and the packet beside the sampler, a sample requires no Go install, cloud, SQL, graphics driver or external package:

```sh
node sample_profile_tree_growth.mjs juvenile-cycle-156-v1.json pose 45.5
node sample_profile_tree_growth.mjs juvenile-cycle-156-v1.json releases 43 75
node sample_profile_tree_growth.mjs juvenile-cycle-156-v1.json range 0 156 4 > growth.ndjson
```

The last command streams four samples per fictional day, including both endpoints (integer range, 1–16 subdivisions). An exported `openGrowthStudy(path)` also supplies `pose(t)` and `releases(after, through)` without starting a process per sample. Upstream renderers must not equate a model day with a wall-clock second. The JSON packet is fixed to SHA-256 `a99a3d06ee53ee39f75d61fc494ff7693323d7b2d505837edc1ac777531c78f2`; a future intentional model/fixture revision should receive a new reviewed packet identity, not replace this hash silently.

To regenerate and independently verify from source, run `bash services/anuxeve/tools/verify_profile_tree_growth_study.sh EXISTING_EMPTY_OUTPUT_DIRECTORY`. An available Go 1.23.12+ toolchain and Node are required for regeneration, but no third-party dependencies or database are used. Set `TREE_MOTION_GO` to an explicit Go binary when necessary. The verifier refuses to overwrite a prior packet. It cross-checks the original reducer’s issued leaf mounts, integer source fidelity and bounded interpolation, then rebuilds attachment transforms with an independent rotation formula across 1,249 fractional poses. These are geometry checks, not proof that foliage looks alive on a phone.
