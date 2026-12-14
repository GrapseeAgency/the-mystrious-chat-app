"""Evaluate nursery blades and actual woody meshes at native Blender poses.
No modifications to input. NPZ is temporary working data for trajectory and light-leaf studies.
"""
import bpy,sys,numpy as np,time,json,hashlib
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Matrix
start=time.time()
d,mode,*option=sys.argv[sys.argv.index('--')+1:]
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
def survey(s,camera,dg,fr,w,t,owners):
    # 25x25 pinhole probes on the active laminae and nursery wood. These
    # diagnose gross camera drift such as an accidental tracker on a fixed
    # lens; they are not a substitute for looking at the rendered pictures.
    from mathutils import Vector
    obj=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith(camera))
    c=obj.evaluated_get(dg);original=json.loads((out/'unfurl.json').read_text())['organs'][obj.name]
    assert c.parent is None and not c.constraints
    pivot=c.matrix_world@Vector((0.,0.,-c.data.dof.focus_distance))
    target_delta=(pivot-Vector(original['aim'])).length*1000
    assert target_delta<.002 and c.data.sensor_fit=='HORIZONTAL'
    assert abs(c.data.sensor_width/c.data.lens*c.data.dof.focus_distance-original['width'])<1.e-5
    assert c.data.shift_x==0. and c.data.shift_y==0.
    X=np.concatenate(w);mesh=BVHTree.FromPolygons(X,np.concatenate(t),all_triangles=True)
    A=np.concatenate(owners)
    hits=[];hits6=0;eye=c.matrix_world.translation.copy()
    for z in range(-12,13):
        row=[]
        for j in range(-12,13):
            v=c.matrix_world.to_quaternion()@Vector((j*.04*c.data.sensor_width,z*.04*c.data.sensor_width,-c.data.lens))
            where,_,ix,_=mesh.ray_cast(eye,v.normalized())
            who=int(A[ix]) if ix is not None else -2
            row.append(who);hits6+=int(who==6)
        hits.append(row)
    print('Field',camera,fr,'station 06 samples',hits6,'of',25*25,'middle',hits[12][12],flush=True)
    return dict(camera=c.name,frame=fr,focus_offset_mm=target_delta,width_mm=1000*original['width'],
       source06_hits=hits6,centre_id=hits[12][12],sample_count=625,stations_on_grid=hits,
       scope='Pinhole camera over 25 by 25 equally spaced probes, bottom row first. Native evaluated first-flush lamina sheets and trunk/feather geometry, excluding fine ribs, buds, stalks, other scene geometry and depth of field. IDs 0+ are nursery station numbers; -1 wood; -2 no hit.')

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
 dates=[1280,1298,1319,1326,1341,1360,1390,1424,1445]
 if 'path' in option:dates=sorted(set(dates+[1275,1285,1294,1306,1434,1439,1441,1442,1443,1444,1446,1447,1448,1449,1450,1452,1455,1459]))
 if 'flight' in option:dates=sorted(set(dates+list(range(1438,1463))))
 if 'spot' in option:dates=([1275,1285,1294,1446,1447,1452]if prefix=='01'else[1275,1285,1294,1452])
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
  if optics:scope=[[w],[t],[np.full(len(t),-1)]];skip=len(w)
  # Rooted to the branch draws one stream in ascending active-point order.
  # Verify the native donor at each station; fail instead of guessing on a mismatch.
  idx=iter([int(j)for j in age if initial[j]<fr-1144])
  for item in dg.object_instances:
   if not item.is_instance or item.parent.name!=tags:continue
   ob=item.object
   if not ob.name.startswith('Blade '):continue
   original_id=int(item.persistent_id[0]);pos=np.array(item.matrix_world.translation)
   axis_gap=np.linalg.norm(X-pos,axis=1);j=int(np.argmin(axis_gap))
   stable=next(k for k in idx if int(form[k])==int(ob.name[6:8]))
   name=patt+str(stable)+'_'
   tr,mi=tri(ob.data)
   skin_id=next(i for i,slot in enumerate(ob.data.materials)if slot and slot.name.startswith('Blade '))
   tr=tr[mi==skin_id];co=xyz(ob.data.vertices)
   # Independently query the existing 18 secondary-vein ribbons and each
   # centreline point against the live blade of this donor after deformation.
   if prefix=='01' and fr in (1280,1319,1360,1424,1445) and name not in surfaces:
    raw=ob.data;assert 'Axil tissue' in raw.attributes
    kinds=np.empty(len(co),'f');raw.attributes['Axil tissue'].data.foreach_get('value',kinds)
    rad=np.empty(len(co)*3,'f');raw.attributes['Axil rail'].data.foreach_get('vector',rad)
    tips=np.flatnonzero(kinds>2.5)
    xx=np.flatnonzero((kinds>1.5)&(kinds<2.5))
    rail=co[xx]-rad.reshape(-1,3)[xx]
    assert len(tips)==(3060 if mode=='output' else 1530) and len(xx)==802
    skin=BVHTree.FromPolygons(co,tr,all_triangles=True)
    one=lambda Y:np.array([(skin.find_nearest(pt)[0]-__import__('mathutils').Vector(pt)).length for pt in Y])*1000
    delta=one(co[tips]);ribs=one(rail)
    if mode=='output':
        assert np.median(delta)<.034 and delta.max()<.051,(fr,name,delta.max())
        assert np.median(ribs)<.002 and ribs.max()<.01,(fr,name,ribs.max())
    surfaces[name]=dict(frame=fr,station=stable,source=ob.name,lamina_faces=len(tr),ribbon_vertices=len(tips),
      ribbon_mm_p50_95_100=np.percentile(delta,[50,95,100]).tolist(),midline_samples=len(rail),
      midline_mm_p50_95_100=np.percentile(ribs,[50,95,100]).tolist())
   ind,flat=np.unique(tr,return_inverse=True);tr=flat.reshape(-1,3).astype('i');co=co[ind]
   mat=np.array(item.matrix_world)
   pts=point(co,mat)
   if optics:
    scope[0].append(pts);scope[1].append(tr+skip);scope[2].append(np.full(len(tr),stable));skip+=len(pts)
   hits=BVHTree.FromPolygons(pts,tr,all_triangles=True).overlap(wood)
   rec['leaves'].append(dict(source=ob.name,station=stable,instance_id=original_id,tip_reach_mm=1000*float(np.max(np.linalg.norm(pts-mat[:3,3],axis=1))),closest_node=j,error_mm=round(1000*float(axis_gap[j]),6),position=mat[:3,3].round(8).tolist(),trunk=sum(v[1]<len(f)for v in hits),shoot=sum(v[1]>=len(f)for v in hits)))
   if mode in ('input','output'):rec['leaves'][-1]['transform']=mat.tolist()
   if fr in (1319,1326) and "cache" in option:
    cache[name+'raw']=xyz(ob.data.vertices)
   if 'cache' in option:cache[name+'xyz']=co;cache[name+'tri']=tr;cache[name+'world']=mat
  print(prefix,fr,round(time.time()-start,1),len(rec['leaves']),[(q['station'],q['source'][:8],q['trunk'],q['shoot'])for q in rec['leaves']if q['trunk']+q['shoot']],flush=True)
  data[prefix].append(rec)
  if optics:
   assert any(x['station']==6 for x in rec['leaves'])
   for camera in ['Pinnate','Network','Above'] if fr==1319 else ['Pinnate']:fields.append(survey(s,camera,dg,fr,*scope))
  if fr==1319:print('Sources',[(q['station'],q['source'][:8])for q in rec['leaves']],flush=True)
sums={'field_study':fields,'donor_survey':surfaces,'donor_scales':'Measured in donor space in millimetres before scale by host. Input rail is a mean of each cross-section, output rail is recomputed from evaluated lateral offset vectors. BVH nearest points are float precision.','sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'poses':data,'stations':labels}
(out/(mode+'-blades.json')).write_text(json.dumps(sums,indent=2,ensure_ascii=False)+'\n')
if 'cache' in option:np.savez(out/(mode+'.npz'),**cache)



