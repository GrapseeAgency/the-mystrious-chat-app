"""Read registered whole-specimen and portrait cameras, not the default macro. No render."""
import bpy,sys,json,hashlib
from bpy_extras.object_utils import world_to_camera_view
from pathlib import Path
from mathutils import Vector
from itertools import product
import numpy as np

def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
parent,life_path,out=map(Path,sys.argv[sys.argv.index('--')+1:]);scene_src=Path(bpy.data.filepath)
life=json.loads(life_path.read_text());assert sha(parent)==life['source_sha256'] and sha(scene_src)==life['current_sha256']
requests={'Yoshino | growing leader':None,'Yoshino | whole specimen':None,'Profile | 390 × 844':(390,844)}
def take():
 D=bpy.data;S=bpy.context.scene
 rows=[]
 for r in life['observations']:
  f=r['frame'];S.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
  n=r['reference'];corners=[Vector(q)for q in product(*zip(n['wood_min_m'],n['wood_max_m']))]
  c={}
  for k,viewport in requests.items():
   S0=(S.render.resolution_x,S.render.resolution_y)
   if viewport:S.render.resolution_x,S.render.resolution_y=viewport
   o=D.objects[k].evaluated_get(dg);d=o.data
   q=np.asarray([world_to_camera_view(S,o,p)for p in corners]);assert np.isfinite(q).all()
   c[k]=dict(camera_world=[list(row)for row in o.matrix_world],native_lens_mm=d.lens,shift=[d.shift_x,d.shift_y],
        sensor=[d.sensor_width,d.sensor_height],canvas=[S.render.resolution_x,S.render.resolution_y],
        near_far=[d.clip_start,d.clip_end],permanent_wood_projected_world_box=[q.min(0).tolist(),q.max(0).tolist()])
   S.render.resolution_x,S.render.resolution_y=S0
  rows.append(dict(frame=f,stage=r['stage'],camera_controls=c))
 return rows
current=take();bpy.ops.wm.open_mainfile(filepath=str(parent.resolve()),load_ui=False,use_scripts=False);prior=take();assert current==prior
out.write_text(json.dumps(dict(source_sha256=life['source_sha256'],current_sha256=life['current_sha256'],
 exact_control_comparisons=len(current)*len(requests),poses=current,
 scope='Original named leader, specimen, and portrait lenses evaluated on the same before/after world-space permanent-wood envelopes. A bounding box is not a pixel silhouette or an actual device; box corners can extend outside a valid frame.'),ensure_ascii=False,indent=2)+'\n')
print('ORIGINAL NAMED LENSES EXACT',len(current)*len(requests),flush=True)
