"""Reopen the exact two assets and measure the same evaluated fork."""
import bpy,numpy as np,sys,json,hashlib
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
D,NEW,REG=(Path(x).resolve()for x in sys.argv[sys.argv.index('--')+1:])
D.mkdir(exist_ok=True,parents=True)
cfg=json.loads(REG.read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(bpy.data.filepath)==cfg['input_SHA256'] and sha(NEW)==cfg['master_SHA256']
ID='trunk-lateSkirtLeft'
FR=[978,1145,1326,2682,2786,3325,4246,5881,6436,9617,9721,9826,9896,9904]
def arr(x,k='co',n=3,dt='f'):
 a=np.empty((len(x),n),dtype=dt);x.foreach_get(k,a.ravel());return a
def points(e):
 M=np.array(e.matrix_world);return arr(e.data.vertices)@M[:3,:3].T+M[:3,3]
def readattr(e,name,n,k):
 if name not in e.data.attributes:return None
 return arr(e.data.attributes[name].data,k,n)
def bv(X,m):
 m.calc_loop_triangles()
 return BVHTree.FromPolygons(X,arr(m.loop_triangles,'vertices',3,'i'),all_triangles=True)
def snapshot():
 out={}
 for s in bpy.data.scenes:
  if not s.name.startswith(('01','04')):continue
  tag=s.name[:2];bpy.context.window.scene=s
  A=sorted((o for o in s.objects if o.get('V67 ID')),key=lambda a:a['V67 ID'])
  assert len(A)==1016
  parent=next(o for o in A if o['V67 ID']=='trunk')
  child=next(o for o in A if o['V67 ID']==ID)
  for f in FR:
   s.frame_set(f);g=bpy.context.evaluated_depsgraph_get();H=hashlib.sha256()
   for o in A:
    if o in (parent,child):continue
    e=o.evaluated_get(g);H.update(o['V67 ID'].encode());H.update(points(e).astype('<f8').tobytes())
   records={}
   for key,o,attr in [('parent',parent,'Axil grain origin'),('child',child,'Unswollen wood')]:
    q=o.evaluated_get(g);m=q.data
    X=points(q);p=readattr(q,attr,3,'vector')
    copied=p is not None
    if p is None:p=arr(m.vertices)
    records[key]=dict(vertices=X,pre_fair=p,loops=hashlib.sha256(arr(m.loops,'vertex_index',1,'i').tobytes()).hexdigest(),
      hide_render=bool(q.hide_render),pre_fair_attr=copied,faces=len(m.polygons),object_matrix=np.array(q.matrix_world),
      rise=readattr(q,'Axil parent rise'if key=='parent'else'Union rise',1,'value'),
      live_width=readattr(q,'Forkline live heel',1,'value')if key=='child'else None)
   p=records['parent'];c=records['child'];Q=c['vertices'];P=p['vertices']
   area=float(np.ptp(Q,axis=0).max())if len(Q)else 0.
   eligible=area>.006 and not p['hide_render'] and not c['hide_render']
   witness=None
   if eligible:
    m=parent.evaluated_get(g).data;n=child.evaluated_get(g).data
    pb=bv(P,m);cb=bv(Q,n);hits=pb.overlap(cb)
    NN=arr(n.vertices,'normal').astype(float) @ np.linalg.inv(c['object_matrix'][:3,:3]);NN/=np.maximum(np.linalg.norm(NN,axis=1)[:,None],1e-10)
    nearby=[]
    for i,pt in enumerate(Q):
     L,N,fi,gap=pb.find_nearest(V(pt))
     if L is None:continue
     angle=float(np.rad2deg(np.arccos(np.clip(np.dot(N,NN[i]),-1,1))))
     nearby.append([float(1000*gap),int(i),angle])
    nearest=sorted(nearby)[:max(10,round(.03*len(Q)))]
    witness=dict(intersecting_native_triangles=len(hits),known_bearing_sites=nearest,
      median_sampled_seat_normal_angle_degrees=float(np.median([r[2]for r in nearest])),
      median_gap_to_trunk_at_sampled_sites_mm=float(np.median([r[0]for r in nearest])))
   out[(tag,f)]=dict(check=H.hexdigest(),pr=eligible,witness=witness,**records)
   print(tag,f,eligible,len(P),len(Q),0 if witness is None else witness['intersecting_native_triangles'],flush=True)
 return out
a=snapshot()
bpy.ops.wm.open_mainfile(filepath=str(NEW),load_ui=False,use_scripts=False)
b=snapshot()
metrics=[]
same_tip_max=0.;older_max=0.
for tag,f in a:
 p=a[(tag,f)];q=b[(tag,f)]
 assert p['check']==q['check'] and p['pr']==q['pr'],(tag,f)
 order= {}
 for k in ('child','parent'):
  S,T=p[k],q[k]
  assert S['vertices'].shape==T['vertices'].shape and S['loops']==T['loops'] and S['hide_render']==T['hide_render']
  assert S['pre_fair_attr']==T['pre_fair_attr'] and np.array_equal(S['pre_fair'],T['pre_fair'])
  assert np.array_equal(S['object_matrix'],T['object_matrix'])
  d=1000*np.linalg.norm(S['vertices']-T['vertices'],axis=1)
  if not len(d):continue
  X=S['vertices']
  if k=='child':
   lo=X[np.argsort(X[:,2])[:16]].mean(0)
   dist=np.linalg.norm(X-lo,axis=1)
   far=dist>=np.quantile(dist,.78)
   assert d[far].max(initial=0)<.003,(tag,f,k,d[far].max())
   same_tip_max=max(same_tip_max,d[far].max(initial=0))
  peak=float(d.max());older_max=max(older_max,peak)
  moving=d>.005
  order[k]=dict(topology_exact=True,changed_count=int(moving.sum()),original_count=len(d),max_mm=peak,
    changed_z_window_m=None if not moving.any()else [float(X[moving,2].min()),float(X[moving,2].max())])
 if p['pr'] and p['witness']['intersecting_native_triangles']>0:
  assert q['witness']['intersecting_native_triangles']>0,(tag,f,p['witness'],q['witness'])
 w=q['child']['live_width']
 if w is not None and len(w):
  assert np.isfinite(w).all() and float(np.ptp(w))<1e-6,(f,tag)
  mm=float(w.mean())*1000
  Y=q['child']['rise']
  assert Y is not None and float(Y.max())*1000 <= mm*.3101+.004,(f,tag,mm,float(Y.max())*1000)
 else:mm=None
 metrics.append(dict(pose=tag,frame=f,original_other_axis_centres_exact=True,branch_live=p['pr'],parent_render_hidden=p['parent']['hide_render'],own_live_heel_radius_mm=mm,
   before=p['witness'],after=q['witness'],skin=order))
for y in cfg['records']:
 out=next(g for g in metrics if g['pose']==y['pose']and g['frame']==9896)
 assert out['skin']['parent']['changed_count']>0 and out['skin']['child']['changed_count']>0,out
result=dict(input_SHA256=cfg['input_SHA256'],master_SHA256=cfg['master_SHA256'],cases=metrics,frames=FR,
 paired_pose_cases=len(metrics),max_amended_mm=float(older_max),max_distant_branch_tip_mm=float(same_tip_max),
 scope='Exact evaluated wood positions on all nonselected axes. Original pre-fair support positions on trunk and skirt are exact. Displacements are sampled in the authored local shoulder. A mesh-pair test preserves previously observed intersections at the tracked sites; these are existing contact crossings, not a weld or physical strength test. Near-surface normal angles are contextual diagnostics at the named contact neighborhoods, not an exhaustive seam error measurement.')
(D/'native-fork-readback.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
print('Native fork proof',len(metrics),older_max,same_tip_max,flush=True)
