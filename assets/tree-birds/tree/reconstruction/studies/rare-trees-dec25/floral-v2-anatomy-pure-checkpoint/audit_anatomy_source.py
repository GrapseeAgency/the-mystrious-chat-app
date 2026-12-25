"""Pure source audit; no Blender, native execution, render claim or library.
Test both species' actual mesh topology, measured adult area, identity and
rooted growth envelopes. Independent reproducible source checkpoint.
"""
import hashlib,json,math,sys
from pathlib import Path
BASE=Path(__file__).resolve().parent;sys.path.insert(0,str(BASE))
import plant_graph as plant
from legacy_plant_graph import graph as legacy_graph
from vascular_skin import Skin

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def audit(slug):
 cfg,axes,sites=plant.graph(slug);_,previous,prev_sites=legacy_graph(slug)
 assert [(x.id,x.parent,x.kind,x.order,x.terminal) for x in axes]==[(x.id,x.parent,x.kind,x.order,x.terminal) for x in previous]
 assert [(s['axis'],s['variant'],s['flower'],s['phase']) for s in sites]==[(s['axis'],s['variant'],s['flower'],s['phase']) for s in prev_sites]
 g=plant.validate(slug);sk=Skin(cfg,axes,slug);v=sk.positions(720);areas=[]
 for face in sk.faces:
  x=v[face[0]];area=sum(plant.norm(plant.cross(plant.sub(v[face[i]],x),plant.sub(v[face[i+1]],x)))*.5 for i in range(1,len(face)-1));areas.append(area)
 assert all(math.isfinite(x) and x>1e-12 for x in areas)
 roots=[]
 for i in sorted(sk.plans):
  a=axes[i]
  if a.kind=='root':
   vv=[v[j] for j,(axis,k,n) in enumerate(sk.descriptors) if axis==i and k==len(sk.plans[i]['us'])-1];assert vv and max(p[2] for p in vv)<0
   roots.append(dict(axis=i,last_ring_max_z_m=max(p[2] for p in vv),last_ring_min_z_m=min(p[2] for p in vv)))
 bounds={}
 for f in (1,36,85,140,180,263,365,720):
  pts=sk.positions(f);assert all(math.isfinite(x) for q in pts for x in q)
  lo=[min(x[j] for x in pts) for j in range(3)];hi=[max(x[j] for x in pts) for j in range(3)];bounds[str(f)]=dict(minimum_m=lo,maximum_m=hi)
 assert 0.06<bounds['1']['maximum_m'][2]<.15
 assert bounds['1']['minimum_m'][2]<0 and bounds['365']['minimum_m'][2]<0
 heights=[x['maximum_m'][2] for x in bounds.values()];assert all(b>=a-1e-6 for a,b in zip(heights,heights[1:]))
 return dict(taxon=cfg['taxon'],retained_legacy_axis_identity_count=len(axes),retained_legacy_site_identity_count=len(sites),graph=g,connected_skin=sk.proof,min_adult_face_area_square_m=min(areas),adult_nondegenerate_face_count=len(areas),actual_root_terminal_rings=roots,developmental_geometry_bounds=bounds,scope='Pure actual constructed geometry and metric/topological audit only. Native Blender author/reopen/scout and real visual judgement still pending.')

if __name__=='__main__':
 rec=dict(revision='V2 connected cambial anatomy pure source',source_pins={n:sha(BASE/n) for n in ('legacy_plant_graph.py','plant_graph.py','vascular_skin.py','audit_anatomy_source.py')},species=[audit(s) for s in plant.SPECIES],native_launched=False)
 print(json.dumps(rec,indent=2))
