"""Verify actual additional source leaf positions, exact old graph, and
real timeline visibility; seasonal late cohorts preserve original actors."""
import argparse,sys,importlib.util,json,math
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser()
for n in ('previous','candidate','output'):p.add_argument('--'+n,type=Path,required=True)
a=p.parse_args();sys.path.insert(0,str(a.candidate))
from plant_graph import graph,validate,ArcPath,length_fraction
from animation_plan import scale_rows,upper_individual_leaf_rows
sp=importlib.util.spec_from_file_location('old_graph',a.previous/'plant_graph.py');old=importlib.util.module_from_spec(sp);sp.loader.exec_module(old)
results=[]
for slug in ('rhododendron-arboreum','camellia-japonica'):
 c,ax,sites=graph(slug);oc,oa,os=old.graph(slug);assert c==oc and ax==oa and sites[:len(os)]==os
 new=sites[len(os):];assert len(new)==12 and all(s['terminal_flush'] and s['individual_upper'] for s in new)
 rows=[]
 for i,s in enumerate(new,len(os)):
  path=ArcPath(ax[s['axis']].points,ax[s['axis']].radii);p,t,r=path.at(s['station']);assert p==s['point'] and t==s['tangent'] and length_fraction(ax[s['axis']],s['birth'])>=s['station']
  same=[x for x in sites if x is not s and x['axis']==s['axis'] and x.get('individual_upper')]
  sep=min(math.dist(p,x['point'])for x in same);assert sep>0.004
  rows.append(dict(site=i,host=s['axis'],station=s['station'],birth=s['birth'],actual_nearest_individual_leaf_seat_distance_m=sep,drop=s['fade_start'],actual_scale_f115=float(np.interp(115,*zip(*scale_rows(upper_individual_leaf_rows(s)))))))
 counts=[]
 for f in (65,85,100,115,140,180,205,365,430,500,720):
  visible=lambda x:sum(float(np.interp(f,*zip(*scale_rows(upper_individual_leaf_rows(s)))))>=.18 for s in x if s.get('individual_upper'))
  counts.append(dict(frame=f,prior_visible_true_individual_leaves=visible(os),actual_new_visible_true_individual_leaves=visible(new),candidate_visible_true_individual_leaves=visible(sites)))
 results.append(dict(species=slug,existing_axis_and_site_prefix_exact=True,individual_new_leaves=rows,actual_visible_source_counts=counts))
 print(slug,counts[3],flush=True)
a.output.write_text(json.dumps(dict(scope='Actual source graph physical stations and original actor visibility; no native optics.',species=results),indent=2,sort_keys=True)+'\n')
