"""Read the original flower donors and their already-authored falling twins."""
from pathlib import Path
import hashlib,json,collections,bpy
D=bpy.data;s=bpy.context.scene
PRE='0073adb300135603a6650c880cd1eae89317bc802410f1e38221ac01169a21ed'
with Path(D.filepath).open('rb')as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
assert sha==PRE and s.name.startswith('Sawa •')
p=next(c for c in D.collections if c.name.startswith('01  /  Standard'))
air=next(c for c in p.children if c.name.startswith('21  /  Aoba'))
rows=[];tag=collections.Counter()
for z in sorted(air.objects,key=lambda o:o.name):
 n=z['Aoba · flower'];o=D.objects[n]
 assert z.data==o.data and z.parent is None and o.parent.name==z['Aoba · source spray']
 assert len(z.data.vertices)==157 and len(z.data.polygons)==107
 assert len(o.data.shape_keys.key_blocks)>=2 and z.rotation_mode=='QUATERNION'
 f,l,k=(int(z['Aoba · '+q])for q in ('launch','landing','clears'))
 assert int(o['Aoba · launch'])==f and f<l<k<880
 old=[m.name for m in o.modifiers]
 opts=[m.name for m in o.modifiers if m.name.startswith(('Fusa · bending','Uke · live sepal skin'))]
 assert all(m.type=='NODES' for m in o.modifiers if m.name in opts)
 tag[(tuple(old),tuple(m.name for m in z.modifiers))]+=1
 rows.append({'attached':o.name,'flying':z.name,'original_cluster':o.parent.name,'mesh':z.data.name,'launch':f,'land':l,'last':k,
   'attached_modifiers':old,'existing_air_modifiers':[m.name for m in z.modifiers],
   'study_fusa_uke_stack':opts})
assert len(rows)==296
cam=next((o for o in s.objects if o.type=='CAMERA' and o.name.startswith('67 ·')),None)
prior_lens={'camera':cam.name,'actor':cam.get('Flower'),'air':cam.get('Air control'),'first':cam.get('Cast frame'),'land':cam.get('Land frame')} if cam else None
ans={'parent_sha256':sha,'existing_release_lens':prior_lens,'native_release_count':len(rows),'candidates_for_same_surface':sum(bool(q['study_fusa_uke_stack'])for q in rows),'event_roster':rows,
 'scope':'Earlier native Aoba flying twins of the actual live florets. No scene changes; only exact parent surface treatment, shared mesh identity and existing release dates.'}
Path('release-roster.json').write_text(json.dumps(ans,ensure_ascii=False,indent=2)+'\n')
print('RELEASE ROSTER',len(rows),ans['candidates_for_same_surface'],flush=True)
for k,n in tag.items():print('STACK',n,k,flush=True)
print('638..',[(q['attached'],q['flying'],q['launch'],q['land'])for q in rows if q['study_fusa_uke_stack']][:12],flush=True)
