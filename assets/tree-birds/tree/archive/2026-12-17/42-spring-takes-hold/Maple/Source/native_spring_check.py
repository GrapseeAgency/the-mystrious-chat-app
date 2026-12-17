"""Reopen the exact candidate and measure matched old/new wood, live seats, all flowering pins, and mature litter."""
from pathlib import Path
import bpy,sys,json,hashlib,numpy as np,re
from mathutils import Vector,kdtree
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path(__file__).resolve().parent))
from spring_takes_hold import sha,curve,NS,CAGE,BASE,PROTECTED,WINDOWS,MAIN,D
S=D.scenes['Maple | Between the Lobes'];W=bpy.context.window;out=Path(sys.argv[-1]);P=Path(D.filepath)
assert not out.exists() and not bpy.utils.blend_paths(absolute=False,packed=False)
L=json.loads(D.texts[NS+'Native spring ledger'].as_string());assert L['parent_sha256']==BASE and L['parent_commit']==MAIN
C=S.objects[CAGE];K=C.data.shape_keys;A=K.animation_data.action
npaths={K.key_blocks[k['key']].path_from_id('value')for k in L['shape_fields']}
old=[curve(f)for f in A.fcurves if f.data_path not in npaths]
assert len(npaths)==3 and len(old)==22 and hashlib.sha256(json.dumps(old,ensure_ascii=False).encode()).hexdigest()==L['original_support_action_digest']
U=D.scenes.new('Unsaved exact late-spring acceptance');W.scene=U
quiet=C.copy();quiet.data=C.data.copy();quiet.name='Unsaved native reference · previous spring';U.collection.objects.link(quiet);U.collection.objects.link(C)
Q=quiet.data.shape_keys;Q.animation_data.action=A.copy()
for f in Q.animation_data.action.fcurves:
 if f.data_path in npaths:f.mute=True
for k in L['shape_fields']:Q.key_blocks[k['key']].value=0.
assert Q!=K and Q.animation_data.action!=A
maps=[{},{}]
def clone(o,i):
 if not o:return None
 if o==C:return C if i else quiet
 if o in maps[i]:return maps[i][o]
 q=o.copy();q.name='Review '+str(i)+' '+o.name;U.collection.objects.link(q);maps[i][o]=q
 if o.parent:q.parent=clone(o.parent,i)
 for a,b in zip(o.constraints,q.constraints):
  if getattr(a,'target',None) and S.objects.get(a.target.name)==a.target:b.target=clone(a.target,i)
 for a,b in zip(o.modifiers,q.modifiers):
  if a.type=='LATTICE'and a.object:b.object=clone(a.object,i)
 return q
roles=('Wood 1c73bbb2b483902c68e1709e','Acer | buttress roots · 8 buried tips','Acer | Pendant bough and low sprays',
       'Acer | annual wood 1','Acer | annual wood 2','Acer | annual wood 3','Acer | annual wood 4','Acer | renewal on source sockets')
wood={n:[clone(S.objects[n],i)for i in (0,1)]for n in roles}
for i,original in enumerate(wood['Acer | renewal on source sockets']):
 # Keep the shared cloned station actor and its live cohort modifier intact;
 # this separate unsaved object exposes only its coordinate-bearing mesh.
 o=original.copy();o.name='Review only renewal wooden base '+str(i);U.collection.objects.link(o)
 for m in tuple(o.modifiers):
  if m.type!='LATTICE':o.modifiers.remove(m)
 wood['Acer | renewal on source sockets'][i]=o
