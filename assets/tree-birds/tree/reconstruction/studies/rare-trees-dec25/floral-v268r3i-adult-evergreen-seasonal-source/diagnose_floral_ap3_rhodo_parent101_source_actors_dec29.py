import sys,json,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D/'ap3-integrated-engine-source'))
from plant_graph import graph
from vascular_skin_final import Skin
from floral_ap3_rhodo_coherent_young_stage_source_v3_dec28 import rows_at
cfg,axes,sites=graph('rhododendron-arboreum');skin=Skin(cfg,axes,'rhododendron-arboreum')
parents=(101,102,103,110,2786,2787);original=json.load(open(D/'floral-ap3-rhodo-coherent-young-stage-f188-v3-dec28-proof.json'));ids={int(x['name'][5:])for x in original['actual_actor_rows']if x['name'].startswith('leaf-')}
rows=[dict(site=i,axis=s['axis'],station=s['station'],birth=s['birth'],source_pose=rows_at(s,188))for i,s in enumerate(sites)if s['axis']in parents and i in ids]
assert set(x['axis']for x in rows)<set(parents) or set(x['axis']for x in rows)==set(parents)
p=dict(scope='Actual parent101 original actor identities and material ring plan f188; not geometry proof',axes=list(parents[1:]),parent101_ring_count=skin.plans[101]['n'],parent101_material_holes=skin.plans[101]['holes'],rows=rows)
o=D/'floral-ap3-rhodo-parent101-original-actors-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(p,sort_keys=True,indent=2)+'\n');print(hashlib.sha256(o.read_bytes()).hexdigest(),p,flush=True)
