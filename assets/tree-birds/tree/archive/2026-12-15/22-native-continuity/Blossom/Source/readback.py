"""Read the submitted and previous native studio, without scripts or file edits.
Check raw and refined geometry by date, including in-between poses.
blender -b THIS.blend --disable-autoexec -t 1 --python-exit-code 7 -P Source/readback.py -- PARENT.blend Proof/Readback.json
"""
import bpy,sys,math,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
import numpy as np
previous,dst=map(lambda s:Path(s).resolve(),sys.argv[sys.argv.index('--')+1:sys.argv.index('--')+3])
current=Path(bpy.data.filepath).resolve();S=bpy.context.scene;D=bpy.data
sha=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
original='d196e55f3da62a79576517cd543061691313d0d0a2b71f723aa77bd04458ccb8'
assert previous!=current and sha(previous)==original==S['previous_hash']
assert S['main_base']=='a7d6eda4f1647b82d38507cc7c0ced56223a5131'
assert not D.libraries
name='Nurse wood | annual extension and release'
meta=json.loads(S['lateral_study']);spec={q['axis']:q for q in meta}
ctrl=D.objects[name];tab=json.loads(ctrl['site_table'])
assert len(spec)==len(meta)==59
record=dict(revision=S['main_base'],studio=current.name,studio_sha256=sha(current),parent=previous.name,parent_sha256=original,timeline=[S.frame_start,S.frame_end,S.render.fps],axes=meta)
def coords(vs):
 a=np.empty(len(vs)*3,'f');vs.foreach_get('co',a);return a.reshape(-1,3).astype('d')
def attr(m,n):
 a=m.attributes[n];vec=a.data_type=='FLOAT_VECTOR'
 b=np.empty(len(a.data)*(3 if vec else 1),'i' if a.data_type=='INT' else 'f')
 a.data.foreach_get('vector' if vec else 'value',b)
 return b.reshape(-1,3).astype('d') if vec else b
def read(t):
 S.frame_set(int(t),subframe=t%1);bpy.context.view_layer.update()
 return ctrl.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
def bvh(points,tri):
 if not len(tri):return None
 ids,idx=np.unique(tri.ravel(),return_inverse=True)
 return BVHTree.FromPolygons(points[ids].tolist(),idx.reshape(-1,3).tolist(),all_triangles=True,epsilon=0.)
def raw_digest(o):
 k=o.data.shape_keys;assert len(k.key_blocks)==202
 dig=hashlib.sha256()
 for rose in k.key_blocks:dig.update(coords(rose.data).astype('f').tobytes())
 dig.update(o['site_table'].encode())
 for c in k.animation_data.action.fcurves:
  assert c.data_path=='eval_time';dig.update(np.asarray([[*p.co,*p.handle_left,*p.handle_right]for p in c.keyframe_points],'f').tobytes())
 return dig.hexdigest()
