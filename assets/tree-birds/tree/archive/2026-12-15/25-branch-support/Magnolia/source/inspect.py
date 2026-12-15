import bpy,math,json,numpy as np,collections,sys
from mathutils import Vector as V
from pathlib import Path
D=Path(sys.argv[sys.argv.index('--')+1]);D.mkdir(parents=True,exist_ok=True)
s=next(s for s in bpy.data.scenes if s.name.startswith('01'));bpy.context.window.scene=s
s.frame_set(481);cam=next(o for o in s.objects if o.type=='CAMERA'and o.name.startswith('April •'))
s.camera=cam;s.render.resolution_x=s.render.resolution_y=640;s.render.resolution_percentage=100
bpy.context.view_layer.update();g=bpy.context.evaluated_depsgraph_get();C=cam.evaluated_get(g)
P=cam.calc_matrix_camera(g,x=640,y=640,scale_x=1.,scale_y=1.)
T=np.array(P@C.matrix_world.inverted())
iP=P.inverted()
N=np.array(C.matrix_world)
def ray(x,y):
 v=iP@V((2*x/640-1,1-2*y/640,-1.,1.))
 q=C.matrix_world@V((v.x/v.w,v.y/v.w,v.z/v.w))
 return C.matrix_world.translation,(q-C.matrix_world.translation).normalized()
def proj(p):
 X=np.c_[p,np.ones(len(p))]@T.T
 xy=X[:,:2]/X[:,3,None];xy[:,1]*=-1
 return (xy+1)*320
def ar(v,field='co',k=3,dtype='f'):
 X=np.empty(len(v)*k,dtype=dtype);v.foreach_get(field,X);return X.reshape(-1,k)
def M(obj):return np.array(obj.matrix_world)
for y,xc in [(452,305),(483,315),(502,321),(523,328),(541,336),(560,342),(576,349)]:
 hits=[]
 for x in range(xc-6,xc+7,2):
  hit,q,n,idx,ob,m=s.ray_cast(g,*ray(x,y),distance=9.)
  if hit and ob and not ob.name.startswith(('Tepal','Cup','Leaf','Bud')):
   hits.append(dict(x=x,name=ob.name,id=ob.get('V67 ID'),face=idx,pos=list(q)))
 print('RAY',y,json.dumps(hits,ensure_ascii=False),flush=True)
for name in ('Flower • before leaves','Field / Side flowers','Field / Early cups','Bud • winter casing','Field / Spur wood','Field / Feather shoots'):
 o=s.objects[name]
 attrs=[(x.name,x.data_type,x.domain)for x in o.data.attributes]
 print('OBJECT',name,len(o.data.vertices),[m.node_group.name if m.type=='NODES'else m.name for m in o.modifiers],attrs,dict((k,str(o[k]))for k in o.keys()),flush=True)
 if 'Spur wood' in name or 'Feather shoots' in name:
  ev=o.evaluated_get(g);v=ar(ev.data.vertices)@M(ev)[:3,:3].T+M(ev)[:3,3]
  uv=proj(v)
  pick=(uv[:,0]>280)&(uv[:,0]<369)&(uv[:,1]>427)&(uv[:,1]<620)
  print('VISIBLE',name,len(v),np.sum(pick),[a.name for a in ev.data.attributes],flush=True)
  if pick.any():
   out=np.c_[np.flatnonzero(pick),uv[pick],v[pick]]
   np.save(D/(name.split()[-1]+'.npy'),out)
 else:
  if name not in ('Flower • before leaves','Bud • winter casing'):continue
  m=o.data
  for k in m.attributes:
   if k.domain!='POINT' or k.name.startswith('.') or len(k.data)<=558:continue
   x=k.data[558]
   v=getattr(x,'value',None)
   if v is None:v=list(x.vector)
   print('REG',name,k.name,v,flush=True)
  print('SHAPE',name,[(k.name,list(k.data[558].co))for k in m.shape_keys.key_blocks[17:24]],flush=True)
# Source branch controls and projected native editable wood near the subject.
X=[];tags=[]
for o in s.objects:
 if o.get('V67 ID') is None:continue
 E=o.evaluated_get(g);m=E.data;Q=ar(m.vertices)
 if not len(Q):continue
 W=Q@M(E)[:3,:3].T+M(E)[:3,3];uv=proj(W)
 edge=ar(m.edges,'vertices',2,'i')
 ds=[]
 for y,x in [(452,305),(502,321),(541,336),(576,349)]:
  a=uv[edge[:,0]];b=uv[edge[:,1]];v=b-a
  q=np.array([x,y]);u=(np.sum((q-a)*v,axis=1)/np.maximum(np.sum(v*v,axis=1),1e-9)).clip(0,1)
  d=np.linalg.norm(a+v*u[:,None]-q,axis=1)
  ii=d.argmin()
  ds.append([float(d[ii]),[int(a)for a in edge[ii]],W[edge[ii]].tolist(),int(ii)])
 if min(i[0]for i in ds)<11.:
  X.append(dict(id=o['V67 ID'],parent=o.get('support'),name=o.name,n=len(W),base=len(o.data.vertices),branch_order=o.get('branch order'),ds=ds,world_bounds=[W.min(0).tolist(),W.max(0).tolist()]))
print('WOOD near lens',len(X),flush=True)
for e in sorted(X,key=lambda a:min(z[0]for z in a['ds']))[:23]:print(e,flush=True)
(D/'nearby-axes.json').write_text(json.dumps(X,indent=2,ensure_ascii=False)+'\n')
