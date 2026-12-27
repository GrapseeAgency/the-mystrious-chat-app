"""Exact source mount-track composition proof; no native operations."""
import argparse,pathlib,sys,importlib.util,json,math,hashlib,dataclasses
p=argparse.ArgumentParser();p.add_argument('base',type=pathlib.Path);p.add_argument('candidate',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args()
sys.path.insert(0,str(a.candidate));import plant_graph as new
from vascular_skin_final import Skin
spec=importlib.util.spec_from_file_location('prior_t_plant_graph',a.base/'plant_graph.py');old=importlib.util.module_from_spec(spec);sys.modules[spec.name]=old;spec.loader.exec_module(old)
assert old.EARLY_PETIOLE_RAW_CORRECTION['camellia-japonica']==new.EARLY_PETIOLE_RAW_CORRECTION['camellia-japonica']
assert {k:v for k,v in new.EARLY_PETIOLE_RAW_CORRECTION['rhododendron-arboreum'].items() if k!=36}==old.EARLY_PETIOLE_RAW_CORRECTION['rhododendron-arboreum']
assert new.EARLY_PETIOLE_RAW_CORRECTION['rhododendron-arboreum'][36]=={1:0.,209:0.,217:.00015,225:.00015,233:0.,720:0.}
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert [n for n in sorted(p.name for p in a.base.glob('*.py')) if sha(a.base/n)!=sha(a.candidate/n)]==['plant_graph.py']
rows=[]
for slug in ('camellia-japonica','rhododendron-arboreum'):
 cfg,axes,sites=new.graph(slug);oc,oa,os=old.graph(slug)
 assert cfg==oc and [dataclasses.asdict(x) for x in axes]==[dataclasses.asdict(x) for x in oa] and sites==os
 skin=Skin(cfg,axes,slug);frames=(209,217,225,233)
 prev=old.source_mounted_tracks(skin,axes,sites,slug,frames);cur=new.source_mounted_tracks(skin,axes,sites,slug,frames)
 assert set(prev)==set(cur)
 changed=[]
 for i in prev:
  for (f,q),(f2,r) in zip(prev[i],cur[i]):
   assert f==f2
   if q!=r:
    assert slug.startswith('rhodo') and i==4666 and f in (217,225)
    radial=new.individual_leaf_radial(sites[i])
    delta=tuple(y-x for x,y in zip(q,r));assert math.dist(delta,tuple(-.00015*t for t in radial))<1e-12
    changed.append(dict(site=i,frame=f,actual_signed_radial_m=-.00015,delta=delta))
 assert len(changed)==(2 if slug.startswith('rhodo') else 0)
 rows.append(dict(species=slug,axes=len(axes),sites=len(sites),exact_graph=True,mount_tracks=len(cur),changed_witnesses=changed))
 print(slug,len(cur),len(changed),flush=True)
a.output.write_text(json.dumps(dict(source_only=True,prior_plant_graph_sha256=sha(a.base/'plant_graph.py'),candidate_plant_graph_sha256=sha(a.candidate/'plant_graph.py'),exact_changed_track_support_frames=[217,225],linear_affected_intervals=[209,233],rows=rows),indent=2,sort_keys=True)+'\n')
