"""Actual six original young site graph identities and scalar growth exact;
true individual species donor replaces large adult spray at original site."""
import argparse,sys,types,importlib.util,json,math,re
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser();p.add_argument('--previous',type=Path,required=True);p.add_argument('--candidate',type=Path,required=True);p.add_argument('--vector-reference',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();sys.path.insert(0,str(a.candidate))
def load(n,p):
 sp=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
stub=types.ModuleType('mathutils');stub.Vector=load('vectorref',a.vector_reference).Vector;sys.modules['mathutils']=stub
import plant_graph as pg
old=load('old_pg',a.previous/'plant_graph.py')
from organs import foliage_geo,juvenile_annual_leaf_geo
from animation_plan import foliage_rows,seedling_individual_growth_rows,seedling_individual_turnover_rows,scale_rows,member_detachment_date
M={n:i for i,n in enumerate(re.findall(r'material\("([A-Za-z0-9_]+)"',(a.candidate/'author.py').read_text()))}
results=[]
for slug in ('rhododendron-arboreum','camellia-japonica'):
 cfg,axes,sites=pg.graph(slug);c0,a0,s0=old.graph(slug);assert cfg==c0 and axes==a0 and sites==s0
 rows=[];rho=slug.startswith('rho')
 for i,s in enumerate(sites):
  if not pg.true_seedling_individual_site(s):continue
  g,_=foliage_geo(rho,cfg,s['variant'],M);q=juvenile_annual_leaf_geo(rho,cfg,s['variant'],M,True)
  assert g.leaf_count>1 and q.leaf_count==1 and len(q.senescence_members)==1
  fade=max(s['birth']+43,142+round(s['phase']*29));f=np.arange(1,fade+1)
  x=scale_rows(foliage_rows(s));y=scale_rows(seedling_individual_growth_rows(s))
  assert np.max(np.abs(np.interp(f,*zip(*x))-np.interp(f,*zip(*y))))<1e-12
  assert member_detachment_date(seedling_individual_turnover_rows(s),.999)==fade+48
  rows.append(dict(site=i,actual_old_donor_leaf_count=g.leaf_count,actual_new_donor_leaf_count=q.leaf_count,actual_axis=s['axis'],station=s['station'],birth=s['birth'],actual_original_growth_scalar_samples=len(f),actual_full_leaf_release=fade+48))
 assert len(rows)==6
 results.append(dict(species=slug,original_graph_ids_sites_all_exact=True,actual_six_sites=rows))
 print(slug,[(x['site'],x['actual_old_donor_leaf_count'])for x in rows],flush=True)
a.output.write_text(json.dumps(dict(scope='Exact original graph clocks and six old seedling site identities; actual donor source large adult sprays replaced with one true photosynthetic leaf and local abscission. Native/optical pending.',species=results),indent=2,sort_keys=True)+'\n')
