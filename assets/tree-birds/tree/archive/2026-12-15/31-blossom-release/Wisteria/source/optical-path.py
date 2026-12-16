"""Recover a temporary matching shot along the original Sawa flight.
Focus is derived from the unchanged petals, not from the new cup or stalk.
"""
import bpy,hashlib,json,math,os
from pathlib import Path
from mathutils import Vector
import numpy as np
D=bpy.data;s=bpy.context.scene
P=Path(os.environ.get('FOCUS','focus-floret.json'))
target=json.loads(P.read_text())
f0=int(target['launch']);land=int(target['land'])
a=D.objects[target['attached']];z=D.objects[target['flying']]
assert s.name.startswith('Sawa •') and a.data==z.data
frames=sorted(set([f0-2,f0-1,f0,f0+1,f0+2,f0+3,f0+5,f0+9,land]))
frames=[f for f in frames if f<target['last']]
cam0=next(c for c in s.objects if c.type=='CAMERA'and c.name.startswith('67 ·'))
def centre(o, de):
 q=o.evaluated_get(de)
 key=o.data.shape_keys;shape=key.reference_key
 base=np.array([shape.data[i].co[:] for i in range(27,152)])
 for b in list(key.key_blocks)[1:]:
  base+=float(b.value)*(np.array([b.data[i].co[:]for i in range(27,152)])-np.array([b.relative_key.data[i].co[:]for i in range(27,152)]))
 p=np.array(q.matrix_world);x=base@p[:3,:3].T+p[:3,3]
 return x.mean(0),x
shots={}
s.frame_set(f0);dep=bpy.context.evaluated_depsgraph_get();launch_center,_=centre(a,dep)
s.frame_set(f0+1);dep=bpy.context.evaluated_depsgraph_get();free_first,_=centre(z,dep)
static_center=Vector(launch_center*.60+free_first*.40)
fixed_rgb=cam0.matrix_world.to_quaternion()@Vector((0,0,1))
fixed_rgb=(fixed_rgb.normalized()+Vector((0,0,.10))).normalized()
for f in frames:
 s.frame_set(f);d=bpy.context.evaluated_depsgraph_get()
 item=a if f<=f0 else z;assert not item.hide_render
 center,cloud=centre(item,d)
 out=fixed_rgb.copy()
 # At the takeoff, lock the same camera across the held and first
 # free poses so the difference is visible against the same raceme.
 # Then frame the midpoint of the two exact trajectories.
 if f<=f0+1:c=static_center
 else:
  n=target['duration_frames'];t=f-f0
  shape=(t*(1.-t/n)**3/(1.-1./n)**3) if 0<=t<n else 0.
  adj=Vector(target['first_frame_additive_world_offset'])*shape
  c=Vector(center)+adj*.5
 if f==land:out=(out+Vector((0,0,.25))).normalized()
 dist=.32;eye=c+out*dist
 rot=(c-eye).to_track_quat('-Z','Y')
 shots[f]={'eye':eye[:],'rotation':rot[:],'focus':dist,'centre':c[:],'scope':'Temporary exact same camera transform for the two files'}
Path(os.environ.get('LENS','flight-lens.json')).write_text(json.dumps({'target':target,'orders':frames,'shots':shots,'width':680,'height':560,'optical_width':max(.145,target['maximum_native_offset_mm']*.001+.081)},indent=2,ensure_ascii=False)+'\n')
print('NATIVE FLIGHT LENS',a.name,z.name,f0,land,frames,flush=True)
