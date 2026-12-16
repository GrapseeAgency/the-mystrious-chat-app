"""Independent native comparison of the exact Air in the Branches predecessor."""
import bpy,sys,json,hashlib,numpy as np
from pathlib import Path
from mathutils import Matrix,Euler,Vector
from mathutils.kdtree import KDTree
from collections import Counter
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from donors import BANKS,FRAME,TARGET,TEMPLATE
p=sys.argv.index('--')
parent,target,ledger=map(lambda x:Path(x).resolve(),sys.argv[p+1:p+4]);current=Path(bpy.data.filepath).resolve()
record=json.loads(ledger.read_text());records=record['records'];H=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
assert record['source_sha256']==H(parent) and len(records)==TARGET and record['frame']==FRAME
DEST='Original autumn leaves | What Winter Keeps'
TYPES=set(bpy.data.collections[TEMPLATE].objects.keys())
points=[Vector(r['origin'])for r in records]
seats=KDTree(len(points));oldseats=KDTree(len(points))
for i,a in enumerate(points):seats.insert(a,i);oldseats.insert((a.x,a.y,0),i)
seats.balance();oldseats.balance()
dates=[1,22,49,113,203,337,533,843,949,1282,1327,1382,1403,1456,1498,1514,1522,1536,1545,1548,1549,1550,1554,1557,1560,1564,1567,1568,1576,1585,1593,1607,1623,1632,1646,1665,1685,1693,1702]
if '--quick'in sys.argv:dates=[1,1456,1548,1549,1555,1567,1568,1623,1685,1702]
protected=['TRUNK','B01','B03','B05','B08','Bole | living branch collars','B01.1','Renewal | wood retained over winter',
   'Short shoots | nursery forks','Nurse wood | annual extension and release','03 • Axillary clusters','05 • Scattered petals',
   'Renewal | petioles and blades',*[f'Collar tongue {i:02d}'for i in range(6)]]
scatter=['03 • Axillary clusters','Fan | clustered flowers','05 • Scattered petals','Renewal | petioles and blades',
    'Nurse wood | alternating serrate blades','06 • Whip and scaffold foliage']
def arr(v,key,n=3,d='f'):
 a=np.empty(len(v)*n,d);v.foreach_get(key,a);return a
def tag(w):return isinstance(w,str)and (w==DEST or w.startswith('Resting blade '))
def static(D,S):
 P=hashlib.sha256();K=hashlib.sha256();N=Q=0
 for o in sorted((x for x in D.objects if x.type=='MESH' and not tag(x.name)),key=lambda x:x.name):
  m=o.data;N+=len(m.vertices);P.update(o.name.encode());P.update(arr(m.vertices,'co').tobytes());P.update(arr(m.loops,'vertex_index',1,'i').tobytes())
  for a in sorted(m.attributes,key=lambda x:x.name):
   if a.name=='what_winter_keeps_selected':continue
   typ={'FLOAT':('value',1,'f'),'FLOAT_VECTOR':('vector',3,'f'),'FLOAT2':('vector',2,'f'),'INT':('value',1,'i')}.get(a.data_type)
   P.update(repr((a.name,a.domain,a.data_type,len(a.data))).encode());P.update(arr(a.data,*typ).tobytes()if typ else b'')
  if m.shape_keys:
   for r in m.shape_keys.key_blocks:
    Q+=1;K.update(repr((r.name,r.frame,r.interpolation)).encode());K.update(arr(r.data,'co').tobytes())
 wind=D.objects['Wind | prevailing breeze and crown habit'].data.shape_keys.animation_data.action
 W=hashlib.sha256()
 for f in sorted(wind.fcurves,key=lambda x:(x.data_path,x.array_index)):
  W.update(repr((f.data_path,f.array_index)).encode())
  for key in ('co','handle_left','handle_right'):W.update(arr(f.keyframe_points,key,2).tobytes())
 return dict(earlier_mesh_vertices=N,earlier_native_shapes=Q,geometry_attributes=P.hexdigest(),shape_keys=K.hexdigest(),
             wind_action=wind.name,wind_exact=W.hexdigest(),scene=[S.frame_start,S.frame_end,S.render.fps,S.camera.name])
