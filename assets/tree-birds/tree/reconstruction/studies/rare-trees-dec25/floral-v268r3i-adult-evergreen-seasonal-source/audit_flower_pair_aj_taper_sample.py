"""Held localized geometry probe: only two existing juvenile dates/species.
No full shape-date scan, no native. Source report is not stock acceptance."""
import argparse,hashlib,json,pathlib,sys,math,collections
p=argparse.ArgumentParser();p.add_argument('candidate',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args()
sys.path.insert(0,str(a.candidate))
from plant_graph import graph
from vascular_skin_final import Skin
rows=[]
for slug in ('camellia-japonica','rhododendron-arboreum'):
 cfg,axes,sites=graph(slug);skin=Skin(cfg,axes,slug)
 for f in (115,180):
  p=skin.positions(f);r=skin._juvenile_taper_change_report
  rows.append({'species':slug,'frame':f,'changed_rings':len(r),'changed_axes':len({i for i,k in r}),'max_m':max((abs(x-y)for x,y in r.values()),default=0.),'rows':[[i,k,x,y]for (i,k),(x,y)in sorted(r.items())]})
  for (i,k),(x,y)in r.items():assert k not in skin._juvenile_taper_blocked[i] and .91*x<=y<=1.065*x
  print(slug,f,len(r),flush=True)
a.output.write_text(json.dumps({'source_only':True,'full_lifecycle_geometry_hold':True,'samples':rows},indent=2,sort_keys=True)+'\n')