pin=S.objects['The original 15 | moving leaf axils'];pins=[clone(pin,i)for i in (0,1)]
assert any(m.type=='LATTICE' and m.object==C for m in pin.modifiers)
sites=sorted([x for x in S.objects if x.name.startswith('Fruit site ')],key=lambda x:x.name)
assert len(sites)==15 and all(o.parent==pin and o.parent_type=='VERTEX' for o in sites)
flower=sorted([x for x in S.objects if re.fullmatch(r'Calyx \d+/\d+',x.name)],key=lambda x:x.name)
stems=sorted([x for x in S.objects if re.fullmatch(r'Coral peduncle \d+|Pedicels \d+|Opposite \| flower stalk shoulder \d+',x.name)],key=lambda x:x.name)
assert len(flower)==177 and len(stems)>=30
sitepair=[(q,[clone(q,i)for i in (0,1)])for q in sites];plant=[(q,[clone(q,i)for i in (0,1)])for q in flower+stems]
def site(o):
 k=o;seen=set()
 while k and k not in seen:
  if k in sites:return k
  seen.add(k);k=k.parent
 return None
by_site={q:q.parent_vertices[0]for q in sites}
assert sorted(by_site.values())==list(range(15))
assert all(site(o) is not None for o in flower)
fruit=[]
for o in S.objects:
 c=o.constraints.get('On the pedicel until release') if o.name.startswith('Windborne | ')else None
 if not c:continue
 assert c.type=='COPY_LOCATION' and site(c.target) is not None
 fpairs=[clone(o,i)for i in (0,1)];tpairs=[clone(c.target,i)for i in (0,1)]
 fruit.append((o,fpairs,tpairs))
assert len(fruit)==90
ledger=json.loads(D.texts['Maple | Staying with the Moss · Edit ledger'].as_string());groups={};leaves={}
def expose(grp,ground):
 key=(grp.name,ground)
 if key in groups:return groups[key]
 g=grp.copy();g.is_modifier=True;n=g.nodes['A leaf remains after the tree moves on' if ground else 'Current cohort · never realize'];out=next(q for q in g.nodes if q.type=='GROUP_OUTPUT'and q.is_active_output)
 p=n.inputs['Points'].links[0].from_socket
 fields=(('spring_selected','FLOAT',n.inputs['Selection'].links[0].from_socket),('spring_scale','FLOAT_VECTOR',n.inputs['Scale'].links[0].from_socket))
 if not ground:fields+= (('spring_flight','FLOAT',g.nodes['Detach and settle'].outputs['Result']),)
 for label,typ,x in fields:
  v=g.nodes.new('GeometryNodeStoreNamedAttribute');v.data_type=typ;v.domain='POINT';v.inputs['Name'].default_value=label
  g.links.new(p,v.inputs['Geometry']);g.links.new(x,v.inputs['Value']);p=v.outputs['Geometry']
 if ground:g.links.new(p,g.nodes['Last year’s paper'].inputs[0])
 else:g.links.new(p,next(q for q in out.inputs if q.type=='GEOMETRY'))
 groups[key]=g;return g
for row in ledger['actors']:
 src=S.objects[row['actor']];value=[]
 for i in (0,1):
  q=clone(src,i);m=q.modifiers[row['modifier']]
  # The native render has several intentionally hidden-at-start collectors.
  # This unsaved proof observes their evaluated seats irrespective of viewport
  # presentation, exactly as the earlier point-only census did.
  if q.animation_data and q.animation_data.action:
   action=q.animation_data.action.copy();q.animation_data.action=action
   for f in tuple(action.fcurves):
    if f.data_path in ('hide_viewport','hide_render'):action.fcurves.remove(f)
  q.hide_viewport=False;q.hide_render=False;q.hide_set(False,view_layer=U.view_layers[0])
  for later in tuple(q.modifiers)[list(q.modifiers).index(m)+1:]:q.modifiers.remove(later)
  for earlier in q.modifiers:earlier.show_viewport=earlier.show_render
  m.show_viewport=True;m.node_group=expose(m.node_group,False);value.append(q)
 leaves[src.name]=value
assert len(leaves)==12
litter_src=S.objects['Acer | cohort stations 4'];ground=[]
for i in (0,1):
 g=D.objects.new('Unsaved weathered ground control '+str(i),litter_src.data);U.collection.objects.link(g)
 la=g.modifiers.new('Original site field','LATTICE');la.object=C if i else quiet
 n=g.modifiers.new('Exact previously saved litter graph','NODES');n.node_group=expose(D.node_groups[ledger['active_group']],True);ground.append(g)
