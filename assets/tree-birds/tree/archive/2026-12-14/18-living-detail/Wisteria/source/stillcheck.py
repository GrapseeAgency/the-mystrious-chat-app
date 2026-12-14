"""Verify the final stills and movie against proof descriptors. Run from the package directory."""
from pathlib import Path
import re,hashlib,json,subprocess
from PIL import Image
def h(file):return hashlib.sha256(Path(file).read_bytes()).hexdigest()
def read(name):return json.loads(Path(name+'.json').read_text())
base=read('kasaneiro-petals')['master']
master=h('Wisteria-Aoba.blend')
assert read('verified')['sha256']==master
assert read('aoba-petals')['master']==master
assert read('lineage')['source_SHA256']==base
assert read('lineage')['current_SHA256']==master
for probe in ('aoba-socket','repack-check','attachment-check','aoba-runners','margin-check','air-check','close-check','aoba-stations','wood-check'):
 assert read(probe)['master_sha256']==master
for v in ('aoba-pinna','sightlines','blade-checks','cutting-checks'):
 assert read(v)['master']==master
assert read('close-check')['movie_sha256']==h('Aoba-Through-the-Leaves.mp4')
assert read('throat-check')['aoba']['master']==master
checks=re.findall(r'(\d+):(\d+):(\d+):(\d+):((?:Kasaneiro|Aoba)-[\w-]+)',Path('source/proofs.sh').read_text())
assert {q.stem for q in Path('.').glob('*.png')}=={q[-1]for q in checks}
proof={}
for view,frame,samples,pct,tag in checks:
 path=Path(tag+'.png')
 with Image.open(path) as im:
  im.load();m=im.info
  assert m['Camera'].startswith(view+' ') and int(m['Frame'])==int(frame)
  assert int(m['cycles.ViewLayer.samples'])==int(samples)
  origin=tag.split('-')[0]
  assert m['Scene'].startswith(origin+' ') and 'File' not in m
  proof[path.name]=dict(camera=m['Camera'].encode('latin1').decode('utf8'),frame=int(frame),samples=int(samples),size=im.size,sha256=h(path),master=base if origin=='Kasaneiro' else master)
for name in ['Lifting','Tired','Release','Falling']:
 old,new=[proof[a+'-'+name+'.png'] for a in ('Kasaneiro','Aoba')]
 assert all(old[k]==new[k] for k in ['camera','frame','samples','size'])
 assert old['sha256']!=new['sha256']
print('Verified stills:',len(proof))
Path('still-check.json').write_text(json.dumps(dict(master_sha256=master,baseline_sha256=base,stills=proof),indent=2,ensure_ascii=False))