def den(p):return np.linalg.norm(p,axis=-1)
def brief(cols):return [round(float(v),7)for v in cols]
saved=raw_digest(ctrl)
dates=[22,50,62,70,87,113,116.5,117,126,158,173,193,199,200.8,201.5,202,203,204,204.65,205,207,211,214,219,224,228,234,256,307,336,391,425,454,483,516,538,574,628,643,647,653,655,662,732,809,916,944,1382,1522,1702]
dates+=sorted({round(q['through']+.55,2)for q in meta})
dates=sorted(set(dates))
if '--quick' in sys.argv:dates=[173,203,207,219,234,391,634]
dates_prev=[q for q in dates if q in (22,70,87,117,173,201.5,203,204.65,207,219,234,307,391,454,634,647,662,809)]
geometry={};points={};samples=[];seams=[];labels=set();opening=set()
for t in dates:
 m=read(t);v=coords(m.vertices)
 assert np.isfinite(v).all()
 ids=attr(m,'fork_id') if 'fork_id'in m.attributes else np.zeros(len(v),'i')
 wood=ids==0
 if t in dates_prev:geometry[t]=v[wood]
 which=sorted(int(x)for x in np.unique(ids)if x>0)
 phases=dict(frame=t,visible=which)
 samples.append(phases)
 if not which:print('REST',t,len(v),flush=True);continue
 atoms=attr(m,'atom');scales=attr(m,'scale_no')
 base=attr(m,'fork_anchor');r=attr(m,'base_radius');rd=attr(m,'side_radius');h=attr(m,'fresh_length')
 opening_=attr(m,'unzipped');dry=attr(m,'spent');bud=attr(m,'set_fraction')
 assert np.isfinite(base).all() and np.isfinite(h).all()
 assert len(np.unique(atoms[~wood]))==(~wood).sum()
 y=ids[~wood];labels.update(which)
 for a in np.unique(ids[(opening_>0)&(opening_<1)&(scales>0)]):opening.add(int(a))
 if t in dates_prev:
  points[t]={q:base[np.flatnonzero(ids==q)[0]] for q in which}
 focus=[q for q in which if ((q==3 and t<484) or (q==6 and t<=125) or q==57 and 627<=t<=732 or abs(spec[q]['through']+.55-t)<.006)]
 if not focus:print('POSE',t,len(which),flush=True);continue
 m.calc_loop_triangles()
 tri=np.empty(3*len(m.loop_triangles),'i');m.loop_triangles.foreach_get('vertices',tri);tri=tri.reshape(-1,3)
 wood_tri=tri[ids[tri[:,0]]==0]
 donor=attr(m,'source_branch')
 assert np.all(donor[wood_tri]==donor[wood_tri[:,:1]])
 for axis in focus:
  mask=ids==axis;sample=int(np.argmax(mask))
  A=base[sample]
  subset=tri[ids[tri[:,0]]==axis]
  low=v[mask].min(0)-.000003;high=v[mask].max(0)+.000003
  host=wood_tri[np.all(v[wood_tri].max(1)>=low,1)&np.all(v[wood_tri].min(1)<=high,1)]
  parent_id=spec[axis]['carrier']
  own=donor[host[:,0]]
  host=host[(own==parent_id)|(own==axis)]
  origin=bvh(v,host[donor[host[:,0]]==parent_id])
  lateral=bvh(v,host[donor[host[:,0]]==axis])
  matte=bvh(v,host);kinds=scales[subset[:,0]]
  parts={int(k):bvh(v,subset[kinds==k])for k in np.unique(kinds)}
  trunk=int(len(parts[0].overlap(matte))) if matte else 0
  at_base=len(parts[0].overlap(origin)) if origin else 0
  at_side=len(parts[0].overlap(lateral)) if lateral else 0
  touched={0}if trunk else set()
  for key,tree in parts.items():
   if matte and tree.overlap(matte):touched.add(key)
  direct=sorted(touched);missing=set(parts)-touched
  while missing:
   more={k for k in missing if any(parts[k].overlap(parts[j]) for j in touched)}
   if not more:break
   touched.update(more);missing-=more
  row=dict(axis=axis,frame=t,hub_m=brief(A),parent_radius_mm=float(r[sample])*1000,shoot_radius_mm=float(rd[sample])*1000,first_segment_mm=float(h[sample])*1000,build=float(bud[sample]),open=float(opening_[mask].mean()),dry=float(dry[sample]),components=len(parts),host_triangle_pairs=trunk,carrier=parent_id,parent_pairs=at_base,lateral_pairs=at_side,direct=direct,floating=sorted(missing))
  seams.append(row)
  print('AXIS',axis,t,len(parts),trunk,row['floating'],round(row['first_segment_mm'],2),flush=True)
print('READ',len(labels),len(opening),len(seams),flush=True)
bpy.ops.wm.open_mainfile(filepath=str(previous),load_ui=False,use_scripts=False)
S=bpy.context.scene;D=bpy.data;ctrl=D.objects[name]
assert raw_digest(ctrl)==saved
checks=[]
for t in dates_prev:
 y=coords(read(t).vertices);assert len(y)==5313
 a=geometry[t];tree=KDTree(len(a))
 for j,p in enumerate(a.tolist()):tree.insert(p,j)
 tree.balance()
 worst=max(tree.find(p)[2]for p in y.tolist())
 hubs=[float(den(y[spec[k]['hub']:spec[k]['hub']+7].mean(0)-base)) * 1000 for k,base in points.get(t,{}).items()]
 checks.append(dict(frame=t,vertices=len(y),max_vertex_distance_mm=worst*1000,active_anchors=len(hubs),max_hub_distance_mm=max(hubs or [0.])))
 print('OLD',t,len(y),round(1.e3*worst,6),max(hubs or [0.]),flush=True)
record.update(shape_clock_digest=saved,poses=samples,comparisons=checks,contacts=seams,visible=sorted(labels),parting=sorted(opening),scope='Parent measurements use the old mesh evaluated through the same wind, and compare it to nearest vertices of the new wood, excluding the added scales and collars. A connected scale touches wood directly or through the adjoining surfaces, checked by triangle overlap. Each test excludes all branches except the tagged lateral and its actual parent. These are sampled geometry checks rather than a calculation of tissue growth.')
assert sha(current)==record['studio_sha256'] and sha(previous)==original
dst.write_text(json.dumps(record,indent=2))
