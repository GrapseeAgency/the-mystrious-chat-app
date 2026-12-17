"""Exact Blender point-side audit of the one edited litter branch, without instantiating the yard."""
import sys,hashlib,json,bpy,numpy as np
from pathlib import Path
sys.dont_write_bytecode=True
Q=Path(__file__).resolve().parent;sys.path.insert(0,str(Q))
from staying_with_the_moss import D,NS,OLD,BASE,DEEP,MAIN,edit,h
mode,out=sys.argv[sys.argv.index('--')+1:]
assert mode in ('trial','reopen')
P=Path(D.filepath);out=Path(out);original=D.scenes['Maple | Between the Lobes']
if mode=='trial':memo=edit();assert h(P)==BASE
else:memo=json.loads(D.texts[NS+'Edit ledger'].as_string());assert memo['parent_sha256']==BASE
G=D.node_groups[OLD]; fresh=D.node_groups[memo['active_group']]
def default(i):
 p=getattr(i,'default_value',None)
 if hasattr(p,'name'):return p.name
 if isinstance(p,(int,float,bool,str,type(None))):return p
 try:return tuple(p)
 except TypeError:return str(type(p))
def graph(g):
 return {n.name:(n.bl_idname,getattr(n,'operation',None),getattr(n,'data_type',None),getattr(n,'mute',None),tuple(
   (p.identifier,tuple((l.from_node.name,l.from_socket.identifier)for l in p.links)if p.is_linked else default(p))
   for p in n.inputs if p.enabled))for n in g.nodes}
for r in memo['actors']:
 o=original.objects[r['actor']];m=o.modifiers[r['modifier']]; before=D.node_groups[r['stored_outer']]
 now=m.node_group;assert now.name==r['active_outer']
 g0,g1=graph(before),graph(now)
 assert g0==g1 and before.nodes[r['call']].node_tree==G and now.nodes[r['call']].node_tree==fresh
before,after=graph(G),graph(fresh)
assert {k for k,v in before.items()if v!=after[k]}=={'Height above the moss','A leaf remains after the tree moves on'}
assert D.texts[NS+'staying_with_the_moss.py'].as_string().rstrip()==(Q/'staying_with_the_moss.py').read_text().rstrip()
W=bpy.context.window; S=D.scenes.new('Unsaved Maple weathering comparison');W.scene=S
def group(base,modern):
 g=base.copy();g.is_modifier=True;i=g.nodes['A leaf remains after the tree moves on'];U=g.nodes['Last year’s paper']
 p=i.inputs['Points'].links[0].from_socket
 def dup(name,typ,v):
  nonlocal p
  n=g.nodes.new('GeometryNodeStoreNamedAttribute');n.data_type=typ;n.domain='POINT';n.inputs['Name'].default_value=name
  g.links.new(p,n.inputs['Geometry']);g.links.new(v,n.inputs['Value']);p=n.outputs['Geometry']
 def read(name,value,tag='FLOAT'):
  v=i.inputs[name].links[0].from_socket
  if v.type=='ROTATION':
     q=g.nodes.new('FunctionNodeRotationToEuler');g.links.new(v,q.inputs['Rotation']);v=q.outputs['Euler']
  dup(value,tag,v)
 read('Selection','rp_in_litter'); read('Scale','rp_scale','FLOAT_VECTOR');read('Rotation','rp_angles','FLOAT_VECTOR');read('Instance Index','rp_variant')
 dup('rp_arrives','FLOAT',g.nodes['Absolute landing day'].outputs[0])
 dup('rp_age','FLOAT',g.nodes['Days on the grass'].outputs[0])
 dup('rp_original_depth','FLOAT',g.nodes['Bank takes the paper'].outputs['Result'])
 g.links.new(p,U.inputs[0])
 return g
models=[group(a,j)for j,a in enumerate((G,fresh))]; fixtures={}
for r in memo['actors']:
 base=original.objects[r['actor']]
 if not base.data.attributes.get('wr_touch'):raise RuntimeError(base.name)
 p=[]
 for i,m0 in enumerate(models):
  o=D.objects.new('Proof '+str(i)+' '+base.name,base.data);S.collection.objects.link(o);o.modifiers.new('Read only committed ground-state inputs','NODES').node_group=m0;p.append(o)
 fixtures[base.name]=p
