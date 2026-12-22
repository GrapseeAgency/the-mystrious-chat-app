# Wisteria Profile: three separate stages

This offline selector verifies and selects one original stage at a time. It does not morph stages together, advance time, or create a viewer. It uses three independently evidenced dates, not a complete lifecycle.

| Choice | Verified source input | Camera |
| --- | --- | --- |
| `nursery-f217` (default) | Existing [nursery GLB and handoff](../Nursery-Collar/Full-Scale-Portable/Profile-Handoff/README.md), eight captured actors. Scene 0 is original geometry only; the separate authored grade requires explicit opt-in. | A **new consumer review camera**, not original optics |
| `cedar-training-f420` | [Native geometry](../F420-Early-Cedar-Profile-Native-Capture/README.md), with optional [exact generated draw input](../F420-Early-Cedar-Profile-Draw-Pack/README.md), 477 placements | Original **Fujidana · matched front**, 390×640 |
| `mature-green-f832` | [Native component source](../F832-Mature-Cedar-Profile-Native-Components/README.md), 1,733 placements. Exact component references require the earlier f420 ZIP but never inherit its pose/camera or air gap. | Original **20 · Wisteria \| full specimen**, 768×1366 |

Run these locally from this directory in the checkout:

```sh
python3 -I select_wisteria_profile_stage.py nursery-f217
python3 -I select_wisteria_profile_stage.py cedar-training-f420 --f420-zip Wisteria-f420-Early-Cedar-Profile.meshzip
python3 -I select_wisteria_profile_stage.py mature-green-f832 --f420-zip Wisteria-f420-Early-Cedar-Profile.meshzip
```

Rejoin the existing f420 parts using their published verifier first. If you have already compiled the exact f420 draw ZIP, supply it with `--f420-draw`; otherwise the selector returns verified native source and the published compiler location. `--viewport WIDTH HEIGHT` returns a fitted review frustum for f217, or a letterbox/pillarbox rectangle that preserves the original aperture for f420 and f832. Only the nursery accepts `--authored-grade`. Never load two stage roots together or interpolate between their authored actors.

## Full mature renderer input, without a duplicate binary

The [mature role streamer](measure_f832_role_batch_stream.py) resolves the exact native members and exposes a callback supplying ordered renderer-ready chunks per material role, plus the original f32 actor palette. It does not write a draw archive. The actual measured [stream receipt](f832-profile-render-stream.metrics.json) covers all 1,733 original placements and 2,605,443 triangle rows: **42 exact role batches**, 1,585,141 seam-preserving vertex records, and **78,373,411 bytes** of binary streams including the 110,912-byte matrix palette. These are exact source layout costs and per-role stream hashes, not measured draw calls, GPU allocations, or a mobile-load guarantee.

The stream layout is the same family as f420: 28 little-endian bytes per render vertex (local f32 position, corner f32 normal, uint32 actor ID), triangle indices uint32, sparse exact source UV tuples, and unsigned LEB128 original-triangle ordinal deltas. The callback may be used to assemble the named streams transactionally; do not expose partial output before whole-source identity and receipt validation. Keep the published f832 logical component source canonical.

```sh
python3 -I measure_f832_role_batch_stream.py ../F832-Mature-Cedar-Profile-Native-Components Wisteria-f420-Early-Cedar-Profile.meshzip
```

The f420 and f832 studio sweeps are only original geometric ray witnesses, not exported soil. No visual styling, physical fit, attachment forces, playback, device usage, or app integration was checked by these readers.
