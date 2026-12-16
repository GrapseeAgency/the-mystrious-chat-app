"""Independent full-precision native sample at the old seats, before release and on the same litter."""
import bpy,numpy as np,json,sys,hashlib
from pathlib import Path
A=sys.argv[sys.argv.index('--')+1:];TAG=A[0];D=Path(A[1]).resolve()
H=json.loads((D/'lamina-authoring.json').read_text())
NEW=D/'Magnolia-Lamina.blend'
def sha(p):
 with open(p,'rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(bpy.data.filepath)==H['parent_SHA256'] and sha(NEW)==H['master_SHA256']
Q=H['objects'][TAG]
def P(seq):
 x=np.empty(len(seq)*3,'<f4');seq.foreach_get('co',x);return x.reshape(-1,3)
def setf(s,f):
 s.frame_set(f);bpy.context.view_layer.update()
 return bpy.context.evaluated_depsgraph_get()
def ar(m):
 return np.asarray(m,dtype='<f4')
units={}
for j,q in enumerate(Q):
 f,d=q['visible'],q['release'];last=q['original_last_visible']
 for l,k in [(f,'initial'),(f+5,'opening'),(f+11,'opening'),(f+19,'opening'),(min(f+36,d-18),'expanded'),
             (d-9,'weathering'),(d-2,'original_before_release'),(d,'original_release'),(d+4,'original_flight'),
             (last,'original_rest')]:
  units.setdefault(l,[]).append((j,k))
 for l in (last+1,last+5,1200,1270):
  units.setdefault(l,[]).append((j,'litter'))
def collect(is_new):
 s=next(s for s in bpy.data.scenes if s.name.startswith(TAG));bpy.context.window.scene=s
 base=[s.objects[r['object']]for r in Q]
 floor=[next(o for o in s.objects if o.get('Afterlight source object')==r['object'])for r in Q]
 if is_new:
  assert all(len(o.modifiers)>0 and o.modifiers[-1].name==H['layer'] for o in base)
  assert all(not o.modifiers.get(H['layer']) for o in floor)
 records={}
 for k,items in sorted(units.items()):
  g=setf(s,k)
  for j,t in items:
   o=(floor if t=='litter' else base)[j]
   v=o.evaluated_get(g)
   q=P(v.data.vertices)
   assert len(q)==Q[j]['xyz_controls']
   records[(k,j,t)]=(q,ar(v.matrix_world),bool(v.hide_render))
 return records
old=collect(False)
bpy.ops.wm.open_mainfile(filepath=str(NEW),load_ui=False,use_scripts=False)
new=collect(True)
st=[]
for (f,j,t),A in old.items():
 B=new[(f,j,t)]
 p,q=A[0],B[0]
 M=A[1]
 assert A[2]==B[2] and np.array_equal(M,B[1]), (TAG,f,j,t,'socket matrix or timing')
 v=q-p
 keep=p[:,0]<=Q[j]['protected_X']
 assert np.array_equal(p[keep],q[keep]) and np.array_equal(p[:,0],q[:,0]),(TAG,f,j,t)
 delta=float(np.linalg.norm(v@M[:3,:3].T,axis=1).max())*1000.
 if t in ('initial','litter') or t.startswith('original_'):
  assert np.array_equal(p,q),(TAG,f,j,t,delta)
 else:
  assert delta>2e-5,(TAG,f,j,t,'no visible change',delta)
  assert delta<11.0,(TAG,f,j,t,delta)
 st.append(dict(frame=f,index=j,phase=t,visibility_unchanged=True,matrix_unchanged=True,
                root_anchors_checked=int(keep.sum()),old_width_native_mm=float(np.ptp(p[:,1]) * np.linalg.norm(M[:3,1]) *1000),
                new_width_native_mm=float(np.ptp(q[:,1]) * np.linalg.norm(M[:3,1]) *1000),max_world_position_change_mm=delta))
out=D/'proof'/('lamina-'+TAG+'.json');out.parent.mkdir(parents=True,exist_ok=True)
out.write_text(json.dumps(dict(parent_SHA256=H['parent_SHA256'],master_SHA256=H['master_SHA256'],planting=TAG,samples=st,
    exact_after_exit=sum(1 for w in st if w['max_world_position_change_mm']==0.),max_world_position_change_mm=max(w['max_world_position_change_mm']for w in st),
    unchanged_all_attachment_matrices=True,scope='Existing first leaf evaluated vertices at every listed pose; phase and matrix exact. Not a leaf/branch collision simulation or real biological clock.'),indent=2,ensure_ascii=False)+'\n')
print(out.name,len(st),max(w['max_world_position_change_mm']for w in st),flush=True)
