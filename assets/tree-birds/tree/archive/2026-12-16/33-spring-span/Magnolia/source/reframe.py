"""Find a clear camera through the *existing* canopy using native donor raycasts."""
import bpy,sys,math,json,hashlib
import numpy as np
from pathlib import Path
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
R=sys.argv[sys.argv.index('--')+1:];D=Path(R[0]);TAG=R[1];keys=R[2:]
q=json.loads((D/('old-leaf-register-'+TAG+'.json')).read_text())
with open(bpy.data.filepath,'rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()==q['parent']
s=next(x for x in bpy.data.scenes if x.name.startswith(TAG));bpy.context.window.scene=s
shots={k:(a,r)for a in q['entries'].values()for k,r in a['photos'].items()}
donors={}
def mesh_p(o):
 key=o.data.name
 if key not in donors:
  m=o.data;p=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',p);p=p.reshape(-1,3)
  m.calc_loop_triangles();tri=[list(t.vertices)for t in m.loop_triangles]
  b=BVHTree.FromPolygons(p.tolist(),tri,all_triangles=True)
  L=float(np.ptp(p[:,0]));m0=float(np.min(p[:,0]));W=float(np.max(abs(p[:,1])))
  test=[]
  for x,y in [(a,b)for a in (.24,.45,.65,.80)for b in (-.48,0,.48)]:
   pos=(m0+L*x,y*W)
   j=int(np.argmin(((p[:,0]-pos[0])/(L+.00001))**2+((p[:,1]-pos[1])/(W+.00001))**2))
   test.append(Vector(p[j]))
  donors[key]=(b,test)
 return donors[key]
def data_at(r):
 s.frame_set(r['actual_frame']);bpy.context.view_layer.update()
 dg=bpy.context.evaluated_depsgraph_get()
 T=Matrix(r['source_matrix']);M=T.translation
 own=None;best=.001
 nearby=[]
 for it in dg.object_instances:
  if not it.is_instance or not it.object.name.startswith('Blade '):continue
  A=it.matrix_world
  if (A.translation-M).length>.51:continue
  E=it.object
  delta=(A.translation-M).length
  b,p=mesh_p(E)
  if E.name==r['donor'] and delta<best:
   if own is not None:nearby.append(own[:2])
   inv=A.inverted_safe();own=(b,inv,p);best=delta
  else:nearby.append((b,A.inverted_safe()))
 assert own is not None,(r['donor'],r['actual_frame'])
 targets=[T@v for v in own[2]]
 return targets,nearby
def angle_candidates(T):
 xs,ys,zs=[a.normalized()for a in T.to_3x3().col]
 V=(.87*zs-.31*ys+.55*xs).normalized()
 u=[(V,.09)]
 for up in (1.,-1.):
  for x in (-.48,.17,.68):
   for y in (-.73,-.25,.25,.73):
    D=(up*.77*zs+x*xs+y*ys).normalized()
    u.append((D,.05+.01*up+.012*x))
 return u
def see(eye,targets,scatters):
    count=0
    for p in targets:
        clear=True
        for b,J in scatters:
            l0=J@eye;l1=J@p
            v=l1-l0;d=v.length
            if d<1e-9:continue
            ray,_,_,_=b.ray_cast(l0,v/d,d-1e-6)
            if ray is not None:
                clear=False;break
        count+=clear
    return count/len(targets)
def solve(key,series):
 a,r=shots[key];rows=[shots[t][1]for t in series]
 T=Matrix(r['source_matrix'])
 old=Matrix(r['view_matrix']);forward=old.to_3x3().col[2].normalized()
 pt=old.translation-forward*r['focus']
 dist=r['focus']*(1.05 if len(series)>1 else 1.)
 table=[]
 for x in rows:table.append(data_at(x))
 vv=[]
 for d,bias in angle_candidates(T):
  eye=pt+d*dist
  vis=[see(eye,p,t)for p,t in table]
  score=.58*min(vis)+.41*sum(vis)/len(vis)+.11*bias
  vv.append((score,d,vis))
 score,d,vis=max(vv,key=lambda x:x[0]);cam=d.to_track_quat('Z','Y').to_matrix().to_4x4();cam.translation=pt+d*dist
 print(TAG,key,', '.join(series),'visible',vis,flush=True)
 return dict(view_matrix=[list(t)for t in cam],focus=dist,lens=r['lens'],estimated_original_clear_fraction=vis,optic_method='Native leaf-donor BVH sight check on the unedited optical parent; scope is camera only.')
out={}
for k in keys:
 if k=='motion':
  a0,r=shots['Ease-12']
  r=r.copy();r['source_matrix']=shots['Ease-12'][1]['source_matrix']
  # Each fixed-frame row uses the native period-start lens anchored at day 12.
  # Individual old transforms need to be evaluated for the actual frame.
  W=shots['Mature-Settling'][0]
  from mathutils import Vector as V
  name=W['emitter'];idx=W['index']
  emitter=s.objects[name]
  M=next(m for m in emitter.modifiers if m.type=='NODES'and m.node_group.nodes.get('Rooted to the branch'))
  cp=emitter.copy();m=next(d for d in cp.modifiers if d.type=='NODES'and d.node_group.nodes.get('Rooted to the branch'))
  G=m.node_group.copy();m.node_group=G;s.collection.objects.link(cp);cp.hide_render=True
  rn=G.nodes['Rooted to the branch'];rt=G.nodes.new('GeometryNodeStoreNamedAttribute');rt.data_type='FLOAT';rt.domain='POINT'
  rt.inputs['Name'].default_value='Spring camera root selection'
  G.links.new(rn.inputs['Points'].links[0].from_socket,rt.inputs[0]);G.links.new(rn.inputs['Selection'].links[0].from_socket,rt.inputs['Value'])
  G.links.new(rt.outputs[0],next(n for n in G.nodes if n.type=='GROUP_OUTPUT').inputs[0])
  for i in range(8,17):
   name0='Ease-'+str(i)
   a,p=shots[name0]
   s.frame_set(p['actual_frame']);bpy.context.view_layer.update();g=bpy.context.evaluated_depsgraph_get()
   obj=cp.evaluated_get(g);L=obj.data.attributes['Spring camera root selection']
   q0=np.empty(len(L.data),'f');L.data.foreach_get('value',q0);ix=np.flatnonzero(q0>.5)
   rs=[j.matrix_world.copy()for j in g.object_instances if j.is_instance and j.parent.name==name and j.object.name.startswith('Blade ')]
   assert len(ix)==len(rs)
   p['source_matrix']=[list(row)for row in rs[int(np.where(ix==idx)[0][0])]]
  v=solve('Ease-12',['Ease-'+str(i)for i in (8,10,12,14,16)])
  for j in range(8,17):out['Ease-'+str(j)]=v
 else:out[k]=solve(k,[k])
o=D/('clear-optics-'+TAG+'.json')
o.write_text(json.dumps(dict(parent=q['parent'],views=out),indent=2,ensure_ascii=False,allow_nan=False)+'\n')
