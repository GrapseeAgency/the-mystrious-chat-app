# Japanese wisteria growth study

An editable, offline **starter** for a Japanese wisteria (*Wisteria floribunda*) trained as a standard. Wisteria is a deciduous woody climber, not a naturally freestanding tree. The asymmetric low crown is an authored trained form, not a natural growth projection. This contains original geometry and colors, no embedded reference photo, and no app integration.

## Open and edit

Keep `preview.html` and `model.js` together and open `preview.html` in a browser. It runs locally, with no server, packages, fonts, images, or account required. Drag **Illustrative age** to grow from a young trained stem to old wood with multiple branch orders. **Season day** changes the current annual cycle without replacing the branch skeleton; the presets give dormant, early and peak flower, summer, senescence, and early winter samples. Drag **Camera yaw** to see branching and hanging racemes from different sides.

Pick any visible woody axis, compound leaf, raceme or pod using the scene or labeled picker. Change its editable dimensions there, or edit the authored station/angle/timing parameters in `model.js`. **Export JSON** saves the full scene and numeric overrides. **Open scene edits** restores a saved export using its bounded numeric overrides and age/phase; generated coordinates are derived again from source, not trusted from the file. Click **Reset organ** to restore the selected organ. ID retention: wood IDs, persistent nodes, and annual cohort IDs are separate; edits to a seasonal organ apply to its cohort ID only. Every flower in a raceme has a stable child ID and its dimensions are editable in source; interactive editing of individual corolla parts is not included.

## Reproduce checks

```sh
node verify.cjs
```

`generate({age, day, edits})` and `world(scene)` are available in the browser as `Wisteria` and from Node through `require('./model.js')`. `verification.txt` captures the exact 42 sampled scenes checked from the published generator and checker: stable woody IDs across growth and seasons, parent and node anchoring, taper, base-to-tip flowering front, absence of juvenile blooms, seasonal leaves and pods, stable unrelated geometry when editing, and finite projected input. The exact scripts were executed with a V8 harness; real-browser interaction, physical clearance, animation performance on target devices, and visual sign-off are not certified by that suite.

## Botanical design and season assumptions

- The structure uses a twisted training leader and older lateral spurs rather than an upright single-stem tree architecture. The modeled reproductive gate is synthetic, not an estimate of commercial flowering age. [RHS standard training and pruning](https://www.rhs.org.uk/plants/wisteria/pruning-guide).
- The upper/base flowers open before the smaller distal buds along the purple pendulous raceme; young leaf color warms toward green. Dated reference lengths and approximate flower scale inform the scene, not a cultivar measurement. [NC State Extension Japanese wisteria](https://plants.ces.ncsu.edu/plants/wisteria-floribunda/), [Oregon State University plant description](https://landscapeplants.oregonstate.edu/plants/wisteria-floribunda), [Royal Botanic Gardens Victoria HortFlora](https://hortflora.rbg.vic.gov.au/taxon/ad972a64-5340-11e7-b82b-005056b0018f).
- Leaves are pinnate with 15–19 leaflets in this model, mature green, and change toward yellow before shedding. Fall color is variable in life; mature retained pods can outlast leaves. The editable day windows are a stylized temperate timeline, not a forecast for a climate, month, location, user activity, or observed individual. [Purdue Arboretum](https://www.arboretum.purdue.edu/explorer/plants/752/), [NC State Extension](https://plants.ces.ncsu.edu/plants/wisteria-floribunda/).

## Handoff boundary

This is original, editable 3D centerline/organ geometry with a local Canvas preview, **not** a Blender mesh project, finished photographic asset, verified whole-growth simulation, plant-care recommendation, or native Profile integration. Next: real-browser/device QA; finer branch collars and bark; improve depth-sorted flowers and crowns against the authorized visual reference; add a real structural mesh, movement, physical contact checks and seasonal transitions for the eventual renderer. Large adult views can contain thousands of tiny flowers and separate leaflets; rendering all organs at every age is intentionally simple rather than a mobile budget guarantee.
