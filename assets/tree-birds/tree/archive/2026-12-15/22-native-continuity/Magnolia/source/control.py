"""Independent native readback: first spring through first winter, then the
inherited crown calendar and insertion points in both editable fields."""
from pathlib import Path
import sys, bpy, numpy as np, json, math, hashlib, collections
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
D=Path(sys.argv[sys.argv.index('--')+1])
book=json.loads((D/'first-wood.json').read_text())
def coords(obj):
 me=obj.data;x=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',x)
 T=np.asarray(obj.matrix_world);return x.reshape(-1,3)@T[:3,:3].T+T[:3,3]
def bvh(o):
 m=o.data;m.calc_loop_triangles()
 ids=np.empty(3*len(m.loop_triangles),dtype='i');m.loop_triangles.foreach_get('vertices',ids)
 return BVHTree.FromPolygons(coords(o),ids.reshape(-1,3),all_triangles=True)
def check(sc):
 code=sc.name[:2];q=book[code];bpy.context.window.scene=sc
 is_profile=code=='04'
 g={};p=[];w={};winter={};living=[];flying=[];dist=[]
 if is_profile:
  sc.render.resolution_x=752;sc.render.resolution_y=1482;sc.render.resolution_percentage=100
 bpy.context.view_layer.update()
 def active(o):
  ev=o.evaluated_get(dg)
  return not ev.hide_render and not ev.hide_viewport
 leader,shoot=[sc.objects[k]for k in q['wood']]
 mature=next(o for o in sc.objects if o.get('V67 ID')=='trunk')
 ftr=next(o for o in sc.objects if o.name.endswith('Feather shoots'))
 for f in sorted(set([961,962,965,969,974,980,987,994,1001,1008,1017,1022,1026,1030,1035,1041,1046,1051,1058,1063,1070,1072,1075,1079,1082,1085,*range(1087,1124),1127,1138,1143,1144,1145])):
  sc.frame_set(f);dg=bpy.context.evaluated_depsgraph_get()
  if f==961 and not active(mature):
   # Activate the saved secondary view layer before rechecking the survey.
   bpy.context.view_layer.update()
   sc.frame_set(960);sc.frame_set(961);dg=bpy.context.evaluated_depsgraph_get()
  if f in (961,962,1144,1145):
   print('Visibility',code,f,mature.name,leader.name,active(mature),active(leader),flush=True)
  assert active(mature)==(f in (961,1145)),(code,f,active(mature))
  assert active(leader)!=(f in (961,1145))
  if f==961:continue
  if f==1145:
   e1,e2=[coords(o.evaluated_get(dg)) for o in (mature,ftr)]
   check=np.array([np.max(np.linalg.norm(a-b,axis=1)) for a,b in zip([e1,e2],rest)])*1000
   assert np.max(check)<.003,(code,check)
   instances=np.array([np.array(i.matrix_world)for i in dg.object_instances if i.is_instance])
   assert len(instances)==8
   x=np.abs(np.array(seats)-instances)
   assert x.max()<1.e-4,(code,x.max())
   winter=dict(f1144_to_f1145_wood_max_millimetres=check.tolist(),matching_vertices=[len(e1),len(e2)],winter_organs=len(seats),max_abs_matrix_element_delta=float(x.max()))
   break
  e=leader.evaluated_get(dg);C=coords(e);arm=shoot.evaluated_get(dg)
  tr=float(e.matrix_world.translation.z)
  wood=bvh(e);sleeve=bvh(arm) if active(shoot)else None
  if f==1144:
   rest=[C,coords(arm)]
   seats=[np.array(sc.objects[k['name']].evaluated_get(dg).matrix_world)for k in q['dormant_sheaths_and_tips']]
  frame=dict(leader_mm=round(1000*float(C[:,2].max()-tr),4),first_arm_mm=0.,standing=0,loose=0,rest=0,leaf_origins={},contact_failures=[])
  if f<=1056:
   apex=sc.objects[q['dormant_sheaths_and_tips'][6]['name']].evaluated_get(dg)
   frame['terminal_contact']=len(wood.overlap(bvh(apex)))
   print('Apex',code,f,frame['terminal_contact'],flush=True)
  if sleeve:
   tip=coords(arm).reshape(28,10,3).mean(1)
   frame['first_arm_mm']=float(np.linalg.norm(np.diff(tip,axis=0),axis=1).sum()*1000)
   crossing=bool(wood.overlap(sleeve))
   frame['arm_skin_crosses']=crossing
   if not crossing:
    # A first-season side axis begins embedded in the leader. A mesh
    # intersection test alone cannot distinguish this from a floating tip.
    n=[]
    for step in [(1,.23,0.),(-1,-.23,0.),(-.12,1.,0.),(.12,-1.,0.)]:
     v=Vector(step).normalized();a=Vector(tip[0]);hits=0
     for _ in range(20):
      pt,_,_,_=wood.ray_cast(a,v,.12)
      if pt is None:break
      hits+=1;a=pt+v*.0000003
     n.append(hits)
    frame['heel_ray_crossings']=n
    frame['heel_distance_to_bark_mm']=wood.find_nearest(Vector(tip[0]))[3]*1000.
    print('Heel',code,f,n,frame['heel_distance_to_bark_mm'],flush=True)
   frame['arm_heel_inside_or_touching']=crossing or all(int(t)%2==1 for t in n)
  for rec in q['leaves']:
   ob=sc.objects[rec['name']]
   if not active(ob):continue
   o=ob.evaluated_get(dg)
   v=coords(o)
   origin=np.array(o.matrix_world.translation)
   frame['leaf_origins'][ob.name]=origin.tolist()
   if f<=rec['release']:
    frame['standing']+=1
    skin=sleeve if rec['side'] else wood
    touch=len(skin.overlap(bvh(o)))
    living.append([f,ob.name,touch])
    if not touch:frame['contact_failures'].append(ob.name)
   elif f<rec['settled']:frame['loose']+=1
   else:
    frame['rest']+=1
    dist.append(v[:,2].min()-tr)
  w[str(f)]=frame
  if f in (962,969,987,1017,1046,1070,1090,1100,1112,1144):print('Wood',code,f,frame['leader_mm'],frame['first_arm_mm'],frame['standing'],frame['loose'],frame['contact_failures'],flush=True)
 assert w['962']['leader_mm']<36 and w['1070']['leader_mm']>260.
 assert w['1070']['standing']==8 and w['1144']['standing']==0
 assert w['1017']['first_arm_mm']<1 and w['1070']['first_arm_mm']>45.
 return dict(frames=w,winter=winter,petioles_sampled=len(living),matched=sum(int(r[2]>0)for r in living),observations=living,
             floor_range_mm=[float(min(dist))*1e3,float(max(dist))*1e3])
results={'editable_SHA256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
         'method':'First-season dates in both scenes. Live contact means at least one two-sided triangle intersection between the moving leaf and the bearer, not a weld. The final two poses compare the frozen first winter to the regular trunk, side shoot, paired stipules and terminal buds at the first tick of year two. The resting plane is local to the plant; grass is not in the tests.'}
for s in bpy.data.scenes:
 if s.name.startswith(('01','04')):
  results[s.name[:2]]=check(s)
  print('SUMMARY',s.name,results[s.name[:2]]['matched'],results[s.name[:2]]['petioles_sampled'],results[s.name[:2]]['floor_range_mm'],flush=True)
(D/'first-year-control.json').write_text(json.dumps(results,indent=2,ensure_ascii=False)+'\n')