def attr(m,k,cols=1):
 a=m.attributes[k].data;out=np.empty(len(a)*cols,'f');a.foreach_get('value'if cols==1 else 'vector',out)
 return out if cols==1 else out.reshape(-1,cols)
def positions(q,dg,real=False):
 o=q.evaluated_get(dg);m=o.to_mesh()if real else o.data
 v=np.empty(3*len(m.vertices),'f');m.vertices.foreach_get('co',v)
 if real:o.to_mesh_clear()
 T=np.asarray(o.matrix_world,dtype='d');return v.reshape(-1,3).astype('d')@T[:3,:3].T+T[:3,3]
def station(q,dg,g=False):
 o=q.evaluated_get(dg);m=o.data
 p=positions(q,dg)
 if not len(p):return (p,np.empty(0,'f'),np.empty((0,3),'f'))if g else(p,np.empty(0,'f'),np.empty((0,3),'f'),np.empty(0,'f'))
 assert 'spring_selected' in m.attributes and 'spring_scale' in m.attributes,(q.name,len(p),[(k.name,k.show_viewport)for k in q.modifiers],[k.name for k in m.attributes],o.hide_viewport)
 a=attr(m,'spring_selected');b=attr(m,'spring_scale',3)
 return (p,a,b)if g else(p,a,b,attr(m,'spring_flight'))
