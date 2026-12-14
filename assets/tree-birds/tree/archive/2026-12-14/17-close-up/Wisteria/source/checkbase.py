"""Probe actual keys after reopening each master. Nothing is altered or hidden.
Offsets are from the studio plane, not from the separate UI grass study."""
import bpy,json,numpy as np,hashlib,math
from pathlib import Path
D=bpy.data;s=bpy.context.scene
old=s.name.startswith('Kioku')
sha=hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest()
assert (old and sha=='83e4086cb42cfd8038d27b4c4b1cb348d35d32b5027ff04767057ae7e4a7dc33')or(not old and s.name.startswith('Kasaneiro'))
grade=next(o for o in s.objects if o.name.startswith('Sweep ·')).location.z
assert abs(grade-.018)<.00001
def read(q):
 v=np.empty(len(q)*3,'f');q.foreach_get('co',v);return v.reshape(-1,3).astype('d')
def curve(o,k):return o.animation_data.action.fcurves.find(k) if o.animation_data else None
def visible(o):return int(math.ceil(min(p.co.x for p in curve(o,'hide_render').keyframe_points if p.co.y<.5)))
def weights(o,fs):
 b=o.data.shape_keys
 if not b:return np.ones((len(fs),1))
 assert b.use_relative
 ks=list(b.key_blocks)[1:]
 assert all(q.relative_key==b.reference_key and not q.mute and not q.vertex_group for q in ks)
 cs=[curve(b,q.path_from_id('value'))for q in ks]
 a=np.array([[c.evaluate(float(f))for c in cs]for f in fs])
 w=np.column_stack((1.-np.sum(a,axis=1),a))
 assert w.min()>-1e-5 and w.max()<1.00001
 return w
def at(o,fs,idx=slice(None)):
 assert not o.parent and not o.constraints and max(map(abs,o.rotation_euler))<.0000001
 b=o.data.shape_keys
 v=np.stack([read(k.data)[idx]for k in b.key_blocks]if b else [read(o.data.vertices)[idx]])
 w=weights(o,fs)
 q=(w@v.reshape(len(w[0]),-1)).reshape(len(fs),-1,3)
 c=curve(o,'scale')
 if c:
  transforms=[o.animation_data.action.fcurves.find('scale',index=k)for k in range(3)]
  x=np.array([[axis.evaluate(float(f)) for axis in transforms]for f in fs])
  q*=x[:,None,:]
 else:assert tuple(o.scale)==(1.,1.,1.)
 return q+np.asarray(o.location)
def report(q):
 return {'observations':int(q.size),'above_grade':int((q>0.).sum()),'highest_signed_mm':float(1000*q.max())}
def footprint(o,count,primary):
 fs=np.arange(visible(o),528)
 x=at(o,fs).reshape(len(fs),-1,count,3)
 top=x[:,-1,:,2].max(1)-grade
 bottom=x[:,-1,:,2].min(1)-grade
 result={'frame_span':[int(fs[0]),int(fs[-1])],'tip_top':report(top),'tip_bottom':report(bottom)}
 if primary:
  outside=x[...,2].min(2)-grade
  result['all_station_bottoms']=report(outside)
  if not old:assert outside.max()<-.0001,(o.name,outside.max())
 if not old:assert top.max()<-.0001,(o.name,top.max())
 return result
out={'master_sha256':sha,'plane_z_m':float(grade),'version':bpy.app.version_string,'surfaces':{},'scope':'Local studio soil level. Sampled all active whole-frame control poses to 527 for the old root meshes, including their retained basis at 527. A positive tip_bottom means a complete terminal ring was hanging above the floor. A negative tip_top means it was entirely below grade. Not a collision or subframe test.'}
for i in range(4):
 o=D.objects['A · root%d'%i];out['surfaces'][o.name]=footprint(o,24,True)
for i in range(5):
 o=D.objects['Root toe • %02d'%i];out['surfaces'][o.name]=footprint(o,13,False)
