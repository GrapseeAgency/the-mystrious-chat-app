"""Future actual V256.1 per-seed local exit into same real source
worldspace native transport. Shared true local donor per variant and
batched world seed meshes by actual existing fruit site/release date,
not thousands of fake enlarged proxy objects. Exact source seed shape
and certified capsule corridor unchanged. Native root future only.
"""
import math,json,hashlib
from mathutils import Vector
from pathlib import Path
from actual_native_capsule_shell_geometry import need
from seed_exit_calendar import verified_seed_release_dates
from source_seed_shell_handoff import actual_source_seed_world_launch,unit,sub,add,mul,rotate,smooth
A={'p0':'V256 original seed center','p1':'V256 certified local exit waypoint','p2':'V256 certified local exit endpoint','l1':'V256 certified first segment length','l2':'V256 certified second segment length','offset':'V256 original seed release date offset','seed':'V256 true source seed identity'}
B={'center':'V256 actual source seed launch world center','delta':'V256 actual true grade landing world offset','axis':'V256 seed source world rotation axis','angle':'V256 seed source flight rotation angle','wind':'V256 modest source seed wind detour','hump':'V256 actual grade path safety correction','seed':'V256 true source seed identity'}
def math_ops(n,l):
 def put(s,v):
  if isinstance(v,(float,int,tuple,list)):s.default_value=v
  else:l.new(v,s)
 def m(op,*vals):
  q=n.new('ShaderNodeMath');q.operation=op
  for i,v in enumerate(vals):put(q.inputs[i],v)
  return q.outputs[0]
 def vn(op,a,b):
  q=n.new('ShaderNodeVectorMath');q.operation=op;put(q.inputs[0],a);put(q.inputs['Scale']if op=='SCALE'else q.inputs[1],b);return q.outputs['Vector']
 def plus(a,b):return m('ADD',a,b)
 def minus(a,b):return m('SUBTRACT',a,b)
 def mul(a,b):return m('MULTIPLY',a,b)
 def div(a,b):return m('DIVIDE',a,b)
 def clamp(x):return m('MINIMUM',1.,m('MAXIMUM',0.,x))
 def smoothn(t):return mul(mul(t,t),minus(3.,mul(2.,t)))
 return m,vn,plus,minus,mul,div,clamp,smoothn
def field(n,key,table,vector=False,int_=False):
 q=n.new('GeometryNodeInputNamedAttribute');q.data_type='FLOAT_VECTOR'if vector else'INT'if int_ else'FLOAT';q.inputs['Name'].default_value=table[key];return q.outputs['Attribute']
def interface(bpy,name,props):
 g=bpy.data.node_groups.new(name,'GeometryNodeTree');g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry');s={}
 for k in props:
  x=g.interface.new_socket(name=k,in_out='INPUT',socket_type='NodeSocketFloat');x.default_value=1.;s[k]=x.identifier
 n=g.nodes;l=g.links;i=n.new('NodeGroupInput');o=n.new('NodeGroupOutput');return g,s,n,l,i,o
def attached_seed_nodes(bpy):
 g,s,n,l,i,o=interface(bpy,'V256 exact source seeds continuous certified local exit',['Actual mature fruit set','Actual fully open capsule frame']);m,vn,plus,minus,mul,div,clamp,sm=math_ops(n,l);time=n.new('GeometryNodeInputSceneTime').outputs['Frame'];f=plus(i.outputs['Actual fully open capsule frame'],field(n,'offset',A));t=clamp(div(minus(time,f),3.));a=field(n,'p0',A,True);b=field(n,'p1',A,True);c=field(n,'p2',A,True);L1=field(n,'l1',A);L2=field(n,'l2',A);u=mul(sm(t),plus(L1,L2));d1=vn('SCALE',vn('SUBTRACT',b,a),clamp(div(u,L1)));d2=vn('SCALE',vn('SUBTRACT',c,b),clamp(div(minus(u,L1),m('MAXIMUM',1e-8,L2))))
 q=n.new('GeometryNodeSetPosition');pos=n.new('GeometryNodeInputPosition');l.new(i.outputs['Geometry'],q.inputs['Geometry']);l.new(vn('ADD',pos.outputs['Position'],vn('ADD',d1,d2)),q.inputs['Position'])
 delete=n.new('GeometryNodeDeleteGeometry');delete.domain='FACE';delete.mode='ALL';l.new(q.outputs['Geometry'],delete.inputs['Geometry']);# exact ownership transfer at clear frame, no duplicate attached/world faces
 pre=m('LESS_THAN',time,i.outputs['Actual mature fruit set']);post=minus(1.,m('LESS_THAN',time,plus(f,3.)));d=m('MAXIMUM',pre,post);l.new(d,delete.inputs['Selection']);l.new(delete.outputs['Geometry'],o.inputs['Geometry']);return g,s
