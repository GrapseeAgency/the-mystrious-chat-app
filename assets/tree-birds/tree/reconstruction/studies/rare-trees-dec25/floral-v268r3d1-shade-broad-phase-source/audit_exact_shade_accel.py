import argparse,sys,json,time,hashlib,importlib.util
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--prior',type=Path,required=True);p.add_argument('--candidate',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
sys.path.insert(0,str(a.prior.resolve()))
from plant_graph import graph
from root_refinement import RootTerrain
from surface_floor import MeshGrade,shade_blade_rows as old
spec=importlib.util.spec_from_file_location('new_floor',a.candidate/'surface_floor.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
out=[]
for slug in ('rhododendron-arboreum','camellia-japonica'):
 c,axes,sites=graph(slug);rho=slug.startswith('rho');soil=RootTerrain(c,axes);g=soil.grid();grade=MeshGrade(g,[(x,y,soil.height(x,y))for x in g for y in g])
 t=time.monotonic();a0=old(c,axes,grade,rho);t0=time.monotonic()-t;t=time.monotonic();a1=m.shade_blade_rows(c,axes,grade,rho);t1=time.monotonic()-t
 assert a0==a1
 rows=dict(species=slug,actual_all_blade_rows_equal=True,count=len(a0),canonical_rows_sha256=hashlib.sha256(json.dumps(a0,separators=(',',':')).encode()).hexdigest(),old_seconds=t0,new_seconds=t1)
 out.append(rows);print(rows,flush=True)
a.output.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
