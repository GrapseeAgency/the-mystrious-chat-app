"""Exact source ring transfer and mature geometry preservation; no Blender/pixel claim."""
from pathlib import Path
import importlib.util,sys,argparse,json,math
p=argparse.ArgumentParser();p.add_argument('--previous',type=Path,required=True);p.add_argument('--candidate',type=Path,required=True);p.add_argument('--species',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
sys.path.insert(0,str(a.previous.resolve()))
from plant_graph import graph
from vascular_skin_final import Skin as Prior
spec=importlib.util.spec_from_file_location('candidate_skin',a.candidate/'vascular_skin_final.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
cfg,axes,_=graph(a.species);old=Prior(cfg,axes,a.species);new=m.Skin(cfg,axes,a.species)
assert old.faces==new.faces and old.descriptors==new.descriptors and old.proof==new.proof
roots={x.id for x in axes if x.kind=='root'}
# All changed vertices must belong to these roots; unchanged scene axes
# are established by identical graph and identical code on other axes.
idx=[j for j,(i,k,r) in enumerate(old.descriptors) if i in roots|{0}];lookup={j:k for k,j in enumerate(idx)}
faces=[tuple(lookup[j]for j in f)for f in old.faces if all(j in lookup for j in f)]
edges=sorted({tuple(sorted((x,y)))for f in faces for x,y in zip(f,f[1:]+f[:1])})
desc=[old.descriptors[j]for j in idx]
for s in old,new:
 s.plans={i:q for i,q in s.plans.items()if i in roots|{0}};s.descriptors=desc
rows=[]
for f in (1,36,65,85,100,115,140,160,180,205,235,263,365,720):
 v0=old.positions(f);v1=new.positions(f);ch=[];rings={}
 assert len(v0)==len(v1)==len(desc)
 for j,(a0,a1,d) in enumerate(zip(v0,v1,desc)):
  assert a0[:2]==a1[:2];delta=a0[2]-a1[2]
  assert delta>=-1e-12
  if d[0] not in roots or f>=263:assert a0==a1
  rings.setdefault(d[:2],[]).append(delta)
  if delta>1e-12:ch.append(delta)
 assert all(max(v)-min(v)<1e-12 for v in rings.values())
 e0=[math.dist(v0[x],v0[y])for x,y in edges];e1=[math.dist(v1[x],v1[y])for x,y in edges]
 ratios=[(b/a,a,b)for a,b in zip(e0,e1)if a>.001 and b>a+1e-7]
 row=dict(frame=f,changed_root_vertices=len(ch),max_ring_lowering_m=max(ch,default=0),max_edge_length_increased_m=max((b-a for a,b in zip(e0,e1)),default=0),worst_edge_stretch_ratio_over_1mm=max((r for r,_,_ in ratios),default=1),trunk_coordinates_exact=True,ring_xy_and_cross_section_exact=True)
 rows.append(row);print(f,row['changed_root_vertices'],round(row['max_ring_lowering_m'],4),round(row['max_edge_length_increased_m'],4),round(row['worst_edge_stretch_ratio_over_1mm'],3),flush=True)
a.output.write_text(json.dumps(dict(species=a.species,topology=old.proof,root_grade_transfer=rows,scope='Exact source-only juvenile root ring changes, mature trunk and root vertices exact from f263. No native float32 or optics.'),indent=2)+'\n')
