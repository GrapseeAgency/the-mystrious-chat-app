"""Inspect native input donors, position carriers and node routes. No writes to the project."""
import bpy,numpy as np,json,sys,hashlib
from pathlib import Path
D=Path(sys.argv[sys.argv.index('--')+1])
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='3b5242b57f40bccc33481a0ace0a8bf016d6ad92dc4c1cdfb28e8954bbfc2a7f'
s,bank,p=(next(sc for sc in bpy.data.scenes if sc.name.startswith(q)) for q in ('01','03','04'))
def arr(a,field='co'):
 q=np.empty(len(a)*3,'f');a.foreach_get(field,q);return q.reshape(-1,3)
def read(a):
 if a.data_type=='FLOAT_VECTOR':return arr(a.data,'vector')
 if a.data_type not in ('FLOAT','INT','BOOLEAN'):return None
 r=np.empty(len(a.data),{'FLOAT':'f','INT':'i','BOOLEAN':'?'}[a.data_type]);a.data.foreach_get('value',r);return r
def graph(g):
 return {node.name:dict(type=node.bl_idname,op=str(getattr(node,'operation','')),inputs={str(k)+' '+i.name:([l.from_node.name+'.'+l.from_socket.name for l in i.links]if i.links else str(getattr(i,'default_value','')))for k,i in enumerate(node.inputs)if i.enabled and not i.is_unavailable})for node in g.nodes}
data={};pts={}
for t in bpy.data.node_groups:
 if 'ein' in t.name or 'Blade' in t.name:pts[t.name]=graph(t)
for sc in (s,p):
 tag=sc.name[:2];data[tag]={}
 for name in ['Nursery flush','Feather shoots','Circlet • stipule rings and leaf scars','trunk','trunk-0']:
  ob=next((o for o in sc.objects if (o.get('V67 ID')==name if name.startswith('trunk') else o.name.endswith(name))),None)
  if ob is None:continue
  row=dict(name=ob.name,count=len(ob.data.vertices),matrix=[list(r)for r in ob.matrix_world],mat=[m.name for m in ob.data.materials if m],attributes={a.name:(a.data_type,len(a.data))for a in ob.data.attributes},mods=[(m.name,m.type,getattr(getattr(m,'node_group',None),'name',None))for m in ob.modifiers])
  data[tag][name]=row
  if name=='Nursery flush':
   idx=np.flatnonzero(read(ob.data.attributes['born'])<2.0)
   row['sites']={'i':idx.tolist()}
   for a in ob.data.attributes:
    if a.name.startswith('.')or len(a.data)!=len(ob.data.vertices):continue
    v=read(a)
    if v is not None:row['sites'][a.name]=v[idx].tolist()
  if tag=='01':
    for m in ob.modifiers:
     if m.type=='NODES':pts[m.node_group.name]=graph(m.node_group)
 if tag=='01':
    data['cameras']={o.name:[round(x,4)for x in o.location]for o in sc.objects if o.type=='CAMERA'}
data['sculpts']={}
for o in bank.objects:
 if not o.name.startswith(('Stipule ','Blade ')):continue
 m=o.data
 mods=[(a.type,a.name)for a in o.modifiers];materials=[b.name for b in m.materials]
 row=dict(xyz=arr(m.vertices).tolist(),faces=[list(p.vertices)for p in m.polygons],material=[p.material_index for p in m.polygons],mods=mods,materials=materials)
 if m.shape_keys:
  row['keys']={q.name:arr(q.data).tolist()for q in m.shape_keys.key_blocks}
 if not o.name.startswith('Blade '):
  del row['faces'];del row['material'];del row['xyz']
 data['sculpts'][o.name]=row
for m in bpy.data.materials:
 if m.use_nodes and any(w in m.name for w in ['Blade 04','Stipule','oliv','Copper','Silk','Nerve','Stalk','Bark','petiole','Leaf','Twig','Vein','vein','Stamen','rosette']):pts[m.name]=graph(m.node_tree)
(D/'inspection.json').write_text(json.dumps(data,ensure_ascii=False))
(D/'routes.json').write_text(json.dumps(pts,ensure_ascii=False))
print('Inspected',len(data['sculpts']),len(pts))


