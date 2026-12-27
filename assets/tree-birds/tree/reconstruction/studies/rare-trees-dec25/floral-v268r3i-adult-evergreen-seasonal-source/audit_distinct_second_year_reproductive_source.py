"""Actual original first cycle scalar schedules held exact, new branchlet
true local geometry and physical new flower location, old pod persistence."""
import argparse,sys,types,importlib.util,json,math,re
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser();p.add_argument('--engine',type=Path,required=True);p.add_argument('--vector-reference',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();sys.path.insert(0,str(a.engine))
sp=importlib.util.spec_from_file_location('vectorref',a.vector_reference);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);stub=types.ModuleType('mathutils');stub.Vector=m.Vector;sys.modules['mathutils']=stub
from plant_graph import graph
from animation_plan import flower_rows,flower_open_rows,flower_schedule,second_year_reproductive_plan,scale_rows,evaluated_scalar_rows
from organs import foliage_geo,second_year_branchlet_geo
M={n:i for i,n in enumerate(re.findall(r'material\("([A-Za-z0-9_]+)"',(a.engine/'author.py').read_text()))}
def val(rows,f):return float(np.interp(f,*zip(*rows)))
def compare(x,y,lo,hi):
 f=np.arange(lo,hi+1);assert np.max(np.abs(np.interp(f,*zip(*x))-np.interp(f,*zip(*y))))<1e-12;return len(f)
results=[]
for slug in ('rhododendron-arboreum','camellia-japonica'):
 c,axes,sites=graph(slug);rho=slug.startswith('rho');donors=[]
 for v in range(8):
  old,L=foliage_geo(rho,c,v,M);g,tip,tan,leaves=second_year_branchlet_geo(rho,c,v,M);base=np.array((0.,0.,L*(.82 if rho else .63)));tip=np.array(tip)+base;oldtip=np.array((0,0,L if rho else .9*L))
  separation=float(np.linalg.norm(tip-oldtip));assert separation>.045;r=.0025 if rho else .003
  # Source actual proximal 8-point tube ring must have centroid exactly
  # at the original living central old twig center, not floating.
  first=np.array(g.v[:8]);assert np.linalg.norm(first.mean(0))<1e-8
  assert len(g.f)>0 and len(leaves)==2 and all(r0>0 for _,_,r0,_,_ in leaves)
  donors.append(dict(variant=v,actual_prior_bloom_location_m=oldtip.tolist(),actual_new_bloom_location_m=tip.tolist(),separation_m=separation,actual_new_wood_vertices=len(g.v),actual_new_wood_faces=len(g.f),actual_new_branchlet_leaf_stations=[list(q)for q,_,_,_,_ in leaves]))
 counts=dict(original_flower_sites=0,actual_new_second_sites=0,old_fruit_sites=0,new_second_fruiting_sites=0,old_first_scalar_samples=0,new_second_scalar_samples=0)
 for i,s in enumerate(sites):
  if not s['flower']:continue
  counts['original_flower_sites']+=1;plan=second_year_reproductive_plan(i,s,rho);b,fl,fr,end=flower_rows(s,rho);opening=flower_open_rows(s,rho);_,_,_,re,_,shift=flower_schedule(s,rho)
  tracks=[(scale_rows(b),scale_rows(plan['old_bud']),end+7),(scale_rows(fl),scale_rows(plan['old_flower']),end),(opening,plan['old_opening'],end+4)]
  for x,y,last in tracks:
   counts['old_first_scalar_samples']+=compare(x,y,1,last)
  assert val(scale_rows(plan['old_flower']),720)<.00002
  if plan['selected']:
   counts['actual_new_second_sites']+=1;counts['new_second_fruiting_sites']+=s['phase']<.32
   assert plan['actual_new_stem_full']<565+shift
   assert val(scale_rows(plan['wood']),565+shift)>.999 and val(scale_rows(plan['leaf']),720)>.999
   for x,y in ((scale_rows(b),scale_rows(plan['new_bud'])),(scale_rows(fl),scale_rows(plan['new_flower'])),(opening,plan['new_opening'])):
    counts['new_second_scalar_samples']+=compare(x,y,re-1,720)
   assert val(scale_rows(plan['new_flower']),720)>.9
  if s['phase']<.32:
   counts['old_fruit_sites']+=1;assert val(scale_rows(plan['fruit']),720)>.999
   compare(scale_rows(fr),scale_rows(plan['fruit']),1,fr[-3][0])
 results.append(dict(species=slug,actual_physical_branchlet_variants=donors,counts=counts))
 print(slug,counts,flush=True)
a.output.write_text(json.dumps(dict(scope='Actual original first-cycle scalar samples exact, distinct new source branchlet positions and second cycle clocks; native/optical pending.',species=results),indent=2,sort_keys=True)+'\n')
