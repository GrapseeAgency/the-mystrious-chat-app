# Magnolia Orchard: dormant casing to spring cup

This source study maps the original Orchard’s winter casing banks to its cup banks. It is not a render or a bloom count. The immutable input is the 103,964,138-byte R10 Blender file at commit `e61e1e44f10e8cec011ff05e6fff7f66e6aea969` (Git blob `fe4bbe439e58b1a793a4e696d2ec31e64f81e1a4`).

The saved main bank has **1,796** paired points and the side bank has **5,517**. Each pair has identical binary32 source position, axis, start, end and resting-season fields; position plus axis is unique within each bank. The original authored scene connects each corresponding carrier to its original seasonal graph and the same protected-collar group. Cup ledger bases are globally unique; the separate `Flower number` field starts anew per bank. **7,313 is a count of paired authored stations, not of emitted buds, complete flowers, open cups, or contacts.**

| Original Orchard sample | Evidence |
| --- | --- |
| **f9564 / authored day 25** | A separate read-only Blender 4.3.2 viewport capture found 6,523 emitted dormant bud parts (1,794 main; 4,729 side), with no flower or live leaf parts in its closure. This receipt does not recreate that run. |
| **f9615 / authored day 76** | The original `Full cups` marker and source action clock; **actual Orchard activation, contact and image are held**. A marker is not a visual observation. |

The three source candidates are main row 50 (ledger 1200), main row 1157 (ledger 27768), and side row 100 (ledger 45504); their authored seasonal intervals contain day 76 and their rest masks are zero. Those locators do not prove emitted flowers or physical attachment. The f9564 capture used dense evaluated `persistent_id` ranks, which must not be substituted for authored rows or joined between frames.

## Reproduce

With Python 3.11+ and the `zstandard` Python package already available:

```sh
python verify_orchard_station_ledger.py /path/to/Magnolia-R10.blend > orchard-check.json
cmp orchard-check.json Orchard-Adult-Casing-to-Cup.source.json
```

The verifier accepts only the exact original input by size and hash and reads its serialized Blender structures. It does not require Blender itself, change the source, run the scene, download anything, or emit a visual.

## Next evidence, not yet collected

Use the archived owner, source row and ledger base as provenance, but authenticate the evaluated placement separately. A future bounded read-only check should first recover the native anchor-to-part correspondence through the original field chain (or a separately validated identity-only witness). Measure heel or heart base against evaluated branch faces at both authored frames, record the branch/parent chain, exact donor and face IDs, distances, native intersection evidence and any stand-off; retain the unchanged counterpart pose. Classify leaf state and actual reproductive-part exposure separately. Reject ambiguity, tag-induced numerical drift, or a merely nearest-projected branch; if identity cannot be traced without altering the original, leave the candidate held. Do not use viewport geometry to imply render-level contact or visible pixels.
