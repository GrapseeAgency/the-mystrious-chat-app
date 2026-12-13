"""Use Blender to measure the saved fourth-pass tree and compare it with its predecessor.
Run on the new file, with -- <previous botanical .blend> <readback.json>. No project is saved."""
from pathlib import Path
import sys,hashlib,json,math
import numpy as np
import bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree as BV
args=sys.argv[sys.argv.index('--')+1:]
prior,dest=map(lambda a:Path(a).resolve(),args)
new=Path(bpy.data.filepath).resolve();D=bpy.data;S=bpy.context.scene
assert dest.suffix=='.json' and new!=prior
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert S['previous_hash']==sha(prior) and not D.libraries
report={'native':new.name,'sha256':sha(new),'prior':prior.name,'prior_sha256':sha(prior),'main':S['main_base'],'blender':bpy.app.version_string,'linked_projects':len(D.libraries),'timeline':[S.frame_start,S.frame_end,S.render.fps]}
W={o.name:o for o in D.collections['01 Woody organs'].objects}
arms=['B%02d'%i for i in range(1,9)]
fans=list(D.collections['06 | Sweeping lateral fans'].objects)
floor=set(o.name for o in D.collections['80 | Removable ground and forest litter'].objects)
rig=next(iter(D.collections['09 | Shared crown and wind controls'].objects))
assert len(W)==1503 and len(fans)==12
assert all(o['persistent_id']==n and tuple(o.scale)==(1,1,1) for n,o in W.items())
affected={o.name for o in S.objects if any(m.type=='LATTICE'and m.object==rig for m in o.modifiers)}
assert len(affected)==S['field_members']==1527 and set(W)<=affected
for ob in [o for o in S.objects if o.name in affected]:
 seq=[m.type for m in ob.modifiers]
 if 'NODES'in seq:assert seq.index('NODES')>seq.index('LATTICE')
report['deformation_field']={'member_objects':len(affected),'control_points':len(rig.data.points),'poses':[k.name for k in rig.data.shape_keys.key_blocks]}
def readkeys():
 d=bpy.data;w={o.name:o for o in d.collections['01 Woody organs'].objects}
 ids=hashlib.sha256();raw=hashlib.sha256();positions=0;count=0;axis={};stitched=0;gaps=[]
 for name,ob in sorted(w.items()):
  ks=ob.data.shape_keys.key_blocks
  ids.update(name.encode()+b'\0')
  for key in ks:
   v=np.empty(len(key.data)*3,'f');key.data.foreach_get('co',v);assert np.all(np.isfinite(v))
   ids.update((key.name+'|'+str(len(key.data))).encode()+b'\0')
   count+=1;positions+=len(key.data)
   if name not in arms+['TRUNK']:raw.update(v.tobytes());continue
   n,r=(10,11)if name=='TRUNK'else(8,6)
   p=v.reshape(-1,3)[:n*r].reshape(n,r,3).astype('d')
   mids=p.mean(1);axis[name+'|'+key.name]=mids
   for j in range(1,n):
    if np.linalg.norm(mids[j]-mids[j-1])>=.00001:continue
    stitched+=1
    if np.max(np.abs(p[j]-p[j-1]))>.00001:gaps.append((name,key.name,j))
 cameras={}
 for w0,h in [(360,640),(390,844),(430,932)]:
  c=d.objects[f'Profile | {w0} × {h}']
  cameras[str(w0)]=[h,list(c.location),list(c.rotation_euler),c.data.ortho_scale,c['ground_scale'],c['yaw_deg']]
 return {'native_source_members':len(w),'keys':count,'keyed_positions':positions,'source_layout_sha256':ids.hexdigest(),'unchanged_1494_members_sha256':raw.hexdigest(),'profile_cameras':cameras,'dormant_pairs':stitched,'diverging_duplicate_rings':gaps},axis
report['source_structure'],current_axis=readkeys()
assert not report['source_structure']['diverging_duplicate_rings']
def positions(view):
 a=np.empty(len(view.data.vertices)*3,'f');view.data.vertices.foreach_get('co',a);return a.reshape(-1,3)
