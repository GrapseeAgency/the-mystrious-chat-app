"""Compare original and accelerated J51 actual full living owner tracks
and complete metric graph proof; raw shape source module exact J4a."""
import argparse,sys,hashlib,json,time,subprocess
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('previous','candidate','engine','output'):p.add_argument('--'+k,type=Path)
p.add_argument('--species',required=True);a=p.parse_args()
if a.engine:
 sys.path.insert(0,str(a.engine))
 from plant_graph import graph,validate,source_mounted_tracks
 from vascular_skin_final import Skin
 from native_anatomy import shape_frames
 t=time.monotonic();c,ax,sites=graph(a.species);metric=validate(a.species);skin=Skin(c,ax,a.species);tracks=source_mounted_tracks(skin,ax,sites,a.species,shape_frames())
 h=hashlib.sha256(json.dumps(tracks,separators=(',',':'),sort_keys=True).encode()).hexdigest()
 print(json.dumps(dict(metric=metric,topology=skin.proof,actual_owner_sha256=h,owner_count=len(tracks),dates=len(shape_frames()),elapsed_seconds=time.monotonic()-t),sort_keys=True));sys.exit()
docs=[]
for e in (a.previous,a.candidate):
 r=subprocess.run([sys.executable,str(Path(__file__).resolve()),'--engine',str(e),'--species',a.species],capture_output=True,text=True,check=True);docs.append(json.loads(r.stdout));print(a.species,e.name,docs[-1]['elapsed_seconds'],flush=True)
x,y=docs;assert x['owner_count']==84 and x['dates']==61
assert all(x[k]==y[k]for k in ('metric','topology','actual_owner_sha256','owner_count','dates'))
a.output.write_text(json.dumps(dict(scope='Actual original and accelerated full J51 owner tracks and graph proof byte exact; all previous source raw seat gates unchanged.',species=a.species,actual_old=x,actual_new=y),indent=2,sort_keys=True)+'\n')
