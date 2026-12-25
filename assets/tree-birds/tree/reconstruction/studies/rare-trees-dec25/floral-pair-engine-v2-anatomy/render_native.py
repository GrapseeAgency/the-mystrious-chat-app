"""Controlled exact-source native renderer entry. Parent reserves resource slot separately.
Run via trusted local Blender binary with --python-exit-code, bounded by supervisor.
No arbitrary scripts or downloads, no app changes, exclusive fresh output.
"""
import bpy,sys,json,argparse,hashlib,os
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--input',required=True);p.add_argument('--sha256',required=True);p.add_argument('--output',required=True)
p.add_argument('--frames',required=True,help='Comma-separated unique source frame numbers, at most six.')
p.add_argument('--camera',choices=['portrait','detail','root','branch'],default='portrait');p.add_argument('--samples',type=int,choices=[12,16,24,32],default=16)
a=p.parse_args(sys.argv[sys.argv.index("--")+1:])
q=Path(a.input);o=Path(a.output);fs=[int(x) for x in a.frames.split(',')]
assert 1<=len(fs)<=6 and len(fs)==len(set(fs)) and all(1<=f<=720 for f in fs)
assert hashlib.sha256(q.read_bytes()).hexdigest()==a.sha256
o.mkdir(parents=True,exist_ok=False)
bpy.ops.wm.open_mainfile(filepath=str(q),load_ui=False,use_scripts=False)
s=bpy.context.scene;assert s["taxon"].startswith(("Rhododendron","Camellia"))
assert s.render.resolution_x==360 and s.render.resolution_y==640 and s.render.resolution_percentage==100
assert not any(i.source=='FILE' and not i.packed_file for i in bpy.data.images)
s.camera=bpy.data.objects[{"portrait":"Main fixed root portrait","detail":"Detail camera • authored bloom anatomy","root":"Detail camera • living root flare","branch":"Detail camera • welded branch collar"}[a.camera]]
s.cycles.device='CPU';s.cycles.samples=a.samples;s.cycles.use_denoising=True;s.render.threads_mode='FIXED';s.render.threads=2
rows=[]
for f in fs:
 s.frame_set(f);s.render.filepath=str(o/("frame-%04d.png"%f));bpy.ops.render.render(write_still=True)
 pn=Path(s.render.filepath)
 assert pn.is_file() and pn.stat().st_size>1000
 rows.append(dict(frame=f,file=pn.name,size_bytes=pn.stat().st_size,sha256=hashlib.sha256(pn.read_bytes()).hexdigest()))
assert hashlib.sha256(q.read_bytes()).hexdigest()==a.sha256
(o/"complete.json").write_text(json.dumps(dict(scene_sha256=a.sha256,species=s["taxon"],camera=s.camera.name,samples=a.samples,width=360,height=640,outputs=rows,scope="actual native rendered frames; not complete film unless all intended samples accounted for"),indent=2)+"\n")
print("SEALED_NATIVE_FRAMES",len(rows))