def envelope(view):
 return BV.FromPolygons([p.co.copy() for p in view.data.vertices],[tuple(p.vertices)for p in view.data.polygons])
# Inspect parent-child material contact in the evaluated mesh, including the animated lattice.
# An overlap is an actual BVH triangle intersection. For a buried tip the nearest normal is a heuristic.
def contact(f):
 S.frame_set(f);g=bpy.context.evaluated_depsgraph_get()
 meshes={};geo={};gaps=[];actual=0;buried=0;primary=[];crotches=[];fanrings=[];fan_tips=[]
 for name,ob in W.items():
  q=ob.evaluated_get(g)
  if max(q.dimensions[:])<=.00001:continue
  meshes[name]=envelope(q);geo[name]=q
 for name,q in geo.items():
  if name=='TRUNK':continue
  p=W[name]['parent_id']
  if p not in geo:gaps.append([name,'support not active']);continue
  surf=meshes[p]
  if meshes[name].overlap(surf):
   actual+=1
   if name in arms:primary.append(name)
   continue
  ds=[]
  for vert in q.data.vertices:
   pos=vert.co
   hit,n,_,diff=surf.find_nearest(pos)
   if hit is not None:ds.append(((pos-hit).dot(n),diff))
  if ds and (min(a for a,b in ds)<.00001 or min(b for a,b in ds)<.00001):buried+=1
  else:gaps.append([name,round(1000*min((x[1]for x in ds),default=0.),5)])
 maxring=0;paired=0
 for ob in fans:
  table=json.loads(ob['axis_table'])
  if f<table[0][6]+3:continue
  evaluated=ob.evaluated_get(g);v=positions(evaluated).astype('d');initial=table[0][0]
  if envelope(evaluated).overlap(meshes[ob['parent_id']]):crotches.append(ob.name)
  for index,start,w,n,parent,slot,born,span in table:
   if parent<0 or f<born+3:continue
   ref=table[parent-initial];ix=ref[1]+ref[2]*slot
   target=v[ix:ix+ref[2]].mean(0);ctr=v[start:start+w].mean(0);d=float(np.linalg.norm(target-ctr))
   maxring=max(maxring,d);paired+=1
  fan_tips.append(v[table[0][2]*(table[0][3]-1):table[0][2]*table[0][3]].mean(0))
 tip=fan_tips[0]if fan_tips else []
 return dict(frame=f,active=len(geo),triangle_intersections=actual,buried_or_shared=buried,gaps_mm=gaps,primary_intersections=len(primary),laterals_contact=len(crotches),laterals_checked=len(fan_tips),side_axes_checked=paired,maximum_lateral_centroid_error_mm=round(1000*maxring,6),west_projected_tip_m=[round(float(x),6)for x in tip])
checks=sorted(set(list(range(1,374,12))+[37,73,111,148,181,260,373,404,423,439,440,441,451,462,481,504,514,531,557,580,596,625,645,681,717,760]))
report['contact']=[]
for f in checks:
 v=contact(f);report['contact'].append(v)
 print('CONTACT',f,v['active'],v['primary_intersections'],v['laterals_contact'],v['laterals_checked'],v['gaps_mm'][:3],flush=True)
