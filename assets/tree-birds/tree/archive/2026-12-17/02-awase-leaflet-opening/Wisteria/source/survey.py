"""Inventory native continuity across a cutting, the trained garden, and both spring curves."""
import bpy,hashlib,json
from pathlib import Path
from collections import Counter,defaultdict
r='2a9f0d26be36554b730f44b9b0866e9eed573cf38da9250880cf1e16697d1d48'
B=bpy.data;s=bpy.context.scene
with open(B.filepath,'rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==r
assert s.name.startswith('Nokori R2 •') and [s.frame_start,s.frame_end]==[1,1092]
kind=lambda o:('pod' if 'Grain · floral axis' in o else 'kernel' if 'Grain · mother' in o else 'husk' if 'Grain · husk' in o else 'old stalk' if 'Nodo · fruit' in o else 'young grounded' if 'Nokori · real first autumn donor' in o else 'standing/fallen foliage' if 'Leaflets' in o else 'florets' if (o.name.startswith(('Flower','Blossom','Floret')) or 'Yuragi · original floret' in o) else '')
obs=s.objects; groups=defaultdict(list)
for o in obs:
 if k:=kind(o):groups[k].append(o)
print('MARKERS',[(m.frame,m.name) for m in s.timeline_markers],flush=True)
print('COUNTS',[(k,len(g))for k,g in groups.items()],flush=True)
def arr(a):return list(a) if hasattr(a,'__iter__') and not isinstance(a,str) else a
def curve(o,which):
 a=o.animation_data.action if o.animation_data else None
 if not a:return []
 return [{'index':f.array_index,'x':[round(p.co[0],3) for p in f.keyframe_points], 'y':[round(p.co[1],7)for p in f.keyframe_points]} for f in a.fcurves if f.data_path==which]
def variant(o):
 a=o.animation_data.action if o.animation_data else None
 k=o.data.shape_keys if o.type=='MESH' else None
 return dict(name=o.name,pros={key:arr(o[key])for key in o.keys()if not key.startswith('_')},parent=o.parent.name if o.parent else None,
  location=list(o.location),scale=list(o.scale),z=float(o.matrix_world.translation.z),data=o.data.name if o.data else None,mat=[m.name for m in o.data.materials if m] if o.type=='MESH' else [],
  object_curves=[(c.data_path,c.array_index,len(c.keyframe_points))for c in a.fcurves] if a else [],
  shapes=[b.name for b in k.key_blocks] if k else [],modifiers=[(m.name,m.type) for m in o.modifiers],
  timed={p:curve(o,p)for p in ['scale','hide_render','location','rotation_euler','rotation_quaternion','color']})
rows={}
for fr in (1,14,94,129,141,178,217,262,367,420,526,565,598,622,645,666,686,706,726,746,776,806,829,863,890,910,925,939,947,955,962,969,976,983,990,997,1004,1011,1018,1025,1040,1060,1084,1092):
 s.frame_set(fr); gg=bpy.context.evaluated_depsgraph_get(); obs={}
 for k,g in groups.items():
  c=Counter();samples=[]
  for o in g:
   e=o.evaluated_get(gg)
   if e.hide_render or max(e.scale)<1e-4:continue
   z=e.matrix_world.translation.z
   c.update(visible=1);c.update(below_collar_or_ground=int(z<.14));c.update(overhead=int(z>1.4)); c.update(fading=int(e.color[3]<1))
   if len(samples)<3 and k in ('pod','husk','old stalk'): samples.append([o.name, round(z,3),[round(x,3)for x in e.matrix_world.to_euler()]])
  obs[k]=dict(c)|dict(samples=samples)
 rows[str(fr)]=obs
 print(fr,[(k,d.get('visible',0),d.get('below_collar_or_ground',0)) for k,d in obs.items()],flush=True)
out=dict(master=r,rows=rows,markers=[(m.frame,m.name)for m in s.timeline_markers],
 by_kind={k:[variant(o) for o in ([g[i]for i in [0,min(4,len(g)-1),len(g)//2,-1]] if len(g)>4 else g)] for k,g in groups.items()})
Path('tmp/survey.json').write_text(json.dumps(out,ensure_ascii=False,indent=2,default=str)+'\n')
