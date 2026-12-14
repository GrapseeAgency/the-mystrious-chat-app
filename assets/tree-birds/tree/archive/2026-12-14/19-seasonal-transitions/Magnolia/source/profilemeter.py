"""Direct readback of the reopened Magnolia • Unfurl master, in Blender 4.3.2."""
import bpy,numpy as np,sys,time,json,math,hashlib
from pathlib import Path
from mathutils import Vector as V
D=Path(sys.argv[sys.argv.index('--')+1])
s,p=(next(q for q in bpy.data.scenes if q.name.startswith(k)) for k in ('01','04'))
def prop(m,k):
    a=m.attributes[k];v=a.data_type=='FLOAT_VECTOR';q=np.empty((len(a.data),3) if v else (len(a.data),),dtype='f')
    a.data.foreach_get('vector' if v else 'value',q.ravel())
    return q.astype('d')
def ar(v):
    q=np.empty((len(v),3),dtype='f');v.foreach_get('co',q.ravel());return q.astype('d')
def fw(obj,v):
    m=np.array(obj.matrix_world)
    return v@m[:3,:3].T+m[:3,3]
def length(q):return np.linalg.norm(q,axis=-1)
def on(sc,fr):
    if bpy.context.window.scene!=sc:bpy.context.window.scene=sc
    sc.frame_set(int(fr),subframe=float(fr-int(fr)))
    return bpy.context.evaluated_depsgraph_get()
def write(name,out):
    out.update(SHA256=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest())
    (D/(name+'.json')).write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
from bpy_extras.object_utils import world_to_camera_view
W,H=752,1482
N=next(o for o in p.objects if o.type=='CAMERA' and o.name.startswith('Nurse'))
M=next(o for o in p.objects if o.type=='CAMERA' and o.name.startswith('Mirror'))
p.render.resolution_x=W;p.render.resolution_y=H;p.render.resolution_percentage=100
def project(cam):
    u,v,_=world_to_camera_view(p,cam,V((0,0,0)))
    return np.array([u*W,(1-v)*H])
def frame(y,d):return 1144+(y-2)*365+d
steps=[frame(y,d) for y in range(2,26) for d in (1,78,182,365)]
extra=[1,11,231,485,1144,1244,1466,1588]
samples=sorted(steps+extra);data=[]
assert len(samples)==104
# Native camera readback: evaluate animation channels on an unlinked test
# lens to avoid recomputing the entire visible crown for each point.
label=N.copy();label.data=N.data.copy();label.animation_data_clear();label.data.animation_data_clear()
loc=sorted([f for f in N.animation_data.action.fcurves if f.data_path=='location'],key=lambda q:q.array_index)
zoom=N.data.animation_data.action.fcurves.find('ortho_scale')
assert len(loc)==3 and label.parent==None and not label.constraints and zoom and M.data.type=='ORTHO'
bpy.context.window.scene=p;p.frame_set(1326)
old=project(M)
for f in samples:
    tr=label.matrix_world.copy();tr.translation=V(tuple(k.evaluate(f)for k in loc));label.matrix_world=tr
    label.data.ortho_scale=zoom.evaluate(f)
    at=project(label);drift=float(length(at-old))
    if f in (1,1326,1509,1691,2056,2786,5602,9617):
        dg=on(p,f);real=project(N.evaluated_get(dg));assert length(real-at)<.003,(f,real,at)
    data.append(dict(frame=f,zoom=round(M.data.ortho_scale/label.data.ortho_scale,7),origin=at.tolist(),drift_px=drift))
assert abs(data[0]['zoom']-3.65)<1e-5 and data[-1]['zoom']==1.
result=dict(samples=len(samples),origin=old.tolist(),worst_px=max(r['drift_px']for r in data),measures=data,method='Projection of (0,0,0) at 752×1482. Matrix and orthographic scale read from native curves; eight spot checks against evaluated camera. Not a UI collision or performance test.')
print('Nurse',old,result['worst_px'],flush=True)
write('profile-meter',result)
assert result['worst_px']<.004



