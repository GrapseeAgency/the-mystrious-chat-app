"""Independently compare evaluated material faces, exact inlet, rim and thickness."""
import bpy,hashlib,json,os,sys
import numpy as np
from collections import Counter
from pathlib import Path
from mathutils import Vector as V
from mathutils.kdtree import KDTree
D=bpy.data;s=bpy.context.scene
assert s.name.startswith('Uke •')
assert len(s.name)>3
TAG='Uke · live sepal skin';ROLE='Uke · calyx position'
q=sorted([o for o in s.objects if TAG in o.modifiers],key=lambda o:o.name)
whole=len(q);assert whole==s['Uke · curved calyces']
hero=[o for o in q if o.get('Site','')=='arm2.side2.shoot1/n6']
chosen=[];seen=set()
for kind in (0,1,2):
 e=[o for o in q if int(o.get('Fusa · amount of refinement',0))==kind]
 v=[o for o in hero if o in e]
 v+=sorted([o for o in e if o not in v],key=lambda o:hashlib.sha256(o.name.encode()).hexdigest())[:43]
 for o in v:
  if o not in seen:chosen.append(o);seen.add(o)
keep=set(chosen)
for o in chosen:
 p=o
 while p.parent:
  p=p.parent;keep.add(p)
keep|={o for o in s.objects if o.name.startswith('Uke · 5 teeth') or o.name.endswith('-station construction tube')}
D.batch_remove(ids=[o for o in D.objects if o not in keep]);D.orphans_purge(do_recursive=True)
def digest(f): 
 with Path(f).open('rb')as r: return hashlib.file_digest(r,'sha256').hexdigest()
def xyz(z):
 ar=np.empty(3*len(z.vertices),dtype='f')
 z.vertices.foreach_get('co',ar)
 return ar.reshape(-1,3).astype('d')
def signature(o):
 z=o.data; v=xyz(z)
 attr=z.attributes.get(ROLE)
 if attr:
  a=np.empty(len(v),dtype='f');attr.data.foreach_get('value',a)
 else:a=np.zeros(len(v))
 # Use unordered exact XYZ/material face signatures; existing vertices may
 # have different output indices, but each real retained face must be exact.
 faces=Counter()
 for p in z.polygons:
  nm=z.materials[p.material_index].name
  if nm=='09 · Bracts':continue
  faces[(nm,tuple(sorted(map(tuple,v[list(p.vertices)]))))]+=1
 return v,a,faces
def metric(m,geo):
 v,a,_=geo;kind=int(m.get('Fusa · amount of refinement',0))
 # Return the actual pedicel terminal square and five old calyx control tips.
 first={0:8,1:32,2:64}[kind];stride=1 if kind==0 else 2;outer=v[first:first+stride*4:stride]
 delta={0:0,1:34,2:66}[kind]
 native_base=v[12+delta:17+delta];upper=v[22+delta:27+delta]
 return outer,native_base,upper
def fit_dist(p,q):
 r=np.roll(q,-1,axis=0)-q
 t=np.clip(((p[:,None,:]-q)*r).sum(2)/(r*r).sum(1),0.,1.)
 return float(np.linalg.norm(p[:,None,:]-q-t[:,:,None]*r,axis=-1).min(1).max()*1e3)
def report_cup(old,new,m):
 b,oldbase,oldmouth=metric(m,old);v,a,_=new
 layers=[v[np.abs(a-(10+i))<1e-4] for i in range(9)]
 assert all(x.shape==(20,3) for x in layers),(m.name,[l.shape for l in layers])
 assert old[2]==new[2],(m.name,'Non-calyx polygons changed!')
 close=fit_dist(layers[0],b)
 assert close<.000009,(m.name,'Old pedicel rim moved',close)
 z=oldmouth.mean(0)-oldbase.mean(0);n=z/np.linalg.norm(z)
 height=(layers[6]-oldmouth.mean(0))@n
 ref=np.array([0,4,8,12,16])
 tooth=height[(ref+2)%20]-(height[ref]+height[(ref+4)%20])*.5
 assert (tooth>.00002).sum()>=4,(m.name,'Most of the five inherited sepal tips should read above their intervening lip',tooth)
 first_five=np.array([x.mean(0) for x in layers[:5]])
 ax=np.diff(first_five,axis=0)@n
 assert min(ax)>0,(m.name,'The calyx would fold back into the pedicel',ax)
 xyz_union=np.concatenate(layers,axis=0)
 assert np.isfinite(xyz_union).all()
 # This is not an all-surface collision solver. Check spread at the inlet,
 # belly and mucosal curl as well as fixed stem/petal tissue.
 belly=layers[4]-layers[4].mean(0)
 wall=np.linalg.norm(layers[6]-layers[7],axis=1)*1e3
 edges=[np.linalg.norm(x-np.roll(x,1,axis=0),axis=1) for x in layers]
 assert float(min(map(np.min,edges)))>1e-6 and float(np.min(wall))>.005
 return {'old_ring_offset_mm':close,'sealed_layer_points':len(xyz_union),'same_surface_faces':sum(new[2].values()),
   'five_lobe_height_above_neighboring_valleys_mm':list(tooth*1e3),'median_belly_diameter_mm':float(np.median(np.linalg.norm(belly,axis=1))*2e3),
   'rim_fold_width_mm':[float(wall.min()),float(wall.max())],
   'minimum_forward_base_increment_mm':float(min(ax)*1e3),'original_pedicel_level':kindname(m)}
def kindname(m):return int(m.get('Fusa · amount of refinement',0))
records={}
for f in (588,624,646,660,668,679,696,715,726,747,1003,1018,1040,1068,1084):
 s.frame_set(f)
 live=[o for o in chosen if not o.hide_render and o.scale[0]>.12]
 if not live:continue
 dep=bpy.context.evaluated_depsgraph_get()
 current={o:signature(o.evaluated_get(dep))for o in live}
 for o in chosen:o.modifiers[TAG].show_viewport=False
 dep=bpy.context.evaluated_depsgraph_get()
 for o in live:
  then=signature(o.evaluated_get(dep))
  a=report_cup(then,current[o],o)
  a['frame']=f;records.setdefault(o.name,[]).append(a)
 for o in chosen:o.modifiers[TAG].show_viewport=True
 print('CALYX',f,len(live),sum(map(len,records.values())),flush=True)
rows=[a for v in records.values()for a in v]
assert rows
answer={'master_sha256':digest(D.filepath),'native_objects_authored':whole,'live_sampled_objects':len(records),'all_sampled_poses':len(rows),
 'insertion_error_mm_max':max(r['old_ring_offset_mm']for r in rows),'retained_pedicel_and_petal_faces_exact_per_pose':sum(r['same_surface_faces']for r in rows),
 'all_sampled_lobe_deltas_mm':list(np.quantile([q for r in rows for q in r['five_lobe_height_above_neighboring_valleys_mm']],[0,.10,.5,.90,1])),
 'scope':'Calyx evaluated on the original editable joints, with exact terminal-pedicel and old non-calyx surfaces. This is not a collision solver, field measurement or live device test.',
 'per_site':records}
Path(os.environ.get('REPORT','calyx-readback.json')).write_text(json.dumps(answer,ensure_ascii=False,indent=2)+'\n')
print('CHECKED',len(records),len(rows),answer['insertion_error_mm_max'],answer['all_sampled_lobe_deltas_mm'],flush=True)
