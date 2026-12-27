import argparse,sys,json,importlib.util,time
from pathlib import Path
p=argparse.ArgumentParser()
for n in 'prior','candidate','output':p.add_argument('--'+n,type=Path,required=True)
a=p.parse_args();sys.path.insert(0,str(a.candidate.resolve()))
from plant_graph import graph
import animation_plan as n
spec=importlib.util.spec_from_file_location('old_clock',a.prior/'animation_plan.py');o=importlib.util.module_from_spec(spec);spec.loader.exec_module(o)
result=[]
for slug in ('rhododendron-arboreum','camellia-japonica'):
 c,axes,sites=graph(slug);rho=slug.startswith('rho');cases=[]
 for i,s in enumerate(sites):
  if n.seasonal_renewal_site(s,rho):cases.append((i,'leaf',n.foliage_turnover_rows(s,rho),.68))
  if s['flower']:cases.append((i,'flower',n.flower_senescence_rows(s,rho),.64))
 t=time.monotonic();old=[o.member_detachment_date(r,th)for i,k,r,th in cases];oldtime=time.monotonic()-t
 t=time.monotonic();new=[n.member_detachment_date(r,th)for i,k,r,th in cases];newtime=time.monotonic()-t
 assert old==new and o.representative_seasonal_members(sites,rho)==n.representative_seasonal_members(sites,rho)
 l,f=n.representative_seasonal_members(sites,rho);dates=sorted({n.member_detachment_date(n.foliage_turnover_rows(sites[i],rho),.68)for i in l}|{n.member_detachment_date(n.flower_senescence_rows(sites[i],rho),.64)for i in f})
 assert len(dates)<=6
 row=dict(species=slug,actual_source_owners_queried=len(cases),all_original_scan_integer_dates_exact=True,actual_representative_leaf_ids=l,actual_representative_flower_ids=f,actual_natural_release_dates=dates,prior_scan_seconds=oldtime,exact_query_seconds=newtime)
 result.append(row);print(row,flush=True)
a.output.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
