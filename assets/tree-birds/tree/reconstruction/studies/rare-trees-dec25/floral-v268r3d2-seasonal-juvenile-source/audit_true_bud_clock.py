import argparse,sys,json,importlib.util
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser();p.add_argument('--prior',type=Path,required=True);p.add_argument('--candidate',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
sys.path.insert(0,str(a.candidate.resolve()));from plant_graph import graph
import animation_plan as n
spec=importlib.util.spec_from_file_location('old_animation_plan',a.prior/'animation_plan.py');o=importlib.util.module_from_spec(spec);spec.loader.exec_module(o)
def wt(rows,f):return float(np.interp(f,*zip(*n.scale_rows(rows))))
out=[]
for slug in ('rhododendron-arboreum','camellia-japonica'):
 c,axes,sites=graph(slug);rho=slug.startswith('rho');flowers=[s for s in sites if s['flower']];old=[];new=[];first=[]
 for s in flowers:
  b0,f0,r0,end0=o.flower_rows(s,rho);b1,f1,r1,end1=n.flower_rows(s,rho)
  assert f0==f1 and r0==r1 and end0==end1 and o.flower_open_rows(s,rho)==n.flower_open_rows(s,rho)
  start,*_=n.flower_schedule(s,rho);assert dict(b1)[start-25]==dict(b0)[start-25] and dict(b1)[start-8]==dict(b0)[start-8] and dict(b1)[start-2]==dict(b0)[start-2]
  old.append(n.scale_rows(b0));new.append(n.scale_rows(b1));first.append(max(s['birth']+1,start-55))
 counts=[]
 for f in (1,36,85,115,140,180,205,235,263,280,300,320,365,390,407,533,648,720):
  old_active=sum(np.interp(f,*zip(*r))>.001 for r in old);new_active=sum(np.interp(f,*zip(*r))>.001 for r in new);counts.append(dict(frame=f,old_visible_reproductive_bud_actors=int(old_active),new_visible_reproductive_bud_actors=int(new_active)))
  if f<=263:assert new_active==0
 report=dict(species=slug,old_flower_and_fruit_and_actual_local_corolla_rows_exact=True,flower_actuator_count=len(flowers),earliest_actual_reproductive_bud_onset=min(first),source_actor_counts=counts,scope='Pure actual source schedule, zero premature visible young reproductive buds; native proof pending.')
 out.append(report);print(report,flush=True)
a.output.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
