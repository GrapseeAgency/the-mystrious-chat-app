# Yoshino R10 Profile: exact f1 and f611 selector

This source-only handoff is a demand-loaded input for a future neutral
renderer or artist review. It switches between two **independent**
authenticated original viewport samples at the exact same camera and
native world basis. It neither renders a preview nor changes an app.
There is no timeline player, interpolation, recentering, material
simulation, relighting or new stage.

## Exact published inputs

- [Frame 1 canonical parts](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/a8185018a4140b3b8b73adbbbca7e8da0434d332/assets/tree-birds/tree/reconstruction/studies/blossom/r10-profile-f0001-exact-capture/Yoshino-R10-Profile-f0001-segments).
  This is the original frame 1 timeline marker “Two side shoots.”
- [Frame 611 canonical parts](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/bd7e97f50994d37fc499a38f2e6b91388ce169ad/assets/tree-birds/tree/reconstruction/studies/blossom/r10-profile-f0611-exact-capture/Yoshino-R10-Profile-f0611-components)
  and [the pinned f611 portable resolver](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/bd7e97f50994d37fc499a38f2e6b91388ce169ad/assets/tree-birds/tree/reconstruction/studies/blossom/r10-profile-f0611-exact-capture/resolve_f0611.py).
  This is a later native sample inside the phase starting at f606 (“Season 07
  • bud break”), not a separate timeline marker.

Keep the two manifests and all their original component names and bytes.
The selector refuses a missing or mismatched f611 source rather than
fall back to f1. Use only the pinned resolver SHA-256 from `source-pins.json`.

```sh
python two_stage_review.py F1_PARTS F611_PARTS PINNED_RESOLVE_F0611.py --frame 1
python two_stage_review.py F1_PARTS F611_PARTS PINNED_RESOLVE_F0611.py --frame 611
```

A renderer can instantiate `Review`, call `select(1)` or `select(611)`,
and request only the needed prototypes using `draw(frame, actor["mesh"])`.
The returned corner positions, normals and indexed triangles are in
original native local units. The actor records keep their original
transforms and effective material slot identities. The API preserves both
camera matrices, native scale and original world zero. Call `close()`
when finished. No binary data or target runtime is bundled here.

The `original` mode is the default and changes no actor visibility policy:
complete capture rosters are 2,049 and 2,426 occurrences. The opt-in
`artist_exclude_named_rig_helper` consumer mode excludes exactly one
authenticated direct Icosphere at each frame. It is dormant until selected,
leaves the raw source intact, and says nothing about original render
eligibility, original raster pixels or birds. The native habitat and all
other roles remain present.

All four original direct growth witnesses change their exact local XYZ
streams under unchanged native actor transforms: trunk, extending scion,
first-leader collar and nurse wood. Nurse wood has 79,932 source vertices
at f1 and 94,262 at f611. Three other witnesses retain their vertex counts,
which is not proof of correspondence, welding or contact. The rosters,
member hashes and witness/source identity are validated against both
canonical captures. Source-only checks exercised indexed draw inputs for
all four witnesses at both dates, original and artist modes, and the
missing-f611 failure. They did not render, interpolate or run an app.

## Offline archival reference: f1567 Winter outline

The [published winter archive](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/5c383b3c8fab5c5703016aec9c054badcf902240/assets/tree-birds/tree/reconstruction/studies/blossom/r10-profile-f1567-archival-capture)
is intentionally **not** a third viewer stage. Its original camera and
root are unchanged, but an actual indexed vertex of direct original
`B01.2` is outside the right clip plane (normalized camera x ≈1.2964).
The archive preserves all 37,597 eligible occurrences; it is neither a
fitted winter portrait nor an interpolation endpoint that the viewer
accepts. The f1/f611 selector and its default original helper policy
remain unchanged.

For offline, verify-only reference, keep the winter data parts and both
manifest pieces together and use the same pinned f1 base plus the
published winter portable resolver:

```sh
python winter_archive.py F1_PARTS WINTER_PARTS PINNED_RESOLVE_F1567_ARCHIVE.py
```

This entry refuses preview/draw or original-Profile-fit use. It returns
only the verified archival identity, occurrence count, digest and
clipping witness; it does not extract geometry or create a preview.
Optional pressure-aware draw staging for the original f1/f611 selector
is a separate concern and is not needed by this offline entry. No
binary component or draw adapter is duplicated here.
