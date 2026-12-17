"""Independently compare inherited separated blooms, banners and Hirari controls."""
import bpy,hashlib,json,os
from pathlib import Path
import numpy as np
from collections import Counter
D=bpy.data;s=bpy.context.scene
vine=next(c for c in D.collections if c.name.startswith('01  /  Standard'))
target=os.environ.get('RELEASE_DIGEST','release-digest.json')
z=hashlib.sha256()
def add(x):
 z.update(x if isinstance(x,bytes)else repr(x).encode('utf8'));z.update(b'\0')
seen=set()
def motion(o):
 if o.name in seen:return
 seen.add(o.name)
 add((o.name,o.type,o.parent.name if o.parent else None,o.rotation_mode,list(o.delta_scale),list(o.delta_rotation_euler),list(o.delta_rotation_quaternion)))
 a=o.animation_data
 if not a:return
 if a.action:
  add(a.action.name)
  for k in sorted(a.action.fcurves,key=lambda c:(c.data_path,c.array_index)):
   add((k.data_path,k.array_index,k.extrapolation,k.mute))
   for p in ('co','handle_left','handle_right'):
    buf=np.empty(len(k.keyframe_points)*2,dtype='<f4');k.keyframe_points.foreach_get(p,buf);add(buf.tobytes())
   add(tuple((q.interpolation,q.handle_left_type,q.handle_right_type)for q in k.keyframe_points))
 for c in sorted(a.drivers,key=lambda c:(c.data_path,c.array_index)):
  d=c.driver
  add((c.data_path,c.array_index,d.type,d.expression))
  for v in d.variables:
   add((v.name,v.type,[(t.id.name if t.id else None,t.data_path)for t in v.targets]))
   for w in v.targets:
    if w.id and w.id.name.startswith('Hirari · release relief'):motion(w.id)
counts=Counter()
for o in sorted(vine.all_objects,key=lambda q:q.name):
 if 'Aoba · flower'in o and 'Aoba · launch'in o:
  a=D.objects[o['Aoba · flower']];counts['whole blossom']+=1
  assert a.data==o.data
  add((o.name,a.name,tuple(o[k]for k in ('Aoba · launch','Aoba · landing','Aoba · clears')),o.data.name))
 elif 'Mother'in o and 'Cast frame'in o:
  a=D.objects[o['Mother']];counts['banner']+=1
  add((o.name,a.name,tuple(o[k]for k in ('Cast frame','Land frame','Handoff')),o.data.name))
 else:continue
 add(tuple((m.name,m.type,m.show_viewport,m.show_render)for m in o.modifiers))
 motion(o)
assert counts=={'whole blossom':296,'banner':156},counts
fliers=[o for o in D.objects if o.name.startswith('Hirari · release relief')]
assert len(fliers)==206 and set(q.name for q in fliers)<=seen
with Path(D.filepath).open('rb')as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
q=dict(master_sha256=sha,digest=z.hexdigest(),actors=dict(counts),retained_original_hirari_controls=len(fliers),scope='Exact native airborne and ground actions, original driver expressions and controller curves, visibility keys, handoff identifiers and original modifier enable states. Attached donor guard poses are tested separately.')
Path(target).write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n');print('ORIGINAL RELEASES',q,flush=True)
