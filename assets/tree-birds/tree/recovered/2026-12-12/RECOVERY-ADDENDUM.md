# Four-tree recovery addendum

These are authoring checkpoints, not the missing final Astra workspaces. No app assets or runtime are changed.

| Tree | Editable scene | Source |
| --- | --- | --- |
| Blossom / Yoshino | [10 verified scenes](editable/blossom-yoshino) | [Source](source/blossom-yoshino-source.tar.gz) |
| Maple | [Reassemble four V38 scenes](README.md) | [V38 source](source/maple-editable-v38-source.tar.gz), [V40 source](source/maple-v40-source.tar.gz) |
| Magnolia | [Earlier spring-bloom scene](editable/magnolia-spring-checkpoint/Magnolia-Spring-Bloom.blend) | [Spring source](editable/magnolia-spring-checkpoint/magnolia.mjs), [V46 source](source/magnolia-v46-source.tar.gz) |
| Wisteria | [Rebuilt V10 scene](editable/wisteria-v10-rebuilt/Wisteria-V10-Rebuilt.blend) | [V10 generator and reproduction steps](../../wisteria/studies/v10-editable/README.md) |

Magnolia's spring scene is an earlier native checkpoint, not a V46 scene. Wisteria was regenerated from the checked-in V10 authoring source (age 8.6, day 159) and is not the unpushed Astra original.

## Additional source and diagnostic evidence

- [Magnolia later crown held study](diagnostics/Magnolia-Later-Crown-Held.zip): source, triage and previews; no native scene and not an accepted candidate.
- [Maple V40 complete-component receipts](diagnostics/Maple-v40-complete-component-receipts.zip): supporting diagnostics, not native scenes.
- Maple V41 held study: exact archived source and failed-candidate evidence, not an asset and not a replacement for V38. Reassemble the three numbered ZIP parts from `diagnostics/` with `cat Maple-v41-source-frame-failure-exact.zip.part{00,01,02} > Maple-v41-source-frame-failure-exact.zip` in Bash. SHA-256: `daf3ac7a4b7db0291e8d8891dd7e32e9730a32669b021cb406e7266c4e989679`.
