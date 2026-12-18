"""Nenrin: later radial wood growth on the very same native Wisteria collar."""
import bpy,math,json,hashlib,os,heapq,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=bpy.data;S=bpy.context.scene
SHA='58b615e05782fac2f8d203bd7f8de9fd8afab84ee19897d564a2bdd4f4988566'
COMMIT='f2f81faea8b959cba54d63a1c2e81107a5a75a88'
COLLAR='A · Wisteria | Root collar'
FIELD='Nenrin · native coupled radial vector'
GN='Nenrin · lower braid, later radial stem growth'
MOD='Nenrin · later wood, anchored through the old seasons'
TAG='Nenrin · '
CURVE=[(676.,0.),(865.,.79),(1018.,.79),(1092.,1.)]
Z0=.156;Z1=.34; Z2=1.80;Z3=2.316
C0=.031; C1=.091
def hashfile(p):
 with open(p,'rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def at(x):i=math.floor(x);S.frame_set(i,subframe=x-i)
def sat(x,a,b):
 q=np.clip((x-a)/(b-a),0.,1.);return q*q*(3.-2.*q)
def vecs(m):
 a=np.empty(3*len(m.vertices),'f');m.vertices.foreach_get('co',a);return a.reshape(-1,3)
def world(o,g=None):
 e=o.evaluated_get(g)if g else o
 m=e.data
 p=vecs(m);M=np.asarray(e.matrix_world,dtype='d')
 return p@M[:3,:3].T+M[:3,3],M
def anatomy(proof):
 P=np.asarray(proof['collar_world_xyz'],dtype='d')
 C=np.asarray(proof['old_axis_center'],dtype='d');assert len(C)>50 and np.all(np.diff(C[:,2])>0.)
 owners=np.asarray([p==[1]for p in proof['collar_point_owners']],dtype=bool)
 clear=np.asarray(proof['sampled_attachment_mindist_m'],dtype='d')
 assert P.shape==(4270,3)and len(clear)==len(P)
 z=P[:,2]; held=(~owners)|(z<=Z0)|(z>=Z3)|(clear<=C0)
 return P,C,owners,clear,held,P[held]
def ambient(Q,C,anchors):
 H=Q[:,2];D2=Q[:,:2]-np.column_stack([np.interp(H,C[:,2],C[:,j])for j in (0,1)])
 rad=np.linalg.norm(D2,axis=1)
 t=np.arctan2(D2[:,1],D2[:,0])
 D0=np.full(len(Q),999.,'d');ids=np.flatnonzero((H>Z0)&(H<Z3)&(rad<.36))
 for a in range(0,len(ids),160):
  p=ids[a:a+160]
  d=(Q[p,None,:]-anchors[None,:,:])**2
  D0[p]=np.sqrt(np.min(np.sum(d,axis=2),axis=1))
 # One broad, continuous spatial map shared across the bole, its bark and its
 # older co-braced stems. A folded companion no longer jumps between unrelated
 # nearest faces. None of its points use a separately solved displacement.
 h=sat(H,Z0,Z1)*(1.-sat(H,Z2,Z3))
 pin=sat(D0,.027,.125)
 loam=sat(rad,.018,.055)*(1.-sat(rad,.20,.36))
 lobes=.88+.105*np.cos(t-1.85*H)+.046*np.cos(3.*t+.75*H)
 amplitude=.82*np.minimum(rad*.153,.0141)*h*pin*loam*lobes
 V=np.column_stack((D2/np.maximum(rad[:,None],1.e-8)*amplitude[:,None],np.zeros(len(Q))))
 return V
def field(proof):
 P,C,owners,clear,held,anchors=anatomy(proof)
 V=ambient(P,C,anchors)
 assert np.all(V[held]==0.)
 N=np.linalg.norm(V,axis=1)
 assert np.count_nonzero(N>0.)>230 and .004<float(N.max())<.015
 assert np.all(N<=np.maximum(0.,clear-.013)+1.e-9)
 return V,dict(moved_vertices=int(np.count_nonzero(N>0.)),held_vertices=int(np.count_nonzero(N==0.)),
    max_outside_radial_mm=float(N.max()*1000.),owner1_pure_vertex_count=int(owners.sum()),height_window_m=[Z0,Z3],
    externally_sampled_attachment_distance_cut_m=C0,protected_contact_cloud_points=int(held.sum()),
    original_ground_and_mixed_junctions_held=True,clearance_source_dates=len(proof['samples']),
    radial_vector_hash=hashlib.sha256(V.astype('<f4').tobytes()).hexdigest())
def bary(p,T):
 a,b,c=T
 u=b-a;v=c-a;w=p-a
 uu=u@u;vv=v@v;uv=u@v;uw=u@w;vw=v@w
 den=uu*vv-uv*uv
 if den<=1.e-15:return None
 B=(vv*uw-uv*vw)/den;C=(uu*vw-uv*uw)/den
 a=np.array([1.-B-C,B,C]);a=np.clip(a,0.,1.);return a/a.sum()
def bind(t,a,b):
 if isinstance(a,bpy.types.NodeSocket):t.links.new(a,b)
 else:b.default_value=a
def tnode(t,typ,label,x,y):
 n=t.nodes.new(typ);n.name=label;n.label=label;n.location=(x,y);return n
def make():
 assert GN not in D.node_groups
 t=D.node_groups.new(GN,'GeometryNodeTree');t.is_modifier=True
 t.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
 t.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 I=tnode(t,'NodeGroupInput','The original vine remains editable',-875,420)
 G=tnode(t,'NodeGroupOutput','The same wood and paired surfaces',1090,400)
 src=tnode(t,'GeometryNodeInputSceneTime','Original native calendar',-880,160).outputs['Frame']
 m=tnode(t,'GeometryNodeInputNamedAttribute','The old braid advances relative to its own axis',-870,-250)
 m.data_type='FLOAT_VECTOR';m.inputs['Name'].default_value=FIELD
 def ramp(start,end,amount,name,row):
  n=tnode(t,'ShaderNodeMapRange',name,-620,row);n.clamp=True;n.interpolation_type='SMOOTHERSTEP'
  for a,b in [('Value',src),('From Min',start),('From Max',end),('To Min',0.),('To Max',amount)]:bind(t,b,n.inputs[a])
  return n.outputs['Result']
 v1=ramp(676.,865.,.79,'Wood accumulates while the original canopy is active',160)
 v2=ramp(1018.,1092.,.21,'A little additional growth after winter',-80)
 sum=tnode(t,'ShaderNodeMath','Absolutely steady through winter rest',-320,100);sum.operation='ADD';bind(t,v1,sum.inputs[0]);bind(t,v2,sum.inputs[1]);k=sum.outputs[0]
 scale=tnode(t,'ShaderNodeVectorMath','Taper and preserve root contact',175,-210);scale.operation='SCALE'
 bind(t,m.outputs['Attribute'],scale.inputs[0]);bind(t,k,scale.inputs['Scale'])
 length=tnode(t,'ShaderNodeVectorMath','Do not apply math to held vertices',-340,-230);length.operation='LENGTH';bind(t,m.outputs['Attribute'],length.inputs[0])
 g=tnode(t,'ShaderNodeMath','Motion only when growing or already grown',145,130);g.operation='MULTIPLY';bind(t,k,g.inputs[0]);bind(t,length.outputs['Value'],g.inputs[1])
 w=tnode(t,'ShaderNodeMath','Stay exactly original when the field is zero',365,150);w.operation='GREATER_THAN';bind(t,g.outputs[0],w.inputs[0]);w.inputs[1].default_value=1.e-8
 edit=tnode(t,'GeometryNodeSetPosition','Radial motion only; no topology or height change',660,350)
 bind(t,I.outputs['Geometry'],edit.inputs['Geometry']);bind(t,w.outputs[0],edit.inputs['Selection'])
 bind(t,scale.outputs['Vector'],edit.inputs['Offset']);bind(t,edit.outputs['Geometry'],G.inputs['Geometry'])
 return t
def bind_object(o,V,M,node):
 assert o.type=='MESH'and o.data.users==1 and FIELD not in o.data.attributes and MOD not in o.modifiers
 local=V@np.linalg.inv(M[:3,:3]).T
 assert np.max(np.abs(local))<.020 and len(local)==len(o.data.vertices)
 a=o.data.attributes.new(FIELD,'FLOAT_VECTOR','POINT');a.data.foreach_set('vector',local.astype('f').ravel())
 ng=o.modifiers.new(MOD,'NODES');ng.node_group=node
 n=np.linalg.norm(V,axis=1)
 return dict(mesh=o.data.name,old_shape_key_blocks=[k.name for k in o.data.shape_keys.key_blocks]if o.data.shape_keys else [],
   native_ancestor=o.parent.name if o.parent else None,
   vertex_count=len(V),world_mm=float(n.max()*1000.),moved=int(np.count_nonzero(n)),zero_ground_and_height=True,
   local_field_sha=hashlib.sha256(local.astype('<f4').tobytes()).hexdigest())
def apply():
 assert hashfile(D.filepath)==SHA and (S.frame_start,S.frame_end)==(1,1092)
 path=Path(os.environ['NENRIN_SURVEY']);proof=json.loads(path.read_text())
 assert proof['parent_sha']==SHA and max(x['collar_to_old_drift_mm']for x in proof['samples'].values())==0.
 assert all(f'Cambium · 0{i}'in proof['coupled_bark']for i in range(8))
 o=D.objects[COLLAR]
 at(676.);dg=bpy.context.evaluated_depsgraph_get()
 P,M=world(o,dg)
 assert np.array_equal(P,proof['collar_world_xyz']) and np.array_equal(M,proof['collar_matrix'])
 v,stats=field(proof)
 _,axis,_,_,_,anchors=anatomy(proof)
 rigs={};work={COLLAR:(o,v,M)}
 for name,meta in sorted(proof['coupled_bark'].items()):
  o2=D.objects[name]
  assert not meta['old_mods'] and meta['max_original_adult_variation_mm']<=.005
  Q,A=world(o2,dg)
  assert np.array_equal(Q,meta['basis']) and len(Q)==len(o2.data.vertices)
  R=ambient(Q,axis,anchors)
  contacts=int(np.count_nonzero(np.linalg.norm(R,axis=1)>1.e-9))
  if contacts:
   work[name]=(o2,R,A);rigs[name]=dict(matched=contacts,shared_ambient_bole_field=True,old_mature_pose_max_delta_mm=meta['max_original_adult_variation_mm'])
 assert len(work)>=9,(len(work),len(proof['coupled_bark']))
 node=make()
 for n,(o1,Q,U)in work.items():
  rigs[n]={**rigs.get(n,{}),**bind_object(o1,Q,U,node)}
 result=dict(parent_commit=COMMIT,parent_sha256=SHA,survey_sha256=hashfile(path),programmed_weight_ref=CURVE,
   new_field=FIELD,new_group=GN,new_modifier=MOD,targeted_native_surfaces=rigs,collar_statistics=stats,
   independent_exclusions_from_the_true_static_braid=proof['held_independent_wood'],
   fixed_sampled_independent_actor_names=sorted(set(proof['sampled_attachment_closest_actor'])-{''}),
   sampled_independent_contact_count_within_31mm=int(sum(x<=C0 for x in proof['sampled_attachment_mindist_m'])),
   scope='Secondary radial development of the already mature lower braided stem. Old source axis/topology, wood/cambium morphs, foliage, roots, ground and cameras stay. Eight prior bark strips and close static adult woody bodies receive one smooth, restrained spatial field of their supporting bole growth; the vascular scaffold is not replaced. Not measured plant growth or an exhaustive collision claim.')
 return result
if __name__=='__main__':
 prior=S.frame_current_final
 r=apply()
 at(prior)
 Path(os.environ['NENRIN_AUTHOR']).write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
 print('NENRIN REAL RADIAL FIELD',r['collar_statistics'],[(k,v['moved'])for k,v in r['targeted_native_surfaces'].items()],flush=True)
 if os.environ.get('NENRIN_SAVE'):
  p=Path(os.environ['NENRIN_SAVE']).resolve();assert not p.exists()
  bpy.context.preferences.filepaths.save_version=0
  bpy.ops.wm.save_as_mainfile(filepath=str(p),compress=False,relative_remap=False)
