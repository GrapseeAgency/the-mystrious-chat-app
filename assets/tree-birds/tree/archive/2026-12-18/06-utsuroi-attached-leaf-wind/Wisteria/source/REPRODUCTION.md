# Reproduce the existing Utsuroi motion layer

Start from **exact Kihada** main `9651710f2bfd3d97660fbe8a6a27b410e61a8e65`, tag `tree-wisteria-05-kihada-cane-tissue`, master SHA-256 `b398e3be430971c104c5e55cbea096f66394eeacae4acd81150c0d76491e67ca`.

Use stock Blender 4.3.2 and an unoccupied output location. For example:
```sh
UTSUROI_REPORT=/private/author.json UTSUROI_SAVE=/private/new.blend \
blender -b /path/to/Wisteria-Kihada.blend --python-exit-code 17 --python source/author-utsuroi.py
```
Set `UTSUROI_TRIAL=1` to use the separate in-memory geometry pilot instead; it writes no Blender master. The regular author gathers the unchanged Ibuki first attachment windows and the older existing release keys based on both the original locally attached scale and the native first falling position key. It uses a smooth heel ramp, a protected pointed tip and a consistent local cage direction so the movement does not form abrupt folds. It attaches one stock Geometry Nodes group with each confirmed leaf's individual dates and phase to the end of the existing modifiers. The shape change uses the pre-existing Mizue leaflet coordinates to preserve exactly the rachis, rib, and the old levelling at release. No texture, screen overlay or faked media is needed by the new master.

Relevant empirical observations: [Tadrist et al., foliage motion under wind](https://pmc.ncbi.nlm.nih.gov/articles/PMC6000177/) distinguishes individual motion from broader branch buffeting, while [Vogel, drag and reconfiguration of broad leaves](https://doi.org/10.1093/jxb/40.8.941) compares different leaf and compound-leaf mechanical configurations. This is only an artistic translation of those general behaviors; no airflow simulation or species-specific compliance measurements are inferred. Native leaf anatomy, seasonal cues and existing prior dynamics were retained.

The lossless pack preserves exact Blender-decoded bytes. Independent stock readbacks include the automatically checked attachment, motion and camera states with quiet and exact native release controls. Rendered studies at the same lens are separate optional proof.
