"""Provenance of the released native photos and movie. Run from a separate package copy."""
from pathlib import Path as P
from PIL import Image
import json,re,hashlib
def read(file):return json.loads(P(file+'.json').read_text())
def h(file):
 with P(file).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
base='8bf00ea1ffe5670188f96399fdd74b74bb59239ec400c44d176b834b82f5b346'
master=h('Wisteria-Fuyume.blend')
assert read('verified')['sha256']==master
assert read('lineage')['source_SHA256']==base and read('lineage')['current_SHA256']==master
for test in ('identity','seats'):
 assert read('aoba-'+test)['master_sha256']==base
 assert read('fuyume-'+test)['master_sha256']==master
for test in ('repack-check','attachment-check','fuyume-runners','traces','air-check','close-check','fuyume-stations','wood-check','wood-coverage'):
 assert read(test)['master_sha256']==master,test
for test in ('fuyume-pinna','blade-checks','cutting-checks'):
 assert read(test)['master']==master,test
assert read('wood-coverage')['poses']==read('lineage')['nursery']['new_unconfirmed']
assert read('close-check')['movie_sha256']==h('Fuyume-The-Vacant-Place.mp4')
checks=re.findall(r'(\d+):(\d+):(\d+):(\d+):((?:Fuyume|Aoba)-[\w-]+)',P('source/proofs.sh').read_text())
assert {q.stem for q in P('.').glob('*.png')}=={q[-1]for q in checks}
proof={};unique=set()
for view,frame,samples,pct,tag in checks:
 path=P(tag+'.png')
 with Image.open(path) as im:
  im.load();m=im.info
  assert m['Camera'].startswith(view+' ') and int(m['Frame'])==int(frame)
  assert int(m['cycles.ViewLayer.samples'])==int(samples)
  origin=tag.split('-')[0]
  assert m['Scene'].startswith(origin+' ') and 'File' not in m
  rgb=hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()
  assert rgb not in unique,tag
  unique.add(rgb)
  proof[path.name]=dict(camera=m['Camera'].encode('latin1').decode('utf8'),frame=int(frame),samples=int(samples),size=im.size,sha256=h(path),rgb_sha256=rgb,master=base if origin=='Aoba' else master)
for name in ['First-Winter','First-Return','Gold','Bare']:
 old,new=[proof[a+'-'+name+'.png']for a in ('Aoba','Fuyume')]
 assert all(old[k]==new[k]for k in ['camera','frame','samples','size'])
 assert old['rgb_sha256']!=new['rgb_sha256']
print('Verified stills:',len(proof))
P('still-check.json').write_text(json.dumps(dict(master_sha256=master,baseline_sha256=base,stills=proof),indent=2,ensure_ascii=False))
