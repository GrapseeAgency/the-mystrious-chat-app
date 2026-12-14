"""Read back two springs directly from each master. This independently
compares the same eight sprays, before subdivision, without using editor code."""
import bpy,hashlib,math,os,json
from pathlib import Path
import numpy as np
s=bpy.context.scene;D=bpy.data
s.frame_set(726)
p=next(c for c in D.collections if c.name.startswith('01  /  Standard'))
groups={c.name[:2]:list(c.objects) for c in p.children}
flowers=sorted(groups['05'],key=lambda x:x.name)
axes=sorted(groups['04'],key=lambda o:(o.matrix_world.translation.y,o.name))[:8]
scene=s.name.split()[0].lower()
assert scene in ('kasaneiro','aoba')
if scene=='aoba':
 prior=np.load(Path(os.environ['READBACK'])/'kasaneiro.npz',allow_pickle=False)
 eligible={(r[0],int(r[1]),int(r[2])) for r in prior['labels']}
new=True
pack=[];label=[];clocks_supported=[];breeze_mm=[]
def clocks(o,sk,turn,age,ps,v,b,u,r):
 # Reevaluate both springs using exactly the artist's Bezier curves.
 # A detached sheet has no area, so it is not counted as a collision.
 mask=o.animation_data.action.fcurves.find('hide_render')
 loose=point(sk,sk.key_blocks['Standard released']) if 'Standard released' in sk.key_blocks else None
 pigments=o.animation_data.action.fcurves.find('["silk_age"]')
 if scene in ('kasaneiro','aoba'):
  assert loose is not None or pigments
  assert sk.animation_data.action
  assert o.data.polygons[21].material_index==7
  assert o.data.materials[7].name.startswith('Kasaneiro')
  if pigments:
   assert len(pigments.keyframe_points)==8
   for q in pigments.keyframe_points:
    assert abs(q.co.y-age.evaluate(q.co.x))<.0001
   base_times=[q.co.x for q in pigments.keyframe_points]
   for k in (0,4):
    begin=ps[k+1].co.x;end=base_times[k]
    if end-begin<2:continue
    assert abs(age.evaluate(begin))<.0001
    w=[age.evaluate(float(t)) for t in np.linspace(begin,end,13)]
    assert min(w)>=-.0001 and .001<max(w)<.262
    breeze_mm.append(float(max(w)*np.linalg.norm(r[74])*1000.))

   clocks_supported.append(o.name)
  assert any(m.type=='SUBSURF' and not m.show_viewport and m.render_levels>=2 for m in o.modifiers)
 for j in (0,4):
  a,z,d,e=[ps[j+l].co.x for l in range(4)]
  for slot,t in enumerate([*np.linspace(a,z,13),d,(d+e)*.5,e]):
   t=float(t)
   # Even after release, the exact same mesh lives on in its air control.
   # Repeat the archived sample dates regardless of the transform's owner.
   if scene=='aoba' and (o.name,j//4+1,slot) not in eligible:continue
   if scene=='kasaneiro' and slot>=13 and (t>s.frame_end or (loose and loose.evaluate(t)>.001) or (mask and mask.evaluate(t)>.5)):continue
   w=cv.evaluate(t)
   shape=v+w*(b-v)+turn.evaluate(t)*u+age.evaluate(t)*r
   pack.append(shape)
   label.append((o.name,j//4+1,slot,round(t,5)))

assert len(flowers)==6306 and len(groups['04'])==179
def vec(seq):
 a=np.empty(len(seq)*3,dtype='f');seq.foreach_get('co',a)
 return a.reshape(-1,3).astype('d')
def mm(q):
 return {'n':len(q),'min':float(np.min(q)),'median':float(np.median(q)),'max':float(np.max(q))}
def sign_file(x):
 return hashlib.sha256(x.read_bytes()).hexdigest()
def point(o,k):
 return o.animation_data.action.fcurves.find(k.path_from_id('value'))
def digest(a,b):
 a.update(np.asarray(b,dtype='<f4').tobytes())
def chord(v):
 return np.linalg.norm(v[49]-v[29])
def misses(vec):
 # Test whether either diagonal gives normals on different hemispheres.
 a=vec[...,:-1,:-1,:];b=vec[...,:-1,1:,:];c=vec[...,1:,1:,:];d=vec[...,1:,:-1,:]
 def oppose(P,Q):return np.sum(P*Q,axis=-1)<0
 m=oppose(np.cross(b-a,c-a),np.cross(c-a,d-a))
 n=oppose(np.cross(b-a,d-a),np.cross(c-b,d-b))
 return m|n
labels=('lineage','calendars','donor_full_banners','endpoint_pivots','stalk_and_lower_cup','other_flower_cages')
H={k:hashlib.sha256() for k in labels}
angles=[];rim=[];width=[];seats=[];ratios=[];pairs=[];donors=0;turned=[];faded=[];surface=[0,0];hero=[]
for o in flowers:
 sk=o.data.shape_keys;bk=sk.key_blocks
 H['lineage'].update((o.name+'|'+o.parent.name+'\n').encode())
 for name in ('In bud','Standard released'):
  if name not in bk:continue
  curve=point(sk,bk[name])
  digest(H['calendars'],[(q.co.x,q.co.y) for q in curve.keyframe_points])
 v=vec(bk[0].data);b=vec(bk['In bud'].data)
 for z in (v,b):
  digest(H['endpoint_pivots'],z[:4])
  digest(H['stalk_and_lower_cup'],z[:17])
  if o.parent not in axes:digest(H['other_flower_cages'],z)
  c=z[12:17].mean(0);d=z[17:22].mean(0)-c
  seats.append(float(np.dot(z[8:12].mean(0)-c,d)/np.dot(d,d)))
 if 'Standard released' in bk:
  donors+=1;digest(H['donor_full_banners'],v[27:52])
 mod='Fuji • unfurling turn' in bk
 assert mod==(new and o.parent in axes)
 if o.parent not in axes:continue
 r0,r1,r2=v[:12].reshape(3,4,3).mean(1)
 h=r1-r0;tip=r2-r0
 t=h.dot(tip)/tip.dot(tip)
 angles.append(float(np.linalg.norm(h-tip*t)*1000))
 width.append(float(np.linalg.norm(v[62]-v[87])*1000))
 rim.append(float(np.linalg.norm(v[8:12]-r2,axis=-1).mean()*1000))
 cv=point(sk,bk['In bud'])
 ps=cv.keyframe_points
 turn=point(sk,bk['Fuji • unfurling turn']) if mod else None
 age=point(sk,bk['Fuji • tired silk']) if mod else None
 if mod:
  u=vec(bk['Fuji • unfurling turn'].data)-v
  r=vec(bk['Fuji • tired silk'].data)-v
  clocks(o,sk,turn,age,ps,v,b,u,r)
  faded.append(float(np.linalg.norm(r[74])*1000))
 for j in (0,4):
  a,z=ps[j].co.x,ps[j+1].co.x
  ts=np.linspace(a,z,13)
  betas=np.array([cv.evaluate(float(t)) for t in ts])[:,None,None]
  poses=v+betas*(b-v)
  if mod:
   poses+=np.array([turn.evaluate(float(t)) for t in ts])[:,None,None]*u
   poses+=np.array([age.evaluate(float(t)) for t in ts])[:,None,None]*r
  mid=poses[6]
  ratio=float(2*chord(mid)/(chord(v)+chord(b)))
  ratios.append(ratio)
  bad=misses(poses[:,27:152].reshape(len(ts),5,5,5,3))
  surface[0]+=int(bad.sum());surface[1]+=int(bad.size)
  row=[o.name,j//4+1,float(ts[6]),round(ratio,6)]
  pairs.append(row)
  if o.name=='K • 000.06':hero.append(row)
assert len(seats)==12612 and len(pairs)==608
stats={'master':sign_file(Path(D.filepath)),'count':len(flowers),'donors':donors,'axes':[ax.name for ax in axes],
 'seating':dict(mm(seats),behind_first_plane=sum(x<0 for x in seats),definition='Mean ring 8:12 projected on calyx first-to-second ring centreline, both endpoint shapes.'),
 'midway_ratio':mm(ratios),'pairs':hero,'surface_orientation':{'opposing_pairs_either_diagonal':surface[0],'control_cells':surface[1],'note':'5 petal grids; 13 time samples in each of two opening periods. A twist diagnostic, not a self-intersection test.'},
 'aged_wing_tip_delta_mm':mm(faded) if faded else None,**{k:v.hexdigest() for k,v in H.items()}}
print(json.dumps(stats,ensure_ascii=False))
stats['full_pose_pedicel_local_mm']={'rim_radius':mm(rim),'bow':mm(angles),'inner_wing_clearance':mm(width)}
stats['name_spring_time_midpoint_ratio']=pairs
stats['pigment_clocks']=len(clocks_supported)
stats['opening_samples_after_native_end']=sum(1 for item in label if item[2]<13 and item[3]>s.frame_end)
if scene in ('kasaneiro','aoba'):
 assert len(clocks_supported)==296 and len(breeze_mm)>=296
 stats['maximum_pre_wilt_upper_wing_local_mm']=mm(breeze_mm)
out=Path(os.environ['READBACK']);out.mkdir(exist_ok=True,parents=True)
np.savez(out/(scene+'.npz'),surface=np.stack(pack),labels=np.array(label),master=stats['master'])
Path(scene+'-petals.json').write_text(json.dumps(stats,ensure_ascii=False,indent=1))
