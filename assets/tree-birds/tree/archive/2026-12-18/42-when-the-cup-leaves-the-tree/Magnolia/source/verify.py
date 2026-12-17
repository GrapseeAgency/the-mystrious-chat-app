"""Complete in-memory native A/B; safe to repeat on independent exact candidate .blend."""
from pathlib import Path
import hashlib,sys,json,collections,bpy,numpy as np
S=sys.argv[sys.argv.index('--')+1:]
P=Path(S[0]);TAG=S[1]; C=Path(S[2]) if len(S)==3 else None
parent='1530c7af0b502fff8de4de9e6725e150cb1792dec2390e6e163e34b60d3ad4c4'
def h(p):
 with open(p,'rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert h(bpy.data.filepath)==parent
if C:assert h(C)==json.loads((P/'authoring.json').read_text())['master_sha256']
nms={'01':('Flower • before leaves','Field / Side flowers','Field / Early cups'),
     '04':('P / Flower • before leaves','Profile / Side flowers','Profile / Early cups')}[TAG]
grade={'01':0.,'04':-.044}[TAG]
FR=[962,1058,1144,1272,2604,3780,3790,3795,7094,9539,9614,9627,9633,9640,9648,9656,9674,9721,9826,9904] if TAG=='01' else [962,1058,1144,1272,2604,3780,3790,3795,7094,9539,9614,9627,9633,9638,9642,9645,9674,9721,9826,9904]
if C:FR=sorted(set(FR)|{483,491,800})
def shade():
 s=next(s for s in bpy.data.scenes if s.name.startswith(TAG));bpy.context.window.scene=s;return s
def arr(c,n,k,d):
 Q=np.empty(len(c)*n,d);c.foreach_get(k,Q);return Q.reshape(-1,n)
def digest(xx):
 q=hashlib.sha256()
 for x in xx:q.update(x if isinstance(x,bytes)else x.tobytes())
 return q.hexdigest()
def read_scene(s,f):
 s.frame_set(f);bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get()
 Q={}; rest=[]; ds={}
 for j in d.object_instances:
  if not j.is_instance:continue
  u,e=j.parent.name,j.object
  M=np.asarray(j.matrix_world,'<f4')
  if u not in nms or not e.name.startswith('Tepal '):
   rest.append((u+'\0'+e.name).encode()+M.tobytes())
   continue
  K=(u,e.name,tuple(j.persistent_id)[:6]); assert K not in Q
  Q[K]=M[:3].copy()
  if e.name not in ds:ds[e.name]=arr(e.data.vertices,3,'co','<f4')
 cams=[];direct=[]
 for o in sorted(s.objects,key=lambda o:o.name):
  if o.type=='CAMERA':
   e=o.evaluated_get(d)
   cams.append(o.name.encode()+np.array([*np.array(e.matrix_world).ravel(),e.data.lens,e.data.shift_x,e.data.shift_y,e.data.ortho_scale],'<f4').tobytes())
  if o.type=='MESH' and (o.get('V67 ID') or 'First Wood' in o.name or 'Afterlight / settled' in o.name or 'Root flare' in o.name):
   e=o.evaluated_get(d)
   direct.append(o.name.encode()+bytes([e.hide_render,e.hide_viewport])+np.asarray(e.matrix_world,'<f4').tobytes())
   if not(e.hide_render or e.hide_viewport):direct.append(arr(e.data.vertices,3,'co','<f4').tobytes())
 return Q,dict(cameras=digest(cams),branches_seedling_root_litter=digest(direct),other_visible_instances=digest(sorted(rest))),ds
original_file=bpy.data.filepath
old=shade();A={}
for f in FR:
 A[f]=read_scene(old,f);print(TAG,f,'exact parent petal count',len(A[f][0]),flush=True)
if C:
 bpy.ops.wm.open_mainfile(filepath=str(C.resolve()),load_ui=False,use_scripts=False)
else:
 bpy.ops.wm.open_mainfile(filepath=original_file,load_ui=False,use_scripts=False)
 sys_argv=sys.argv[:];sys.argv=[sys.argv[0],str(P)]
 a=P/'pilot.py';exec(compile(a.read_bytes(),str(a),'exec'),{'__file__':str(a),'__name__':'__main__'})
 sys.argv=sys_argv
scene=shade(); rows=[]
for f in FR:
 y,b,donors=read_scene(scene,f); old,a,ds=A[f]
 assert a==b,(TAG,f,'nontepal control changed',[(k,a[k],b[k])for k in a if a[k]!=b[k]])
 assert y.keys()==old.keys(),(TAG,f,'petal birth/retirement differs',len(y),len(old))
 assert ds.keys()==donors.keys() and all(np.array_equal(ds[k],donors[k])for k in ds),(TAG,f,'an original tepal donor changed')
 n=len(old); move=0
 S=collections.defaultdict(list)
 if n:
  K=list(old);W=np.stack([old[k]for k in K]);V=np.stack([y[k]for k in K])
  assert np.array_equal(W[:,:,3],V[:,:,3]),(TAG,f,'original center moved')
  different=np.any(W!=V,axis=(1,2));move=int(different.sum())
  if f<1145:assert not move,(TAG,f,'historical survey changed')
  sw=np.linalg.norm(W[:,:,:3],axis=1);sv=np.linalg.norm(V[:,:,:3],axis=1)
  norm=W[:,:,:3]/np.maximum(sw[:,None,:],1.e-7)
  newnorm=V[:,:,:3]/np.maximum(sv[:,None,:],1.e-7)
  if move:
   assert np.max(abs(norm[different]-newnorm[different]))<.000009,(TAG,f,'old rotation changed')
   assert float(W[different,2,3].max())<grade+.155,(TAG,f,'changed an above-ground body')
  scales=(sv/np.maximum(sw,1.e-7))[different]
  for i in np.flatnonzero(different): S[K[i][1]].append(i)
  floor=[]
  for dname,ids in S.items():
   J=np.asarray(ids,'i')
   oldlow=(W[J,2,:3]@ds[dname].T).min(axis=1)+W[J,2,3]
   newlow=(V[J,2,:3]@ds[dname].T).min(axis=1)+V[J,2,3]
   D=newlow-oldlow
   for ii,lo0,lo1,delta in zip(ids,oldlow,newlow,D):
    floor.append((float(lo0),float(lo1),float(delta),K[ii][0],K[ii][1],W[ii,:,3].tolist()))
  new_intrusions=[x for x in floor if x[0]>grade-.0015 and x[1]<grade-.0015]
  worst=min(floor,key=lambda x:x[2])if floor else None
  row=dict(frame=f,tepal_instances=n,settled_shape_changes=move,center_and_rotation_preserved=True,
       exact_unaffected=a,axis_change_p05_p50_p95=np.percentile(scales,[5,50,95],axis=0).tolist()if move else [],
       model_datum_m=grade,new_under_datum_count=len(new_intrusions),worst_support=worst)
 else:
  row=dict(frame=f,tepal_instances=0,settled_shape_changes=0,exact_unaffected=a)
 rows.append(row);print(TAG,f,'actual changes',move,'new low-count',row.get('new_under_datum_count',0),'worst',row.get('worst_support'),flush=True)
assert sum(z['settled_shape_changes']for z in rows)>100
out=P/(('exact-' if C else 'pilot-')+TAG+'.json')
assert not out.exists()
out.write_text(json.dumps(dict(scene=scene.name,Blender=bpy.app.version_string,baseline=parent,master=h(C)if C else None,dates=rows),indent=2,ensure_ascii=False))
