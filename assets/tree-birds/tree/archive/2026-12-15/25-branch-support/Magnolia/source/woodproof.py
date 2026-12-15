"""Reopen both Blender masters, certify the finite bore/terminal scope.
Match original ring centrelines, morphology, weather phase and organ
attachment witness, not exhaustive mesh contact or biomechanical strength."""
import bpy,numpy as np,hashlib,json,sys,time
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
out,NEW,ledger=(Path(q).resolve()for q in sys.argv[sys.argv.index('--')+1:])
out.mkdir(exist_ok=True,parents=True)
rec=json.loads(ledger.read_text())
F='trunk-1-late1-3-2'
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb')as q:
  while x:=q.read(1024*1024):h.update(x)
 return h.hexdigest()
assert sha(bpy.data.filepath)==rec['source_sha256']
assert sha(NEW)==rec['master_sha256']
R={(q['pose'],q['id']):q for q in rec['records']}
def ar(a,k='co',n=3,dtype='f'):
 v=np.empty(len(a)*n,dtype=dtype);a.foreach_get(k,v)
 return v.reshape(-1,n).astype('d')
def xyz(ev):
 T=np.array(ev.matrix_world)
 return ar(ev.data.vertices)@T[:3,:3].T+T[:3,3]
def tree_mesh(v,m):
 m.calc_loop_triangles()
 faces=ar(m.loop_triangles,'vertices',3,'i').astype('i')
 return BVHTree.FromPolygons(v,faces,all_triangles=True)
def seat_witness(wood,other,g):
 P=other.evaluated_get(g);W=xyz(P)
 if not len(W):return dict(parent_not_present=True)
 n=(28,16,11,8,6)[int(other['branch order'])]
 center=W.reshape(-1,n,3).mean(1)
 cross=W.reshape(-1,n,3)-center[:,None,:]
 radius=np.linalg.norm(cross,axis=2).mean(1)
 a,b=center[:-1],center[1:];d=b-a;h=wood[0].mean(0)
 u=(np.sum((h-a)*d,axis=1)/np.maximum(np.sum(d*d,axis=1),1e-10)).clip(0,1)
 gap=np.linalg.norm(h-a-u[:,None]*d,axis=1)
 j=gap.argmin();t=u[j];r=(1.-t)*radius[j]+t*radius[j+1]
 field=tree_mesh(W,P.data)
 hit=field.find_nearest(V(h))
 return dict(parent_id=other['V67 ID'],first_ring_parent_axis_mm=float(gap[j]*1000),
   parent_interpolated_radius_mm=float(r*1000),nearest_true_parent_surface_mm=float(hit[3]*1000),
   parent_nearest_triangle=j.item(),root_radial_proxy=bool(gap[j]<=r))
def organ_witness(s,frame,g,wood,e):
 tip=wood[-1].mean(0)
 prefix='Bud • winter casing' if frame in (458,9904)else 'Field / Fruit set' if frame==556 else 'Flower • before leaves'
 name='Bud' if frame in (458,9904)else 'Fruit' if frame==556 else 'Cup'
 circ=tree_mesh(wood.reshape(-1,3),e.data)
 d=1e9;nearest=None
 for it in g.object_instances:
  if not it.is_instance or it.parent.name!=prefix or it.object.name.split()[0]!=name:continue
  T=np.array(it.matrix_world);Q=np.linalg.norm(T[:3,3]-tip)
  if Q<d:
   d=float(Q)
   m=it.object.data
   if d<.10:
    V0=ar(m.vertices)@T[:3,:3].T+T[:3,3]
    native=tree_mesh(V0,m)
    inter=circ.overlap(native)
    _,_,_,gap=native.find_nearest(tip)
    sample=np.r_[wood[-1],wood[-1].mean(0,keepdims=True),wood[-2]]
    per=[native.find_nearest(V(a))[-1] for a in sample]
    nearest=dict(native_object=it.object.name,role=name,placement=[list(z)for z in T],
      origin_to_wood_axis_mm=d*1000,axis_to_surface_mm=float(gap)*1000,
      ring_probe_to_surface_min_mm=min(per)*1000,sampled_intersecting_triangles=len(inter))
 if nearest is None:return dict(role=name,not_visible_near_tip=True,nearest_origin_mm=(None if d>=1e9 else d*1000))
 return nearest
frames=[978,989,1145,1326,2682,3151,3516,6436,8078,8190,8310,8445,8554,458,472,481,489,556,9179,9257,9544,9617,9721,9826,9904]
def read():
 q={};adj={}
 for s in bpy.data.scenes:
  if not s.name.startswith(('01','04')):continue
  k=s.name[:2];bpy.context.window.scene=s
  obs=sorted((o for o in s.objects if o.get('V67 ID')),key=lambda o:o['V67 ID'])
  assert len(obs)==1016
  axis_by_id={o['V67 ID']:o for o in obs}
  foc={}
  for f in frames:
   s.frame_set(f);g=bpy.context.evaluated_depsgraph_get();sumold=hashlib.sha256();x={}
   for o in obs:
    id=o['V67 ID'];e=o.evaluated_get(g);z=xyz(e)
    if (k,id)not in R:
     sumold.update(id.encode());sumold.update(z.astype('<f8').tobytes())
     continue
    if not len(z):
     x[id]=None;continue
    meta=R[(k,id)];m,n=meta['ring_count'],meta['points_per_ring']
    assert len(z)==m*n,(o.name,len(z))
    S=z.reshape(m,n,3);centre=S.mean(1)
    rad=np.linalg.norm(S-centre[:,None,:],axis=2)
    invariant=hashlib.sha256(ar(e.data.loops,'vertex_index',1,'i').tobytes()).hexdigest()
    x[id]=dict(centre=centre.tolist(),radius_mm=(1000*rad.mean(1)).tolist(),vertex_hash=digest(z),
      topology=invariant,vertices=len(z),native_hidden=bool(o.hide_render))
    if id==F and k=='01':
     item={**x[id]}
     if f in (458,481,489,556,9904):
      item['nearest_organ']=organ_witness(s,f,g,S,e)
      item['actual_parent_seat']=seat_witness(S,axis_by_id[o['support']],g)
     foc[f]=item
   q[(k,f)]=[sumold.hexdigest(),x]
   print(s.name[:2],f,'selected',len(x),'focus',None if f not in foc else foc[f]['radius_mm'][-1],flush=True)
  adj[k]=foc
 return q,adj
