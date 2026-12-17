"""Read the same tree and its stored camera in both exact Blender files. This does not render."""
import bpy,sys,json,hashlib,numpy as np
from bpy_extras.object_utils import world_to_camera_view
from collections import Counter
from mathutils import Vector
from pathlib import Path

def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
parent,receipt,out=map(Path,sys.argv[sys.argv.index('--')+1:])
body=Path(bpy.data.filepath);j=json.loads(receipt.read_text());assert sha(body)==j['output_sha256'] and sha(parent)==j['input_sha256']
poses=[('first planted graft',1),('early growing stem',233),('juvenile scaffold',547),('established young canopy',843),
 ('first mature spring',1382),('summer canopy',1456),('autumn transition',1522),('winter rest',1567),
 ('return opening, half-step before',1590.5),('return opening',1591),('return opening, half-step after',1591.5),
 ('later spring, after pocket correction has ended',1623),('summer after return',1702)]
leaves={'04 • Leaf fans','06 • Whip and scaffold foliage','07 • Copper terminal flush','Fan | alternate blades',
'Nurse wood | alternating serrate blades','Renewal | petioles and blades','Short shoots | alternate foliage'}
corymbs={'03 • Axillary clusters','Fan | clustered flowers','Renewal | flowers on last year’s wood','Nurse wood | first axillary flowers'}
petals={'05 • Scattered petals','Fan | falling petals','Renewal | their petal fall'}
rest={'Original young autumn leaves | Under the Young Wood','Original autumn leaves | What Winter Keeps'}

def take(t):
 D=bpy.data;S=bpy.context.scene
 S.frame_set(int(t),subframe=t-int(t));bpy.context.view_layer.update()
 dg=bpy.context.evaluated_depsgraph_get()
 names=json.loads(S['source_wood_ids']);assert len(names)==1503 and names[0]=='TRUNK'
 wood=hashlib.sha256()
 def points(o):
  a=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',a)
  w=np.asarray(o.matrix_world);p=a.reshape(-1,3).astype('d')
  return p@w[:3,:3].T+w[:3,3]
 allwood=[]
 for n in names:
  o=D.objects[n].evaluated_get(dg)
  if o.hide_render or o.type!='MESH' or len(o.data.vertices)==0:continue
  M=np.asarray(o.matrix_world);bb=np.asarray(o.bound_box)
  if np.linalg.norm(np.ptp(bb@M[:3,:3].T,axis=0))<.001:continue
  x=points(o)
  if np.linalg.norm(np.ptp(x,axis=0))<.001:continue
  wood.update(n.encode());wood.update(x.tobytes());allwood.append(x)
 assert allwood
 trunk=D.objects['TRUNK'].evaluated_get(dg);v=points(trunk);z=.2
 E=np.empty(len(trunk.data.edges)*2,'i');trunk.data.edges.foreach_get('vertices',E)
 u,w=v[E.reshape(-1,2)].transpose(1,0,2);mask=(u[:,2]-z)*(w[:,2]-z)<0
 u,w=u[mask],w[mask];assert len(u)>4
 cross=u+(w-u)*((z-u[:,2])/(w[:,2]-u[:,2]))[:,None]
 xyz=np.concatenate(allwood,axis=0);low=xyz.min(0);high=xyz.max(0)
 C=S.camera.evaluated_get(dg);data=C.data
 M=np.asarray(C.matrix_world);intrinsic=[data.lens,data.sensor_width,data.sensor_height,data.shift_x,data.shift_y,data.type,S.render.resolution_x,S.render.resolution_y]
 proj=np.asarray([world_to_camera_view(S,C,Vector((x,y,z))) for x in (low[0],high[0]) for y in (low[1],high[1]) for z in (low[2],high[2])]);assert np.isfinite(proj).all()
 counts=Counter();scales=Counter()
 for q in dg.object_instances:
  if not q.is_instance or not q.parent:continue
  name=q.parent.original.name
  if name not in leaves|corymbs|petals|rest:continue
  m=q.matrix_world.copy()
  if abs(m.to_3x3().determinant())<=1.e-12:continue
  counts[name]+=1;scales[name]+=m.to_scale().length_squared
 select=lambda names:sum(counts[n]for n in names)
 return dict(whole_permanent_wood_pose_sha256=wood.hexdigest(),visible_permanent_axes=len(allwood),wood_min_m=low.tolist(),wood_max_m=high.tolist(),
   bole_span_at_20cm_mm=(np.ptp(cross[:,:2],axis=0)*1000).tolist(), camera=dict(name=C.name,world=M.tolist(),optics=intrinsic,
       projected_world_box_corners_ndc_xy=[proj.min(0)[:2].tolist(),proj.max(0)[:2].tolist()]),attached_leaf_instances=select(leaves),
   bloom_bank_instances=select(corymbs),petal_motion_bank_instances=select(petals),selected_floor_layer_instances=select(rest),
   bloom_bank_scale_area_proxy=sum(scales[n]for n in sorted(corymbs)))

def collect(mark):
 r=[]
 for label,f in poses:
  q=take(f);r.append(q);print('WHOLE LENS',mark,label,f,q['visible_permanent_axes'],q['attached_leaf_instances'],flush=True)
 return r
current=collect('edit')
bpy.ops.wm.open_mainfile(filepath=str(parent.resolve()),load_ui=False,use_scripts=False)
prior=collect('reference')
a=[]
for (name,f),p,q in zip(poses,prior,current,strict=True):
 can_change=1571<f<1619
 delta={k:dict(reference=p[k],edit=q[k])for k in p if p[k]!=q[k]}
 assert set(delta)<=({'bloom_bank_instances','bloom_bank_scale_area_proxy'} if can_change else set()),(name,f,list(delta))
 if can_change:assert abs(q['bloom_bank_scale_area_proxy']-p['bloom_bank_scale_area_proxy'])>1.,(f,delta)
 a.append(dict(stage=name,frame=f,reference=p,edition_differences=delta,wood_and_view_exact=True))
assert prior[0]['visible_permanent_axes']==1 and prior[5]['visible_permanent_axes']==1503
assert prior[5]['attached_leaf_instances']>prior[6]['attached_leaf_instances']>prior[7]['attached_leaf_instances']==0
assert prior[-2]['attached_leaf_instances']>0 and prior[-1]['attached_leaf_instances']>prior[-2]['attached_leaf_instances']
out.write_text(json.dumps(dict(source_sha256=j['input_sha256'],current_sha256=j['output_sha256'],same_native_tree_and_lens=True,
 observations=a,limits=['Exact decoded Blender samples, not a device or new frame renders.','Camera projected bound is the full permanent-wood world box, not an occlusion-resolved image silhouette.',
 'Most woody motion, leaf flutter and ground/season succession are inherited authored mechanics, not independently simulated.','Aperture follows normalized stage-scale rather than individual petals visibly unfolding. Short subframes exercise that phase entry, not a season-long dynamics or collision test.']),ensure_ascii=False,indent=2)+'\n')
print('WHOLE LIFECYCLE READBACK PASS',len(a),flush=True)
