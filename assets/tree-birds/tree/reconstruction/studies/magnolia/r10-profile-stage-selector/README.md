# Magnolia R10 Profile stages

Use this catalog to select a real separate geometry sample of the **same** original Light-trained Profile plant. It is not the Orchard, a signed personalized tree, a phone release, or an animation. The exact root transform and metre coordinates are common; adult summer and autumn even have the same original camera matrix and projection. Earlier samples keep their own authored camera, so a cut does not imply equal image scale or a continuous change in trunk length. Ages in years are not inferred.

| Track | Choice | Geometry status |
|---|---|---|
| Growth | First-wood sapling f1258 | Canonical original; below triangle ceiling |
| Growth | First boughs f3770 | Canonical original, optional published fixed-camera far overlay |
| Growth | Growing crown f6250 | Canonical original, optional published fixed-camera far overlay |
| Adult season | Dormant adult f9564 | Canonical original; below triangle ceiling |
| Adult season | Spring bloom f9615 (full cups) | Canonical original; offline only, no mobile preview or overlay |
| Adult season | Summer f9721 | Canonical original; not within mobile triangle ceiling |
| Adult season | Autumn f9825 | Canonical original, optional published fixed-camera far overlay |

- **Exact selection:** use published manifest and joiner paths at the named commit in `profile-stages.json`. Check the exact canonical archive SHA and byte length, internal stage/master pin, actor-row hash, position basis, root and authored camera before parsing for drawing. No remote lookup, donor substitution, ID matching across frames or inferred tween occurs in the selector.
- **Optional far branch:** use only the listed overlay with its byte-identical canonical base. Overlay paths replace only enumerated member paths; all other streams come from that exact base. This is approximate geometry at the frozen authored camera, at most 168 CSS pixels high and conservatively at most DPR 2 for this selector. Disable camera yaw, pan, zoom and fit override. Reject the overlay outside scope or explicitly choose the exact offline source; never change source stage as a fallback. The overlays keep actual placements but simplify identified tissues. Their receipts specify the omissions. They are not original colors or mobile speed claims.
- **Switch:** replace one selected scene with the selected scene only; unavailable stays unavailable. The archive is public and is not a model of a user's signed personal tree. No clearances, date mapping, leaves falling, shade, biological age, appearance or phone behavior are implied.

```sh
python3 select_profile_stage.py --list
python3 select_profile_stage.py first-wood --base f1258-R10-Profile.meshzip
python3 select_profile_stage.py adult-autumn --mode fixed-overlay --base f9825-R10-Profile.meshzip \
  --overlay f9825-far-camera.delta.zip --bind-original-fixed-view --height-css 168 --dpr 2
```

The selector validates or describes, never draws, downloads, or changes the app. The trusted catalog schema and immutable file SHA are pinned in its source. First boughs f3770 uses the same original Profile scene, not Orchard. The optional published far overlay changes only two verified stipule index streams and requires the original f3770 camera. Exact early cups and actor positions remain. Spring f9615 preserves the whole authored Profile pose and original Grove camera. Its 40,419,037 expanded triangles exceed the mobile budget, and fixed-overlay mode rejects this stage because no reviewed overlay is available. The previous native appearance is a separate reference; this archive does not reproduce native shaders or color.
