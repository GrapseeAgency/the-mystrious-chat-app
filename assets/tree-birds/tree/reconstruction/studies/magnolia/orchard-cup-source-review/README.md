# Magnolia Orchard seasonal evidence handoff

Review only. The pinned original R10 archive is not bundled, edited, or rendered. No new native observation appears here. In particular, f9615 Orchard activation, contact, and visibility are still unobserved. None of these artifacts is an in-app tree or a finished seasonal sequence.

## Dependency graph

```text
immutable original R10 .blend
  └─ verify_orchard_station_ledger.py → paired authored stations JSON
       ├─ verify_cup_anatomy.py + original R10 → original anatomy and saved graph JSON
       │    └─ read_source_seat_candidates.py + original R10 → three donor-form seat candidate JSON
       └─ check_orchard_contact.py + both pinned receipts ← checker-shaped observations
                                                    ↑
         independent approved stock VIEWPORT matrix capture → normalize_stock_observations.py
         original Spreadsheet rows + corroborating evidence  ↗
         independently measured live contact and wood ancestry ─↗ (not yet obtained)

check_orchard_contact.py + both pinned receipts → test_check_orchard_contact.py
                                                   (synthetic units only)
```

One copy per artifact; use SHA256SUMS to verify all shipped bytes. Station-Ledger.md, Cup-Anatomy.md, Input-Bridge.md, and Checker.md document each component. The no-injection review describes stock UI field access and robust attribution; no UI or renderer was launched for this handoff. The prior f9564 native winter specimen is referenced by its existing source-ledger hashes, not reissued. Never turn the stock-input bridge's shape-only output into a native contact claim. Absence, mixed mode, ambiguous joins and unverified biological phase stay unknown.

## First improvement to isolate: the base of the actual flower

Start with main 50, cup form 03. Use main 1157/form 02 and side 100/form 14 as cross-form controls, not as substitute views. The newly read original sources bind a real proximal tepal edge (both endpoints within 0.664–0.694 mm of its own local hinge) for each of 27 donors. This replaces pivot-only checking with actual indexed material geometry. Each heart also supplies seven indexed lower-receptacle face candidates for its separate **wood** attachment. Those basal face candidates are not the upper tepal insertion surfaces. The compact donor report includes original indexed vertices, local coordinates and retained-buffer hashes; it is not a measured fit, collision report or native correspondence. When a donor carries evaluated modifiers, independently confirm vertex membership and topology before reusing an archived edge or face index.

Keep the first potential visual correction local to the tepal-heel/receptacle transition at the same site. First authenticate f9564 casing and f9615 living heart through their independent original pose observations. Then determine whether an attached, non-released tepal actually floats or intersects wrongly through the receptacle's upper insertion zone. Measure with an original edge witness and independently identified current receptacle faces; also inspect base-to-branch separately. If both joins already hold, preserve the authoring. Only if a distinct local defect is observed should a future detached-edit proposal correct it without changing the nine-part whorl ordering, individual tepal angles/lift, anatomy of the visible heart, existing donor form, twig seat, or season settings. No broad reshaping, regenerated symmetry, or master edits are proposed now.

```sh
sha256sum -c SHA256SUMS
python read_source_seat_candidates.py /path/to/Magnolia-R10.blend Orchard-Cup-Anatomy.source.json | cmp - Orchard-Archived-Seat-Candidates.json
python test_check_orchard_contact.py Orchard-Cup-Anatomy.source.json Orchard-Adult-Casing-to-Cup.source.json
```