S.frame_set(440)
fan_ranges={o.name:json.loads(o['axis_table'])for o in fans}
wide=S.camera;follow=D.objects['Yoshino | growing leader']
def season(f):
 S.frame_set(f);g=bpy.context.evaluated_depsgraph_get()
 clusters=buds=flowers=leaves=petals=0
 points=[];boxes={};instances=[]
 for inst in g.object_instances:
  k=inst.object;n=k.name
  if n in floor:continue
  if not inst.is_instance:
   if k.type!='MESH' or not k.data.polygons or max(k.dimensions)<.00001:continue
   # A dormant fan is stored as hundreds of point-collapsed future axes, not a single
   # collapsed point. Whole-object boxes would falsely count their future positions.
   if n in fan_ranges:
    v=positions(k)
    for index,a,w,rows,*meta in fan_ranges[n]:
     axis=v[a:a+w*rows]
     if np.ptp(axis,axis=0).max()>.00001:points.append(axis)
    continue
   if n=='TRUNK' or n in arms:
    points.append(positions(k));continue
   points.append(np.asarray(k.bound_box));continue
  if n.startswith('Cluster'):clusters+=1;flowers+=int(n.split('|')[1].split()[0])
  if n.startswith('Blade'):leaves+=1
  if n.startswith('Closed'):buds+=1
  if n.startswith('Loose'):petals+=1
  if n not in boxes:
   box=np.array(k.bound_box);hi=box.max(0);lo=box.min(0);boxes[n]=(len(boxes),.5*(hi+lo),.5*(hi-lo))
  instances.append([boxes[n][0],*[x for row in list(inst.matrix_world)[:3]for x in row]])
 points=np.concatenate(points)
 if instances:
  t=np.asarray(instances);m=t[:,1:].reshape(-1,3,4);i=t[:,0].astype('i')
  centers=np.asarray([v[1]for v in boxes.values()])[i];radii=np.asarray([v[2]for v in boxes.values()])[i]
 limits=[]
 for c in [wide,follow]:
  A=np.array(c.matrix_world.inverted(),dtype=float,copy=True);span=c.data.ortho_scale;A[1,3]-=c.data.shift_y*span;world=points@A[:3,:3].T+A[:3,3]
  lo=world.min(0);hi=world.max(0)
  if instances:
   trans=A[:3,:3]@m;trans[:,:,3]+=A[:3,3]
   mid=(trans[:,:,:3]*centers[:,None,:]).sum(axis=2)+trans[:,:,3]
   r=(np.abs(trans[:,:,:3])*radii[:,None,:]).sum(axis=2)
   lo=np.minimum(lo,(mid-r).min(0));hi=np.maximum(hi,(mid+r).max(0))
  limits.append([round(float(x),5)for x in [.5+lo[0]/span*6/5,.5-hi[1]/span,.5-hi[0]/span*6/5,.5+lo[1]/span]])
 return dict(frame=f,clusters=clusters,flowers=flowers,leaf_instances=leaves,buds=buds,petals=petals,whole_ltrb=limits[0],tracked_ltrb=limits[1])
report['season']=[]
for f in [1,4,7,13,19,25,37,49,61,73,85,100,111,126,149,173,195,221,245,261,282,304,322,349,373,385,402,421,440,451,461,481,514,557,573,580,598,610,620,625,626,644,658,681,703,727,760]:
 row=season(f);report['season'].append(row);print('SEASON',row,flush=True)
report['whole_min_margin']=min(min(x['whole_ltrb'])for x in report['season'])
report['tracking_min_margin']=min(min(x['tracked_ltrb'])for x in report['season'])
bpy.ops.wm.open_mainfile(filepath=str(prior),load_ui=False,use_scripts=False)
report['prior_structure'],previous_axis=readkeys()
assert set(previous_axis)==set(current_axis)
report['pith_radius_comparison']={'rings_compared':sum(len(k)for k in current_axis.values()),'max_pith_delta_mm':max(float(np.linalg.norm(a-previous_axis[k],axis=1).max()*1000)for k,a in current_axis.items())}
report['limits']='Counts are scene instances, not visible pixels. Comparison of original pith coordinates is before the new bend, smoothing and bark modifiers. Contacts are sampled, not an all-subframe or watertight guarantee. Parent-surface intersections, embedded tissue and ring offsets are distinct tests. Boxes include drifting material. They exclude point-collapsed axes below 10 micrometres, studio floor and grasses. The close profile view is deliberately cropped; no live-device or app test.'
dest.write_text(json.dumps(report,indent=2))
for k in ('native_source_members','keys','keyed_positions','source_layout_sha256','unchanged_1494_members_sha256','profile_cameras'):
 assert report['source_structure'][k]==report['prior_structure'][k],k
assert sha(new)==report['sha256'] and sha(prior)==report['prior_sha256']
print('PASS',report['pith_radius_comparison'],report['whole_min_margin'],report['tracking_min_margin'])
