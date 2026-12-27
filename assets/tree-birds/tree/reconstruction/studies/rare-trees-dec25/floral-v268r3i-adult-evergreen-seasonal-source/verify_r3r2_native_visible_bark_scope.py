"""Read-only actual native bark shell stock against evaluated Blender
Catmull-Clark wood surface. Root-authorized native execution only."""
import argparse,sys,hashlib,json,math
from pathlib import Path
import bpy
from mathutils import Vector
p=argparse.ArgumentParser()
for k in ('engine','input','manifest'):p.add_argument('--'+k,required=True,type=Path)
p.add_argument('--sha256',required=True);p.add_argument('--species',required=True);p.add_argument('--metric-cache',required=True,type=Path);p.add_argument('--metric-cache-sha256',required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
ref=json.loads(a.manifest.read_text());assert sha(a.input)==a.sha256 and all(sha(a.engine/n)==h for n,h in ref['prepared_source_sha256'].items())
sys.path.insert(0,str(a.engine));from plant_graph import graph,cross,sub,unit
from vascular_skin_final import Skin
from physical_bark_flakes import FlakePlan
from native_anatomy import shape_frames
cfg,axes,sites=graph(a.species);rho=a.species.startswith('rho');skin=Skin(cfg,axes,a.species);plan=FlakePlan(skin,rho)
bpy.ops.wm.open_mainfile(filepath=str(a.input),load_ui=False,use_scripts=False);sc=bpy.context.scene
core=sc.objects['Connected cambial wood | roots and scaffold'];shell=sc.objects['Real small species bark flakes | attached cambial shell']
assert shell['actual_species_flake_count']==len(plan.flakes) and len(shell.data.vertices)==14*len(plan.flakes)
assert [tuple(x.vertices)for x in shell.data.polygons]==plan.shell_faces
base=shape_frames();ff=sorted(set(base)|{(x+y)/2 for x,y in zip(base,base[1:])if y>=230 and y-x>=2})
assert list(shell['actual_shell_shape_source_frames'])==[float(x)for x in ff]
assert len(shell.data.shape_keys.key_blocks)==len(ff) and core.modifiers['Continuous bark and collar surface refinement'].levels==1
from array import array
cm=a.metric_cache/'source-cache-manifest.json';assert sha(cm)==a.metric_cache_sha256;cache=json.loads(cm.read_text())
assert cache['source_sha256']==ref['prepared_source_sha256'] and cache['bark_source_frames']==ff
full={}
for k,date in zip(shell.data.shape_keys.key_blocks,ff):
 q=array('f',[0.])*(len(k.data)*3);k.data.foreach_get('co',q);full[str(date)]=hashlib.sha256(q.tobytes()).hexdigest()
# JSON source date keys preserve int vs float; dict lookup canonicalizes
# numerically equal dates consistently in both exact lists.
assert full==cache['bark_frame_f32_sha256']
rows=[]
for f in (115,263,365,533,720):
 sc.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 co=core.evaluated_get(dg);sh=shell.evaluated_get(dg)
 pts=skin.positions(f);expected,rec=plan.positions(pts,f);fp=plan.face_points(pts)
 # Dormant shell may intentionally have exact viewport mirror; verify
 # its actual stored native shape coordinates, and evaluate visible shells
 # against actual Blender CC bark as before.
 if f==115 and shell.hide_viewport:
  rawkey=shell.data.shape_keys.key_blocks['Actual bark shell growth frame %07.2f'%f]
  err=max(math.dist(tuple(v.co),q)for v,q in zip(rawkey.data,expected))
 else:err=max(math.dist(tuple(v.co),q)for v,q in zip(sh.data.vertices,expected))
 assert err<4e-6
 if f==115:assert shell.hide_render and not any(r['age'] for r in rec)
 inside=[];outside=[]
 for k,(row,r) in enumerate(zip(plan.flakes,rec)):
  if r['age']<.20:continue
  P=plan.triangle(pts,fp,row);normal=Vector(unit(cross(sub(P[1],P[0]),sub(P[2],P[0]))))
  for j in range(7):
   bottom=sh.data.vertices[k*14+j].co;top=sh.data.vertices[k*14+7+j].co
   # Both points in core/shell world identity; cast from outside through
   # actual evaluated subdivision, not raw or predicted triangles.
   origin=top+normal*.006;hit,q,n,face=co.ray_cast(origin,-normal,distance=.012);assert hit
   base=(q-bottom).dot(normal);relief=(top-q).dot(normal)
   assert base>=-.000025 and relief>=-.000025
   assert relief<(.002 if rho else .0006)
   inside.append(base);outside.append(relief)
 rows.append(dict(frame=f,actual_native_shell_coordinate_error_m=err,actual_active_native_shell_rays=len(inside),actual_native_bottom_min_depth_m=min(inside)if inside else None,actual_native_top_min_relief_m=min(outside)if outside else None,actual_native_top_max_relief_m=max(outside)if outside else None))
assert rows[-1]['actual_active_native_shell_rays']==7*len(plan.flakes) and sha(a.input)==a.sha256
print('NATIVE_REOPEN_VERIFIED '+json.dumps(dict(species=a.species,sha256=a.sha256,actual_native_closed_shell_count=len(plan.flakes),actual_full_native_bark_shape_f32_sha256=full,actual_native_host_surface_rays=rows,source_sha256=ref['prepared_source_sha256'],scope='Actual native shell shape and evaluated host seating; art acceptance separate'),sort_keys=True),flush=True)