def mat(o,dg):return np.asarray(o.evaluated_get(dg).matrix_world,dtype='d')
def scale(o,dg):return float(o.evaluated_get(dg).scale.x)
frames=sorted(set([*PROTECTED,2826,2828,3007,3008,2857.5,2861.5,3032.5,3035.5,*range(2851,2868),*range(3028,3040)]))
metrics={};wp=lp=gp=fp=direct_seat_dates=fruit_count=free_count=0;root_hi=stem_gap=leaf_hi=outer_hi=pin_hi=wing_gap=long_chain_gap=0.;aim=None;leaf_targets=None
for t in frames:
 U.frame_set(int(t),subframe=t-int(t));dg=bpy.context.evaluated_depsgraph_get();active=any(a<t<b for a,b,_ in WINDOWS)
 st={};outer=[];wood_samples=[]
 for k,o in wood.items():
  a,b=[positions(q,dg,True)for q in o];assert a.shape==b.shape and np.isfinite(b).all();wp+=len(a)
  delta=np.linalg.norm(b-a,axis=1)*1000.;root=a[:,2]<.16
  if root.any():root_hi=max(root_hi,float(delta[root].max()));assert not np.any(delta[root]),(t,k)
  if not active:assert np.array_equal(a,b),(t,k,float(delta.max()))
  z=(a[:,2]>2.0)&(np.linalg.norm(a[:,:2],axis=1)>.45)
  if z.any() and k.startswith('Acer | annual wood'):outer.extend(delta[z]);wood_samples.append((a,b))
  st[k]=float(delta.max())
 # Existing live templates share the physically moved seat; masks and scales never change.
 live=0;lt=0.;select=[]
 for k,o in leaves.items():
  x,y=[station(q,dg)for q in o];a,p,s,f=x;b,q,ss,ff=y;assert a.shape==b.shape;lp+=len(a)
  assert np.array_equal(p,q)and np.array_equal(s,ss)and np.array_equal(f,ff),(t,k)
  if not active:assert np.array_equal(a,b),(t,k)
  mask=(p>.5)&(f<=0.)
  n=int(mask.sum());live+=n
  if n:
   dd=np.linalg.norm(b[mask]-a[mask],axis=1)*1000.;lt=max(lt,float(dd.max()))
   if t==2858 and k.startswith('Acer | cohort stations'):
    ia=np.flatnonzero(mask&(a[:,2]>1.35));ia=ia[::max(1,len(ia)//32)][:32];select.extend(zip(a[ia],b[ia]))
 # The old two-part stem/flower tree follows the same specific single-vertex pin.
 p0,p1=[positions(q,dg)for q in pins];assert p0.shape==p1.shape==(15,3)
 if not active:assert np.array_equal(p0,p1)
 for o,pair in sitepair:
  a,b=[mat(q,dg)for q in pair];i=by_site[o]
  assert np.array_equal(a[:3,:3],b[:3,:3])
  assert np.linalg.norm(a[:3,3]-p0[i])<.000003 and np.linalg.norm(b[:3,3]-p1[i])<.000003,(t,o.name)
 residual=0.;peak=0.;flowers_seen=0
 for o,pair in plant:
  a,b=[mat(q,dg)for q in pair];root=site(o);fp+=1
  vi=[q.evaluated_get(dg)for q in pair];shown=[not(x.hide_render or x.hide_viewport) and x.scale.x>.025 for x in vi]
  assert shown[0]==shown[1],(t,o.name,'original flower visibility clock')
  if shown[0] and not active:assert np.array_equal(a,b),(t,o.name)
  if shown[0]:assert np.array_equal(a[:3,:3],b[:3,:3]),(t,o.name)
  if root:
   i=by_site[root];diff=b[:3,3]-a[:3,3];move=p1[i]-p0[i]
   long_chain_gap=max(long_chain_gap,float(np.linalg.norm(diff-move)*1000.))
   peak=max(peak,float(np.linalg.norm(diff)*1000.))
   # Check the actual immediate seat, not an assumed rigid translation of
   # the entire articulated, small parent chain from a distant axil pin.
   # The native flower, main peduncle and branchlet object origins are all
   # zero at their own parent, with growth and turn already animated there.
   if shown[0] and (o in flower or o.name.startswith(('Coral peduncle ','Pedicels '))):
    direct_seat_dates+=1
    assert o.location.length<.000001 and all(q.parent for q in pair),(t,o.name)
    parents=[mat(q.parent,dg)for q in pair]
    err=max(float(np.linalg.norm(a[:3,3]-parents[0][:3,3])*1000.),float(np.linalg.norm(b[:3,3]-parents[1][:3,3])*1000.))
    residual=max(residual,err);assert err<.010,(t,o.name,'actual own parent attachment',err)
   if shown[0] and o in flower and scale(pair[0],dg)>.26:
    flowers_seen+=1
    if active and o in flower and t in (2857.5,2858,2859,3032,3033,3034):
     score=float(np.linalg.norm(diff))*scale(pair[0],dg)*(1.10 if a[1,3]<.15 else 1.)
     if not aim or score>aim['decision_metric']:
      aim=dict(name=o.name,pin=root.name,frame=float(t),decision_metric=score,quiet_xyz_m=a[:3,3].tolist(),moved_xyz_m=b[:3,3].tolist(),motion_mm=float(np.linalg.norm(diff)*1000.))
  else:
   # Some ornamental shoulder collars share the common lattice directly.
   assert all(q.type=='MESH'for q in pair)
 fruit_at_date=free_at_date=0;wing_residual=0.
 for o,wing0,target in fruit:
  v=[q.evaluated_get(dg)for q in wing0];w=[np.array(q.matrix_world,dtype='d')for q in v]
  co=[q.constraints['On the pedicel until release'].influence for q in v]
  hide=[bool(q.hide_render)for q in v];sizes=[float(q.scale.x)for q in v]
  assert co[0]==co[1] and hide[0]==hide[1] and sizes[0]==sizes[1]
  if not hide[0] and (not active or co[0]<=.00001):assert np.array_equal(w[0],w[1]),(t,o.name)
  if not hide[0] and sizes[0]>.025:
   if co[0]>.9999:
    u=[mat(q,dg)for q in target]
    residual0=max(float(np.linalg.norm(w[i][:3,3]-u[i][:3,3])*1000.)for i in (0,1))
    assert residual0<.012 and np.array_equal(w[0][:3,:3],w[1][:3,:3]),(t,o.name,residual0)
    wing_residual=max(wing_residual,residual0);fruit_at_date+=1
   elif co[0]<.00001:
    assert not active,(t,o.name,'free wing visible while new spring action plays')
    free_at_date+=1
 fruit_count+=fruit_at_date;free_count+=free_at_date;wing_gap=max(wing_gap,wing_residual)
 if t==2858 and select and wood_samples:
  a0,b0=[np.concatenate([p[j]for p in wood_samples])for j in (0,1)];tree=kdtree.KDTree(len(a0))
  for j,v in enumerate(a0):tree.insert(Vector(v),j)
  tree.balance();err=[]
  for a,b in select:
   _,j,d=tree.find(Vector(a))
   if d<.014:err.append((d*1000.,float(np.linalg.norm(b-b0[j]))*1000.))
  if err:
   q=np.array(err);leaf_targets=dict(support_samples=len(q),nearest_original_vertex_distance_mm_percentile=np.percentile(q[:,0],[10,50,90,100]).tolist(),after_distance_mm_percentile=np.percentile(q[:,1],[10,50,90,100]).tolist(),largest_new_span_mm=float((q[:,1]-q[:,0]).max()))
   assert leaf_targets['largest_new_span_mm']<1.4
 g0,g1=[station(o,dg,True)for o in ground]
 assert all(np.array_equal(a,b)for a,b in zip(g0,g1)),('moss litter seat or scale changed',t)
 gp+=len(g0[0]);stem_gap=max(stem_gap,residual);pin_hi=max(pin_hi,peak);leaf_hi=max(leaf_hi,lt);outer_hi=max(outer_hi,max(outer,default=0.))
 metrics[str(t)]=dict(active_spring_wind=active,wood_peak_mm=st,outer_p90_mm=float(np.percentile(outer,90))if outer else 0.,outer_peak_mm=float(max(outer,default=0.)),original_leaf_season_active_count=live,leaf_seat_motion_mm=lt,flower_pin_motion_mm=peak,flower_attachment_differential_mm=residual,visible_florets_estimate=flowers_seen,original_attached_wing_dates=fruit_at_date,original_visible_free_wing_dates=free_at_date,wing_root_delta_mm=wing_residual,litter_exact=True)
 if t in (2824,2856,2858,2860,2867,3004,3033,3035,3039):print('SPRING NATIVE',t,'outer',round(max(outer,default=0.),3),'leaf seat',round(lt,3),'flower',round(peak,3),'visible',flowers_seen,flush=True)
assert 7.<outer_hi<60. and leaf_hi>7. and pin_hi>2. and aim and leaf_targets and leaf_targets['support_samples']>=10
rec=dict(editable_sha256=sha(P),parent_commit=MAIN,parent_sha256=BASE,previous_22_cage_curves_exact=True,original_signed_date_controls_exact=list(PROTECTED),
 native_wood_vertex_date_samples=wp,native_leaf_station_date_samples=lp,native_flower_or_stalk_matrix_dates=fp,native_visible_flower_and_stalk_direct_seat_dates=direct_seat_dates,native_moss_station_date_samples=gp,attached_wing_root_dates=fruit_count,visible_released_or_ground_wing_matrix_dates=free_count,worst_attached_wing_root_delta_mm=wing_gap,
 root_delta_mm=root_hi,peak_outer_wood_mm=outer_hi,peak_leaf_seat_mm=leaf_hi,peak_flower_support_mm=pin_hi,worst_flower_attachment_delta_mm=stem_gap,largest_difference_from_rigid_axil_translation_mm=long_chain_gap,leaf_support_near_samples=leaf_targets,close_native_aim=aim,frames=metrics,
 scope='Native stored mesh and supporting-cage evaluation. Floral transform equality is tested when the source organ is visible, as Blender retains stale viewport matrices on intentionally hidden organs; visibility clocks themselves are compared on every sampled frame. No rendered optics, physical collision or whole-lifecycle device claim. Sampled controls use the same exact saved candidate versus an unsaved copy in which only the three new live-spring fields are muted.')
out.write_text(json.dumps(rec,indent=2,ensure_ascii=False)+'\n')
print('REOPENED SPRING SUPPORT',wp,lp,fp,gp,root_hi,outer_hi,leaf_hi,pin_hi,stem_gap,aim,flush=True)
