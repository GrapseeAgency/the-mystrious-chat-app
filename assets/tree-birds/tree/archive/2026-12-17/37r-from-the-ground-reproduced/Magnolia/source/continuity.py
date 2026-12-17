"""Verify exact source preservation and the new, locally moved collar on reopened native data."""
import bpy,numpy as np,sys,hashlib,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
P,D,tag=sys.argv[sys.argv.index('--')+1:];P=Path(P);D=Path(D)
H=json.loads((P.parent/'authoring.json').read_text()); scope=next(s for s in H['scopes']if s['planting']==tag)
def sha(p):
 with open(p,'rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(bpy.data.filepath)==H['exact_published_parent_sha256'] and sha(P)==H['new_master_SHA256']
cold=[962,978,1000,1058,1095,1144,1145,1326,2388,2390]
shots=[962,1058,1144,1145,1326,2388,2390,2786,3151,6436,9539,9617,9721,9826,9904]
def A(v,k='co',n=3,t='<f4'):
 p=np.empty(len(v)*n,t);v.foreach_get(k,p);return p.reshape(-1,n)
def g(s,f):
 s.frame_set(f);bpy.context.view_layer.update();return bpy.context.evaluated_depsgraph_get()
def get(o,d):
 a=o.evaluated_get(d);m=a.data
 return A(m.vertices), np.asarray(a.matrix_world,dtype='<f4').copy(), bool(a.hide_render),bool(a.hide_viewport)
def native_edges(m):
 a=hashlib.sha256()
 for q,k,n in [(m.edges,'vertices',2),(m.loops,'vertex_index',1),(m.polygons,'loop_start',1),(m.polygons,'loop_total',1)]:
  a.update(A(q,k,n,'<i4').tobytes())
 return a.hexdigest()
def top(o,d):
 m=o.evaluated_get(d).data;m.calc_loop_triangles()
 return A(m.loop_triangles,'vertices',3,'<i4')
def tree(data,t):
 v,M,*_=data
 return BVHTree.FromPolygons((v@M[:3,:3].T+M[:3,3]).tolist(),t.tolist(),all_triangles=True)
def mesh(m):
 h=hashlib.sha256()
 h.update(A(m.vertices).tobytes());h.update(native_edges(m).encode())
 if m.shape_keys:
  for k in m.shape_keys.key_blocks:h.update(k.name.encode()+A(k.data).tobytes())
 # Preserve the authored plant charts as well as their underlying meshes.
 for x in m.attributes:
  if not any(x.name.startswith(k) for k in ('FW ','Imprint','Afterlight ','Lamina • ')):continue
  h.update(x.name.encode()+x.data_type.encode()+x.domain.encode())
  attrs={'FLOAT_VECTOR':('vector',3,'<f4'),'FLOAT':('value',1,'<f4'),'INT':('value',1,'<i4'),'FLOAT2':('vector',2,'<f4')}
  if x.data_type in attrs:
   k,n,t=attrs[x.data_type];h.update(A(x.data,k,n,t).tobytes())
  else:raise ValueError((m.name,x.name,x.data_type))
 return h.hexdigest()
def action(o):
 h=hashlib.sha256()
 for x in o.fcurves:
  h.update(x.data_path.encode()+str(x.array_index).encode())
  for k in x.keyframe_points:
   h.update(k.interpolation.encode()+np.asarray([*k.co,*k.handle_left,*k.handle_right],'<f4').tobytes())
 return h.hexdigest()
def stored():
 return dict(mesh={m.name:mesh(m)for m in bpy.data.meshes},
  actions={a.name:action(a)for a in bpy.data.actions},
  packed={i.name:hashlib.sha256(i.packed_file.data).hexdigest()for i in bpy.data.images if i.packed_file},
  scene_rosters={s.name:sorted(o.name for o in s.objects)for s in bpy.data.scenes},
  materials=sorted(m.name for m in bpy.data.materials))
def cams(s,d):
 r={}
 for o in s.objects:
  if o.type!='CAMERA':continue
  a=o.evaluated_get(d)
  r[o.name]=(np.asarray(a.matrix_world,dtype='<f4').tobytes(),a.data.lens,a.data.ortho_scale,a.data.shift_x,a.data.shift_y)
 return r
def organ(d):
 values=[]
 for it in d.object_instances:
  if it.is_instance:
   values.append(it.parent.name.encode()+b'\x00'+it.object.name.encode()+b'\x00'+np.asarray(it.matrix_world,dtype='<f4').tobytes())
 h=hashlib.sha256()
 for x in sorted(values):h.update(x)
 return (len(values),h.hexdigest())
def curr():
 s=next(s for s in bpy.data.scenes if s.name.startswith(tag));bpy.context.window.scene=s
 return s,s.objects[scope['target']]
def actual_cold():
 s,t=curr()
 # The invisible old adult cache can be stale while the early shoot is visible.
 # Force genuine evaluation of a duplicate with only its independent visibility action removed.
 action=t.animation_data.action
 assert set(x.data_path for x in action.fcurves)=={'hide_render','hide_viewport'}
 s.frame_set(961);bpy.context.view_layer.update()
 o=t.copy();assert o.data==t.data
 o.name='Audit only • same hidden-source trunk, actually evaluated';o.animation_data_clear()
 s.collection.objects.link(o)
 o.hide_viewport=False;o.hide_render=False;o.hide_set(False)
 z={}
 for f in cold:
  d=g(s,f);a=o.evaluated_get(d)
  assert a.original==o and not a.hide_viewport and not a.hide_render
  z[f]=(get(o,d), native_edges(a.data))
 bpy.data.objects.remove(o,do_unlink=True)
 return z
def sample():
 s,t=curr();p=tag+' / First Wood / '
 roots=[x.name for x in s.objects if x.type=='MESH' and 'Root flare 'in x.name]
 old_crown=[x.name for x in s.objects if x.get('support')=='trunk' and 'V67 ID'in x]
 n=[p+'Leader',p+'Lateral',*roots,*old_crown]
 all={}
 for f in shots:
  d=g(s,f);state=get(t,d);ix=top(t,d);other={k:get(s.objects[k],d)for k in n};touch={}
  if not any(state[2:]) and len(ix):
   q=tree(state,ix)
   for k in roots:
    if not any(other[k][2:]):touch[k]=len(q.overlap(tree(other[k],top(s.objects[k],d))))
  all[f]=dict(root_data=state,connectivity=native_edges(t.evaluated_get(d).data),tri=ix,
   early_roots_branches=other,contacts=touch,cam=cams(s,d),organs=organ(d))
 return all
baseline=stored();old=sample();old0=actual_cold()
bpy.ops.wm.open_mainfile(filepath=str(P),load_ui=False,use_scripts=False)
assert baseline==stored(),[k for k,v in baseline.items()if v!=stored()[k]]
new=sample();new0=actual_cold()
c=[]
for f in cold:
 (X,e),(Y,f0)=old0[f],new0[f]
 assert e==f0 and X[2:]==Y[2:] and np.array_equal(X[0],Y[0]) and np.array_equal(X[1],Y[1]),(tag,f,'actual cold equality')
 c.append(dict(frame=f,actual_trunk_geometry_unchanged=True,vertex_count=len(X[0])))
r=[]
for f in shots:
 x=old[f];y=new[f]
 assert x['connectivity']==y['connectivity'] and x['cam']==y['cam'] and x['organs']==y['organs'],(tag,f,'real topology, cameras or instanced tissue altered')
 for k,a in x['early_roots_branches'].items():
  b=y['early_roots_branches'][k]
  assert np.array_equal(a[0],b[0]) and np.array_equal(a[1],b[1]) and a[2:]==b[2:],(f,k)
 p,m,*vis=x['root_data'];q,n,*other=y['root_data']
 assert vis==other and p.shape==q.shape and np.array_equal(m,n)
 assert np.array_equal(p[:,2],q[:,2])
 keep=p[:,2]>=scope['protected_height_m']
 assert np.array_equal(p[keep],q[keep]),(f,'upper wood')
 dist=1000*np.linalg.norm(p-q,axis=1);v=float(dist.max())
 if f<=2390 and not any(vis):assert np.array_equal(p,q),(f,'visible young collar')
 for k,n0 in x['contacts'].items():
  assert k in y['contacts']
  assert not(n0>0 and y['contacts'][k]==0),(f,k,'lost original root intersection')
 row=dict(frame=f,old_actually_visible=not any(vis),
  local_shift_mm=v if not any(vis)else None,hidden_trunk_caches_observed_delta_mm=v if any(vis)else None,
  root_contact_pairs={k:[n0,y['contacts'][k]]for k,n0 in x['contacts'].items()},tracked_instance_count=y['organs'][0],
  canopy_stem_and_camera_unchanged=True,original_roots_unchanged=True,actual_edge_face_connectivity_exact=True,
  original_height_exact=True,renderer_diagonals_equal=bool(np.array_equal(x['tri'],y['tri'])))
 r.append(row)
 print(tag,f,row['local_shift_mm'],flush=True)
limit=max(q['local_shift_mm']for q in r if q['local_shift_mm']is not None)
assert abs(limit-76.260075)<.001,(tag,limit,'historically approved late magnitude')
D.mkdir(parents=True,exist_ok=True)
(D/f'continuity-{tag}.json').write_text(json.dumps(dict(planting=tag,master_SHA256=H['new_master_SHA256'],parent_SHA256=H['exact_published_parent_sha256'],
 original_data_bank_sizes={k:len(v)for k,v in baseline.items()},preflare_actual_geometry=c,poses=r,
 exact_saved_artwork_from_reconstructed_recipe=True,
 scope='Genuine early geometry, later rooted-only change, same stock edge/face topology, materials, native age controls, canopy/organ/ground instance census and old cameras through sampled frames. Hidden cache outputs and renderer diagonals explicitly reported. Native geometry proof only.'),indent=2,ensure_ascii=False,allow_nan=False)+'\n')
print('Verified reproduction both file opens',tag,flush=True)
