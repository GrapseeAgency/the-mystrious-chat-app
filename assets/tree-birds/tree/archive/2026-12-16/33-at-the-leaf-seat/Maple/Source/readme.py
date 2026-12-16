from pathlib import Path
import json
R=Path(__file__).resolve().parent.parent
g=lambda n:json.loads((R/'checks'/(n+'.json')).read_text())
A,N,I=g('archive'),g('reopened-seats'),g('identity');T=g('matched-seats')
assert I['identical'] and I['output_sha256']==N['output_sha256']==A['archive_sha256']
n=sum(x['count']for x in I['current']['collections'].values())
rest=sorted((R/'Proof'/'Portrait').glob('*.png'))
w=T['native_optical_matches']
pair='\n'.join(f"- Frame {k['frame']}: [Before]({k['before']}) · [At the leaf seat]({k['after']})." for k in w)
rr=' · '.join(f"[{name}]({p.relative_to(R).as_posix()})" for p,name in zip(rest,('The young crown','Mature leaf fall','The bare winter crown')))
m=f"""# Maple | At the Leaf Seat

A Japanese maple’s leaf stalk is more than a thin wire. On this same tree, it now broadens softly just above the twig, then eases into the base of the palm of veins. The original twig joint, the original blade joint and the middle of each native ring do not move. The veins and the little hairs are still the ones the tree had before. The changes are local to the outer tissue and a small area of pigment.

This is the exact existing maple with no new trunk, branches, leaf stations or growth cycle. The wing and earliest origin scene, the fixed phone lens, existing branch movement, autumn flight, dry leaves and the timing and position of each original landing remain as published. The new bare winter crown compares pixel for pixel with the already published native winter photograph at the same phone framing. [Original image and receipt provenance](checks/published-winter-control.json).

## Native views

{pair}

{rr}

The proof-only lenses zoom the already animated native branch views, keeping the same original world pose in each before/after. They do not replace cameras in the editable. Study an original adult petiole on the Blender **BB** camera near frame 3029 and its blade junction on **BF** near 3039. The original portrait is **MC**, on the optional **Maple portrait · first fork to crown** view layer, at 390 × 844. The original continuous reading scene still joins the two live editable timelines.

## What was checked

The exact reopened Blender master retained **{n:,} inherited mesh records** and **{N['original_camera_registrations']}** camera registrations. **{N['variant_count']} living templates** were compared at **{len(N['dates'])}** native dates (**{N['original_living_template_vertex_date_observations']:,}** vertex/date observations). The original blade positions and both complete eight-vertex seats were exact in those checks; the largest sampled shift of any ring centre was **{N['max_template_centre_delta']:.9f}** in normalized template coordinates. The actual outer ring swells are bounded to **{N['max_original_radius_ratio']:.3f}×** the sampled original radius and taper to zero at the original sockets. These ratios describe the model, not botanical measurements. The tested dry blade, the older autumn flight graphs and the native scene strips were unchanged. [Reopened gauges](checks/reopened-seats.json) · [Original-tree audit](checks/identity.json) · [Matched native optics](checks/matched-seats.json).

The [Flora of China species account](https://efloras.org/florataxon.aspx?flora_id=2&taxon_id=200013064) documents the Japanese maple’s petiole, thin palmately divided leaf and underside hairs. [Purdue Arboretum](https://www.arboretum.purdue.edu/explorer/plants/23/) documents the petiole base over lateral buds, and [UF/IFAS](https://ask.ifas.ufl.edu/publication/FP009) describes its palmate venation. Those observations support the organic connection; these are not a measured anatomical model, a wind/collision solver or a live app.

The editable is **{A['bytes']:,} bytes**. Direct predecessor: [A Quieter Fall, GitHub main f582891](https://github.com/GrapseeAgency/the-mystrious-chat-app/commit/f58289105c3c11dc1808a7af9ccf87d1d0b20bda), editable SHA-256 `50e002333bcd8e8dfc075a05ff527bd282aa1b87ffe1372d4cd68db033de06b2`. [Source and reproduction](Source/REPRODUCE.md) · [Checksums](SHA256SUMS).
"""
(R/'README.md').write_text(m,encoding='utf-8')
