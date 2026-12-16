"""Differential native fit over all 155 original camera study dates.
The exact Uke archive supplies the previously measured full canopy envelope.
Only new wearer geometry needs to be checked again; the retained wood,
flowers, other leaves, lens matrices and forecast use the same old cages.
"""
import os,json,hashlib
from pathlib import Path
import bpy,numpy as np
D=bpy.data;s=bpy.context.scene
A=Path(os.environ['PREVIOUS'])
P='c62568380331128f5a8fced3af58996dce7ced3272f2d4949e71c3bb610953bc'
q=json.loads((A/'verified.json').read_text());assert q['sha256']==P
plan=json.loads(Path(os.environ.get('PLAN','contacts-plan.json')).read_text());assert plan['parent_sha256']==P
leaves={D.objects[e['leaf']]for e in plan['edited']}
cams={o.name[:2]:o for o in s.objects if o.type=='CAMERA'and o.name[:2] in ('20','21','22','25')}
assert set(cams)=={'20','21','22','25'}
keep=set(cams.values())|leaves|{o for o in s.objects if o.name.startswith('Sawa · living contact')}
for o in list(keep):
 p=o.parent
 while p:keep.add(p);p=p.parent
 for c in o.constraints:
  a=getattr(c,'target',None)
  if a:keep.add(a)
D.batch_remove(ids=[o for o in D.objects if o not in keep]);D.orphans_purge(do_recursive=True)
def xmin(x,cam):
 h=cam.data.ortho_scale;w=h*cam.get('Width',768)/cam.get('Height',1366)
 M=np.asarray(cam.matrix_world.inverted())
 y=x@M[:2,:3].T+M[:2,3]
 a=y[:,0]/w+.5;b=.5-y[:,1]/h
 return [float(a.min()),float(b.min()),float(1-a.max()),float(1-b.max())],y
incursion={};records={}
for key,o in q['frames'].items():
 t=int(key);s.frame_set(t);dep=bpy.context.evaluated_depsgraph_get()
 old=o['insets'];merged={i:old[i].copy()for i in cams}
 raw_min={};hits=[];present=0
 for leaf in leaves:
  if leaf.hide_render:continue
  live=leaf.evaluated_get(dep);m=live.data;T=np.array(live.matrix_world)
  x=np.empty(len(m.vertices)*3,dtype='f');m.vertices.foreach_get('co',x)
  x=x.reshape(-1,3).astype('d')@T[:3,:3].T+T[:3,3];x=x[x[:,2]>.01798]
  if not len(x):continue
  present+=1
  for i,cam in cams.items():
   mins,v=xmin(x,cam);merged[i]=[min(a,b)for a,b in zip(mins,merged[i])]
   if i!='21':continue
   u=cams['21'].data.ortho_scale/cams['21']['Height'];xx=v[:,0]/u+376;yy=741.5-v[:,1]/u
   bad=(yy<59)|((xx>209)&(xx<359)&(yy>466)&(yy<536))|((xx>24)&(xx<566)&(yy>565)&(yy<609))|((xx>52)&(xx<290)&(yy>630)&(yy<1307))
   if np.any(bad) and leaf.name not in o['text_box_vertex_hits']:hits.append(leaf.name)
  raw_min[leaf.name]=float(min(min(h)for h in merged.values()))
 if hits:incursion[key]=hits
 records[key]={'edited_compound_leaves_visible':present,'conservative_all_plant_min_insets':merged,'new_edited_leaves_entering_text_box':hits}
assert len(records)==155
small=min(x for f in records.values()for d in f['conservative_all_plant_min_insets'].values()for x in d)
assert small>0
with Path(D.filepath).open('rb')as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
result={'master_sha256':sha,'parent_sha256':P,'existing_authored_dates':len(records),'smallest_conservative_all_plant_inset':small,
 'new_text_insets':incursion,'frames':records,'scope':'Retain the old measured full specimen envelope and union it with actual adjusted-leaf world points, so it conservatively counts even the old locations. No new lens, old crop or app change. Old overlaps can still exist; only new object entrances are noted.'}
Path('framing-readback.json').write_text(json.dumps(result,indent=2)+'\n')
print('FRAMING',len(records),small,'new text',incursion,flush=True)
