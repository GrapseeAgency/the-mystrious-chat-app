from pathlib import Path
import json,math
R=Path(__file__).resolve().parent.parent
j=lambda k:json.loads((R/'checks'/(k+'.json')).read_text())
a,n,i,m=j('archive'),j('native-wind'),j('identity'),j('matched-review')
assert a['archive_sha256']==n['output_sha256']==i['output_sha256'] and i['identical']
x=sum(r['count']for r in i['current']['collections'].values())
rows=''
for v in n['actors'].values():
 z=v['visible_summary'];lo=z['native_angle_to_local_bend_velocity_before'];hi=z['native_angle_to_local_bend_velocity_after']
 role={'first':'First leaves','sheltered':'Sheltered adult bough','crown':'Upper summer crown'}[v['role']]
 rows+=f"- **{role}:** local angle/bend-motion agreement {lo:.2f} → {hi:.2f} in the same sampled native window.\n"
s=f"""# Maple | Wind at the Fork

The same leaf now gives a little differently depending on how its own branch bends. A blade facing the movement can yield; a neighboring blade turned across it may barely move or lean the other way. The earlier shared flutter still runs underneath this local response. The branch doesn’t have to swing farther, and the leaf doesn’t slide on its socket.

This uses the existing native wood and foliage lattice. Its slow crown development also changes the shape of the tree, so that change is **not** interpreted as wind. A non-rendering reference copy retains the same growth and posture channels with only selected original wind curves held at zero. The effect reads the difference at the same original socket. Each original leaf then receives a small, signed angle in its own facing. Nothing is rescaled, no actual woody cage is replaced, and the extra response fades out before autumn. It also fades out as the inherited late branch animation becomes stationary, rather than borrowing a frozen lean from that pose.

## Native evidence

The exact reopened Blender project retains all **{x:,}** inherited meshes and **{n['original_cameras']}** camera registrations. Across **{n['original_station_date_samples']:,}** native station/date checks, the original contact coordinates, original companion leaf angles and actual detached poses stayed exact. New Cycles phone captures of the preserved autumn flight and the bare winter compare pixel for pixel with the same previously verified Breath in the Crown images. Only the local attached-leaf tilt changed. The largest sampled active adjustment was **{math.degrees(n['max_active_adjustment_rad']):.2f}°**; it is a visual model amount, not a measurement of a real specimen.

{rows}

Use the original **F** landscape or **MC**, on the optional **Maple portrait · first fork to crown** layer (390 × 844). In the existing native file, look at the young foliage around frames 20–25 and follow a grown sheltered bough around 2697–2702; the old autumn and winter at 2982/3004 remain as published. The published camera tracks and two continuous-life strips are unchanged. Temporary same-optics comparison clips and photographs were used to check the work, not added as repository assets.

The distinction between individual flutter and existing woody movement is informed by [the primary wind-tunnel study by Tadrist and colleagues](https://doi.org/10.1098/rsif.2018.0010). This edit is not an airflow or collision simulation and is not a live app capture.

[Native readback](checks/native-wind.json) · [Inherited mesh audit](checks/identity.json) · [Matched native review ledger](checks/matched-review.json) · [Source and reproduction](Source/REPRODUCE.md) · [Manifest](SHA256SUMS).

Direct predecessor: [Maple | Breath in the Crown, main 3674fee](https://github.com/GrapseeAgency/the-mystrious-chat-app/commit/3674feef1450254997316415746df4938d2f2c2f), editable SHA-256 `0b0d4a671f470c65149dfd1172641d6b433e51b54442402f19a4d2156297aaf1`. New editable: **{a['bytes']:,} bytes**.
"""
(R/'README.md').write_text(s,encoding='utf-8')