import bpy,sys,numpy as np,time,json,hashlib
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Matrix
start=time.time()
mode='input';option=['cache'];d=str(D)
out=Path(d);cache={};data={};labels={};surfaces={};fields=[]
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
 form=attr('form');initial=attr('start')
 age=np.flatnonzero(attr('born')<2.0)
 labels[prefix]={k:attr(k)[age].tolist()for k in ('start','end','form','born','size','fall duration','shoot index')};labels[prefix]['index']=age.tolist()
 print(prefix,'nursery',age.tolist(),attr('form')[age].tolist(),flush=True)
 dates=[1275,1285,1294,1446,1447,1452] if prefix=='01' else [1275,1285,1294,1452]
 if 'path' in option:dates=sorted(set(dates+[1275,1285,1294,1306,1434,1439,1441,1442,1443,1444,1446,1447,1448,1449,1450,1452,1455,1459]))
 if 'flight' in option:dates=sorted(set(dates+list(range(1438,1463))))
 for fr in dates:
  s.frame_set(fr);dg=bpy.context.evaluated_depsgraph_get()
  patt=prefix+'_'+str(fr)+'_';rec={'frame':fr,'leaves':[]}
  a=s.objects[root].evaluated_get(dg)
  b=s.objects[pp+'Feather shoots'].evaluated_get(dg)
  v,f=meshxy(a);vv,ff=meshxy(b)
  sockets=probe.evaluated_get(dg);X=point(xyz(sockets.data.vertices),sockets.matrix_world)
  w=np.concatenate((v,vv));t=np.concatenate((f,ff+len(v)))
  wood=BVHTree.FromPolygons(w,t,all_triangles=True)
  cache[patt+'wood']=w;cache[patt+'woodTris']=t
  optics=(mode=='output' and prefix=='01' and fr in (1319,1390,1434))
  # Rooted to the branch draws one stream in ascending active-point order.
  # Verify the native donor at each station; fail instead of guessing on a mismatch.
  idx=iter([int(j)for j in age if initial[j]<fr-1144])
  seat=next(o for o in s.objects if o.name.endswith('Circlet • stipule rings and leaf scars')).evaluated_get(dg)
  yes=lambda n:np.array([u.value for u in seat.data.attributes[n].data])>.5
  for key in ['Socket','Spoke']:
   cache[patt+key]=np.array([x.vector[:]for x in seat.data.attributes[key].data])[yes('Focus')]
  cache[patt+'base']=xyz(seat.data.vertices)[yes('Focus')]
  if prefix=='01':
   cache[patt+'shapeFactors']=np.array([[ob.data.shape_keys.key_blocks[1].value,ob.data.shape_keys.key_blocks[2].value] for ob in sorted(bank.objects,key=lambda q:q.name)if ob.name.startswith('Blade ')])
   ob=bank.objects['Blade 11 • lamina and veins'].evaluated_get(dg)
   sheet=ob.data
   tr,j=tri(sheet)
   cache[patt+'allTri']=tr;cache[patt+'material']=j
   cache[patt+'normal']=np.array([v.normal[:]for v in sheet.vertices])
   cache[patt+'live']=xyz(sheet.vertices)
   for z in ('Axil tissue',):
    cache[patt+z]=np.array([a.value for a in sheet.attributes[z].data])

  for item in dg.object_instances:
   if not item.is_instance or item.parent.name!=tags:continue
   ob=item.object
   if not ob.name.startswith('Blade '):
    if ob.name.startswith('Stipule '):
      cache[patt+ob.name.split(' •')[0]+str(item.persistent_id[0])]=np.array(item.matrix_world)
    continue
   original_id=int(item.persistent_id[0]);pos=np.array(item.matrix_world.translation)
   axis_gap=np.linalg.norm(X-pos,axis=1);j=int(np.argmin(axis_gap))
   stable=next(k for k in idx if int(form[k])==int(ob.name[6:8]))
   name=patt+str(stable)+'_'
   tr,mi=tri(ob.data);tr=tr[mi==0];co=xyz(ob.data.vertices)
   ind,flat=np.unique(tr,return_inverse=True);tr=flat.reshape(-1,3).astype('i');co=co[ind]
   mat=np.array(item.matrix_world)
   pts=point(co,mat)
   hits=BVHTree.FromPolygons(pts,tr,all_triangles=True).overlap(wood)
   rec['leaves'].append(dict(source=ob.name,station=stable,instance_id=original_id,tip_reach_mm=1000*float(np.max(np.linalg.norm(pts-mat[:3,3],axis=1))),closest_node=j,error_mm=round(1000*float(axis_gap[j]),6),position=mat[:3,3].round(8).tolist(),trunk=sum(v[1]<len(f)for v in hits),shoot=sum(v[1]>=len(f)for v in hits)))
   if mode in ('input','output'):rec['leaves'][-1]['transform']=mat.tolist()
   cache[name+'raw']=xyz(ob.data.vertices)
   cache[name+'xyz']=co;cache[name+'tri']=tr;cache[name+'world']=mat
  print(prefix,fr,round(time.time()-start,1),len(rec['leaves']),[(q['station'],q['source'][:8],q['trunk'],q['shoot'])for q in rec['leaves']if q['trunk']+q['shoot']],flush=True)
  data[prefix].append(rec)

np.savez(D/'issue.npz',**cache)
print('Measured',len(cache),time.time()-start,flush=True)

