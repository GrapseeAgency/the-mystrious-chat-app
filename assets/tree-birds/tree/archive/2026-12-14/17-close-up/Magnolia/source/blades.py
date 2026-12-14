"""Evaluate nursery blades and actual woody meshes at native Blender poses.
No modifications to input. NPZ is temporary working data for the angle trials.
"""
import bpy,sys,numpy as np,time,json,hashlib
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Matrix
start=time.time()
d,mode,*option=sys.argv[sys.argv.index('--')+1:]
out=Path(d);cache={};data={};labels={}
def xyz(v):
 co=np.empty(len(v)*3,'f');v.foreach_get('co',co);return co.reshape(-1,3)
def tri(m):
 m.calc_loop_triangles()
 ids=np.empty(len(m.loop_triangles)*3,'i');m.loop_triangles.foreach_get('vertices',ids)
 mi=np.empty(len(m.loop_triangles),'i');m.loop_triangles.foreach_get('material_index',mi)
 return ids.reshape(-1,3),mi
def point(co,M):
 return co@np.array(M)[:3,:3].T+np.array(M)[:3,3]
def meshxy(o):
 t,mi=tri(o.data)
 return point(xyz(o.data.vertices),o.matrix_world),t
for prefix,pp,root in [('01','Field / ','trunk'),('04','Profile / ','P / trunk')]:
 s=next(s for s in bpy.data.scenes if s.name.startswith(prefix))
 bpy.context.window.scene=s
 tags=pp+'Nursery flush'
 target=s.objects[tags]
 data[prefix]=[]
 probe=target.copy()
 probe.name='Survey • before foliage instances'
 probe.modifiers.remove(probe.modifiers[-1]);s.collection.objects.link(probe);probe.hide_render=True
 def attr(k):
  a=target.data.attributes[k].data; q=np.empty(len(a),dtype='f');a.foreach_get('value',q);return q
 age=np.flatnonzero(attr('born')<2.0)
 labels[prefix]={k:attr(k).tolist()for k in ('start','end','form','born','shoot index')}
 print(prefix,'nursery',age.tolist(),attr('form')[age].tolist(),flush=True)
 for fr in ([1280,1298,1319,1326,1341,1360,1390,1424,1445] if 'many' not in option else list(range(1260,1450,6))+[1319,1326]):
  s.frame_set(fr);dg=bpy.context.evaluated_depsgraph_get()
  patt=prefix+'_'+str(fr)+'_';rec={'frame':fr,'leaves':[]}
  a=s.objects[root].evaluated_get(dg)
  b=s.objects[pp+'Feather shoots'].evaluated_get(dg)
  v,f=meshxy(a);vv,ff=meshxy(b)
  sockets=probe.evaluated_get(dg);X=point(xyz(sockets.data.vertices),sockets.matrix_world)
  w=np.concatenate((v,vv));t=np.concatenate((f,ff+len(v)))
  wood=BVHTree.FromPolygons(w,t,all_triangles=True)
  cache[patt+'wood']=w;cache[patt+'woodTris']=t
  for item in dg.object_instances:
   if not item.is_instance or item.parent.name!=tags:continue
   ob=item.object
   if not ob.name.startswith('Blade '):continue
   raw=int(item.persistent_id[0]);pos=np.array(item.matrix_world.translation)
   delta=np.linalg.norm(X-pos,axis=1);j=int(np.argmin(delta));i=raw
   if delta[j]<.000001 and int(labels[prefix]['form'][j])==int(ob.name[6:8]):i=j
   name=patt+str(i)+'_'
   tr,mi=tri(ob.data);tr=tr[mi==0];co=xyz(ob.data.vertices)
   ind,flat=np.unique(tr,return_inverse=True);tr=flat.reshape(-1,3).astype('i');co=co[ind]
   mat=np.array(item.matrix_world)
   pts=point(co,mat)
   hits=BVHTree.FromPolygons(pts,tr,all_triangles=True).overlap(wood)
   rec['leaves'].append(dict(source=ob.name,station=i,instance_id=raw,closest_node=j,error_mm=round(1000*float(delta[j]),6),position=mat[:3,3].round(8).tolist(),trunk=sum(v[1]<len(f)for v in hits),shoot=sum(v[1]>=len(f)for v in hits)))
   if mode=='output':rec['leaves'][-1]['transform']=mat.tolist()
   cache[name+'xyz']=co;cache[name+'tri']=tr;cache[name+'world']=mat
  print(prefix,fr,round(time.time()-start,1),len(rec['leaves']),[(q['station'],q['source'][:8],q['trunk'],q['shoot'])for q in rec['leaves']if q['trunk']+q['shoot']],flush=True)
  data[prefix].append(rec)
  if fr==1319:print('Sources',[(q['station'],q['source'][:8])for q in rec['leaves']],flush=True)
sums={'sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'poses':data,'stations':labels}
(out/(mode+'-blades.json')).write_text(json.dumps(sums,indent=2,ensure_ascii=False)+'\n')
if 'cache' in option:np.savez(out/(mode+'.npz'),**cache)

