"""Read every existing pinnate leaf's bud fold and native growth windows."""
import bpy,sys,hashlib,json,statistics
from pathlib import Path
from collections import Counter,defaultdict
D=bpy.data; s=bpy.context.scene
H='2a9f0d26be36554b730f44b9b0866e9eed573cf38da9250880cf1e16697d1d48'
with open(D.filepath,'rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==H
assert s.name.startswith('Nokori R2 •')
C=Counter(); J=defaultdict(list)
def get(id,p,index=0):
 d=id.animation_data
 return d.action.fcurves.find(p,index=index)if d and d.action else None
def axis(v):return round(v,5)
def keys(c):return [(axis(k.co.x),axis(k.co.y),k.interpolation)for k in c.keyframe_points] if c else []
for o in s.objects:
 if 'Leaflets' not in o or o.type!='MESH':continue
 Q=o.data.shape_keys
 if Q is None:continue
 items={a.name:a for a in Q.key_blocks}
 if 'Folded primordium' not in items:continue
 g=get(o,'hide_render'); a=get(o,'scale')
 if not a or not g:continue
 b=get(Q,'key_blocks["Folded primordium"].value')
 m=get(Q,'key_blocks["Mizue • opening pairs"].value')
 arm='shoot/cutting'if 'Ibuki attachment intervals'in o else 'mature crown'if o.name.startswith('A')else 'renewal/pinna'
 C[(arm,bool(b),bool(m))]+=1
 f=[k.co.x for k in g.keyframe_points if k.co.y<.5]
 for e in f:
  # Skip any authoring gates that are unrelated to emerging leaves.
  if e<=1 and a.evaluate(1) <.12:continue
  sc=[a.evaluate(t+e) for t in (0,1,3,5,9,13,21,33)]
  if not (sc[0] <= .06 and max(sc)>max(sc[0]*2,.23)):continue
  loc=tuple(o.location)
  f0=keys(b); opening=keys(m)
  v=len(o.data.vertices)
  grp='first new laterals' if e<146 else 'first new spring'if e<260 else 'trained arms'if e<530 else 'adult first spring'if e<765 else 'late foliage build'if e<930 else 'adult next spring'
  J[grp].append(dict(name=o.name,vertices=v,base_color=list(o.color),geometry=o.data.name,keys_count=len(items),approximate_position=loc,
    fold_fn=f0,mizue_fn=opening,e=axis(e),scale=[axis(x)for x in sc],
    folds=[axis(b.evaluate(t+e)if b else items['Folded primordium'].value)for t in (0,1,3,5,9,13,21,33)],
    mizue=[axis(m.evaluate(t+e)if m else items.get('Mizue • opening pairs',items['Folded primordium']).value if 'Mizue • opening pairs'in items else 0)for t in (0,1,3,5,9,13,21,33)]))
print('Leaf Rig Groups',dict(C),flush=True)
for k,o in J.items():
 val=lambda p,j:[i[p][j]for i in o]
 print(k,len(o),'early scale', [round(statistics.median(val('scale',j)),3)for j in range(8)],'fold',[round(statistics.median(val('folds',j)),3)for j in range(8)],'opening pairs',[round(statistics.median(val('mizue',j)),3)for j in range(8)],flush=True)
 print(' representative', [(r['name'],r['e'],r['folds'],r['mizue']) for r in o[:3]],flush=True)
Path('tmp/leaf-unfold-survey.json').write_text(json.dumps(dict(master=H,steps=[0,1,3,5,9,13,21,33],groups=J),ensure_ascii=False,indent=2)+'\n')
