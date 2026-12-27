import argparse,sys,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--engine',type=Path,required=True);p.add_argument('--species',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
sys.path.insert(0,str(a.engine.resolve()))
from plant_graph import graph,depth_fraction,length_fraction
from vascular_skin_final import Skin
from root_refinement import RootTerrain
from surface_floor import MeshGrade
import math
cfg,axes,sites=graph(a.species);skin=Skin(cfg,axes,a.species);roots={x.id for x in axes if x.kind=='root'}
terrain=RootTerrain(cfg,axes);g=terrain.grid();grade=MeshGrade(g,[(x,y,terrain.height(x,y))for x in g for y in g])
skin.plans={i:p for i,p in skin.plans.items() if i in roots|{0}};skin.descriptors=[x for x in skin.descriptors if x[0] in roots|{0}]
out=[]
for f in (1,36,65,85,115,140,180,205,235,263,365,720):
 pts=skin.positions(f);per=[]
 for i in sorted(roots):
  r=[(p,skin.plans[i]['us'][k],p[2]-grade.high(p[0],p[1]) if hasattr(grade,'high') else p[2]-grade.pair(p[0],p[1])[1]) for (j,k,t),p in zip(skin.descriptors,pts) if i==j]
  raised=[(p,u,h) for p,u,h in r if h>0]
  actual=[(p,u,h) for p,u,h in r if u<=length_fraction(axes[i],f)+1e-8]
  per.append(dict(axis=i,root_front=length_fraction(axes[i],f),root_depth=depth_fraction(axes[i],f),root_birth_ring_u=skin.plans[i]['us'][0],max_raise_m=max(h for p,u,h in r),root_tip_high_m=max(h for p,u,h in r if u==1),max_exposed_radius_m=max([math.hypot(p[0],p[1]) for p,u,h in raised]or[0]),exposed_rings=sorted(set(u for p,u,h in raised)),actual_ring_count=len(set(u for p,u,h in actual))))
 row=dict(frame=f,live_basal_bole_radius_m=cfg['base_radius']*depth_fraction(axes[0],f),root=per);out.append(row)
 print(f,'basal',round(row['live_basal_bole_radius_m'],4),'max raise',round(max(r['max_raise_m']for r in per),4),'spread',round(max(r['max_exposed_radius_m'] for r in per),4),'tip max',round(max(r['root_tip_high_m']for r in per),4),flush=True)
a.output.write_text(json.dumps(out,indent=2)+'\n')
