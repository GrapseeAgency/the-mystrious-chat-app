"""Release readback: use python3 Source/verify.py from the editable archive."""
from pathlib import Path
import json,hashlib,struct,subprocess,sys,math
p=Path(__file__).resolve().parent.parent
P=p/'Proof';S=p/'Source'
get=lambda k:json.loads((P/k).read_text())
sha=lambda k:hashlib.sha256(k.read_bytes()).hexdigest()
old=['0c28777b77ce7cc123edaa40ef6eb5c75c00479914f81e9699af3e9b482097c4','575d32140035439dc560ed9cae8810f6f611b1ab10c1aadebe3768583fc42b25']
f0=['Yoshino-Cork-Lines.blend','Yoshino-Cork-Lines-Profile.blend']
base=[sha(p/k)for k in f0]
r=[get(k)for k in ('Studio-surface.json','Profile-surface.json')]
assert r[0]['surfaces']==r[1]['surfaces'] and r[0]['attr']==r[1]['attr']==['yd_cork_chart','yd_cork_tissue']
assert [v['source_sha256']for v in r]==old and [v['output']for v in r]==f0
assert all(v['anchor_commit']=='2d0cbd197951336533741adda5da3aac40e7c339' for v in r)
assert len(r[0]['surfaces'])==1509 and r[0]['surfaces'][0]['id']=='TRUNK'
assert len({q['chart_sha']for q in r[0]['surfaces']})==1509
for v in r[0]['surfaces']:
 assert len(v['ring_formations'])==max(1,v['rings'])
 assert all(1<=f<=1702 for f in v['ring_formations'])
 assert len(v['ring_arc_m'])==len(v['radius_mm'])==len(v['ring_formations'])
 if v['rings']:
  assert sorted(v['ring_arc_m'])==v['ring_arc_m'] and v['ring_arc_m'][0]==0.
t=[v for v in r[0]['surfaces']if v['id']=='TRUNK'][0]
assert t["rings"]==10 and max(t["ring_formations"])-min(t["ring_formations"])>400 and t["integrated_collar"]["vertices"]==264
C=[get(k)for k in ('Numeric.json','Numeric-Profile.json')]
for i,v in enumerate(C):
 assert v['input'][f0[i]]==base[i] and old[i] in v['input'].values()
 assert v['rows']==len(v['preservation']['frames'])==27 and v['pose_range']==[1,1702]
 assert v['preservation']['tags']==1509
 xs={q['frame']:q['active_field_instances']for q in v['preservation']['frames']}
 assert xs[1382].get('03 • Axillary clusters',0)>xs[1456].get('03 • Axillary clusters',0)
 assert xs[1456].get('04 • Leaf fans',0)>0 and xs[1567].get('04 • Leaf fans',0)==0
 assert xs[1623].get('03 • Axillary clusters',0)==xs[1382].get('03 • Axillary clusters',0)
assert C[1]['preservation']['layout'][:3]==[780,1688,50]
matrix={}
images=set()
for i,kind in enumerate(('studio','portrait','before')):
 folder=kind.title()
 d=get(folder+'/'+kind+'.json');assert d['input']['sha256']==[base[0],base[1],old[0]][i]
 for r in d['frames']:
  img=P/folder/r['file'];blob=img.read_bytes()
  assert hashlib.sha256(blob).hexdigest()==r['sha256'] and list(struct.unpack('>II',blob[16:24]))==r['size'],img.name
  assert all(math.isfinite(v)for v in r['optics'])
  key=(r['view'],r['frame'])
  if kind=='studio':matrix[key]=r
  if kind=='before':
   peer=matrix[key]
   for k in ('matrix','size','station','frame','optics','samples'):assert r[k]==peer[k],(key,k)
   assert r['sha256']!=peer['sha256'],key
  images.add(img)
assert images==set(P.rglob('*.png'))
if (P/'Matched-Pixels.json').is_file():
 subprocess.run([sys.executable,str(S/'pixel_check.py'),'--verify'],check=True)
subprocess.run([sys.executable,str(S/'encode.py'),str(P),'--verify'],check=True)
print('PASS',len(images),'native stills and matched optical controls. Both editable input digests verified.')
