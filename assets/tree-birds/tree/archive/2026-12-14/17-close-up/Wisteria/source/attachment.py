"""Test flower ancestry, attachment, ordering and transfer on the reopened artist file."""
import bpy,numpy as np,hashlib,json
from collections import defaultdict
from pathlib import Path
D=bpy.data;s=bpy.context.scene
p=next(c for c in D.collections if c.name.startswith('01  /  Standard'))
group={c.name[:2]:list(c.objects) for c in p.children}
assert len(group['04'])==179 and len(group['05'])==6306
assert s['Source Git blob']=='cdb248a616b056663ad16726ac162a725659943a'
result={'master_sha256':hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest(),'source':s['Seed scene'],'source_commit':s['Source commit'],'source_git_blob':s['Source Git blob'],'scope':'Visible control-mesh sockets against the evaluated raceme centreline, across sampled poses. Recovered endpoints of each selected released banner are measured in world space via explicit native animation curves on the last attached and final landing frames, cross-checked on the first visible pose, before render smoothing. Not a collision or continuous-time test.','poses':{}}
def data(o):
 a=np.empty(3*len(o.data.vertices),dtype='f');o.data.vertices.foreach_get('co',a);return a.reshape(-1,3)
def world(o):
 a=data(o);m=np.array(o.matrix_world)
 return a@m[:3,:3].T+m[:3,3]
def summary(val):
 a=np.array(val,dtype='d')
 assert np.isfinite(a).all()
 return dict(n=len(a),minimum=float(a.min()),median=float(np.median(a)),maximum=float(a.max()))
def value(o,prop,idx,f):
 return o.animation_data.action.fcurves.find(prop,index=idx).evaluate(f)
pairs=defaultdict(list);k0=defaultdict(list)
for o in group['05']:
 pairs[o['Kasumi pair']].append(o);k0[o.parent].append(o)
 assert len(o.data.vertices)==157 and len(o.data.polygons)==107
 assert len(o.data.shape_keys.key_blocks) in [2,3,4,5]
 assert 'Lamina' in o.data.attributes
assert len(pairs)==3153 and all(sorted(o['Island']for o in t)==[0,1]for t in pairs.values())
assert len({o.data for o in group['05']})==6306
assert len({o.animation_data.action for o in group['05']})==6306
assert len({o.data.shape_keys.animation_data.action for o in group['05']})==6306
openings=[];deltas=[];gaps=[];sizes=[];midpoints=[];nudges=[]
for o in group['04']:
 kids=sorted(k0[o],key=lambda q:q['Floret'])
 assert [k['Floret']for k in kids]==list(range(len(kids)))
 ks=[]
 for k in kids:
  anim=k.data.shape_keys.animation_data.action.fcurves.find('key_blocks["In bud"].value')
  assert len(anim.keyframe_points)==8
  mid=[];gap=[]
  for j in (0,4):
   a,b=(anim.keyframe_points[j+i].co.x for i in (0,1))
   assert abs(anim.evaluate(float(a))-1)<.01 and abs(anim.evaluate(float(b)))<.01
   q=(a+b)/2;mid.append(q);gap.append(b-a)
   nudges.append(abs(anim.evaluate(float(q))-.5))
  ks.append(mid);midpoints.extend(gap)
 ks=np.array(ks)
 openings.extend(ks[-1]-ks[0]);deltas.extend(np.diff(ks,axis=0).ravel())
 spacing=-np.diff([float(i.location.z)for i in kids])*value(o,'scale',2,726)*1000
 gaps.extend(spacing)
assert min(gaps)>0 and min(deltas)>.19,(min(gaps),min(deltas))
result['pedicels']=6306;result['inherited_pairs']=3153
result['opening_travel_frames_both_springs']=summary(openings)
result['adjacent_advances_frames_both_springs']=summary(deltas)
result['opening_duration_frames_both_springs']=summary(midpoints)
result['midpoint_weight_deviation']=summary(nudges)
result['f726_separation_on_local_z_world_mm']=summary(gaps)
print('Ordering',result,flush=True)
for f in [668,677,687,694,702,707,712,719,726,731,735,740,745,751,757,762,767,1034,1063,1084]:
 s.frame_set(f);dep=bpy.context.evaluated_depsgraph_get()
 axis={};err=[];values=[];weights=[]
 for o in group['04']:
  q=o.evaluated_get(dep);axis[o]=data(q)[10:].reshape(11,5,3).mean(1)
  values.append(abs(float(o.data.shape_keys.key_blocks['Trailing breeze'].value)))
 for o in group['05']:
  if o.hide_render or o.parent.hide_render:continue
  q=o.evaluated_get(dep);a=data(q);assert len(a)==157
  m=np.array(q.matrix_local);axis0=axis[o.parent]
  point=m[:3,:3]@a[:4].mean(0)+m[:3,3]
  center=np.array([np.interp(-point[2],-axis0[:,2],axis0[:,j]) for j in range(3)])
  err.append(1000*float(np.linalg.norm(point-center))*o.parent.matrix_world.to_scale().x)
  w=o.data.shape_keys.key_blocks[1].value;weights.append(w)
  if f==726 and w<.05 and o.scale.x>.98:
   sizes.append(float(np.linalg.norm((a[46]-a[42])@np.array(q.matrix_world.to_3x3()).T)*1000))
 v=np.array(weights)
 result['poses'][f]={'evaluated_sockets':len(err),'maximum_mm':max(err,default=0),'average_abs_bend_weight':float(np.mean(values)),'buds':int(sum(v>=.95)),'opening':int(sum((v<.95)&(v>.05))),'open_weight':int(sum(v<=.05))}
 print('Socket check',f,result['poses'][f],flush=True)