def get(which):
 D=bpy.data;S=bpy.context.scene;after=which=='new'
 assert not D.libraries and S['revision']==('What winter keeps'if after else'Air in the branches')
 if after:
  o=D.objects[DEST];a=o.data
  assert len(a.vertices)==TARGET
  for name,field in [('winter_source_bank','bank'),('winter_source_id','id'),('winter_template','template')]:
   assert np.array_equal(arr(a.attributes[name].data,'value',1,'i'),np.array([x[field]for x in records],dtype='i'))
  for i,n in enumerate(BANKS):
   m=D.objects[n].data;attrs=arr(m.attributes['what_winter_keeps_selected'].data,'value',1)
   assert np.array_equal(np.flatnonzero(attrs>.5),[r['id']for r in records if r['bank']==i])
 st=static(D,S);result=[]
 for t in dates:
  S.frame_set(t);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
  p=hashlib.sha256()
  for k in protected:
   q=D.objects[k].evaluated_get(dg);v=arr(q.data.vertices,'co')
   p.update(k.encode());p.update(v.tobytes());p.update(np.asarray(q.matrix_world,'f').tobytes())
  co=Counter();snap=[];mu={};oldmatches={};same_reappearing=0;pos_err=0.
  for q in dg.object_instances:
   if not q.is_instance or not q.parent:continue
   k=q.parent.original.name
   if k not in (*BANKS,*scatter,DEST):continue
   X=q.matrix_world
   if abs(X.to_3x3().determinant())<=1e-12:continue
   co[k]+=1
   if k in scatter:
    snap.append((k,q.object.original.name,np.asarray(X,'f').tobytes()))
   if k==DEST:
    v,i,d=seats.find(X.translation)
    assert d<1.e-5 and i not in mu,(t,i,d)
    name=q.object.original.name
    assert name=='Resting blade %02d'%records[i]['template'],(t,name,i)
    mu[i]=(list(X.to_scale()),np.asarray(X,'f'));pos_err=max(pos_err,d)
   if k in BANKS and FRAME<=t<=1566 and X.translation.z<.38:
    z=X.translation;v,i,d=oldseats.find((z.x,z.y,0))
    if d>3e-5 or BANKS[records[i]['bank']]!=k:continue
    n=q.object.original.name
    if n!=list(sorted(TYPES))[records[i]['template']]:continue
    if not after and t==FRAME:
     if (X.translation-points[i]).length<3e-5:oldmatches[i]=np.asarray(X,'f')
    if after and (t==FRAME and (X.translation-points[i]).length<3e-5):
     same_reappearing+=1
  others=hashlib.sha256()
  for k,v,y in sorted(snap):others.update(k.encode());others.update(v.encode());others.update(y)
  print('CHECK',which,t,'old',sum(co[n]for n in BANKS),'retained',len(mu),'poses',len(oldmatches),'duplicates',same_reappearing,flush=True)
  result.append(dict(t=t,source=p.hexdigest(),scatter=others.hexdigest(),counts=co,mu=mu,base=oldmatches,
                    duplicate=same_reappearing,pos_error_m=pos_err))
 return st,result
A,X=get('new')
bpy.ops.wm.open_mainfile(filepath=str(parent),load_ui=False,use_scripts=False)
B,Y=get('old')
assert A==B
stats=[];prior={};err=0.;claims=0;endcount=0
for a,b in zip(X,Y):
 f=a['t'];assert f==b['t'] and a['source']==b['source'] and a['scatter']==b['scatter'],(f,'earlier animated tree')
 if f<FRAME or f>=1568:
  assert all(a['counts'][k]==b['counts'][k]for k in BANKS),(f,'original attached/season counts')
 if f==FRAME:
  assert len(a['mu'])==len(b['base'])==TARGET and not a['duplicate'],(len(a['mu']),len(b['base']),a['duplicate'])
  assert sum(a['counts'][k]for k in BANKS)+TARGET==sum(b['counts'][k]for k in BANKS)
  err=max(float(np.max(np.abs(x-b['base'][i])))for i,(_,x)in a['mu'].items());assert err<.00002,err
 if f>FRAME:
  for i,(v,_)in a['mu'].items():
   assert i in prior,(f,i,'no new leaf after handoff')
   assert max(np.asarray(v)-np.asarray(prior[i]))<.00001,(f,i,'did not grow')
 claims+=len(a['mu'])
 prior={i:k[0]for i,k in a['mu'].items()}
 stats.append(dict(frame=f,retained=len(a['mu']),matched_actual_origin_max_m=a['pos_error_m'],
                  earlier_organs_exact=a['scatter'],existing_canopy={k:a['counts'][k]for k in BANKS},
                  old_canopy_bank_sizes={k:b['counts'][k]for k in BANKS}))
 keep=[r for r in stats if r['frame']>=FRAME];endcount=stats[-1]['retained']
assert claims and next(r for r in stats if r['frame']==1567)['retained']>5000
assert next(r for r in stats if r['frame']==1623)['retained']>1800 and 0<endcount<TARGET*.65
checks=dict(actual_prior_instances_handed_off=TARGET,max_actual_matrix_component_difference=err,
            exact_protected_tree_wind_and_growth=True,original_visible_leaf_counts_before_handoff_and_after_return=True,
            total_station_pose_observations=claims,prior_matching_time=FRAME,max_ground_drift_m=max(q['matched_actual_origin_max_m']for q in stats),
            surviving_at_last_date=endcount)
target.write_text(json.dumps(dict(input={parent.name:H(parent),current.name:H(current)},controls=A,checks=checks,poses=stats,
    scope='Each retained litter point is a measured actual original landed leaf, not a new random drop point. Rendered matrices at handoff are independently compared to the predecessor. Subsequent fixed insertion origins and non-growing scale are checked per identity. This is not an exact decay or collision model.'),indent=2,ensure_ascii=False))
print('PASS',len(stats),checks,flush=True)
