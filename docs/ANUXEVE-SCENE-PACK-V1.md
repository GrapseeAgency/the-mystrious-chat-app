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
80. No assets, identifiers, vectors supplied by the user, links, free text,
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

## What signed publishing would still need

No pack accepted by this editor can appear on someone else's profile.
Before implementing that separately, the server must own validation and
versioning rather than trust device acceptance. Define the canonical format,
store the bounded canonical recipe with its owner and immutable version or
digest, check the current entitlement and revision on every write, and give
the owner a deliberately reviewed visibility choice. No current Scene
Workshop audience or previous Save should grant pack access.

A release workflow still needs a moderation and review policy for publicly
shared art (including report, revoke, appeal and deletion handling), a
privacy-preserving access model, and explicit restricted-reader/expiry
behavior for downgraded or blocked profiles. No moderation policy or public
publication route is implied by this preview. New asset and executable
formats are not supported. Signed persistence, distribution, ownership
transfer, public previews, pack export, and device/release validation are
not implemented here.