out['whole_tips_above_grade']=sum(r['tip_bottom']['above_grade']for r in out['surfaces'].values())
out['terminal_rings_checked']=sum(r['tip_top']['observations']for r in out['surfaces'].values())
print('Basal readback',out['whole_tips_above_grade'],out['terminal_rings_checked'],flush=True)
if not old:
 shoots=[]
 for o in sorted([o for o in s.objects if 'Nebari parent'in o],key=lambda a:a.name):
  parent=D.objects[o['Nebari parent']]
  fs=np.arange(visible(o),math.ceil(o['Settled'])+1)
  q=at(o,fs);v=at(parent,fs,slice(24*o['Section'],24*o['Section']+24))
  r=v.mean(1);pt=r+(v[:,o['Side']]-r)*o['Fraction']
  q0=q[:,:175].reshape(len(fs),25,7,3).mean(2)
  mapped=np.linalg.norm(q0[:,0]-pt,axis=1)*1000
  gap=[]
  for cut,index in zip([175,253],o['Forks']):gap.extend(np.linalg.norm(q[:,cut:cut+6].mean(1)-q0[:,index],axis=1)*1000)
  loc=q[:,:,2].max()-grade
  assert np.isfinite(q).all() and mapped.max()<.002 and max(gap)<.002 and loc<-.00005,(o.name,mapped.max(),max(gap),loc)
  lengths=np.linalg.norm(np.diff(q0,axis=1),axis=2).sum(1)*1000.
  assert lengths[-1]>lengths[0]+25. and np.diff(lengths).min()>-.001,(o.name,lengths[0],lengths[-1],np.diff(lengths).min())
  shoots.append(dict(name=o.name,parent=parent.name,frame_range=[int(fs[0]),int(fs[-1])],socket_checks=len(fs),max_error_mm=float(mapped.max()),fork_checks=len(gap),max_fork_error_mm=float(max(gap)),highest_signed_mm=float(loc*1000),initial_length_mm=float(lengths[0]),last_length_mm=float(lengths[-1])))
 assert len(shoots)==24
 out['sprays']=shoots
 out['all_sockets']=sum(row['socket_checks']for row in shoots)
 out['all_forks']=sum(row['fork_checks']for row in shoots)
 shell=D.objects['A · Wisteria | Root collar']
 out['inherited_grain_owners']=list(shell['Nebari • owner counts'])
 assert sum(out['inherited_grain_owners'])==len(shell.data.vertices)
 print('New root checks',out['all_sockets'],out['all_forks'],flush=True)
 # The juvenile collar's upper and lower contours sit within the stem.
 # Test the first and last ring against actual moving stem sectors.
 foot=D.objects['Heel • 00'];age=np.arange(1,188)
 core=at(D.objects['A · stem'],age,slice(0,96)).reshape(-1,4,24,3)
 q=at(foot,age).reshape(-1,18,11,3)
 h0=.5*core[:,0]+.5*core[:,1]
 h1=.51*core[:,2]+.49*core[:,3]
 h2=.831*core[:,2]+.169*core[:,3]
 ratio=[]
 for i0,k in [(0,h0),(-1,h1)]:
  center=k.mean(1)
  fi=np.arange(11)*24/11.;I=fi.astype(int);mix=(fi-I)[None,:,None]
  ref=k[:,I]*(1.-mix)+k[:,(I+1)%24]*mix
  rel=np.linalg.norm(q[:,i0]-center[:,None],axis=2)/np.linalg.norm(ref-center[:,None],axis=2)
  ratio.append(float(rel.max()))
  assert np.isfinite(rel).all() and .25<rel.min() and rel.max()<.86,(i0,rel.max())
 early=[]
 for j in range(1,5):
  p=at(D.objects['Heel • %02d'%j],age).reshape(-1,18,11,3)
  diff=np.linalg.norm(p[:,0].mean(1)-h2.mean(1),axis=1)
  # Ring shrinks beneath the trunk and is overtaken by wood. The
  # attachment point is the averaged control centre, before smoothing.
  assert np.max(diff)<.000002,diff.max()
  early.append(float(diff.max())*1000.)
 heel=at(D.objects['Healed face • the base of the cutting'],np.arange(1,528))
 assert np.isfinite(heel).all() and heel[:,:,2].max()<.008
 out['heel']={'first_and_last_ring_points':len(age)*22,'largest_seating_fraction':max(ratio),'four_early_roots_base_checks':len(age)*4,'largest_base_diff_mm':max(early),'basal_face_max_z_mm':float(heel[:,:,2].max()*1000.)}
 print('Heel checks',out['heel'],flush=True)
