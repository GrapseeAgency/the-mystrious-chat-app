"""Read the saved studio, and then the previous exact studio in the same process.
A temporary in-memory copy exposes each live point before instancing, even if
the original instancer has culled it. Neither scene is ever saved.
-- <previous.blend> <Proof/Readback.json>
"""
import bpy, numpy as np, hashlib, math, sys, json
from pathlib import Path
old,out=map(lambda x:Path(x).resolve(),sys.argv[sys.argv.index('--')+1:])
new=Path(bpy.data.filepath).resolve()
assert old!=new and out.suffix=='.json'
D=bpy.data
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(old)=='fdf77f2fbc4a30765718b948d57d3ba65b4cd4e16ffbe5daeb51798aa0e8a9bd'
def vecs(a,key='co'):
 f=np.empty(len(a)*3,'f');a.foreach_get(key,f);return f.reshape(-1,3).astype('d')
def data(x,name):
 a=x.attributes[name]
 if a.data_type=='FLOAT_VECTOR':return vecs(a.data,'vector')
 v=np.empty(len(a.data),'f' if a.data_type=='FLOAT' else 'i');a.data.foreach_get('value',v);return v
def keep():
 count=0;xyz=0;keys=0;h=hashlib.sha256()
 for o in sorted(bpy.context.scene.objects,key=lambda o:o.name):
  if not any(m.type=='LATTICE' and m.object and m.object.name=='Wind | prevailing breeze and crown habit' for m in o.modifiers):continue
  if o.get('camera_aim_only'):
   assert o.name=='Flight lens | station 450' and o.hide_render and len(o.data.vertices)==1
   continue
  ks=o.data.shape_keys;count+=1
  if not ks:continue
  h.update(o.name.encode())
  for k in ks.key_blocks:
   xyz+=len(k.data);h.update(k.name.encode());h.update(vecs(k.data).tobytes())
  if ks.animation_data and ks.animation_data.action:
   for fc in ks.animation_data.action.fcurves:
    a=np.empty(2*len(fc.keyframe_points),'f');fc.keyframe_points.foreach_get('co',a);keys+=len(a)//2;h.update(a.tobytes())
 return dict(objects=count,positions=xyz,key_times=keys,sha256=h.hexdigest())

from mathutils.bvhtree import BVHTree
def sample(f):
 s=bpy.context.scene
 s.frame_set(int(f),subframe=f-int(f))
 return bpy.context.evaluated_depsgraph_get()
def shadow(src):
 # Probe just the three locations on the carrier. Do not duplicate the actual
 # blossoms. Compare the input to the old selection field with the new result.
 ob=src.copy();bpy.context.scene.collection.objects.link(ob);ob.hide_render=True
 md=ob.modifiers[-1];base=md.node_group;g=base.copy();md.node_group=g
 n=g.nodes;inst=n['Instance on Points'];root=next(q for q in n if q.type=='GROUP_OUTPUT' and q.is_active_output)
 shape=n['Group Input'].outputs[0];new=inst.inputs['Selection'].links[0].from_socket
 assert new.node.operation=='MULTIPLY'
 for name,kind,src in [('raw','FLOAT',new.node.inputs[0].links[0].from_socket),('masked','FLOAT',new),
 ('rotation','FLOAT_VECTOR',inst.inputs['Rotation'].links[0].from_socket),
 ('opening','FLOAT',inst.inputs['Scale'].links[0].from_socket)]:
  a=n.new('GeometryNodeStoreNamedAttribute');a.data_type=kind;a.domain='POINT';a.inputs['Name'].default_value=name
  g.links.new(shape,a.inputs['Geometry']);g.links.new(src,a.inputs['Value']);shape=a.outputs['Geometry']
 g.links.new(shape,root.inputs[0]);bpy.context.view_layer.update()
 return ob