def world_seed_nodes(bpy,rho):
 g,s,n,l,i,o=interface(bpy,'V256 actual ' + ('Rhodo wind seed'if rho else'Cam heavy seed')+' world clearance and gravity',['Actual source seed launch frame','Actual source seed flight duration']);m,vn,plus,minus,mul,div,clamp,sm=math_ops(n,l);time=n.new('GeometryNodeInputSceneTime').outputs['Frame'];t=clamp(div(minus(time,i.outputs['Actual source seed launch frame']),i.outputs['Actual source seed flight duration']));ang=mul(field(n,'angle',B),sm(t));rotate=n.new('ShaderNodeVectorRotate');rotate.rotation_type='AXIS_ANGLE';l.new(n.new('GeometryNodeInputPosition').outputs['Position'],rotate.inputs['Vector']);l.new(field(n,'center',B,True),rotate.inputs['Center']);l.new(field(n,'axis',B,True),rotate.inputs['Axis']);l.new(ang,rotate.inputs['Angle'])
 delta=field(n,'delta',B,True);sep=n.new('ShaderNodeSeparateXYZ');l.new(delta,sep.inputs['Vector'])
 if rho:
  k=3.6;fall=div(minus(t,div(minus(1.,m('POWER',math.e,mul(-k,t))),k)),1-(1-math.exp(-k))/k)
 else:fall=mul(t,t)
 sn=m('SINE',mul(math.pi,t));comb=n.new('ShaderNodeCombineXYZ')
 l.new(mul(sep.outputs['X'],t),comb.inputs['X']);l.new(mul(sep.outputs['Y'],t),comb.inputs['Y']);l.new(plus(mul(sep.outputs['Z'],fall),mul(field(n,'hump',B),sn)),comb.inputs['Z'])
 vec=vn('ADD',rotate.outputs['Vector'],vn('ADD',comb.outputs['Vector'],vn('SCALE',field(n,'wind',B,True),sn)))
 setp=n.new('GeometryNodeSetPosition');l.new(i.outputs['Geometry'],setp.inputs['Geometry']);l.new(vec,setp.inputs['Position']);delete=n.new('GeometryNodeDeleteGeometry');delete.domain='FACE';delete.mode='ALL';l.new(setp.outputs['Geometry'],delete.inputs['Geometry']);l.new(m('LESS_THAN',time,i.outputs['Actual source seed launch frame']),delete.inputs['Selection']);l.new(delete.outputs['Geometry'],o.inputs['Geometry']);return g,s

def actual_seed_material(bpy,rho):
 # Brown hard mature seed from original identified species sources;
 # true minute metric seed geometry from prior V256 shape. No generic proxy.
 name='V256 native true minute Rhododendron seed coat'if rho else'V256 native Camellia hard brown seed coat';m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;b=n.get('Principled BSDF');color=(.17,.085,.023,1.)if rho else(.078,.024,.007,1.);m.diffuse_color=color;b.inputs['Base Color'].default_value=color;b.inputs['Roughness'].default_value=.58 if rho else .47;b.inputs['Specular IOR Level'].default_value=.26;t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=1900. if rho else 280.;coord=n.new('ShaderNodeTexCoord');l.new(coord.outputs['Object'],t.inputs['Vector']);bu=n.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.12;bu.inputs['Distance'].default_value=.000025 if rho else .00013;l.new(t.outputs['Fac'],bu.inputs['Height']);l.new(bu.outputs['Normal'],b.inputs['Normal']);return m
def seed_key(s):return (s.get('source_original_capsule_id',0),s['source_locule_id'],s['source_seed_id'])
def add_mesh_attr(mesh,name,vals,typ):
 q=mesh.attributes.new(name,typ,'POINT');q.data.foreach_set('vector'if typ=='FLOAT_VECTOR'else'value',[x for v in vals for x in v]if typ=='FLOAT_VECTOR'else vals)
