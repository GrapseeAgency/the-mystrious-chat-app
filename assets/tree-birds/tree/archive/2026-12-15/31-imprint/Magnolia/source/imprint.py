"""Author the branch-surface detail on the exact registered Afterlight bytes."""
import bpy,sys,json,hashlib,math,numpy as np
from pathlib import Path
r=sys.argv[sys.argv.index('--')+1:]
CAP,D=(Path(x).resolve() for x in r[:2])
D.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(Path(__file__).resolve().parent))
from scar_nodes import AXIS,SLOTS,COORD,slotname,fields,continuing_skin
PARENT='0825f34d2b37da193d482f3b0e9da09aa706a8937dbc961bba40e41d3f66a92a'
PUBLISHED='0092aa387d34201b25f47fabb2082d3561ba94d9'
def digest(p):
 with open(p,'rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert digest(bpy.data.filepath)==PARENT
FOCUS='trunk-1-late1-3-2'
EARLY_RELEASE=[1087,1091,1095,1090,1098,1101]
def add(m,name,values):
 assert name not in m.attributes,(m.name,name)
 q=m.attributes.new(name,'FLOAT_VECTOR','POINT')
 v=np.broadcast_to(np.asarray(values,dtype='f'),(len(m.vertices),3)).copy()
 q.data.foreach_set('vector',v.ravel())
 m.update()
def pack(r,i,early):
 Z=r['cork'][2];R=r['ridge_mm']/1000.
 w=float(np.clip((.099 if early else .238)*R,.00017,.00056))
 w*=.93+.105*math.sin(.6+2.148*i)
 theta=r['angle']
 data=dict(station=[Z,w,1.],seat=[math.cos(theta),math.sin(theta),r['leaf_loss_frame']],
           clock=[r['stipule_frame'],.31+.075*math.cos(i*.92),3180 if early else 2250],
           actual_crease_width_model_mm=w*1000)
 return dict(**r,fields=data)
def base_records(Q,S):
 P=Q['seedling'][:6]
 for i,a in enumerate(P):
  assert a['object'].endswith('Leader') and a['distance_mm']<=.250 and int(a['leaf'][-2:])==i
  a['stipule_frame']=a['leaf_time'][0]+6+(i%2)
  a['leaf_loss_frame']=EARLY_RELEASE[i]+1
  a['time_source']='Original keyed first-year leaf visibility and native authored release list.'
 return [pack(a,i,True)for i,a in enumerate(P)]
MATS={};U=fields()
def place(o,notes):
 m=o.data;old=tuple(o.material_slots);assert len(old)==1 and old[0].material and COORD in m.attributes
 add(m,AXIS,[*notes['centre'],0.])
 old=old[0].material
 if old.name not in MATS:MATS[old.name]=continuing_skin(old,U)
 override=o.material_slots[0];override.link='OBJECT';override.material=MATS[old.name]
 assert o.data.materials[0]==old
 for i in range(SLOTS):
  if i<len(notes['stations']):
   d=notes['stations'][i]['fields']; data=(d['station'],d['seat'],d['clock'])
  else:data=([0.,.0003,0.],[1.,0.,99999.],[99999.,.32,3000.])
  for j,(key,a) in enumerate(zip(('Station','Leaf seat','Clocks'),data)):add(m,slotname(i,key),a)
 o['Imprint | role']=notes['role'];o['Imprint | registered seats']=len(notes['stations'])
 notes.update(original_material=old.name,active_material=override.material.name,cage_xyz_count=len(m.vertices))
 print(o.name,notes['role'],len(notes['stations']),flush=True)
saved={}
for s in [x for x in bpy.data.scenes if x.name[:2]in ('01','04')]:
 tag=s.name[:2]
 v=json.loads((CAP/('seats-'+tag+'.json')).read_text())
 assert v['parent']==PARENT and v['scene']==s.name
 first=base_records(v,s)
 nodes=[]
 for n,role in [(s.objects[first[0]['object']],'First six genuine leaf nodes on the seedling leader'),(next(o for o in s.objects if o.get('V67 ID')=='trunk'),'Same original seedling stations on its continuing trunk')]:
  q=dict(name=n.name,role=role,centre=first[0]['axis_center'],channels='Exact same first-year station and clocks continued beyond the inherited handoff',stations=first)
  place(n,q);nodes.append(q)
 used={n['name']for n in nodes}
 for y,limit in [('8',1),('16',3),('24',3)]:
  good=[a for a in v[y] if a['object']not in used and len(a['stations'])>=2]
  if y=='24':
   good=sorted(good,key=lambda b:(b['axis']!=FOCUS,0 if any('lateSkirtLeft-' in x['axis'] and x['axis']!=b['axis']for x in good) else 1,b['rank']))
   assert any(a['axis']==FOCUS for a in good),(tag,'Existing flowering terminal absent from verified seat sample')
  group=good[:limit]
  for a in group:
   n=s.objects[a['object']]; used.add(n.name)
   marks=[]
   for i,b in enumerate(a['stations'][:SLOTS]):
    assert b['leaf_ray_gap_mm']<5. and b['stipule_frame']+25<b['leaf_loss_frame']
    marks.append(pack(b,i,False))
   q=dict(name=n.name,axis=a['axis'],first_sampled_age=a['first_age'],sample_year=int(y),
          centre=a['centre'],role='Earlier crown axis' if y=='8'else ('Midgrowth twig' if y=='16'else 'Existing mature crown twig'),
          stations=marks,world_scope=a['world_scope'])
   place(n,q);nodes.append(q)
 s['Imprint source SHA-256']=PARENT
 s['Imprint published parent']=PUBLISHED
 s['Edition']='Imprint | same saucer magnolia'
 saved[tag]=nodes
text=bpy.data.texts.new('Magnolia | Imprint • source')
text.write("""Imprint on the exact published Afterlight at 0092aa387d34201b25f47fabb2082d3561ba94d9.
Thin stipule seams and independent leaf scars are placed only at the prior plant's observed leaf stations. The underside of the rim is shaded, not displaced. Old buds, wood, serial growth, flowering, branch motion, leaf release and the Afterlight floor remain stock. The earlier six positions share one control ledger through the original 1144/1145 developmental changeover. The known original flowering terminal is not rebuilt. Edit the single shared mark kernel and its point attributes. The dates are the authored calendar, not a measured cultivar timeline. See the portable receipt and direct Blender readback.""")
bpy.context.preferences.filepaths.save_version=0
dst=D/'Magnolia-Imprint.blend';assert not dst.exists()
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
receipt=dict(name='Magnolia Imprint',parent_SHA256=PARENT,published_parent_commit=PUBLISHED,
 master_SHA256=digest(dst),master_bytes=dst.stat().st_size,scopes=saved,
 proof_scope='No point offsets, no altered F-curves, no new branches or organs. Surface-only archived bark-material variants, non-displacing normal and color. Model ages and millimetres are not specimen data.')
(D/'imprint-authoring.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
assert dst.stat().st_size<104857600
print('Saved exact native',receipt['master_SHA256'],dst.stat().st_size,flush=True)
