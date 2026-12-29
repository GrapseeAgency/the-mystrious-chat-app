"""Actual f188 Camellia legacy branch groups and visible foliage at
existing living material owners, for selecting coherent next source."""
import sys,json,collections,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D/'ap3-integrated-engine-source'))
from plant_graph import graph
from vascular_skin_final import Skin
from animation_plan import branch_rows,evaluated_scalar_rows
cfg,axes,sites=graph('camellia-japonica');skin=Skin(cfg,axes,'camellia-japonica')
original=json.load(open(D/'floral-ap3-camellia-coherent-young-stage-f188-v4-dec28-proof.json'));ids={int(x['name'][5:])for x in original['actual_actor_world_rows']if x['name'].startswith('leaf-')}
g=collections.defaultdict(list)
for a in axes:
 if a.id in skin.plans or a.parent not in skin.plans:continue
 l,d=branch_rows(a);f=evaluated_scalar_rows(l,188);dep=evaluated_scalar_rows(d,188)
 if f>0 and dep>0:g[a.parent].append(dict(axis=a.id,front=f,depth=dep,birth=a.birth,end=a.end))
rows=[]
for parent,children in sorted(g.items()):
 hosts={parent,*[a['axis']for a in children]}
 rows.append(dict(parent=parent,ring_count=skin.plans[parent]['n'],material_holes=len(skin.plans[parent]['holes']),children=children,visible_donors=[dict(site=i,axis=s['axis'],station=s['station'],birth=s['birth'],kind='upper'if s.get('individual_upper')else 'pioneer'if s.get('interim')else 'foliage')for i,s in enumerate(sites)if s['axis']in hosts and i in ids]))
o=D/'floral-ap3-camellia-next-crown-maturity-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(dict(scope='Actual original f188 legacy groups and current visible original leaf IDs, not geometry proof',rows=rows),sort_keys=True,indent=2)+'\n');print(hashlib.sha256(o.read_bytes()).hexdigest(),[(r['parent'],r['ring_count'],r['material_holes'],len(r['children']),len(r['visible_donors']))for r in rows],flush=True)
