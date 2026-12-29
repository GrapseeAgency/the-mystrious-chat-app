"""Exact f188 original visible actor inventory minus qualified 114 source.
Classify actual existing physical owner vs unresolved legacy branch,
never claim missing leaf retirement or use synthetic actors."""
import sys,json,collections,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D/'ap3-integrated-engine-source'))
from plant_graph import graph,living_mount_site
from vascular_skin_final import Skin
from floral_ap3_camellia_coherent_young_stage_source_v6_dec28 import rows_at
cfg,axes,sites=graph('camellia-japonica');skin=Skin(cfg,axes,'camellia-japonica')
p=json.load(open(D/'floral-ap3-camellia-coherent-young-stage-f188-v4-dec28-proof.json'));q=json.load(open(D/'floral-ap3-camellia-typed-rooted-crown-f188-dec29-proof.json'))
old={x['name']:x for x in p['actual_actor_world_rows']};qualified={x['name']for x in q['actual_actors']};assert len(old)==309 and len(qualified)==114 and qualified<=set(old)
legacy={a for row in json.load(open(D/'floral-ap3-camellia-next-crown-maturity-dec29-proof.json'))['rows']for a in [x['axis']for x in row['children']]}
rows=[];core=collections.defaultdict(list)
for n in sorted(set(old)-qualified):
 if not n.startswith('leaf-'):rows.append(dict(name=n,role='non_leaf_original_actor'));continue
 i=int(n[5:]);s=sites[i];k,w,h=rows_at(s,188);assert not h;axis=s['axis'];kind='integrated_existing_core'if axis in skin.plans else 'legacy_current_branch'if axis in legacy else 'legacy_deeper';row=dict(name=n,site=i,axis=axis,parent=axes[axis].parent,original_station=s['station'],original_birth=s['birth'],actual_scale=w,actual_kind=k,role=kind,source_live_mount=bool(living_mount_site(s)),original_world_sha256=old[n]['original'],candidate_world_sha256=old[n]['candidate'],faces_sha256=old[n]['faces_sha256']);rows.append(row)
 if kind=='integrated_existing_core':core[axis].append(i)
p=dict(scope='Exact inventory of 195 remaining original visible actors, not retirement or physical qualification',actors=rows,role_counts=dict(collections.Counter(x['role']for x in rows)),core_axes=[dict(axis=i,sites=s)for i,s in sorted(core.items())])
o=D/'floral-ap3-camellia-typed-remaining-actors-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(p,sort_keys=True,indent=2)+'\n');print(hashlib.sha256(o.read_bytes()).hexdigest(),p['role_counts'],p['core_axes'],flush=True)
