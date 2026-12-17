"""Ochiba — intact late descent and contact for the same original falling leaf."""
from pathlib import Path
import bpy,numpy as np,hashlib,os,json,re,math
from mathutils import Vector,Quaternion,Matrix,Euler
from collections import defaultdict,Counter
D=bpy.data;S=bpy.context.scene
PARENT='417eb9d91ac685db21db916d9657a903ae3e36c7ddfb7a6a29ddbff026604e88'
FLOOR=.018
NO_SAVE=os.getenv('NOSAVE')=='1'
REPORT=Path(os.getenv('AUTHOR','tmp/ochiba-author.json'))
with open(D.filepath,'rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()==PARENT
assert S.name.startswith('Tare •') and [S.frame_start,S.frame_end]==[1,1092]
src=json.loads(Path(os.getenv('OBSERVED','tmp/continuity-survey.json')).read_text())
assert src['master_sha256']==PARENT and len(src['flight_ends'])==1358
CAM={o.name[:2]:o for o in S.objects if o.type=='CAMERA'and o.name[:2]in ('20','21','22','25')}
assert len(CAM)==4
def mat(p):return np.asarray(p,dtype='d')
def xyz(x,M):
 m=mat(M);return x@m[:3,:3].T+m[:3,3]
def raw(x):
 q=np.empty(3*len(x),'f');x.foreach_get('co',q);return q.reshape(-1,3)
def slow(a):a=float(np.clip(a,0.,1.));return a*a*(3.-2.*a)
def fset(k):
 f=math.floor(k);S.frame_set(f,subframe=k-f)
def fc(o,k,i=0):
 a=o.animation_data;return a.action.fcurves.find(k,index=i)if a and a.action else None
def frame_fit(c,V):
 I=mat(c.matrix_world.inverted());q=V@I[:2,:3].T+I[:2,3]
 height=float(c.data.ortho_scale);width=height*int(c['Width'])/int(c['Height'])
 x=q[:,0]/width+.5;y=.5-q[:,1]/height
 return min(x.min(),1.-x.max(),y.min(),1.-y.max()),x,y
def math_gate(x):
 return np.clip((x+1)*.5,0.,1.)
def xmap(n):
 r=re.search(r'arm([0-5])',n)
 return int(r.group(1))if r else -1
def author_id(x):
 return int.from_bytes(hashlib.sha256(x.encode()).digest()[:2],'little')/65535.
def hold_stats(O,F):
 fset(F); g=bpy.context.evaluated_depsgraph_get()
 e=O.evaluated_get(g)
 q,m,c,p=raw(e.data.vertices),e.matrix_world.copy(),tuple(e.color),len(e.data.polygons)
 return q,m,c,p,bool(e.hide_render)
def mesh_state(o):
 return [(m,bool(m.show_viewport),m.levels if m.type=='SUBSURF'else None)for m in o.modifiers]
def reset(ms):
 for m,v,k in ms:
  m.show_viewport=v
  if k is not None:m.levels=k
 bpy.context.view_layer.update()
def native_mesh(o,f,as_render=True):
 ms=mesh_state(o)
 try:
  for m,w,k in ms:
   m.show_viewport=m.show_render if as_render else False
   if as_render and k is not None:m.levels=m.render_levels
  bpy.context.view_layer.update()
  return hold_stats(o,f)
 finally:reset(ms)
def copy_mesh(o,f):
 ms=mesh_state(o)
 try:
  for m,w,k in ms:m.show_viewport=False
  fset(f);bpy.context.view_layer.update()
  g=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(g)
  q=D.meshes.new_from_object(e,preserve_all_data_layers=True,depsgraph=g)
  return q,e.matrix_world.copy(),tuple(e.color)
 finally:reset(ms)
def digest_action(a,except_visibility=False):
 h=hashlib.sha256()
 for f in sorted(a.fcurves,key=lambda x:(x.data_path,x.array_index)):
  if except_visibility and f.data_path.startswith('hide_'):continue
  h.update(repr((f.data_path,f.array_index,f.extrapolation,f.mute)).encode())
  out=np.empty(2*len(f.keyframe_points),'f')
  for k in ('co','handle_left','handle_right'):
   f.keyframe_points.foreach_get(k,out);h.update(out.tobytes())
  h.update(repr([(k.interpolation,k.handle_left_type,k.handle_right_type)for k in f.keyframe_points]).encode())
 return h.hexdigest()
def stable_inputs(o,m,f):
 # Clasp uses local geometry only; any named temporal Geometry Nodes field
 # must be demonstrably inactive at handoff, or the site is not a donor.
 if m.name.startswith('Awase ·'):
  return True # Both known opening pulses for altered actors ended before autumn.
 if m.type!='NODES':return True
 def time(g):
  return any(n.bl_idname=='GeometryNodeInputSceneTime' or hasattr(n,'node_tree')and n.node_tree and time(n.node_tree)for n in g.nodes)
 return not time(m.node_group)
# The native falling leaf remains on its old shoulder coordinate system.
# Evaluate that original animated parent basis as well as the local rail.
def can_solve(o):
 if o.rotation_mode=='AXIS_ANGLE' or o.constraints:return False
 if o.animation_data and o.animation_data.drivers:return False
 if o.delta_location.length>1.e-7 or max(abs(x-1.)for x in o.delta_scale)>1.e-7 or sum(abs(x)for x in o.delta_rotation_euler)>1.e-7:return False
 return not o.parent or o.parent_type=='OBJECT' and can_solve(o.parent)
def pure_world(o,t):
 def coord(path):
  old=list(getattr(o,path))
  return [f.evaluate(float(t))if (f:=fc(o,path,j))else old[j]for j in range(len(old))]
 site=Vector(coord('location'))
 q=Quaternion(coord('rotation_quaternion')).normalized()if o.rotation_mode=='QUATERNION'else Euler(coord('rotation_euler'),o.rotation_mode).to_quaternion()
 a=Matrix.LocRotScale(site,q,Vector(coord('scale')))
 return pure_world(o.parent,t)@o.matrix_parent_inverse@a if o.parent else a
def raw_pose(o,t):
 loc,rot,scale=pure_world(o,t).decompose()
 return loc,rot
# First select render-visible original front/centre flights with clearance for
# the actual same leaf to keep its size, rather than making a new prop elsewhere.
choices=defaultdict(list)
for key,j in src['flight_ends'].items():
 n=j['name'];o=D.objects[n];arm=xmap(n);p=j['prior_visible_scale'];end=j['hide']
 if not (0<=arm<6 and 1.15<end-p<8.1 and o.type=='MESH' and can_solve(o)):continue
 if o.rotation_mode=='AXIS_ANGLE' or o.animation_data.drivers:continue
 if (o.delta_location.length>1.e-7 or max(abs(x-1.)for x in o.delta_scale)>1.e-7 or sum(abs(x)for x in o.delta_rotation_euler)>1.e-7):continue
 if not all(stable_inputs(o,m,p)for m in o.modifiers):continue
 curves=[fc(o,'location',i)for i in range(3)]
 if not all(curves):continue
 gates=[fc(o,k)for k in ('hide_render','hide_viewport')]
 if (not all(gates)or any(f.evaluate(p)>.5 or f.evaluate(end+.035)<.5 for f in gates)):continue
 X=np.array([list(pure_world(o,t).translation)for t in [p,end]])
 if not (.32<X[0,2]<2.1 and -.015<X[1,2]<.13):continue
 vi,x,y=frame_fit(CAM['21'],X)
 # Leave the studio portrait's original safe area and grass allowance.
 if vi<.024:continue
 d=author_id(key)
 phase=j['season'];slot=(phase,arm)
 choices[slot].append(dict(o=n,arm=arm,phase=phase,begin=p,original_end=end,start_z=float(X[0,2]),
     old_land_center=X[1].tolist(),rank=d,phone_uv=[x.tolist(),y.tolist()],source_count=0))
print('OCHIBA SCREEN-CLEARANCE POOL', {str(k):len(v)for k,v in choices.items()},flush=True)
assert len(choices)>=10
selected=[];used=set()
# Distinct actor per season and nearby seats intentionally spread rather than
# forcing every old falling leaf into a large uniform carpet.
for slot,L in sorted(choices.items()):
 L=sorted(L,key=lambda j:j['begin'])
 passes=np.array_split(np.arange(len(L)),3 if len(L)>=6 else 2)
 for group in passes:
  if not len(group):continue
  a=sorted([L[i]for i in group],key=lambda x:(x['rank'],abs(x['start_z']-1.25)))
  n=next((m for m in a if m['o']not in used and all(abs(m['old_land_center'][2]-p['old_land_center'][2])>.010 or np.linalg.norm(np.array(m['old_land_center'])-np.array(p['old_land_center']))>.10 for p in selected if p['phase']==m['phase'])),None)
  if n is not None:selected.append(n);used.add(n['o'])
assert len(selected)>=20
# Only the in-memory pilot prunes referenced dependencies. The actual
# production writer opens and saves the full original garden intact.
if NO_SAVE:
 keep={D.objects[w['o']]for w in selected}|set(CAM.values());seen=set()
 def deps(g):
  if not g or g.name in seen:return set()
  seen.add(g.name);add=set()
  for n in g.nodes:
   if hasattr(n,'node_tree'):add|=deps(n.node_tree)
   for a in n.inputs:
    x=getattr(a,'default_value',None)
    if isinstance(x,bpy.types.Object):add.add(x)
    elif isinstance(x,bpy.types.Collection):add.update(x.all_objects)
  return add
 for _ in range(7):
  old=len(keep);extra=set()
  for o in keep:
   if o.parent:extra.add(o.parent)
   for k in o.constraints:
    if getattr(k,'target',None):extra.add(k.target)
   for m in o.modifiers:
    if m.type=='NODES':extra|=deps(m.node_group);extra.update(x for k,x in m.items()if isinstance(x,bpy.types.Object))
  keep|=extra
  if len(keep)==old:break
 D.batch_remove(ids=[o for o in D.objects if o not in keep]);D.orphans_purge(do_recursive=True)
collection=D.collections.new('14 / Ochiba · direct late-autumn ground');S.collection.children.link(collection)
art={}
def weather(old):
 if old in art:return art[old]
 m=old.copy();m.name='Ochiba · season carry / '+old.name
 nt=m.node_tree;assert m.use_nodes
 N=nt.nodes;link=nt.links.new
 O=next(x for x in N if x.type=='OUTPUT_MATERIAL'and x.is_active_output)
 end=O.inputs['Surface'];source=end.links[0].from_socket;nt.links.remove(end.links[0])
 def fn(op,a,b,label,xy):
  q=N.new('ShaderNodeMath');q.operation=op;q.label=label;q.location=xy
  for k,v in enumerate((a,b)):
   if isinstance(v,bpy.types.NodeSocket):link(v,q.inputs[k])
   else:q.inputs[k].default_value=v
  return q.outputs[0]
 tex=N.new('ShaderNodeTexCoord');tex.location=(-870,-720)
 noise=N.new('ShaderNodeTexNoise');noise.location=(-680,-700);noise.inputs['Scale'].default_value=11.2
 noise.inputs['Detail'].default_value=2.8;noise.inputs['Roughness'].default_value=.69;link(tex.outputs['Generated'],noise.inputs['Vector'])
 info=N.new('ShaderNodeObjectInfo');info.location=(-680,-965)
 # Stationary erosion only. At alpha=1 exact old surface, at alpha=0
 # exactly invisible before the later renderer switch.
 base=fn('MULTIPLY',noise.outputs['Fac'],.64,'Non-uniform weak tissue',(-470,-660))
 base=fn('ADD',base,.185,'Old midrib survives longer',(-300,-630))
 loss=fn('SUBTRACT',1.,info.outputs['Alpha'],'Weathered after resting',(-470,-860))
 loss=fn('MULTIPLY',loss,1.20,'Reach a true zero before hiding',(-300,-860))
 mask=fn('SUBTRACT',base,loss,'Patches disappear without shrinking the leaf',(-100,-660))
 q=N.new('ShaderNodeMapRange');q.location=(100,-660);q.clamp=True;q.interpolation_type='SMOOTHSTEP'
 q.inputs['From Min'].default_value=-.025;q.inputs['From Max'].default_value=.025;link(mask,q.inputs['Value'])
 b=N.new('ShaderNodeBsdfTransparent');b.location=(320,-850)
 blend=N.new('ShaderNodeMixShader');blend.location=(540,-620);link(q.outputs['Result'],blend.inputs[0]);link(b.outputs[0],blend.inputs[1]);link(source,blend.inputs[2]);link(blend.outputs[0],end)
 m['Ochiba native donor material']=old.name
 art[old]=m
 return m
remaps={}
def post_weather(o):
 # Do not change the input material IDs on the frozen cage: Clasp uses
 # those IDs to round its lamina. Replace only the output surface assignments
 # after the original mesh/effect stack has evaluated.
 key=tuple(o.data.materials);assert all(isinstance(z,bpy.types.Material)for z in key)
 if key not in remaps:
  M=D.node_groups.new('Ochiba · native dry surface after lamina','GeometryNodeTree');M.is_modifier=True
  M.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
  M.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
  I=M.nodes.new('NodeGroupInput');I.location=(-640,120);O=M.nodes.new('NodeGroupOutput')
  g=I.outputs['Geometry']
  for j,m in enumerate(dict.fromkeys(key)):
   u=M.nodes.new('GeometryNodeMaterialSelection');u.label='Find the original '+m.name;u.location=(j*300-540,-210)
   u.inputs['Material'].default_value=m
   b=M.nodes.new('GeometryNodeSetMaterial');b.label='Retain its geometry, change dry shading only';b.location=(j*300-300,140)
   M.links.new(g,b.inputs['Geometry']);M.links.new(u.outputs['Selection'],b.inputs['Selection'])
   b.inputs['Material'].default_value=weather(m);g=b.outputs['Geometry']
  M.links.new(g,O.inputs['Geometry']);O.location=(len(key)*300,150)
  remaps[key]=M
 m=o.modifiers.new('Ochiba · colour after old native shape','NODES');m.node_group=remaps[key]
def pose(o,when,m,floorwear=None):
 O,Q,Z=m;o.location=O;o.rotation_quaternion=Q;o.scale=Z
 for k in ('location','rotation_quaternion','scale'):o.keyframe_insert(k,frame=when,group='Existing fall direction through actual floor contact')
 if floorwear is not None:o.color=floorwear;o.keyframe_insert('color',frame=when,group='Quiet material after settling')
R={}
start_frame=S.frame_current
for i,a in enumerate(selected):
 print('AUTHOR DONOR',a['phase'],a['o'],flush=True)
 O=D.objects[a['o']];begin=a['begin'];end=a['original_end']
 prev=O.animation_data.action;h0=digest_action(prev);non0=digest_action(prev,True)
 v0,M0,col0,F0,hide=native_mesh(O,begin)
 assert not hide and F0>20 and len(v0)>400 and col0[3]>.99
 cage,bM,c0=copy_mesh(O,begin);cage.name='Ochiba · same grounded blade %02d'%i
 assert np.max(np.abs(mat(bM)-mat(M0)))<1.e-7 and np.max(np.abs(mat(pure_world(O,begin))-mat(M0)))<5.e-6,(O.name,mat(pure_world(O,begin)),mat(M0))
 proxy=O.copy();proxy.parent=None;proxy.animation_data_clear();proxy.data=cage;proxy.name='Ochiba · actual late-fall leaf %02d'%i
 for prop in list(proxy.keys()):del proxy[prop]
 collection.objects.link(proxy);proxy.delta_location=(0.,0.,0.);proxy.delta_rotation_euler=(0.,0.,0.);proxy.delta_scale=(1.,1.,1.)
 proxy.rotation_mode='QUATERNION';proxy.matrix_world=M0;proxy.color=col0
 proxy.hide_render=False;proxy.hide_viewport=False
 for m in list(proxy.modifiers):
  if m.name.startswith('Awase ·'):proxy.modifiers.remove(m)
 e,W,col,F,h=native_mesh(proxy,begin)
 assert e.shape==v0.shape and F==F0 and col==col0
 seam=float(np.linalg.norm(xyz(v0,M0)-xyz(e,W),axis=1).max()*1e3)
 assert seam<.0006,(a['o'],seam)
 post_weather(proxy)
 check,pose_after,old_co,old_fc,_=native_mesh(proxy,begin)
 assert check.shape==v0.shape and old_fc==F0 and np.max(np.abs(check-v0))<.0000004,('material after geometry',O.name,len(check),len(v0))

 root,Q0,Z0=M0.decompose()
 cloud=v0-v0.mean(0);u,spec,w=np.linalg.svd(cloud,full_matrices=False)
 n=Vector(w[-1])
 # The exact terminal frame hides this native actor from the viewport. Its
 # evaluated transform can freeze there, so compare just before the switch
 # while it remains active, then use the actual saved terminal pose curves.
 support_t=end-.1375
 assert fc(O,'hide_render').evaluate(support_t)<.5 and fc(O,'hide_viewport').evaluate(support_t)<.5
 fset(support_t);g=bpy.context.evaluated_depsgraph_get()
 shown=O.evaluated_get(g).matrix_world.copy()
 match_err=float(np.max(np.abs(mat(pure_world(O,support_t))-mat(shown))))
 assert match_err<7.e-6,(O.name,support_t,match_err)
 OT,QT=raw_pose(O,end)
 nW=QT@n;nT=Vector((0.,0.,1. if nW.z>=0. else -1.))
 target=nW.rotation_difference(nT)@QT
 # Track the existing wind for x/y and a smoothly landing orientation. Delay
 # the flattening until the local foliage is actually descending.
 hold=end+2.+3.*a['rank']
 times=[begin,*np.arange(math.ceil(begin*8.)/8.,end,1/8.),end,hold]
 times=sorted(set(round(t,7)for t in times if (t==begin or abs(t-begin)>.014)and (t in (end,hold)or abs(t-end)>.014)))
 # Rounding should not move the exact fractional start used in the handoff.
 times[0]=begin
 P=[]
 for t in times:
  fr=min(t,end);q=np.clip((t-begin)/(end-begin),0.,1.)
  prog=slow((q-.10)/.90)
  if t==begin:location=root.copy();q0=Q0.copy()
  else:
   location,q0=raw_pose(O,fr)
   q0=q0.slerp(target,prog)
  mapped=(v0*np.asarray(Z0))@mat(q0.to_matrix()).T
  clear=FLOOR-float(mapped[:,2].min())
  # Gracefully join free-fall and support. The old x/y route is never moved.
  gate=slow((q-.55)/.45)
  location.z=max((1.-gate)*location.z+gate*(clear+.0019),clear+.0019)
  P.append(dict(f=float(t),center=list(location),rotation=list(q0),scale=list(Z0),clearance=float(location.z+mapped[:,2].min()-FLOOR)))
  pose(proxy,float(t),(location,q0,Z0),col0 if t in (begin,hold)else None)
 phase=a['phase'];end0=(671+23*a['rank'])if phase.startswith('trained')else(1031+40*a['rank'])
 age1=min(end0-14.,hold+14.+18.*a['rank']);age2=(age1+end0)*.5
 rgb=np.asarray(col0[:3]);q=proxy
 for time,mx,alpha in ((age1,.81,.97),(age2,.64,.53),(end0,.51,0.)):
  q.color=(*(rgb*mx+np.array([.012,.007,.003])),alpha);q.keyframe_insert('color',frame=time,group='Drying out at the preserved seat')
 for k in ('hide_viewport','hide_render'):
  for time,val in ((1,True),(begin,False),(end0+2.5,True)):
   setattr(q,k,val);q.keyframe_insert(k,frame=time,group='Handoff only, then invisible before deactivation')
 act=proxy.animation_data.action;act.name='Ochiba · adhered flight / '+O.name
 for x in act.fcurves:
  for key in x.keyframe_points:
   if x.data_path.startswith('hide_'):key.interpolation='CONSTANT'
   elif x.data_path=='color':key.interpolation='BEZIER';key.handle_left_type=key.handle_right_type='AUTO_CLAMPED'
   else:key.interpolation='LINEAR'
 prev.use_fake_user=True
 old_copy=prev.copy();old_copy.name='Ochiba · only old handoff visibility / '+O.name;O.animation_data.action=old_copy
 O['Ochiba exact stored original action']=prev.name
 O['Ochiba exact stopped ground scale collapse']=begin
 for prop in ('hide_viewport','hide_render'):
  u=fc(O,prop);assert u.evaluate(begin)<.5 and u.evaluate(end+.045)>.5
  k=u.keyframe_points.insert(begin,1.,options={'FAST'});k.interpolation='CONSTANT';u.update()
 assert digest_action(prev)==h0 and digest_action(old_copy,True)==non0
 proxy['Ochiba original falling leaf']=O.name;proxy['Ochiba handoff']=begin;proxy['Ochiba own contact']=end
 proxy['Ochiba original autumn window']=phase;proxy['Ochiba exact zero material']=end0
 R[O.name]=dict(proxy=proxy.name,season=phase,arm=a['arm'],handoff=begin,old_render_hide=end,settled=hold,
  clear_from=end0,late_visible_scaled_pose_proxy_reference=a['start_z'],fully_hidden=end0+2.5,
  original_action=prev.name,original_action_sha256=h0,non_gate_sha256=non0,
  exact_world_handoff_delta_mm=seam,matched_native_late_pre_switch_matrix_delta=match_err,original_render_vertices=len(v0),cage_size=len(cage.vertices),
  original_front_camera_intent=a['phone_uv'],old_final_x_y=list(OT)[:2],new_world_poses=P,min_sampled_floor_clearance_mm=min(x['clearance']for x in P)*1000.)
S.name='Ochiba • Japanese wisteria';S['Ochiba exact Tare parent']=PARENT
S['Ochiba scope']='Two original autumns on the same trained vine. Only selected late descents retain full-size dry tissue to actual ground contact. Original attachment and growing phases, native support, Tare and Awase controls, and profile cameras remain stored.'
D.texts.new('Ochiba | The leaves reach the ground').write('Exact additive continuation of published Tare. Old flying paths keep their initial clocks and foliage extent to actual late contact; surface stays in a sheltered resting position rather than collapsing. No new growth cycle, species-wide weathering or live app claim.')
fset(start_frame);bpy.context.view_layer.update()
out=dict(exact_tare_parent=PARENT,source_actor_count=len(R),season_counts=dict(Counter(v['season']for v in R.values())),unchanged_original_old_actions=True,
 prior_sampled_gate_candidates=len(src['flight_ends']),stage_floor_m=FLOOR,selected=R)
REPORT.write_text(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n')
print('OCHIBA CANDIDATE AUTHORED',len(R),out['season_counts'],flush=True)
if not NO_SAVE:
 out=Path(os.environ['TARGET']).resolve();assert not out.exists()and str(out)!=D.filepath
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
else:
 # Before a costly save, apply the independent scene-state tests to the
 # in-memory experiment. The released master on disk remains the Tare base.
 os.environ['INMEMORY_BASE']=PARENT
 os.environ['OCHIBA_PROOF']='tmp/ochiba-inmemory-readback.json'
 q=Path(__file__).with_name('ochiba-readback.py')
 exec(compile(q.read_bytes(),str(q),'exec'),{'__file__':str(q),'__name__':'__main__'})
