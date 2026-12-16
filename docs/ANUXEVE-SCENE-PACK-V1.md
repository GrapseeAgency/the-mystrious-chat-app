# Anuxeve Scene Pack v1: private native preview

In Android or iOS: Edit profile → Scene workshop → Preview a scene pack.
The workshop checks the existing signed owner scene capability (active Elite
or eligible Legacy). Paste a recipe in the app and explicitly press **Preview
pack**. The result uses the shipped local-time scene renderer and draws the
authored wash and vector layers. **Compare base scene** removes the pack
paint without changing the underlying scene; **Pan pack layers** moves the
three depths by different distances.

Nothing here saves or publishes a pack. Close discards the draft; the
workshop also closes when leaving the foreground or losing its account scope.
The pack editor is separate from Save Scene: it never submits data to it.
The app does not use a file picker, read the clipboard automatically, request
a URL or decoder, transmit the recipe, or intentionally retain it. The system
keyboard/paste experience is owned by the device. The app does not claim
control over a recipe the user separately copied or saved elsewhere.

## Recipe

Use ASCII, only single spaces between tokens, and LF or CRLF line endings.
A single final line ending is optional. Blank lines, tabs, additional
headers, comments, unknown records and unknown values are rejected.
Keep the entire recipe within 1,536 ASCII characters and each line within
80. No assets, external identifiers, arbitrary drawing paths, links, free text,
scripts, expression evaluator, executable code or archive/container are accepted.

```text
ANUXEVE-SCENE/1
world forest mist
wash 233446 15
paint halo 285 250 240 e8c19c 45 0
paint ribbon 670 535 220 b7c8bd 31 1
paint ridge 765 850 300 355447 60 2
```

| Line | Grammar | Allowed values |
| --- | --- | --- |
| 1 | ANUXEVE-SCENE/1 | Exact version header. |
| 2 | world SETTING ATMOSPHERE | classic, forest, ocean, city; natural, mist, honey, moonlit. |
| 3 | wash RGB OPACITY | Six lowercase hex digits (no #); integer 0–30 percent. |
| 4–11 | paint SHAPE X Y SIZE RGB OPACITY DEPTH | One to eight paint records. halo, ridge, ribbon, or stars. X and Y are 0–1000 from the top left. Size is 15–300 thousandths of the shorter viewport side. Opacity is 5–65 percent. Depth is 0, 1, or 2 from far to near. |

Use canonical decimal integers: no sign, decimals, whitespace within a
token or leading zero except for 0. Larger depths draw in front, retaining
recipe order within each depth. Deeper foreground elements move more with
the same explicit pan. Curves and star clusters are native fixed shapes, not
arbitrary vector or raster file input.

## Server canonical form (validator only)

The standalone Go parser in
`services/anuxeve/profile_scene_pack_v1.go` accepts the same v1 grammar.
The raw input is limited before normalization, so CRLF bytes count against
the 1,536-byte cap. It rejects malformed records without returning any pack
or digest; no request handler calls it yet.

Canonical output is ASCII with LF between lines and exactly one final LF.
The three header records stay in order. Paint records are grouped by
ascending depth (0, 1, 2), preserving the author's relative order within
each depth. This matches the rendering order both mobile previews derive.
Every other validated token is retained, including repeated marks. The
SHA-256 is over those exact canonical bytes; it is a content fingerprint,
never an entitlement or ownership proof. The clients still preview locally
and neither emit nor accept a server digest.

The recipe shown above is already canonical and its SHA-256 is
`410c09767f3e7b711f9745a1f3e2cf2ea26685f4cb05118fea4ebf12b194eced`.
Changing only line endings within the raw size limit, adding or omitting the
single final newline, or reordering across distinct depths produces the
same canonical bytes; changing the order of two marks within one depth
preserves the different order and therefore changes the fingerprint.

## What signed publishing would still need

No pack accepted by this editor can appear on someone else's profile.
Before implementing that separately, the server must bound the request body
before reading it, use the original recipe bytes with the canonical parser,
and bind the validated recipe to the signed owner and reviewed revision.
Store the bounded canonical recipe with its immutable version or digest,
check the current entitlement and revision on every write, and give the
owner a deliberately reviewed visibility choice. No current Scene Workshop
audience or previous Save should grant pack access.

A release workflow still needs a moderation and review policy for publicly
shared art (including report, revoke, appeal and deletion handling), a
privacy-preserving access model, and explicit restricted-reader/expiry
behavior for downgraded or blocked profiles. No moderation policy or public
publication route is implied by this preview. New asset and executable
formats are not supported. Signed persistence, distribution, ownership
transfer, public previews, pack export, and device/release validation are
not implemented here.
