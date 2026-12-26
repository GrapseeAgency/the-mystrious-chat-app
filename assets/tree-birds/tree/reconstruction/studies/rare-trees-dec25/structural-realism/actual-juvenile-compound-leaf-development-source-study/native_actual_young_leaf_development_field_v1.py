"""Future guarded stock Blender 4.3.2 native juvenile compound leaf field.
Source-only until a separately authorized real native exact-local readback
and bearing-wood/other-organ clearance. Original mesh vertices, topology,
shape-key targets, old actions/owners and old visibility are unchanged;
two shared donor fields on original meshes, no per-actor mesh duplicates.
Call only with a positive actual source donor receipt; held variants cannot
acquire a modifier. No code here launches Blender or saves a scene.
"""
import bpy,numpy as np,hashlib
FIELD_NAMES=('Actual juvenile leaf original pinna collar offset','Actual juvenile leaf true pinna pivot','Actual juvenile leaf true pinna axis','Actual juvenile leaf initial unfolding angle')
NAME='Actual original young compound leaf growth field v1'
PHASE='Actual original young leaf local development progress'
def hd(q):return hashlib.sha256(np.ascontiguousarray(q).tobytes()).hexdigest()
def cols(col,prop,width,dt='f4'):
 a=np.empty(len(col)*width,dtype=dt);col.foreach_get(prop,a);return a.reshape(-1,width)
def check_old(m,d):
 old=cols(m.vertices,'co',3);L=cols(m.loops,'vertex_index',1,'i4').ravel();p=cols(m.polygons,'loop_start',1,'i4').ravel();off=np.r_[p,np.int32(len(L))].astype('i4')
 assert m.name==d['native_donor_name'] and hd(old)==d['actual_position_sha256']and hd(L)==d['actual_corners_sha256']and hd(off)==d['actual_face_offsets_sha256']
 if not d['actual_native_shape_key_targets']:assert m.shape_keys is None
 else:
  assert m.shape_keys and len(m.shape_keys.key_blocks)==len(d['actual_native_shape_key_targets'])
  for k,w in zip(m.shape_keys.key_blocks,d['actual_native_shape_key_targets']):
   assert k.name==w['name'] and hd(cols(k.data,'co',3))==w['sha256']
 return old
def fields(m,donor,proof,add):
 old=check_old(m,donor);assert proof['actual_future_source_acceptance'] is not None;p=proof['actual_future_source_acceptance'];assert p['actual_original_position_sha256']==hd(old)
 rows=p['actual_source_field_arrays'];dep=[('collar_delta','actual_full_point_collar_delta_sha256'),('pivot','actual_full_point_pivot_sha256'),('axis','actual_full_point_axis_sha256'),('young_angle','actual_full_point_young_angle_sha256')]
 result=[]
 for i,(name,(k,hashkey))in enumerate(zip(FIELD_NAMES,dep)):
  v=np.asarray(rows[k],dtype='f4');n=1 if i==3 else 3;assert v.shape==((len(old),)if n==1 else (len(old),3))and hd(v)==p[hashkey]
  typ='FLOAT'if n==1 else 'FLOAT_VECTOR';prop='value'if n==1 else 'vector'
  if add:
   assert name not in m.attributes;a=m.attributes.new(name,typ,'POINT');a.data.foreach_set(prop,v.reshape(-1))
  else:a=m.attributes[name]
  assert a.domain=='POINT'and a.data_type==typ and np.array_equal(cols(a.data,prop,n).reshape(v.shape),v);result.append(v)
 assert not np.any(result[0][:20])and not np.any(result[3][:20]);check_old(m,donor);return result