def attached_donor(bpy,prior,variant,release,mat):
 paths={};seeds=prior['seeds'];corr=prior['corridor']
 for x in corr['source_seed_path_witnesses']:paths[(x['original_real_capsule_id'],x['source_locule_id'],x['source_seed_id'])]=[tuple(p)for p in x['source_true_seed_metric_swept_path_centers_m']]
 need(len(paths)==len(seeds),'actual exact all tiny seed source proven paths missing');by={seed_key(s):s for s in seeds};d0={ (x['source_original_capsule_id'],x['source_locule_id'],x['source_seed_id']):x for x in release};need(set(by)==set(paths)==set(d0),'original source seed exact identities differ')
 V=[];F=[];attrs={k:[]for k in A}
 for j,(key,s)in enumerate(by.items()):
  path=paths[key];p0,p1=path[0],path[1];p2=path[2]if len(path)==3 else p1;r=d0[key];offset=r['source_real_release_frame']-r['source_actual_local_seed_clear_time_range'][0] # always zero at own start, actual caller adds calendar below
  # Provided caller stores exact same source per-variant integer offset
  # computed from all possible site calendars (duration 4).
  offset=r['source_exact_variant_release_offset'];need(0<=offset<=4,'actual original per-seed calendar offset differs')
  t=len(V);V.extend(s['source_seed_vertices']);F.extend(tuple(t+i for i in f)for f in s['source_seed_faces']);row=dict(p0=p0,p1=p1,p2=p2,l1=math.dist(p0,p1),l2=math.dist(p1,p2),offset=offset,seed=j)
  for k in A:attrs[k].extend([row[k]]*len(s['source_seed_vertices']))
 mesh=bpy.data.meshes.new('V256 original actual certified local seed donor %d'%variant);mesh.from_pydata(V,[],F);mesh.materials.append(mat);mesh.update();mesh.polygons.foreach_set('use_smooth',[True]*len(F))
 for k,vals in attrs.items():add_mesh_attr(mesh,A[k],vals,'FLOAT_VECTOR'if k in('p0','p1','p2')else'INT'if k=='seed'else'FLOAT')
 return mesh,paths,by
def true_fall_data(center,shape,duration,rho,seed_index,site,actual_grade,actual_ground_ceiling=None):
 p=site*1.73+seed_index*2.399963;axis=unit((.7+.15*math.sin(p),.33+.15*math.cos(p),.45));angle=.58+.8*(.5+.5*math.sin(p*.7));d=.16 if rho else.035;land=(center[0]+d*math.sin(p),center[1]+d*math.cos(p*.79));wind=(.037*math.cos(p),.04*math.sin(p),0.)if rho else(.007*math.cos(p),.009*math.sin(p),0.)
 end=[rotate(q,axis,angle)for q in shape];zz=max(actual_grade(land[0]+q[0],land[1]+q[1])-q[2]for q in end);delta=(land[0]-center[0],land[1]-center[1],zz-center[2]);need(delta[2]<0.,'actual seed original world launch not above intended local soil')
 # Ensure real grade contact and no terrain penetration at every half
 # frame of the actual source trajectory while keeping rigid seed shape.
 # The source tiny positive lift correction vanishes at both exact
 # endpoints. External branch/foliage collision remains a future native
 # actual scene check, not falsely certified by ground clearance.
 hump=0.;bound=max(math.sqrt(sum(x*x for x in p))for p in shape)
 def fall(t):
  if not rho:return t*t
  k=3.6;return(t-(1-math.exp(-k*t))/k)/(1-(1-math.exp(-k))/k)
 for i in range(2*duration+1):
  t=i/(2*duration);sn=math.sin(math.pi*t);a=angle*smooth(t);x=center[0]+delta[0]*t+wind[0]*sn;y=center[1]+delta[1]*t+wind[1]*sn;z=center[2]+delta[2]*fall(t)
  # Actual piecewise-linear native soil maximum gives a rigorous
  # no-contact upper bound. Avoid expensive per-vertex exact terrain
  # queries only when the entire true seed is provably above it.
  if i not in(0,2*duration)and actual_ground_ceiling is not None and z-bound>actual_ground_ceiling+1e-6:continue
  r=[rotate(q,axis,a)for q in shape];needed=max(actual_grade(x+q[0],y+q[1])-q[2]for q in r)
  if i in(0,2*duration):need(z+1e-8>=needed,'true original seed launch or final grade differs')
  else:hump=max(hump,(needed-z+1e-6)/sn)
 need(hump<.25,'actual source seed fall requires excessive nonphysical ground lift; hold')
 return dict(center=center,delta=delta,axis=axis,angle=angle,wind=wind,hump=max(0.,hump))
