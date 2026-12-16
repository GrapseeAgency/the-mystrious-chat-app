"""Find the actual near calyces in the retained camera 84 composition."""
import bpy,json
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view as project
from mathutils import Vector as V
D=bpy.data;s=bpy.context.scene
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('84 ·'))
c=s.camera
out={}
for f in (646,668,679,696,726,1040,1068):
 s.frame_set(f);deps=bpy.context.evaluated_depsgraph_get();v=[]
 for o in s.objects:
  if o.type!='MESH' or 'Floret' not in o or o.hide_render or o.get('Site','')!='arm2.side2.shoot1/n6':continue
  ey=o.evaluated_get(deps);m=ey.data
  v0=[t.co.copy() for t in o.data.vertices[17:22]]
  k=o.data.shape_keys
  for dd in list(k.key_blocks)[1:]:
   for jj in range(5):v0[jj]+=float(dd.value)*(dd.data[jj+17].co-dd.relative_key.data[jj+17].co)
  where=ey.matrix_world@(sum(v0,V((0,0,0)))/5.)
  p=project(s,c,where)
  if 0<p.x<1 and 0<p.y<1:v.append({'name':o.name,'floret':o['Floret'],'xyz':where[:],'screen':p[:]})
 out[f]=v
 print(f,c.data.type,c.data.ortho_scale,len(v),sorted([(round(d['screen'][0],2),round(d['screen'][1],2),round(d['screen'][2],3),d['floret'],d['name'])for d in v],key=lambda r:(r[2],r[0]))[:8],flush=True)
Path('calyx-positions.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
