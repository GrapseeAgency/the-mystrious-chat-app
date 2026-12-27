"""Compare every original integer clock proof, native source vertex date,
and actual living owner coordinate track against exact prior source.
Run old/new isolated subprocesses; no native execution or reduced gate."""
import argparse,hashlib,json,subprocess,sys,time
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--previous',type=Path);p.add_argument('--candidate',type=Path);p.add_argument('--engine',type=Path);p.add_argument('--species',required=True);p.add_argument('--output',type=Path);a=p.parse_args()
if a.engine:
 sys.path.insert(0,str(a.engine))
 from plant_graph import graph,validate,source_mounted_tracks
 from vascular_skin_final import Skin
 from native_anatomy import shape_frames
 import array
 def h(v):return hashlib.sha256(array.array('d',(z for q in v for z in q)).tobytes()).hexdigest()
 t=time.monotonic();c,axes,sites=graph(a.species);metric=validate(a.species);skin=Skin(c,axes,a.species);g=time.monotonic()-t
 t=time.monotonic();frames=shape_frames();allframes={f:h(skin.positions(f))for f in frames};shape=time.monotonic()-t
 t=time.monotonic();tracks=source_mounted_tracks(skin,axes,sites,a.species,frames);owners=time.monotonic()-t
 track=hashlib.sha256(json.dumps(tracks,separators=(',',':'),sort_keys=True).encode()).hexdigest()
 print(json.dumps(dict(metric=metric,topology=skin.proof,shape_vertex_sha256=allframes,owner_track_sha256=track,owner_count=len(tracks),graph_seconds=g,shape_seconds=shape,owner_seconds=owners),sort_keys=True));sys.exit(0)
docs=[]
for e in (a.previous,a.candidate):
 r=subprocess.run([sys.executable,str(Path(__file__).resolve()),'--engine',str(e),'--species',a.species],check=True,capture_output=True,text=True)
 docs.append(json.loads(r.stdout));print(a.species,e.name,{k:v for k,v in docs[-1].items()if k.endswith('seconds')},flush=True)
old,new=docs
for k in ('metric','topology','shape_vertex_sha256','owner_track_sha256','owner_count'):assert old[k]==new[k],k
record=dict(scope='Every exact original sampled clock, source topology, 61 native shape vertex dates and living owner track byte-identical. Host performance timings descriptive; no native run.',species=a.species,actual_old=old,actual_new=new)
a.output.write_text(json.dumps(record,indent=2,sort_keys=True)+'\n')