def make_group():
 assert NAME not in bpy.data.node_groups
 t=bpy.data.node_groups.new(NAME,'GeometryNodeTree');t.is_modifier=True;N=t.nodes;L=t.links
 for k in ('INPUT','OUTPUT'):t.interface.new_socket(name='Geometry',in_out=k,socket_type='NodeSocketGeometry')
 phase=t.interface.new_socket(name=PHASE,in_out='INPUT',socket_type='NodeSocketFloat');phase.default_value=1.;phase.min_value=0.;phase.max_value=1.
 a=N.new('NodeGroupInput');b=N.new('NodeGroupOutput');p=N.new('GeometryNodeInputPosition')
 field=[]
 for i,name in enumerate(FIELD_NAMES):
  x=N.new('GeometryNodeInputNamedAttribute');x.data_type='FLOAT'if i==3 else 'FLOAT_VECTOR';x.inputs['Name'].default_value=name;field.append(x.outputs['Attribute'])
 add=N.new('ShaderNodeVectorMath');add.operation='ADD';L.new(p.outputs['Position'],add.inputs[0]);L.new(field[0],add.inputs[1])
 sc=N.new('ShaderNodeMapRange');sc.data_type='FLOAT';sc.interpolation_type='SMOOTHSTEP';sc.clamp=True;sc.inputs['From Min'].default_value=0.;sc.inputs['From Max'].default_value=1.;sc.inputs['To Min'].default_value=1.;sc.inputs['To Max'].default_value=0.;L.new(a.outputs[PHASE],sc.inputs['Value'])
 ang=N.new('ShaderNodeMath');ang.operation='MULTIPLY';L.new(field[3],ang.inputs[0]);L.new(sc.outputs['Result'],ang.inputs[1])
 rot=N.new('ShaderNodeVectorRotate');rot.rotation_type='AXIS_ANGLE';rot.invert=False;L.new(add.outputs['Vector'],rot.inputs['Vector']);L.new(field[1],rot.inputs['Center']);L.new(field[2],rot.inputs['Axis']);L.new(ang.outputs[0],rot.inputs['Angle'])
 av=N.new('ShaderNodeMath');av.operation='ABSOLUTE';L.new(ang.outputs[0],av.inputs[0]);nz=N.new('ShaderNodeMath');nz.operation='GREATER_THAN';nz.inputs[1].default_value=0.;L.new(av.outputs[0],nz.inputs[0])
 sw=N.new('GeometryNodeSwitch');sw.input_type='VECTOR';L.new(nz.outputs[0],sw.inputs['Switch']);L.new(add.outputs['Vector'],sw.inputs['False']);L.new(rot.outputs['Vector'],sw.inputs['True'])
 ve=N.new('ShaderNodeVectorMath');ve.operation='LENGTH';L.new(field[0],ve.inputs[0]);nz2=N.new('ShaderNodeMath');nz2.operation='GREATER_THAN';nz2.inputs[1].default_value=0.;L.new(ve.outputs['Value'],nz2.inputs[0]);OR=N.new('FunctionNodeBooleanMath');OR.operation='OR';L.new(nz.outputs[0],OR.inputs[0]);L.new(nz2.outputs[0],OR.inputs[1])
 pos=N.new('GeometryNodeSetPosition');L.new(a.outputs['Geometry'],pos.inputs['Geometry']);L.new(OR.outputs[0],pos.inputs['Selection']);L.new(sw.outputs['Output'],pos.inputs['Position']);L.new(pos.outputs['Geometry'],b.inputs['Geometry'])
 return t,phase.identifier
def old_curve_snapshot(o):
 a=o.animation_data.action;out=[]
 for f in a.fcurves:
  n=len(f.keyframe_points);co=cols(f.keyframe_points,'co',2);lh=cols(f.keyframe_points,'handle_left',2);rh=cols(f.keyframe_points,'handle_right',2)
  out.append((f.data_path,f.array_index,hd(co),hd(lh),hd(rh),tuple((q.interpolation,q.handle_left_type,q.handle_right_type)for q in f.keyframe_points),f.extrapolation))
 return sorted(out)
def bind_actor(o,row,owner,donor,group,socket):
 assert o.name==row['actor']and o.parent.name==owner and o.data.name==donor and o.type=='MESH'
 a=o.animation_data.action;assert a and a.users==1 and not o.constraints
 before=old_curve_snapshot(o);parent=old_curve_snapshot(o.parent);oldmesh=o.data
 assert NAME not in o.modifiers;mod=o.modifiers.new(NAME,'NODES');mod.node_group=group;mod[socket]=1.
 path=mod.path_from_id()+'["'+socket+'"]';assert o.path_resolve(path) is not None and a.fcurves.find(path,index=0) is None
 # Retain the original actor action rather than re-keying growth. The
 # only new channel is the local unfold parameter, linear in actual old
 # visibility-derived dates; no new visibility/render gate.
 start=float(row['source_actual_first_visible_pose']);end=float(row['source_local_unfold_end']);assert 1<=start<end<451
 keys=np.asarray([[start,0.],[end,1.]],dtype='f4');f=a.fcurves.new(data_path=path,index=0,action_group='Exact juvenile local development only');f.keyframe_points.add(2);f.keyframe_points.foreach_set('co',keys.reshape(-1))
 for p in f.keyframe_points:p.interpolation='LINEAR'
 f.extrapolation='CONSTANT';f.update()
 assert np.array_equal(cols(f.keyframe_points,'co',2),keys)and all(p.interpolation=='LINEAR'for p in f.keyframe_points)and o.data is oldmesh
 assert [r for r in old_curve_snapshot(o)if r[0]!=path]==before and old_curve_snapshot(o.parent)==parent
 return mod,path
def local_expected(old,arrays,phase):
 # Independent pure actual intended evaluation, source proof uses same
 # exact actual float32 donor input and local radius invariant, native
 # comparison still required (Blender vector node float operations).
 d,p,ax,a=arrays;w=np.float32(1.-phase*phase*(3.-2.*phase));theta=a*w;q=(old+d).astype('f4');i=np.flatnonzero(theta!=0.);z=q.copy()
 if len(i):
  x=q[i].astype('f8')-p[i].astype('f8');u=ax[i].astype('f8');u/=np.linalg.norm(u,axis=1)[:,None];th=theta[i,None].astype('f8')
  z[i]=(p[i]+x*np.cos(th)+np.cross(u,x)*np.sin(th)+u*np.sum(u*x,axis=1)[:,None]*(1-np.cos(th))).astype('f4')
 return z
