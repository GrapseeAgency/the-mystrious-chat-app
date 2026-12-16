"""Deduct the maximum exact new translation from every prior camera inset."""
import bpy,hashlib,sys,os,json,numpy as np,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from response import vector,PARENT
D=bpy.data;s=bpy.context.scene
assert s.name.startswith('Yuragi •')
prior=Path(os.environ['PRIOR_BOUND'])
p=json.loads(prior.read_text())
assert p['master_sha256']==PARENT and len(p['all_existing_camera_study_dates'])==155
pl=json.loads(Path(os.environ['PLAN']).read_text());assert pl['parent_sha256']==PARENT
cam=[o for o in s.objects if o.type=='CAMERA' and o.name[:2] in ('20','21','22','25')]
assert len(cam)==4 and all(c.data.type=='ORTHO' for c in cam)
axis=[]
for n,q in pl['chosen'].items():
 o=D.objects[n];K=o.data.shape_keys;base=vector(K.reference_key.data,'co')
 delta=vector(K.key_blocks['Yuragi | delayed flex below the collar'].data,'co')-base
 ctrl=K.animation_data.drivers[0].driver.variables[0].targets[0].id
 # The original geometry field and the strongest companion flower
 # coefficient both contribute to the permitted displacement bound.
 dmax=max(np.linalg.norm(delta,axis=1).max(),max(np.linalg.norm(v['native_axis_center_offset'])for v in q['flowers'].values()))
 axis.append((o,ctrl,float(dmax)))
keep={*cam,*[o for q in axis for o in q[:2]]}
for o in list(keep):
 h=o.parent
 while h:keep.add(h);h=h.parent
D.batch_remove(ids=[o for o in D.objects if o not in keep]);D.orphans_purge(do_recursive=True)
rows=[]
for f,inherited in sorted(p['all_existing_camera_study_dates'].items(),key=lambda v:float(v[0])):
 t=float(f);k=math.floor(t);s.frame_set(k,subframe=t-k);g=bpy.context.evaluated_depsgraph_get()
 d=max(float(np.linalg.norm(np.asarray(o.evaluated_get(g).matrix_world)[:3,:3],ord=2))*d0*abs(float(c.evaluated_get(g).location.x))for o,c,d0 in axis)
 w=min(float(c.data.ortho_scale)*min(1.,float(c['Width'])/float(c['Height']))for c in cam)
 shrink=d/w
 new=inherited-shrink
 assert new>0,(f,d,w,inherited,new)
 rows.append(dict(frame=t,inherited_minimum_inset=inherited,largest_new_world_axis_or_flower_displacement_mm=d*1000.,max_normalized_shift=shrink,conservative_inset_after_reserving_shift=new))
with Path(D.filepath).open('rb')as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
ans=dict(master_sha256=sha,parent_sha256=PARENT,authored_dates=len(rows),
 minimum_conservative_inset=min(a['conservative_inset_after_reserving_shift'] for a in rows),maximum_normalized_shift=max(a['max_normalized_shift'] for a in rows),
 records=rows,scope='All 155 previous dated native portrait/full-specimen envelope checks. World displacement bound on the new position field and its child offsets, divided by the tightest unchanged orthographic lens due to width/height. Not a pixel or text check across all possible frames and not a mobile install.')
Path(os.environ.get('FRAMING','framing-bound.json')).write_text(json.dumps(ans,indent=2)+'\n')
print('FRAMING',len(rows),ans['minimum_conservative_inset'],ans['maximum_normalized_shift'],flush=True)
