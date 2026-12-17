"""Reopen exact parent and native candidate independently; count and track genuine evaluated actors."""
from pathlib import Path
import bpy,numpy as np,sys, math, hashlib,json
D,R,tag=sys.argv[sys.argv.index('--')+1:]; D=Path(D);R=Path(R); rec=json.loads((R.parent/'authoring.json').read_text())
def sha(p):
 with open(p,'rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
oldname='After the cup • sparse fruits'
oldhash=rec['parent_SHA256'];newhash=rec['master_SHA256']
assert sha(bpy.data.filepath)==oldhash and sha(R)==newhash
def buf(q,k='co',m=3,t='<f4'):
 vals=np.empty(len(q)*m,t);q.foreach_get(k,vals);return vals.reshape(-1,m)
def action(x):
 h=hashlib.sha256()
 for f in x.fcurves:
  for k in f.keyframe_points:h.update(f.data_path.encode()+str(f.array_index).encode()+k.interpolation.encode()+np.asarray([*k.co,*k.handle_left,*k.handle_right],'<f4').tobytes())
 return h.hexdigest()
def stored():
 def mesh(q):
  h=hashlib.sha256()
  for a,k,n,t in [(q.vertices,'co',3,'<f4'),(q.edges,'vertices',2,'<i4'),(q.loops,'vertex_index',1,'<i4'),(q.polygons,'loop_total',1,'<i4')]:
   h.update(buf(a,k,n,t).tobytes())
  if q.shape_keys:
   for y in q.shape_keys.key_blocks:h.update(y.name.encode()+buf(y.data).tobytes())
  return h.hexdigest()
 return dict( meshes={m.name:mesh(m) for m in bpy.data.meshes}, actions={x.name:action(x)for x in bpy.data.actions},
  packed={i.name:hashlib.sha256(i.packed_file.data).hexdigest() for i in bpy.data.images if i.packed_file},
  scenes={s.name:sorted((o.name,o.type)for o in s.objects)for s in bpy.data.scenes},
  materials=sorted(m.name for m in bpy.data.materials))
oldframes=(962,978,1058,1107,1144,1190,1326,1439,1509,1683,2421,2555,3151,3264,4246,4365,6436,6567,8261,8364,9539,9617,9721,9816,9825)
current=(9826,9828,9830,9832,9834,9835,9836,9838,9840,9842,9844,9846,9849,9853,9854,9904)
def scene():
 s=next(x for x in bpy.data.scenes if x.name.startswith(tag));bpy.context.window.scene=s;return s
def ev(s,f):
 s.frame_set(int(f),subframe=float(f-int(f)));bpy.context.view_layer.update()
 return bpy.context.evaluated_depsgraph_get()
def record(s,f,full=False):
 g=ev(s,f); a={}; h=hashlib.sha256();rows=[]
 for it in g.object_instances:
  if not it.is_instance:continue
  n=it.object.name;parent=it.parent.name
  if n.startswith('Fruit '):
   key=str(it.persistent_id[0])
   assert key not in a
   M=np.asarray(it.matrix_world).copy(); z=buf(it.object.data.vertices)@M[2,:3]+M[2,3]
   a[key]=dict(donor=n,mat=M.tolist(),position=[float(v)for v in M[:3,3]],height=float(np.ptp(z)),low=float(z.min()),scale=it.matrix_world.to_scale().x)
  elif full:
   mat=np.asarray(it.matrix_world,dtype='<f4')
   rows.append((n+'\0'+parent).encode()+mat.tobytes())
 for r in sorted(rows):h.update(r)
 hw=hashlib.sha256();nc=0
 if full:
  for o in sorted(s.objects,key=lambda o:o.name):
   if o.type=='CAMERA':
    x=o.evaluated_get(g);hw.update(o.name.encode()+np.asarray(x.matrix_world,dtype='<f4').tobytes()+np.asarray([x.data.lens,x.data.ortho_scale,x.data.shift_x,x.data.shift_y],'<f4').tobytes());nc+=1
   if o.type=='MESH' and (o.get('V67 ID') or o.name.startswith(tag+' / First Wood / ') or 'Root flare' in o.name or 'Afterlight / settled' in o.name):
    x=o.evaluated_get(g)
    hw.update(o.name.encode()+bytes((x.hide_viewport,x.hide_render))+np.asarray(x.matrix_world,dtype='<f4').tobytes())
    if not (x.hide_viewport or x.hide_render):hw.update(buf(x.data.vertices).tobytes())
 return dict(frame=f,time=s.objects[rec['actors'][0 if tag=='01' else 1]['actor']].modifiers[0].node_group.nodes['Season • day of year'].outputs[0].default_value,fruits=a,
  nonfruit_digest=[len(rows),h.hexdigest(),nc,hw.hexdigest()] if full else None)
s=scene(); baseline=stored(); A={f:record(s,f,f in oldframes or f in (9834,9840,9849,9904)) for f in (*oldframes,*current)}
bpy.ops.wm.open_mainfile(filepath=str(R),load_ui=False,use_scripts=False)
assert baseline==stored(),[k for k,v in baseline.items()if v!=stored()[k]]
s=scene(); B={f:record(s,f,A[f]['nonfruit_digest'] is not None)for f in A}
for f,a in A.items():
 assert a['nonfruit_digest']==B[f]['nonfruit_digest'],(tag,f,'prior tree or cameras')
 assert a['time']==B[f]['time'],(tag,f,'unintended retime')
 optional_noise=0.0
 if f in oldframes or A[f]['time']>=314:
  assert a['fruits'].keys()==B[f]['fruits'].keys(),(tag,f,'early fruit count')
  for k,p in a['fruits'].items():
   q=B[f]['fruits'][k]; err=np.max(abs(np.asarray(p['mat'])-q['mat']))
   assert p['donor']==q['donor'] and err<1.e-6, (tag,f,k,'old fruit dimensions/placement outside correction',err)
for f in current[0:13]:
 assert B[f]['fruits'].keys()==A[9825]['fruits'].keys(),(tag,f,'original station rejected')
 for k,q in B[f]['fruits'].items():assert q['donor']==A[9825]['fruits'][k]['donor']
assert A[9847 if 9847 in A else 9846]['fruits'] and A[9854]['fruits']==B[9854]['fruits']=={}
z=next(a['ground_datum_world_m'] for a in rec['actors']if a['scene'].startswith(tag))
drops={}
for k,p in B[9825]['fruits'].items():
 # Find an interval with a genuine change in z of >1m then bisect the visual start.
 allm=[(f,B[f]['fruits'][k]['position'][2])for f in current if k in B[f]['fruits']]
 hi=next(f for f,zz in allm if zz<p['position'][2]-1.);lo=max(f for f in A if f<hi and k in B[f]['fruits'] and B[f]['fruits'][k]['position'][2]>=p['position'][2]-1.)
 for _ in range(7):
  mid=.5*(lo+hi); q=record(s,mid)['fruits'][k]
  if q['position'][2]<p['position'][2]-1.:hi=mid
  else:lo=mid
 sub=[record(s,hi+d)['fruits'][k]for d in (-.27,-.14,0.,.14,.30,.65)]
 assert abs(B[9849]['fruits'][k]['position'][2]-(z+.026))<.000005,(tag,k,'the old ground datum')
 assert max(q['scale']for q in sub)/min(q['scale']for q in sub)<1.015
 assert sub[0]['position'][2]>sub[2]['position'][2]>sub[4]['position'][2]
 close=A[9840]['fruits'][k]
 drops[k]=dict(native_frame_one_metre_below_nearby_old_seat=hi,scale_immediately_around_release=[q['scale']for q in sub],
  sample_times=[hi+d for d in (-.27,-.14,0.,.14,.30,.65)],release_poses=sub,old_day301_scale=close['scale'],new_day301_scale=B[9840]['fruits'][k]['scale'],
  native_rest_center_z=B[9849]['fruits'][k]['position'][2], native_rest_low_vertex_above_grade=B[9849]['fruits'][k]['low']-z)
assert len(drops)>=4 and max(q['native_frame_one_metre_below_nearby_old_seat']for q in drops.values())-min(q['native_frame_one_metre_below_nearby_old_seat']for q in drops.values())>5
D.mkdir(parents=True,exist_ok=True)
(D/(tag+'-native-ab.json')).write_text(json.dumps(dict(scene=s.name,parent_SHA256=oldhash,master_SHA256=newhash,preservation_banks={k:len(v)for k,v in baseline.items()},
 exact_nonfruit_samples=sum(bool(a['nonfruit_digest'])for a in A.values()), native_poses=[dict(old=A[f],new=B[f])for f in A], fruit_release=drops,
 scope='Two exact reopened assets. Ground shown at authored grade, not collision-checked. Main calendar, attach sites, old early donors, branch and root shapes, original camera matrices, wood and litter unchanged at these actual native samples. Original fruit donor meshes and shape keys bank matched.'),indent=2,ensure_ascii=False)+'\n')
print(tag,'native A/B passes; staggered exits',len(drops),flush=True)