assert result['poses'][726]['evaluated_sockets']==6306
assert max(q['maximum_mm'] for q in result['poses'].values())<.01
result['f726_open_banner_width_control_row_3_world_mm']=summary(sizes)
# Check all standards in the same evaluated surface coordinates on their
# original release pose, even though visibility has just handed over.
casts=defaultdict(list);floors=[];changes=[];returning=[];losses=[];origins=[];live_positions=[]
def placed(o,t):
 # A viewport-hidden object can retain a cached pose from a later frame.
 # Evaluate its own keys directly, independently verifying against a live
 # evaluated transform on the first visible frame after separation.
 from mathutils import Euler
 assert o.parent is None and not o.constraints and o.rotation_mode=="XYZ"
 assert o.delta_location[:]==(0.,0.,0.) and o.delta_scale[:]==(1.,1.,1.)
 v=lambda name:np.array([value(o,name,j,t)for j in range(3)])
 M=np.array(Euler(tuple(v("rotation_euler"))).to_matrix())
 return (data(o)*v("scale"))@M.T +v("location")
for o in group['11']:casts[int(o['Cast frame'])].append(o)
for frame,items in sorted(casts.items()):
 s.frame_set(frame);dep=bpy.context.evaluated_depsgraph_get()
 for o in items:
  parent=D.objects[o['Mother']]
  assert not parent.hide_render and o.hide_render
  currently=parent.data.shape_keys.key_blocks['Standard released'].value
  assert currently<.001
  assert abs(float(o['Handoff'])-(frame+.5))<1.e-5
  p=world(parent.evaluated_get(dep))[27:52];free=placed(o,frame)
  origins.append(1000*float(np.linalg.norm(p-free,axis=1).max()))
  t=o['Land frame']
  from mathutils import Euler
  R=Euler(tuple(value(o,'rotation_euler',i,t)for i in range(3)))
  v0=data(o)@np.array(R.to_matrix()).T
  floors.append(float((v0[:,2].min()*value(o,'scale',2,t)+value(o,'location',2,t)-.018)*1000.))
 s.frame_set(frame+1);dep=bpy.context.evaluated_depsgraph_get()
 for o in items:
  assert not o.hide_render
  a1=world(o.evaluated_get(dep));a2=placed(o,frame+1)
  live_positions.append(1000*float(np.linalg.norm(a1-a2,axis=1).max()))
  m=D.objects[o['Mother']];v=world(m.evaluated_get(dep))[27:52]
  losses.append(float(np.linalg.norm(v-v[0],axis=1).max())*1000)
s.frame_set(1084);dep=bpy.context.evaluated_depsgraph_get()
for o in group['11']:
 m=D.objects[o['Mother']];assert not m.hide_render and o.hide_render
 v=world(m.evaluated_get(dep))[27:52]
 returning.append(float(np.linalg.norm(v-v[0],axis=1).max())*1000)
result['petals']=len(group['11'])
result['release_range']=[min(casts),max(casts)]
result['cast_handoff_surface_error_mm']=summary(origins)
result['live_position_check_mm']=summary(live_positions)
result['lost_banner_spread_one_frame_after_cast_mm']=summary(losses)
result['second_spring_banner_spread_mm']=summary(returning)
result['ground_clearance_at_landing_mm']=summary(floors)
print('Handoff',*[summary(k)for k in [origins,losses,returning,floors,live_positions]],flush=True)
assert max(origins)<.01 and max(losses)<.01 and min(returning)>.1 and min(floors)>=-.001 and max(live_positions)<.01
Path('attachment-check.json').write_text(json.dumps(result,indent=2))