def digest(a):return hashlib.sha256(a.tobytes()).hexdigest()
a,x=read()
bpy.ops.wm.open_mainfile(filepath=str(NEW),load_ui=False,use_scripts=False)
attribute_records=0
for s in bpy.data.scenes:
 if not s.name.startswith(('01','04')):continue
 for ob in s.objects:
  meta=R.get((s.name[:2],ob.get('V67 ID')))
  if not meta:continue
  md=ob.modifiers[-1];assert md.node_group.name=='Bearing Wood • radial strength, exact axis'
  n=meta['points_per_ring'];m=meta['ring_count'];M=ob.data
  for label,value in [('Bearing Wood • original ring',np.arange(m)),
                       ('Bearing Wood • support radius',np.array(meta['target_radii_mm'])/1000.),
                       ('Bearing Wood • bloom follows wood',np.repeat(meta['first_original_bloom_year'],m)),
                       ('Bearing Wood • circle sample count',np.repeat(n,m))]:
   X=ar(M.attributes[label].data,'value',1,'i'if label.endswith('original ring')else'f').ravel().astype('f4')
   expected=np.repeat(np.asarray(value,dtype='f4'),n)
   assert np.array_equal(X,expected),(s.name,ob.name,label,X,expected)
  drv=next(c.driver for c in ob.animation_data.drivers if c.data_path.startswith(md.path_from_id()))
  assert drv.is_simple_expression and 'frame' in drv.expression,(s.name,ob.name,drv.expression)
  attribute_records+=1
assert attribute_records==len(R)
b,y=read()
assert set(a)==set(b)
changes=[]
max_d=0.;c=0
for (pose,fr),(sha0,prior)in a.items():
 sha1,after=b[(pose,fr)]
 assert sha0==sha1 and prior.keys()==after.keys(),(pose,fr,'unselected wood changed')
 peak=0.;tapers=0;deltas=[]
 for id,p in prior.items():
  q=after[id]
  assert (p is None)==(q is None)
  if not p:continue
  assert p['vertices']==q['vertices'] and p['topology']==q['topology'] and p['native_hidden']==q['native_hidden']
  d=float(np.linalg.norm(np.array(p['centre'])-np.array(q['centre']),axis=1).max()*1000)
  assert d<.007,(pose,fr,id,d)
  r=np.array(q['radius_mm'])-np.array(p['radius_mm'])
  assert r.min()>-.006,(pose,fr,id,r)
  peak=max(peak,float(r.max()));max_d=max(max_d,d)
  if r.max()>.005:
   c+=1;deltas.append(float(r[-1]))
   if np.max(np.diff(q['radius_mm']))<.011:tapers+=1
 changes.append(dict(pose=pose,frame=fr,axes_with_added_support=len(deltas),tapering_responders=tapers,
   peak_radius_gain_mm=peak,median_tip_gain_mm=float(np.median(deltas))if deltas else 0.,no_change_in_other_woody_axes=True))
if x['01'] and y['01']:
 assert 481 in x['01'] and 481 in y['01']
 old=x['01'][481]['radius_mm'][-1];new=y['01'][481]['radius_mm'][-1]
 assert new>old*1.16,(old,new)
for f,z in x['01'].items():
 if 'nearest_organ'not in z:continue
 A=z['nearest_organ'];B=y['01'][f]['nearest_organ']
 assert A.get('placement')==B.get('placement'),(f,A,B)
p=dict(source_SHA256=rec['source_sha256'],master_SHA256=rec['master_sha256'],
  selected_counts={k:sum(r['pose']==k for r in rec['records'])for k in ('01','04')},frames=frames,
  verified_authored_attribute_records=attribute_records,frame_pose_pairs=len(changes),max_witness_center_shift_mm=max_d,changed_twigs_over_sampled_pose_records=c,exact_nonselected_axis_hashes=True,cases=changes,
  tracked_orchard_axis=F,season_names={'458':'winter coat','472':'early opening','481':'open cup','489':'spent cup','556':'summer fruit','9904':'final winter buds'},
  tracked_before=x['01'],tracked_after=y['01'],
  scope='Means of the same native, evaluated vertices per ring measure the pre-existing centerline. Ring radii are means of those vertices in world units. Woody triangle overlap and nearest evaluated organ surface are local diagnostics on individually nominated visible samples, not a clinical, biomechanical or exhaustive collision test. Other woody axes match exact evaluated XYZ bytes in both poses on the sampled frames.')
(out/'wood-readback.json').write_text(json.dumps(p,indent=2,ensure_ascii=False)+'\n')
print('Readback passed',len(changes),max_d,old,new,flush=True)