def make_actual_seed_transport(bpy,scene,plan,actual_grade,coll,rho):
 # Source all attached seeds share true original fruit actor transform.
 # At source local clearance date each genuine member moves exactly
 # once into corresponding batch in world space. No fake generic seed.
 soil=scene.objects['Rooted terrain • shade soil'];need(not soil.modifiers,'actual exact native terrain ceiling requires unmodified source soil mesh');ground_ceiling=max((soil.matrix_world@v.co).z for v in soil.data.vertices)
 mat=actual_seed_material(bpy,rho);local_group,local_ids=attached_seed_nodes(bpy);world_group,world_ids=world_seed_nodes(bpy,rho);donors={};siteplans={};byframe={}
 for i,s in sorted(plan['chosen'].items()):
  v=s['variant'];q=plan['calendar'][i];prior=plan['donors'][v];seeds=prior['seeds'];paths={(x['original_real_capsule_id'],x['source_locule_id'],x['source_seed_id']):[tuple(p)for p in x['source_true_seed_metric_swept_path_centers_m']]for x in prior['corridor']['source_seed_path_witnesses']};begin=q['source_real_seed_release_begin_frame'];need(q['source_real_seed_release_complete_frame']-begin==4,'exact source verified seed release offset window differs')
  r=verified_seed_release_dates(seeds,q,rho,v,paths)
  for x in r:x['source_exact_variant_release_offset']=x['source_real_release_frame']-begin
  if v not in donors:donors[v]=attached_donor(bpy,prior,v,r,mat)+(tuple(x['source_exact_variant_release_offset']for x in r),)
  mesh,paths0,by,oldoffset=donors[v];need(tuple(x['source_exact_variant_release_offset']for x in r)==oldoffset,'real shared attached source per-variant release offsets differ')
  ob=bpy.data.objects.new('V256 actual original fruit local seeds %04d'%i,mesh);coll.objects.link(ob);ob.parent=plan['actors'][i];ob.location=(0.,0.,0.);ob.rotation_euler=(0.,0.,0.);ob.scale=(1.,1.,1.);mod=ob.modifiers.new('V256 exact true local seed exit','NODES');mod.node_group=local_group;mod[local_ids['Actual mature fruit set']]=float(q['first_fruit_set_frame']);mod[local_ids['Actual fully open capsule frame']]=float(begin);ob['v256_native_original_seed_source_site']=i
  categories={}
  for j,x in enumerate(r):
   key=(x['source_original_capsule_id'],x['source_locule_id'],x['source_seed_id']);f=x['source_actual_local_seed_clear_time_range'][1];need(f<=q['source_shell_physical_abscission_frame'],'exact source seed clear beyond true original fruit shell detachment');categories.setdefault(f,[]).append((j,key))
  siteplans[i]=(v,categories,ob)
  for f,keys in categories.items():byframe.setdefault(f,[]).append((i,keys))
 launch={}
 for f,z in sorted(byframe.items()):
  scene.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
  for i,keys in z:
   o=plan['actors'][i].evaluated_get(dg);M=tuple(tuple(float(v)for v in row)for row in o.matrix_world);launch[(i,f)]=M
 # World seed mesh batches per original site and actual source release
 # frame prevent a separate object for every tiny seed. Source proof
 # covers every actual representative seed shape, not field total.
 receipts=[]
 for i,(v,categories,_)in siteplans.items():
  mesh,paths,by,oldoffset=donors[v]
  for f,keys in sorted(categories.items()):
   V=[];F=[];attrs={k:[]for k in B};M=launch[i,f];duration=max(16 if rho else 12,min(48 if rho else 32,round((17 if rho else 10)+max(0.,M[2][3])*(4.5 if rho else 3.5))))
   for j,key in keys:
    seed=by[key];C,P,pts=actual_source_seed_world_launch(seed,paths[key],M);tp=true_fall_data(C,P,duration,rho,j,i,actual_grade,ground_ceiling);base=len(V);V.extend(pts);F.extend(tuple(base+k for k in f1)for f1 in seed['source_seed_faces']);tp['seed']=j
    for k in B:attrs[k].extend([tp[k]]*len(pts))
   d=bpy.data.meshes.new('V256 actual world seed source site%04d f%04d'%(i,f));d.from_pydata(V,[],F);d.materials.append(mat);d.update();d.polygons.foreach_set('use_smooth',[True]*len(F))
   for k,val in attrs.items():add_mesh_attr(d,B[k],val,'FLOAT_VECTOR'if k in('center','delta','axis','wind')else'INT'if k=='seed'else'FLOAT')
   ob=bpy.data.objects.new(d.name,d);coll.objects.link(ob);ob['v256_actual_original_seed_site']=i;ob['v256_actual_original_seed_source_release_frame']=f;mod=ob.modifiers.new('V256 real world source seed transport','NODES');mod.node_group=world_group;mod[world_ids['Actual source seed launch frame']]=float(f);mod[world_ids['Actual source seed flight duration']]=float(duration)
   receipts.append(dict(source_site=i,exact_original_source_local_exit_clear_frame=f,actual_original_native_owner_world_matrix=M,source_batch_true_original_seed_ids=[j for j,k in keys],actual_source_world_launch_mesh_vertex_count=len(V),actual_ground_half_frame_clearance_checked_by_source=True,actual_native_external_scene_collision_and_final_optics_pending=True))
 return dict(source_real_seed_local_and_world_batch_receipts=receipts,source_actual_existing_fruit_seed_actor_count=len(siteplans),source_actual_world_seed_batch_count=len(receipts),source_actual_total_true_representative_original_seed_count=sum(len(x['source_batch_true_original_seed_ids'])for x in receipts))
