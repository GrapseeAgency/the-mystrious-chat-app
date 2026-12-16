from pathlib import Path
import json
R=Path(__file__).resolve().parent.parent
j=lambda k:json.loads((R/'checks'/(k+'.json')).read_text())
a,n,o,m=j('archive'),j('native-breath'),j('identity'),j('matched-review')
assert a['archive_sha256']==n['output_sha256']==o['output_sha256'] and o['identical']
original=sum(x['count'] for x in o['current']['collections'].values())
first=next(x for x in n['details']['Acer | young leaf pairs · original node stations']['movement_periods']if x['frames'][0]==18)
later=next(x for x in n['details']['Acer | sheltered lateral fans']['movement_periods']if x['frames'][0]==2696)
text=f"""# Maple | Breath in the Crown

The small leaves now catch a bit of the same passing air without losing their own flutter. As the same maple grows, the sheltered side bough answers that soft wave while the established crown keeps its original, larger motion. The two original leaf banks keep their exact pivots, openings and woody paths. Nearby leaves share more of a rhythm, not an identical pose.

The change reaches only the young leaves’ twist and the sheltered adult leaves’ pitch; the young opening pitch and the sheltered twist remain exactly as before. The new motion fades to zero before the existing autumn. It never raises a leaf from its original seat, retimes a leaf’s flight or moves its landing. The earlier seed scene, the exact beginning of the joined timeline, branch growth, flower, seed wings, camera framing and bare winter remain unchanged.

## Open the editable

- **Maple | Between the Lobes**, frames 1–3120: the two original young and sheltered leaf banks. Look around native frames **20–27** for the small tree and **2697–2704** for the sheltered bough. The original **F** lens is the tracked landscape; the original **MC** lens is the optional portrait on view layer **Maple portrait · first fork to crown** at 390 × 844.
- **Maple | Where the Wing Fell · origin** still contains the seedling; **Maple | One continuous life** still joins both original editable scenes on the same dates.

## Native evidence

The reopened exact master keeps **{original:,}** inherited meshes and **{n['exact_cameras']}** camera registrations. Across **{n['original_station_date_comparisons']:,}** observations of actual native leaf records, the existing socket positions and the previous detached orientations remained exact. The original phase comes back unmodified outside the active window.

In a native short-motion readback, the neighboring visible twist agreement changed from **{first['final_visible_angle_y_velocity_before']:.2f} to {first['final_visible_angle_y_velocity_after']:.2f}** near the first leaves. The visible pitch agreement in the sheltered bough changed from **{later['final_visible_angle_x_velocity_before']:.2f} to {later['final_visible_angle_x_velocity_after']:.2f}**. These numbers compare the same visible sample, not wind speed, timing on a living specimen, or a claim that every pair moves together. The separate portrait render at the former autumn flight and the bare winter is pixel-identical to the exact published reference at each same native frame. The short matched samples are listed with checksums and camera evidence; temporary photos/video are not stored in this archive.

For the distinction between individual flutter and whole-branch movement, see the experimental [Foliage motion under wind](https://doi.org/10.1098/rsif.2018.0010). The present wind response is an authored Blender model, not a species-specific wind-tunnel calibration, a collision solver, or a live app.

[Native field readback](checks/native-breath.json) · [Inherited mesh audit](checks/identity.json) · [Optical evidence](checks/matched-review.json) · [Original phase survey](checks/native-phase-forecast.json) · [Source and reproduction](Source/REPRODUCE.md) · [Manifest](SHA256SUMS).

Direct predecessor: [Maple | At the Leaf Seat on main](https://github.com/GrapseeAgency/the-mystrious-chat-app/commit/38c066b04b01bfd49e6fee9009138f3b169c609e), editable SHA-256 `81a62227d461f258da8fa24b2ef9b841c7944e4bc23a4ba8f18cee4d5fb362dd`. This exact editable is **{a['bytes']:,} bytes**.
"""
(R/'README.md').write_text(text,encoding='utf-8')