def data(obj,dg):
 m=obj.evaluated_get(dg).data;N=len(m.vertices)
 Z={}
 V=np.empty(3*N,'f');m.vertices.foreach_get('co',V);Z['co']=V.reshape(-1,3)
 for k in ('in_litter','arrives','age','scale','angles','variant','original_depth'):
  a=m.attributes['rp_'+k]
  n=3 if a.data_type=='FLOAT_VECTOR'else 1
  v=np.empty(N*n,'f');a.data.foreach_get('vector'if n==3 else'value',v);Z[k]=v.reshape(-1,3)if n==3 else v
 return Z
all_frames=[99,121,128,140,2490,2535,2630,2645,2660,2680,2755,2798,2805,2815,2824,2846,2870,2910,2972,2982,2989,2997,3004,3009,3017,3026,3039,3053,3073,3098,3120]
outcomes={}; observations=0; max_gap=0.
for f in all_frames:
 S.frame_set(f);dg=bpy.context.evaluated_depsgraph_get()
 g=dict(sites=0,active=0,active_weathered=0,active_fresh=0,deep_before=0,deep_after=0,
        visible_area_ratio_about_original_chords=0.,median_weathered_footprint_ratio=None,deepest_old_mm=0.,deepest_new_mm=0.,same_exact_landing=True)
 footprint=[]
 for name,p in fixtures.items():
  a,b=[data(o,dg)for o in p]
  N=len(a['co']);observations+=N;g['sites']+=N
  v=a['in_litter']>.5;fresh0=a['original_depth']==0.;w=(~fresh0)&v
  for key in ('in_litter','angles','variant','arrives','age','original_depth'):assert np.array_equal(a[key],b[key]),(f,name,key)
  assert np.array_equal(a['co'][:,:2],b['co'][:,:2]),(f,name,'exact XY')
  assert np.array_equal(a['co'][fresh0],b['co'][fresh0]),(f,name,'exact at and after fresh landing')
  assert np.array_equal(a['scale'][fresh0],b['scale'][fresh0]),(f,name,'fresh scale')
  assert np.all(b['scale']>=0.)and np.all(b['scale']<=a['scale']+1e-7)
  assert np.all(a['age'][w]>1.9)or not w.any(),(f,name,'all changed were settled')
  if w.any():
   s=a['original_depth'][w]
   target=s*(DEEP/abs(G.nodes['Bank takes the paper'].inputs['To Min'].default_value))
   error=np.abs((b['co'][w,2]-a['co'][w,2])-(target-s));max_gap=max(max_gap,float(error.max()))
   assert float(error.max())<.000002
   g['deep_before']+=int((s<-.025).sum());g['deep_after']+=int((target<-.025).sum())
   g['deepest_old_mm']=min(g['deepest_old_mm'],float(s.min()*1000));g['deepest_new_mm']=min(g['deepest_new_mm'],float(target.min()*1000))
   r=np.prod(b['scale'][w,:2],axis=1)/np.maximum(1e-12,np.prod(a['scale'][w,:2],axis=1))
   footprint.extend(r.tolist())
  g['active']+=int(v.sum());g['active_weathered']+=int(w.sum());g['active_fresh']+=int((v&fresh0).sum())
  g['visible_area_ratio_about_original_chords']+=float((b['scale'][v,0]*b['scale'][v,1]).sum())
 if footprint:g['median_weathered_footprint_ratio']=round(float(np.median(footprint)),5)
 outcomes[str(f)]=g
 if f in (2824,3004,3026):print('DUFF CONTROL',f,g,flush=True)
assert observations==1538623 and outcomes['3004']['active']==16017 and outcomes['3004']['deep_before']==8558 and outcomes['3004']['deep_after']==0
res=dict(mode=mode,current_sha256=h(P),parent_sha256=BASE,parent_commit=MAIN,actors=len(fixtures),station_date_observations=observations,
  original_placement_exact_xy=True,original_unweathered_full_transform_exact=True,original_landing_calendar_and_litter_count_exact=True,
  original_rest_angle_and_prototype_exact=True,original_non_litter_outer_graph_links_exact=True,
  worst_gn_depth_agreement_mm=1000*max_gap,report=outcomes,definition='Only original ground litter point branch; read true final native point positions, instancer selection, scale, angle and timing. Old sculpted wing, air/wood calendar and optics untouched.')
out.write_text(json.dumps(res,indent=2,ensure_ascii=False))
print('NATIVE DUFF',observations,max_gap,flush=True)
