"""Independent readback: shoot joint continuity, projected wind and actual
leaf-to-trunk triangle intersections. No animation code is imported here."""
import bpy, numpy as np, hashlib, json, math
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Euler, Quaternion
D=bpy.data;s=bpy.context.scene
before=s.name.startswith('Nebari')
sha=hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest()
if before:assert sha=='15356d3fce363fe67a26bd8025a59ca7dc1010a33867d8a58001e4ef7235ebb5'
else:assert s.name.startswith('Kasaneiro')
def fc(o,p,i=0):return o.animation_data.action.fcurves.find(p,index=i)
def xyz(vertices):
 q=np.empty(len(vertices)*3,dtype='f');vertices.foreach_get('co',q)
 return q.reshape(-1,3).astype('d')
def sampled(o):
 blocks=o.data.shape_keys;b=blocks.reference_key;base=xyz(b.data)
 diffs=[];fcs=[]
 for k in list(blocks.key_blocks)[1:]:
  assert k.relative_key==b and not k.vertex_group and not k.mute
  fcs.append(fc(blocks,k.path_from_id('value')));diffs.append(xyz(k.data)-base)
 data=np.stack(diffs).reshape(len(diffs),-1)
 return lambda f:base+(np.array([c.evaluate(f)for c in fcs])@data).reshape(-1,3)
def mat(o,p,f,n=3):return np.array([fc(o,p,a).evaluate(f)for a in range(n)])
def rot(o,f):
 q=Quaternion(tuple(mat(o,'rotation_quaternion',f,4))).normalized()
 return np.array(q.to_matrix(),float)
def digest(o):
 h=hashlib.sha256()
 for b in o.data.shape_keys.key_blocks:
  h.update(xyz(b.data).astype('f').tobytes())
 return h.hexdigest()
plant=next(k for k in D.collections if k.name.startswith('01  /  Standard'))
wood=[a for k in plant.children if k.name[:2] in ('01','09','10','13','18') for a in k.objects if a.type=='MESH']
shoots=[D.objects['Aerial runner • %02d'%i] for i in range(10,14)]
leaves=[D.objects['Unfurling pinna • %02d.%02d'%(i,j)] for i in range(10,14) for j in range(6)]
def evaluated(o,dep):
 q=o.evaluated_get(dep);M=np.array(q.matrix_world);data=q.data
 v=xyz(data.vertices)@M[:3,:3].T+M[:3,3];data.calc_loop_triangles()
 t=np.empty(len(data.loop_triangles)*3,'i');data.loop_triangles.foreach_get('vertices',t)
 return v,t.reshape(-1,3)
def bvh(pairs):
 vs=[];ts=[];n=0
 for v,t in pairs:vs.append(v);ts.append(t+n);n+=len(v)
 return BVHTree.FromPolygons(np.vstack(vs).tolist(),np.vstack(ts).tolist(),all_triangles=True)
def active(o):return not o.hide_render
collisions={}
for f in [425,445,466,496,527,560,690,726,1084]:
 s.frame_set(f);dep=bpy.context.evaluated_depsgraph_get()
 structural=[o for o in wood if active(o)]
 wh=bvh([evaluated(o,dep) for o in structural])
 visible=[o for o in leaves if active(o)]
 count=0;hits={}
 for o in visible:
  p=evaluated(o,dep)
  n=len(wh.overlap(bvh([p])))
  if n:hits[o.name]=n;count+=n
 collisions[f]={'leaves':len(visible),'structural_wood_objects':len(structural),'leaves_touching':len(hits),'intersecting_pairs':count,'pairs_by_leaf':hits}
 print('Triangulated control cages, frame',f,len(hits),'of',len(visible),'leaves cross the wood',count,'pairs',flush=True)
def signature(o):
 return {'parent':o.parent.name,'leaflets':o['Leaflets'],'shape_digest':digest(o),
 'visibility_curve':[[round(p.co.x,5),round(p.co.y,3)]for p in fc(o,'hide_render').keyframe_points]}
identity={o.name:signature(o) for o in leaves}
stems={q.name:{'origin':list(q.location),'timing':[[[round(k.co.x,5),round(k.co.y,4)] for k in c.keyframe_points]for c in q.data.shape_keys.animation_data.action.fcurves],
 'wind':[[[round(k.co.x,5),round(k.co.y,7)]for k in fc(q,'rotation_euler',i).keyframe_points]for i in range(3)]}for q in shoots}
