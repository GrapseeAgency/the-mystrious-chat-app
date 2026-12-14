"""Inspect the reopened native leaf meshes, including both opposing
diagonals at every actual stored key. No editor code or scene changes."""
import bpy,hashlib,json,numpy as np
from pathlib import Path
D=bpy.data;s=bpy.context.scene
p=next(c for c in D.collections if c.name.startswith('01  /  Standard'))
group=sorted([o for o in p.all_objects if 'Leaflets'in o],key=lambda o:o.name)
meshes={o.data:o for o in group}
skip={o.data for o in group if 'Hikari departure contact end'in o}
tag=s.name.split()[0].lower()
assert tag in ('kasaneiro','aoba')
def read(d):
 a=np.empty(len(d)*3,'f');d.foreach_get('co',a);return a.reshape(-1,3).astype('d')
def issue(p):
 a,b,c,d=p[...,:-1,:-1,:],p[...,:-1,1:,:],p[...,1:,1:,:],p[...,1:,:-1,:]
 def oppose(u,v):return np.einsum('...i,...i->...',u,v)<0
 return oppose(np.cross(b-a,c-a),np.cross(c-a,d-a))|oppose(np.cross(b-a,d-a),np.cross(c-b,d-b))
def summary(x):
 return dict(n=len(x),lowest=float(np.min(x)),median=float(np.median(x)),p95=float(np.percentile(x,95)),maximum=float(np.max(x)))
def add(h,a):h.update(np.asarray(a,dtype='<f4').tobytes())
def dist(a):return np.linalg.norm(a,axis=-1)
def angle(a,b):
 return np.degrees(np.arccos(np.clip((a*b).sum(-1)/np.maximum(1.e-15,dist(a)*dist(b)),-1.,1.)))
morphs=nblades=held=0
counts=np.zeros(4,dtype=int)
travel=[];tips=[];width=[];heel=[];near=[];far=[]
labels=hashlib.sha256();pivots=hashlib.sha256();limbs=hashlib.sha256()
states=hashlib.sha256()
issues=[];sha=hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest()
for o in group:
 labels.update((o.name+'|'+o.data.name+'|'+str(o['Leaflets'])+'\n').encode())
for m,o in sorted(meshes.items(),key=lambda a:a[0].name):
 sk=m.shape_keys;bk=sk.key_blocks;n=o['Leaflets']
 a=np.stack([read(k.data)for k in bk]);root=a[:,:-n*61]
 add(limbs,root)
 blad=a[:,-n*61:].reshape(len(bk),n,61,3)
 x=blad[:,:,:40].reshape(len(bk),n,8,5,3)
 add(pivots,x[:,:,0,2])
 for k in bk:
  labels.update((k.name+'\n').encode())
  if k!=bk[0]:
   cv=sk.animation_data.action.fcurves.find(k.path_from_id('value'))
   add(states,np.array([p.co[:] for p in cv.keyframe_points]))
 v=issue(x)
 counts[:2]+=[v.size,v.sum()]
 if v.any():issues.append([m.name,np.argwhere(v).tolist()])
 nblades+=n;morphs+=len(bk)
 # Ratio and angle are from the undisturbed full-size blade grid.
 if m in skip:
  held+=n;continue
 mid=x[0,:,:,2,:]
 # Offset from an air key after subtracting the nearby base displacement:
 # not a dynamic wind-speed estimate and not a world-space measurement.
 air=x[2,:,:,2,:]
 delta=(air-mid)[:,-1]-(air-mid)[:,0]
 travel.extend((dist(delta)*1000.).tolist())
 q=np.diff(mid,axis=1)
 tips.extend(angle(q[:,5],q[:,6]).tolist())
 w=dist(x[0,:,:,4,:]-x[0,:,:,0,:])
 width.extend((w[:,6]/w[:,3]).tolist())
 heel.extend((w[:,1]/w[:,3]).tolist())
 near.extend((w[:4,2]/w[:4,4]).tolist())
 far.extend((w[-3:,2]/w[-3:,4]).tolist())
 # Caution: separate control keys can be valid individually but mix
 # badly at particular times. Sample each mesh's original unrolling clock.
 curves=[sk.animation_data.action.fcurves.find(k.path_from_id('value'))for k in list(bk)[1:]]
 p0=curves[0].keyframe_points
 begin=p0[0].co.x;end=next(pt.co.x for pt in list(p0)[1:] if pt.co.y<.01)
 weights=np.array([[c.evaluate(float(t)) for c in curves]for t in np.linspace(begin,end,9)])
 z=x[0]+(weights@(x[1:]-x[0]).reshape(len(curves),-1)).reshape(9,n,8,5,3)
 v=issue(z)
 counts[2:]+=[v.size,v.sum()]
gates=[m.render_levels for o in group for m in o.modifiers if m.type=='SUBSURF' and m.show_render]
report={'master':sha,'objects':len(group),'distinct_meshes':len(meshes),'mesh_keys':morphs,
 'leaflets':nblades,'protected_runner_meshes':len(skip),'held_leaflets':held,
 'leaf_and_shape_identity':labels.hexdigest(),'shape_calendars':states.hexdigest(),
 'shaft_rings':limbs.hexdigest(),'blade_starts':pivots.hexdigest(),
 'render_subdivision_objects':len(gates),'two_level_objects':gates.count(2),
 'key_quad_cells':int(counts[0]),'opposing_key_quads':int(counts[1]),'key_issues':issues,
 'unfolding_quad_cells':int(counts[2]),'opposing_unfolding_quads':int(counts[3]),
 'tip_turn_degrees':summary(tips),'width_ratio_91_to_42_percent_station':summary(width),
 'heel_ratio_09_to_42_percent_station':summary(heel),'basal_pair_width_ratio_24_to_60':summary(near),
 'outer_pair_width_ratio_24_to_60':summary(far),'distal_flex_relative_to_base_local_mm':summary(travel),
 'scope':'Named blade cages, excluding the 24 contact-critical Hikari runner leaves and their other linked mesh users from the shape statistics. Full-size control grid. Opposing cells means at least one choice of diagonal gives normals more than 90 degrees apart. All stored key tests include those runners. Interpolated samples cover nine points from the first folded-primordium key to the next key below 1% folded on each changed mesh, even if hidden. Not all possible blends, contact or biological measurements.'}
print('PINNA',report,flush=True)
Path(tag+'-pinna.json').write_text(json.dumps(report,indent=2))
