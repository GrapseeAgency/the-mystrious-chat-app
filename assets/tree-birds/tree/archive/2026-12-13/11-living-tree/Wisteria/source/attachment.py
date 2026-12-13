"""Measure both pedicel sockets against their own moving axis in Blender."""
import bpy,numpy as np,json,hashlib
from pathlib import Path
D=bpy.data;s=bpy.context.scene
p=next(c for c in D.collections if c.name.startswith('01  /  Standard'))
group={c.name[:2]:list(c.objects) for c in p.children}
assert len(group['04'])==179 and len(group['05'])==3153
assert s['Source Git blob']=='a15cb366c18f1f1fc20f8e65d789c2f19bfbfc3e'
result={'master_sha256':hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest(),'source':s['Seed scene'],'source_commit':s['Source commit'],'source_git_blob':s['Source Git blob'],'scope':'Local control-cage sockets in evaluated Blender poses. Distance is measured to the polyline through the eleven raceme ring centres at the attachment height and converted to world millimetres using the axis scale. No inference of collision-free wind motion or screen visibility.','poses':{}}
def data(o):
 a=np.empty(3*len(o.data.vertices),dtype='f');o.data.vertices.foreach_get('co',a);return a.reshape(-1,3)
def only(o):return o.evaluated_get(dep)
openings=[]
for o in group['04']:
 kids=sorted(o.children,key=lambda q:q['Floret'])
 def opening(j):
  k=kids[j].data.shape_keys.animation_data.action.fcurves[0].keyframe_points
  return float(k[0].co.x+k[1].co.x)*.5
 openings.append(opening(-1)-opening(0))
assert min(openings)>0
result['time_from_first_to_last_opening_midpoints_frames']={'min':min(openings),'max':max(openings),'median':float(np.median(openings))}
for f in [669,687,707,719,726,735,745,757,767,1034,1063,1084]:
 s.frame_set(f);dep=bpy.context.evaluated_depsgraph_get()
 axis={};err=[];values=[]
 for o in group['04']:
  q=only(o);axis[o]=data(q)[10:].reshape(11,5,3).mean(1)
  values.append(abs(float(o.data.shape_keys.key_blocks['Trailing breeze'].value)))
 for o in group['05']:
  if o.hide_render or o.parent.hide_render:continue
  q=only(o);a=data(q)
  assert len(a)==304
  m=np.array(q.matrix_local);axis0=axis[o.parent]
  for p0 in a.reshape(2,152,3)[:,:4,:].mean(1):
   point=m[:3,:3]@p0+m[:3,3]
   center=np.array([np.interp(-point[2],-axis0[:,2],axis0[:,j]) for j in range(3)])
   err.append(1000*float(np.linalg.norm(point-center))*o.parent.matrix_world.to_scale().x)
 result['poses'][f]={'evaluated_sockets':len(err),'maximum_mm':max(err,default=0),'average_abs_bend_weight':float(np.mean(values))}
 print('Socket check',f,result['poses'][f],flush=True)
result['petals']=len(group['11'])
result['release_range']=[min(o['Cast frame'] for o in group['11']),max(o['Cast frame'] for o in group['11'])]
result['renewal_pinnae']=len(group['15'])-1
assert result['poses'][726]['evaluated_sockets']==6306
assert max(q['maximum_mm'] for q in result['poses'].values())<.1
Path('attachment-check.json').write_text(json.dumps(result,indent=2))