def mask_state(ob,g):
 m=ob.evaluated_get(g).data
 before=data(m,'raw')>.5;after=data(m,'masked')>.5
 assert len(before)==4486
 sites=data(m,'flight_socket')
 assert np.array_equal(np.flatnonzero(sites),spots)
 assert not np.any(after[spots]) and np.array_equal(after,before&(sites==0))
 return dict(old_selected_targets=int(sum(before[spots])),unaffected_others=int(sum(after)),duplicates=int(sum(after[spots])))
def touch(m,xyz,serials,t,season):
 # Triangle overlap of the ACTUAL corymb in the Fan, after instancing, wind,
 # and motion. The vertices carry the original cup / claw distinction.
 m.calc_loop_triangles()
 a=m.loop_triangles;n=len(a);ix=np.empty(n,'i');a.foreach_get('polygon_index',ix)
 c=np.empty(3*n,'i');a.foreach_get('vertices',c);c=c.reshape(-1,3)
 owners=serials[c[:,0]];nodes=owners//1000
 labels=nodes*1000+data(m,'floral_zone')[ix]
 rank=np.argsort(labels);sort=labels[rank]
 def surface(key):
  sub=c[rank[np.searchsorted(sort,key):np.searchsorted(sort,key+1)]]
  assert len(sub)>0,key
  idx,inv=np.unique(sub,return_inverse=True)
  return BVHTree.FromPolygons(xyz[idx].tolist(),inv.reshape(-1,3).tolist(),all_triangles=True)
 # The cup and stalk must still touch when the corolla has gone.
 heads={};ped=[];hit=0;separated=0;gaps=[];late=[]
 for e in blades:
  tag=e['serial'];base=tag-tag%100
  if base not in heads:
   heads[base]=surface(base)
   if not heads[base].overlap(surface((base//1000)*1000)):ped.append(base)
  blade=surface(tag)
  intersects=bool(blade.overlap(heads[base]))
  dt=t-e[season]
  if dt<=0.0:
   hit+=1
   if not intersects:gaps.append(tag)
  elif dt>=1.25:
   separated+=1
   if intersects:late.append(tag)
 return dict(frame=t,heads=len(heads),attached_tests=hit,released_tests=separated,cup_or_stalk_gaps=ped,attached_gaps=gaps,delayed_clearance=late)
def smooth(x):
 x=max(0.,min(1.,x));return x*x*(3.-2.*x)
def rms(p):return float(np.sqrt(np.sum((p-p.mean(axis=0))**2,axis=1).mean()))
def error(x,y):return float(1000*np.linalg.norm(x-y,axis=-1).max())
scene=bpy.context.scene
assert not D.libraries and scene['previous_hash']==sha(old)
record=dict(studio=new.name,parent=old.name,studio_sha256=sha(new),parent_sha256=sha(old),revision=scene['main_base'],timeline=[scene.frame_start,scene.frame_end,scene.render.fps],retained=keep())
assert record['timeline']==[1,1702,24]
assert record['revision']=='d1ab9f290fb7532cb394b61cb466499e16b25972'
fans=D.objects['Fan | clustered flowers']
spots=[450,464,513]
blades=json.loads(scene['petal_lineage']);supports=json.loads(scene['later_supports'])
table={v['serial']:v for v in blades+supports}
assert len(blades)==45 and len(supports)==12 and len(table)==57
record['calendar']=list(table.values())
assert all(x['duration']>0 and x['spring']<x['returning'] for x in table.values())
orders={}
for season in ('spring','returning'):
 for site in spots:
  stalk=table[site*1000+90];latest=0.
  for e in [v for v in supports if v['socket']==site and v['head']]:
   all5=[v for v in blades if v['socket']==site and v['head']==e['head']]
   assert len(all5)==5
   assert max(q[season] for q in all5)<e[season]<stalk[season]
   head='%03d/%d'%(site,e['head'])
   orders.setdefault(head,{})[season]=[q['petal'] for q in sorted(all5,key=lambda q:q[season])]
assert len(orders)==9
record['release_order']=orders
counter=shadow(fans);other=shadow(D.objects['Fan | falling petals'])
periods=('spring','returning')
checked=[];contacts=[];attached_cmp={}
cases=[1382.,1393.,1393.1151,1393.35,1394.1,1395.25,1396.5,1397.5,1401.,1406.,1409.,1412.,1418.,1419.3,1421.,1423.,1426.,1429.,1432.,1435.,1438.,1441.,1444.,1447.,1451.,1455.,1459.,1464.,1621.,1634.,1635.,1638.5,1643.,1650.,1656.,1662.,1665.,1668.,1671.,1674.,1677.,1680.,1683.,1686.,1689.,1693.,1700.,1702.]
contact_at=[1382.,1393.,1394.1,1395.25,1397.5,1401.,1621.,1635.,1638.5,1643.]
tested=seat=flight=landed=0
clocks=phase_err=basal=landing_err=flat_err=0.
ratio_lo=1.;ratio_hi=1.
tracks={};poses={};flying={};home={};extents={};furthest=0.
for t in cases:
 g=sample(t);f=t-241.*(t>=1568)
 season='returning' if t>=1568 else 'spring'
 m=fans.evaluated_get(g).data
 v=vecs(m.vertices)
 row=dict(frame=t,flower_selection=mask_state(counter,g),airborne_selection=mask_state(other,g),flower_petals=0,flying_petals=0,resting_petals=0,weathered=0,still_on_branch=[],departed=[])
 live=sorted(key for key,e in table.items() if smooth((t-e[season]-e['duration']-7.4)/8.9)<=.9999)
 if len(v):
  assert np.isfinite(v).all()
  ids=data(m,'petal_id');p=data(m,'attached_surface')
  tick=data(m,'seconds_in_frames');q=data(m,'distance_phase');bed=data(m,'bed')
  keys=np.unique(ids)
  assert list(keys)==live,(t,len(keys),set(keys)^set(live))
  if t in (1382.,1621.):
   attached_cmp[t]={i:v[ids//1000==i].copy() for i in spots}
  if t in contact_at:
   s=touch(m,v,ids,t,season);contacts.append(s);print('CONTACT',s,flush=True)
  for key in live:
   e=table[key];idx=(ids==key);part=v[idx]
   if key not in extents:extents[key]=len(part)
   assert len(part)==extents[key] and len(part)>0
   dt=t-e[season];duration=e['duration'];goal=dt-duration
   tested+=1
   clocks=max(clocks,float(np.max(np.abs(tick[idx]-dt))))
   phase_err=max(phase_err,float(np.max(np.abs(q[idx]-smooth((dt-.134)/(duration-.134))))))
   state=(key,season)
   if dt<=0.:
    seat+=1;basal=max(basal,error(part,p[idx]))
    if 'petal' in e:row['flower_petals']+=1
    else:row['still_on_branch'].append(key)
   elif goal<0.:
    flight+=1
    flying[state]=True
    if 'petal' in e:row['flying_petals']+=1
    else:row['departed'].append(key)
   elif goal<7.4:
    landed+=1
    if 'petal' in e:row['resting_petals']+=1
    landing_err=max(landing_err,error(part.mean(axis=0),bed[idx].mean(axis=0)))
    if state in home:flat_err=max(flat_err,error(home[state],part))
    home[state]=part.copy()
   else:row['weathered']+=1
   if 1.74<=dt and goal<=7.4:
    rad=rms(part)
    if state in poses:
     frac=rad/poses[state];ratio_lo=min(ratio_lo,frac);ratio_hi=max(ratio_hi,frac)
    else:poses[state]=rad
   if key==450105:
    target=part.mean(axis=0)
    points=dict(age=round(dt,5),fraction=float(np.mean(q[idx])),position=target.tolist(),offset_mm=round(error(part,p[idx]),5),size_mm=round(rms(part)*1000.,4))
    if 1393.115<=t<=1421.:
     lens=D.objects['Yoshino | one petal in the breeze'].evaluated_get(g)
     a=np.array(lens.matrix_world,dtype='d')
     local=target-a[:3,3]
     aim=a[:3,3]-a[:3,2]*lens.data.dof.focus_distance
     span=lens.data.dof.focus_distance*lens.data.sensor_width/lens.data.lens
     err=error(aim,target)
     points['target_offset_mm']=err;points['width_mm']=1000.*span
     furthest=max(furthest,err/(span*1000.))
    row['petal_five']=points
 else:assert not live,(t,len(live))
 print('FLIGHT',t,row['flower_petals'],row['flying_petals'],row['resting_petals'],'landed',len(home),'peak landing Δ',round(landing_err,6),'air aim',round(furthest,5),flush=True)
 checked.append(row)
record.update(samples=checked,contact=contacts,counts=dict(role_times=tested,attached=seat,in_transit=flight,at_rest=landed,distinct_flight_roles=len(flying),distinct_at_rest_roles=len(home)),
 maximum_clock_error=clocks,maximum_phase_error=phase_err,max_attached_mm=basal,max_landing_centroid_error_mm=landing_err,max_landed_drift_mm=flat_err,rms_ratio_limits=[ratio_lo,ratio_hi],widest_air_aim_offset_over_width=furthest,
 scope='The 57 released parts are measured in the edited Fan at viewport subdivision, not copied from the source plan. A contact means an overlapping triangle on the evaluated meshes. Rest means settled near the authored litter level, not solved terrain contact. All lengths use the parent Blender metre.')
# Last, match the same pre-release flower meshes to the rendered instances
# of the exact previous studio, rather than a constructed substitute.
bpy.ops.wm.open_mainfile(filepath=str(old),load_ui=False,use_scripts=False)
assert keep()==record['retained']
cmp=[]
for f,sites in attached_cmp.items():
 g=sample(f);prior={}
 for i,v in sites.items():
  name=table[i*1000+90]['template']
  prior[name]=(i,v,v.mean(0))
 best={}
 for obj in g.object_instances:
  if not obj.is_instance or not obj.parent or obj.parent.name!='Fan | clustered flowers':continue
  if obj.object.name not in prior:continue
  i,v,ctr=prior[obj.object.name];mat=np.array(obj.matrix_world,dtype='d')
  if np.linalg.norm(ctr-mat[:3,3])>.125:continue
  body=vecs(obj.object.data.vertices)@mat[:3,:3].T+mat[:3,3]
  approx=np.linalg.norm(ctr-body.mean(0))
  if i not in best or approx<best[i][0]:best[i]=(approx,body,mat)
 for i,v in sites.items():
  score,orig,mat=best[i]
  print('ORIGINAL',i,f,score,v.shape,orig.shape,flush=True)
  assert orig.shape==v.shape
  err=error(v,orig);print('SEAT',err,flush=True)
  cmp.append(dict(frame=f,station=i,vertices=len(v),max_discrepancy_mm=err,original_matrix=mat.tolist()))
record['pre_release']=cmp
assert sha(new)==record['studio_sha256'] and sha(old)==record['parent_sha256']
out.write_text(json.dumps(record,indent=2))
print('RESULT',record['counts'],clocks,phase_err,basal,landing_err,flat_err,ratio_lo,ratio_hi,furthest,flush=True)
assert len(home)==len(flying)==114
assert max(q['max_discrepancy_mm'] for q in cmp)<.01
assert not any(q['cup_or_stalk_gaps'] or q['attached_gaps'] or q['delayed_clearance'] for q in contacts)
assert clocks<.001 and phase_err<.0001 and basal<.002
assert landing_err<1.2 and flat_err<.01 and .993<ratio_lo<=ratio_hi<1.007 and furthest<.25
print('PASS | support and return',flush=True)