report={'master_sha256':sha,'shoots':stems,'leaves':identity,'intersections':collisions,'scope':'Baked controls; native dependency graph, before render-only subdivision. Nine named frames of the four climbers versus visible meshes in collections 01,09,10,13,18 (main wood, leaders, braid, scars and training cuts). Counts intersecting triangle pairs, not unique collisions; no other leaf, animal, grass, or UI collision claim.'}
def ran(a):return dict(n=len(a),min=float(min(a)),max=float(max(a)))
if not before:
 joined=[];buds=[];supports=[];angles=[];minimum=[];lengths={}
 camera=next(o for o in s.objects if o.name.startswith('21 ·'))
 C0=np.array(camera.matrix_world.inverted());k0=float(camera['Height'])/camera.data.ortho_scale
 margin=np.full(4,1.e9);overlap=[];checked=0
 for i,wh in enumerate(shoots,10):
  base=sampled(wh)
  places={f:base(f).reshape(-1,6,3).mean(1) for f in range(400,467)}
  places[527]=base(527).reshape(-1,6,3).mean(1)
  lengths[i]=round(float(np.linalg.norm(np.diff(places[527],axis=0),axis=1).sum()*1000),2)
  Rworld={f:np.array(Euler(tuple(mat(wh,'rotation_euler',f)),'XYZ').to_matrix())for f in range(400,1093)}
  for j,o in enumerate(leaves[(i-10)*6:(i-9)*6]):
   bud=D.objects['Axillary bud • %02d.%02d'%(i,j)]
   assert o.parent==wh and bud.parent==wh
   u=(.092+.147*j)*38;k=int(u);w=u-k
   pt=sampled(o);ab=list(o['Hikari departure contact end']);assert len(ab)==6
   drop,hit,last,drop2,hit2,last2=ab
   pieces=[(drop,hit,last),(drop2,hit2,last2)]
   vis=fc(o,'hide_render');present=fc(bud,'hide_render')
   for f in range(400,1093):
    C=places.get(f,places[527]);joint=C[k]*(1-w)+C[k+1]*w
    if present.evaluate(f)<.5:buds.append(np.linalg.norm(joint-mat(bud,'location',f))*1000)
    if vis.evaluate(f)>.5:continue
    sz=mat(o,'scale',f);xyz0=mat(o,'location',f)
    q=rot(o,f);V=pt(f)*sz@q.T+xyz0
    R=Rworld[f]
    xy=((V@R.T+np.array(wh.location))@C0[:2,:3].T+C0[:2,3])*k0
    x=xy[:,0]+376.;y=741.5-xy[:,1]
    margin=np.minimum(margin,[x.min(),y.min(),752.-x.max(),1483.-y.max()])
    checked+=len(V)
    if np.any((y<59)|((x>209)&(x<359)&(y>466)&(y<536))|((x>24)&(x<566)&(y>565)&(y<609))|((x>52)&(x<290)&(y>630)&(y<1307))):
     overlap.append([o.name,f])
    if drop<f<=last or drop2<f<=last2:
     h=(float((V@R[2]).min())+wh.location.z-.018)*1000
     minimum.append(h)
     if hit<=f<=last or hit2<=f<=last2:supports.append(h)
    else:
     root=V[:5].mean(0)
     joined.append(float(np.linalg.norm(root-joint)*1000))
   ds=[math.degrees(math.acos(min(1.,max(-1.,float((np.trace(rot(o,f).T@rot(o,f+1))-1)/2))))) for f in range(495,530)]
   angles.append(float(max(ds)))
 report['profile_readback']={'vertices_checked_including_repeated_frames':checked,'closest_edge_by_side_LTRB_px':margin.tolist(),'UI_zone_hits_by_leaf_and_frame':overlap,'scope':'Only the 24 moving leaves, every visible integer frame in camera 21. Repeated vertices count repeatedly; UI zones as defined in audit.py.'}
 print(report['profile_readback'],flush=True)
 report['control_readback']={'attachments_mm':ran(joined),'axil_joint_mm':ran(buds),'settled_minimum_clearance_mm':ran(supports),'through_flight_minimum_clearance_mm':ran(minimum),'individual_peak_angular_travel_deg_per_frame_495_to_530':ran(angles),'shed_events':48,'cane_lengths_mm':lengths,'scope':'Whole frames only on these 24 original compounds. Re-evaluated shape-key bases with F-curves, object scale and rotation, and the parent’s rotation and translation for landing. The 18 mm plane is the studio ground, not runtime grass. The 4-frame held contacts are the lowest vertices of the animated control mesh. These keyframes do not simulate impacts with other falling leaves.'}
 print(report['control_readback'],flush=True)
Path(('nebari' if before else 'kasaneiro')+'-runners.json').write_text(json.dumps(report,indent=2))
if not before:
 assert min(margin)>0 and not overlap
 assert len(supports)==192 and len(minimum)==48*16
 assert min(supports)>.16 and max(supports)<.26 and min(minimum)>.13
 assert max(joined)<.01 and max(buds)<.01 and min(angles)>.1
 assert collisions[527]['leaves_touching']==0
