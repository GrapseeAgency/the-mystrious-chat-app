"""Exact pure original branch-site clock census for evidence-backed V243 candidate.
No Blender process or rendered geometry, no native claims. Every source
pioneer donor remains unchanged; measure source arc gap and already reached
existing site visibility without creating extra leaf/canopy geometry.
"""
from pathlib import Path
import hashlib,sys,json,statistics,math
D=Path(__file__).resolve().parent;E=D.parent/'floral-pair-engine-v2.3-root-ribs'
sys.path.insert(0,str(E));sys.path.insert(0,str(D))
from plant_graph import graph,ArcPath,length_fraction,reach_frame
from animation_plan import pioneer_rows,scale_rows
from phenology_verify_plan import at
from branch_flush_plan import target,candidate_rows
F=(140,180,205,258,365,648,720)
results=[]
for slug in ('camellia-japonica','rhododendron-arboreum'):
 rho=slug.startswith('rho');cfg,axes,sites=graph(slug);by={};same_after=0;targets=0
 for i,s in enumerate(sites):
  a=axes[s['axis']]
  if not target(a,s):continue
  old=scale_rows(pioneer_rows(s));new=scale_rows(candidate_rows(a,s,rho))
  assert s['birth']==reach_frame(a,s['station'])+3
  b=s['birth']
  assert all(at(old,f)==at(new,f) for f in range(1,b)) and all(at(old,f)==at(new,f) for f in range(b+30,721))
  assert all(at(new,f)>=at(old,f)-1e-12 for f in range(b,b+31))
  assert at(new,b-1)<=.00001 and at(old,b-1)<=.00001
  same_after+=1;targets+=1;by.setdefault(a.id,[]).append((i,s,old,new))
 census=[]
 for f in F:
  orders=[]
  for order in (1,2,3):
   oldg=[];newg=[];reachable_axes=0;old_bare=0;new_bare=0;oldcounts=[0,0];newcounts=[0,0];reached=0;unreached_new_vis=0;gap_improvements=0
   for ai,qs in by.items():
    a=axes[ai]
    if a.order!=order:continue
    front=length_fraction(a,f)
    if front<=.04:continue
    p=ArcPath(a.points,a.radii)
    available=[(i,s,o,n) for i,s,o,n in qs if s['station']<=front+1e-12 and s['birth']<=f]
    unreached_new_vis+=sum(at(n,f)>.05 and s['station']>front+1e-12 for i,s,o,n in qs)
    if not available:continue
    reachable_axes+=1;reached+=len(available);old_sub=[];new_sub=[]
    for i,s,old,new in available:
     x=at(old,f);y=at(new,f)
     for k,t in enumerate((.05,.45)):oldcounts[k]+=x>t;newcounts[k]+=y>t
     if x>.45:old_sub.append(s['station'])
     if y>.45:new_sub.append(s['station'])
    old_bare+=not old_sub;new_bare+=not new_sub
    og=(front-max(old_sub,default=0.))*p.length;ng=(front-max(new_sub,default=0.))*p.length
    assert ng<=og+1e-10;oldg.append(og);newg.append(ng);gap_improvements+=ng<og-1e-10
   assert unreached_new_vis==0 and new_bare<=old_bare and newcounts[1]>=oldcounts[1]
   orders.append(dict(branch_order=order,axes_with_at_least_one_actual_reached_birth_site=reachable_axes,reached_existing_leaf_sites=reached,old_visible_early_cohorts=oldcounts[0],new_visible_early_cohorts=newcounts[0],old_substantial_cohorts=oldcounts[1],new_substantial_cohorts=newcounts[1],old_no_substantial_leaf_axis_count=old_bare,new_no_substantial_leaf_axis_count=new_bare,old_median_substantial_front_gap_m=statistics.median(oldg)if oldg else None,new_median_substantial_front_gap_m=statistics.median(newg)if newg else None,axes_with_shorter_actual_source_front_gap=gap_improvements,unreached_visible_candidate_count=unreached_new_vis))
  census.append(dict(frame=f,branch_orders=orders))
 result=dict(species=slug,original_axis_count=len(axes),original_site_count=len(sites),target_existing_pioneer_cohorts=targets,existing_actual_axes_with_target_cohorts=len(by),unchanged_all_before_actual_birth_and_after_birth_plus_30=same_after,additional_leaf_instances=0,unchanged_adult_crown_flower_root_geometry=True,census=census)
 results.append(result)
 row=next(q for q in census if q['frame']==180);print(slug,targets,[(x['branch_order'],x['old_substantial_cohorts'],x['new_substantial_cohorts'],x['old_no_substantial_leaf_axis_count'],x['new_no_substantial_leaf_axis_count'])for x in row['branch_orders']],file=sys.stderr)
print(json.dumps(dict(scope='Pure exact source schedule comparison of old and candidate unchanged pioneer leaf sites. No native launch, render or botanical field-calendar claim.',native_launch=False,species=results),indent=2))
