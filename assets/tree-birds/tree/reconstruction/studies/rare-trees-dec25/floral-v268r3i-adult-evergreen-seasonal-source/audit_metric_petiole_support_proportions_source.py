"""Actual new individual leaf source tube radii and pivots, preserve blade
and true original material/topology, physical host support proportions."""
import argparse,sys,types,importlib.util,json,math,re
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser();p.add_argument('--engine',type=Path,required=True);p.add_argument('--vector-reference',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();sys.path.insert(0,str(a.engine))
sp=importlib.util.spec_from_file_location('vectorref',a.vector_reference);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);stub=types.ModuleType('mathutils');stub.Vector=m.Vector;sys.modules['mathutils']=stub
from plant_graph import graph
from organs import upper_individual_leaf_geo,supported_new_individual_leaf_geo
from seasonal_tip_renewal import renewal_branch_plan,leaf_seat_rows
M={n:i for i,n in enumerate(re.findall(r'material\("([A-Za-z0-9_]+)"',(a.engine/'author.py').read_text()))}
results=[]
for slug in ('rhododendron-arboreum','camellia-japonica'):
 c,axes,sites=graph(slug);rho=slug.startswith('rho');rows=[]
 def check(v,host,kind):
  old=upper_individual_leaf_geo(rho,c,v,M);new=supported_new_individual_leaf_geo(rho,c,v,M,host)
  assert old.v[18:]==new.v[18:] and old.f==new.f and old.mi==new.mi and old.leaf_pivots==new.leaf_pivots and new.fixed_renewal
  oldv=np.array(old.v[:18]).reshape(3,6,3);newv=np.array(new.v[:18]).reshape(3,6,3);oc=oldv.mean(1);nc=newv.mean(1)
  err=float(np.linalg.norm(oc-nc,axis=1).max());assert err<1e-9
  oldr=float(np.linalg.norm(oldv-oc[:,None,:],axis=2).max());newr=float(np.linalg.norm(newv-nc[:,None,:],axis=2).max());assert newr<=host*.720001
  rows.append(dict(kind=kind,variant=v,actual_host_radius_m=host,old_petiole_radius_m=oldr,new_petiole_radius_m=newr,actual_new_petiole_host_ratio=newr/host,actual_fixed_ring_center_error_m=err,actual_blade_vertices_exact=len(old.v)-18))
 for v in range(8):
  for j,host in enumerate((.00125*.76+.0009*.24,.0009*.45+.00062*.55)):check(v,host,'second_annual_'+str(j))
 for branch,members in renewal_branch_plan(axes,sites,rho):
  for m in members:check(m['variant'],m['radius']*.96,'adult_persistent_tip')
 results.append(dict(species=slug,actual_donors=rows))
 print(slug,len(rows),'max_ratio',max(x['actual_new_petiole_host_ratio']for x in rows),flush=True)
a.output.write_text(json.dumps(dict(scope='Actual physical new leaf tube dimensions; exact prior blade/topology/material and fixed ring centers; native/art pending.',species=results),indent=2,sort_keys=True)+'\n')