# Probe the switch from individual growth shapes to the mature union on the
# two neighbouring frames. Test every vertex of the union against all five
# separate surfaces. This is a one-way control comparison, not pixel error.
from mathutils.bvhtree import BVHTree
from mathutils import Vector as V
from mathutils.geometry import barycentric_transform
def seamread(o):
 m=o.data
 out=[]
 for name in ('Kioku • pith coordinates','Kioku • station set','Kioku • face'):
  v=m.attributes[name]
  n=3 if v.data_type=='FLOAT_VECTOR' else 1
  t=np.empty(len(v.data)*n,'f');v.data.foreach_get('vector' if n==3 else 'value',t)
  out.append(t.reshape(-1,n))
 return np.hstack(out).astype('d')
def stats(a):
 return {'count':int(len(a)),'median':float(np.median(a)),'P99':float(np.percentile(a,99)),'maximum':float(np.max(a))}
tip=D.objects['A · Wisteria | Root collar']
trunk=[D.objects['A · stem']]+[D.objects['A · root%d'%i]for i in range(4)]
assert all(curve(o,'hide_render').evaluate(526)<.5 and curve(o,'hide_render').evaluate(527)>.5 for o in trunk)
assert curve(tip,'hide_render').evaluate(526)>.5 and curve(tip,'hide_render').evaluate(527)<.5
out['collar_probe']={'scope':'The same welded vertices at 527 against: the separate growth surfaces at 526 (including a step of growth), and again at 527 using their hidden, retained mesh controls. The closest triangle supplies a location and an interpolated station date. Near a seam either adjoining piece can win. This is not rendered colour error or a full surface comparison.'}
positions=at(tip,[527])[0];station=seamread(tip)
for f in (526,527):
 pts=[];faces=[];data=[]
 for o in trunk:
  n=len(pts);o.data.calc_loop_triangles()
  pts+=at(o,[f])[0].tolist()
  faces+=[tuple(n+i for i in t.vertices) for t in o.data.loop_triangles]
  data.extend(seamread(o))
 src=np.vstack(data)
 bvh=BVHTree.FromPolygons(pts,faces,all_triangles=True)
 loc=[];sub=[]
 I,J,K=[V(i)for i in np.eye(3)]
 for v in positions:
  p,normal,face,dist=bvh.find_nearest(V(v))
  i,j,k=faces[face]
  w=barycentric_transform(p,V(pts[i]),V(pts[j]),V(pts[k]),I,J,K)
  weights0=np.clip(np.array(w),0.,1.);weights0/=max(1.e-8,weights0.sum())
  sub.append(weights0@src[[i,j,k]])
  loc.append(dist*1000)
 diff=np.abs(np.vstack(sub)-station)
 assert np.isfinite(diff).all() and np.isfinite(loc).all()
 out['collar_probe'][str(f)]={'one_way_distance_mm':stats(loc),'nearest_station_date_difference_frames':stats(diff[:,3]),'nearest_tone_difference':stats(diff[:,4]),'nearest_pith_xyz_distance_mm':stats(1000*np.linalg.norm(diff[:,:3],axis=1))}
print('Collar probe',out['collar_probe']['527'],flush=True)
Path('kioku-stations.json' if old else 'kasaneiro-stations.json').write_text(json.dumps(out,indent=2))
