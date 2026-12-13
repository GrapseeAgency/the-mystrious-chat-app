"""Evaluate the saved native project, not the author's in-memory mesh arrays."""
import bpy,sys,json,numpy as np,hashlib
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree as BV
src=Path(bpy.data.filepath);s=bpy.context.scene
W={o.name:o for o in bpy.data.collections['01 Woody organs'].objects};clocks=json.loads(s['growth_samples'])
ages=[int(f)for f in clocks.keys()]
expected=json.loads(Path(__file__).with_name('wood-stations.json').read_text())
assert len(W)==1503 and len(ages)==32 and not bpy.data.libraries
assert all(o['persistent_id']==n and o.data.shape_keys for n,o in W.items())
assert all(tuple(o.scale)==(1.,1.,1.)for o in W.values())
S={'file':src.name,'sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'derived_from_sha256':s['source_revision_sha256'],'source_git':s['source_commit'],'blender':bpy.app.version_string,'native_members':len(W),'all_scales_unit':True,'external_libraries':0,'growth_samples':[],'seasons':[]}
# Exact projected envelope of each template's conservative oriented box, including flying matter.
# Exclude only the infinite studio floor; grass on top of it is included in the profile fit.
C=s.camera
assert C.data.type=='ORTHO' and C.data.sensor_fit=='VERTICAL'
Cam=np.array(C.matrix_world.inverted(),dtype='d')
sizes=[(360,640),(390,844),(430,932)]
Z=C.data.ortho_scale
S['vertical_ortho_span_m']=Z;S['layouts']={}
for x,y in sizes:S['layouts'][f'{x}x{y}']={'size':[x,y],'reserved_left_top_right_bottom':[12,round(y*.10),12,round(y*.11)],'minimum_remaining_clearance_px':[9999]*4}
def closest_signed(B,P):
 p,n,_,d=B.find_nearest(P)
 return ((P-p).dot(n),d)
def sample_structure(f):
 s.frame_set(f);g=bpy.context.evaluated_depsgraph_get()
 roots={};bv={};top=0;count=0;collapsed=[]
 for n,o in W.items():
  view=o.evaluated_get(g)
  if max(view.dimensions[:])<=.00001:
   collapsed.append(max(view.dimensions[:]))
   continue
  v=[p.co.copy()for p in view.data.vertices];roots[n]=v
  bv[n]=BV.FromPolygons(v,[tuple(q.vertices)for q in view.data.polygons])
  top=max(top,max(p.z for p in v));count+=len(v)
 report={'frame':f,'max_collapsed_span_micrometres':round(max(collapsed,default=0)*1e6,3),'active_members':len(roots),'top_of_source_wood_m':round(top,5),'surface_contact':0,'basal_embed_or_shared_seam':0,'gaps_over_0.01_mm':[]}
 for n,v in roots.items():
  if n=='TRUNK':continue
  q=W[n]['parent_id']
  if q not in roots:
   report['gaps_over_0.01_mm'].append([n,'parent missing']);continue
  if bv[n].overlap(bv[q]):report['surface_contact']+=1;continue
  d=[closest_signed(bv[q],p) for p in v]
  if min(a for a,b in d)<.00001 or min(b for a,b in d)<.00001:report['basal_embed_or_shared_seam']+=1
  else:report['gaps_over_0.01_mm'].append([n,round(1000*min(b for a,b in d),4)])
 if f in ages:
  report['model_age']=clocks[str(f)]
  digest=hashlib.sha256(('\n'.join(sorted(roots))).encode()).hexdigest()
  report['active_source_ids_match']=(digest==expected[str(f)]['sorted_ids_sha256'])
 if f<=73:
  cap=bpy.data.objects['Scion | extending apical tip'];report['leader_cap_contact']=bool(bv['TRUNK'].overlap(BV.FromObject(cap,g)))
 print('WOOD',f,len(roots),report['gaps_over_0.01_mm'][:5],flush=True);S['growth_samples'].append(report)
def sample_season(f):
 s.frame_set(f);g=bpy.context.evaluated_depsgraph_get()
 templates={};rows=[];points=[];clusters=flowers=blades=spurs=petals=buds=0
 for item in g.object_instances:
  ob=item.object
  if not item.is_instance:
   if ob.name in W and max(ob.dimensions)>1.e-5 or ob.name in ('Short grasses at the drip line','Scion | extending apical tip'):
    points.extend([tuple(item.matrix_world@V(p))for p in ob.bound_box])
   continue
  n=ob.name
  if n not in templates:
   box=np.array(ob.bound_box);mn=box.min(0);mx=box.max(0)
   templates[n]=(len(templates),.5*(mn+mx),.5*(mx-mn))
  i=templates[n][0]
  if n.startswith('Cluster'):clusters+=1;flowers+=int(n.split('|')[1].strip().split()[0])
  if n.startswith('Blade'):blades+=1
  if n.startswith('Spur'):spurs+=1
  if n.startswith('Loose'):petals+=1
  if n.startswith('Closed'):buds+=1
  # Read inverse camera transformation of every instance, including leaf/petal drift.
  rows.append([i,*[a for row in list(item.matrix_world)[:3] for a in row]])
 pts=np.array(points);wpos=pts@Cam[:3,:3].T+Cam[:3,3];lo=wpos.min(0);hi=wpos.max(0);worldtop=pts[:,2].max()
 if rows:
  tab=np.asarray(rows);mat=tab[:,1:].reshape(-1,3,4);idx=tab[:,0].astype(int)
  ctr=np.asarray([x[1]for x in templates.values()])[idx];rad=np.asarray([x[2]for x in templates.values()])[idx]
  def bound(m):
   mid=(m[:,:,:3]*ctr[:,None,:]).sum(2)+m[:,:,3];size=(np.abs(m[:,:,:3])*rad[:,None,:]).sum(2)
   return (mid-size).min(0),(mid+size).max(0)
  _,maximum=bound(mat);worldtop=max(worldtop,maximum[2])
  view=Cam[:3,:3]@mat;view[:,:,3]+=Cam[:3,3]
  a,b=bound(view);lo=np.minimum(lo,a);hi=np.maximum(hi,b)
 record={'frame':f,'clusters':clusters,'blossoms_in_instanced_templates':flowers,'leaf_instances':blades,'loose_petals':petals,'closed_buds':buds,'spurs':spurs,'world_top_bound_m':round(float(worldtop),5),'height_fraction':round(float((hi[1]-lo[1])/Z),5),'edge_distance_px':{}}
 for x,y in sizes:
  label=f'{x}x{y}';r=S['layouts'][label]
  e=np.array([x/2+lo[0]*y/Z,y/2-hi[1]*y/Z,x/2-hi[0]*y/Z,y/2+lo[1]*y/Z]).round(2)
  record['edge_distance_px'][label]=e.tolist()
  r['minimum_remaining_clearance_px']=np.minimum(r['minimum_remaining_clearance_px'],(e-r['reserved_left_top_right_bottom']).round(2)).tolist()
 print('FIT',f,record['edge_distance_px']['390x844'],record['height_fraction'],flush=True)
 S['seasons'].append(record)
for frame in range(1,374):sample_structure(frame)
for frame in [1,37,61,85,111,145,195,222,290,331,373,385,409,421,440,451,457,461,467,473,481,495,514,557,570,580,586,592,598,604,610,617,625,626,645,661,681,705,727,760]:sample_season(frame)
S['total_joint_samples']=sum(x['active_members']-1 for x in S['growth_samples'])
S['limits']='Bounds use the evaluated template boxes, include loose petals, falling leaves and grass, and exclude the infinite studio floor. Clearances refer to assumed profile zones. Point-collapsed future branches below 10 micrometres are inactive; subdividing a collapsed point can add a few micrometres of floating point noise. Direct parent sampling allows overlap, shared seams and embedded tissue; a nearest-surface normal is a heuristic, not a manifold proof. This does not certify off-axis organ collisions or real-device UI.'
(src.parent/'Profile-readback.json').write_text(json.dumps(S,indent=2))
print('PROFILE RESULT',json.dumps(S['layouts']),flush=True)
