"""Trace radial thickening at every 30 fps integer pose through the collar switch.
This is not a substitute for the separate evaluated-mesh and lens audit.
"""
import bpy, json, csv, hashlib,os
from pathlib import Path
import numpy as np
D=bpy.data
parent=Path(os.environ['PREVIOUS'])
record=json.loads((parent/'verified.json').read_text())
assert record['sha256']=='c62568380331128f5a8fced3af58996dce7ced3272f2d4949e71c3bb610953bc'
arms=[D.objects['A · arm%d'%i] for i in range(6)]
assert [round(next(p.co.x for p in o.animation_data.action.fcurves.find('hide_render').keyframe_points if p.co.y<.5),2) for o in arms]==record['arm_births']
stem=D.objects['A · stem'];sk=stem.data.shape_keys;basis=sk.reference_key
assert sk.use_relative and not list(stem.modifiers)
def ring(k):return np.array([p.co[:] for p in k.data[96:120]])
base=ring(basis)
poses=[];fc=[]
for k in list(sk.key_blocks)[1:]:
 assert k.relative_key==basis and not k.mute and not k.vertex_group
 poses.append(ring(k)-base);fc.append(sk.animation_data.action.fcurves.find(k.path_from_id('value')))
positions=np.array(poses).reshape(len(fc),-1)
out=[]
for f in range(1,528):
 weights=np.array([x.evaluate(f) for x in fc]);assert weights.min()>-.0001 and weights.sum()<=1.0001
 p=base+(weights@positions).reshape(24,3)
 mm=float(np.mean(np.linalg.norm(p-p.mean(axis=0),axis=1)))*2000
 if str(f) in record['frames']:
  ref=record['frames'][str(f)]['primary_diameter_mm_at_84mm']
  assert abs(mm-ref)<.0011,(f,mm,ref)
 out.append((f,round(mm,5),sum(t<=f for t in record['arm_births'])))
g=np.diff(np.array(out)[:,1])
print('Minimum/maximum step in mm',g.min(),g.max(),'reference frames', [out[i-1] for i in [1,93,219,401,527]])
assert (g>=-.0001).all()
with Path('primary-growth.csv').open('w',newline='') as w:
 c=csv.writer(w,lineterminator='\n')
 c.writerow(['blender_frame','primary_wood_diameter_mm_at_z084','permanent_arms_emerged']);c.writerows(out)
