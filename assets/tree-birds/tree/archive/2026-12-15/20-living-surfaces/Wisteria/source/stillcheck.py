"""Provenance of the released native photos and movie. Run from a separate package copy."""
from pathlib import Path as P
from PIL import Image
import json,re,hashlib,numpy as np
def read(file):return json.loads(P(file+'.json').read_text())
def h(file):
 with P(file).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
base='7ce6864f5b43df63ab98b27af185ed943d72055659dfb7540cc933a0cf67aed8'
master=h('Wisteria-Sprig.blend')
assert read('verified')['sha256']==master
assert read('lineage')['source_SHA256']==base and read('lineage')['current_SHA256']==master
for test in ('identity','seats'):
 assert read('fuyume-'+test)['master_sha256']==base
 assert read('sprig-'+test)['master_sha256']==master
for test in ('repack-check','bristles','attachment-check','sprig-runners','traces','air-check','close-check','sprig-stations','wood-check','wood-coverage'):
 assert read(test)['master_sha256']==master,test
for test in ('sprig-pinna','blade-checks','cutting-checks'):
 assert read(test)['master']==master,test
assert read('wood-coverage')['poses']==read('lineage')['nursery']['new_unconfirmed']
assert read('close-check')['movie_sha256']==h('Sprig-Before-Summer.mp4')
checks=re.findall(r'(\d+):(\d+):(\d+):(\d+):((?:Sprig|Fuyume)-[\w-]+)',P('source/proofs.sh').read_text())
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
  proof[path.name]=dict(camera=m['Camera'].encode('latin1').decode('utf8'),frame=int(frame),samples=int(samples),size=im.size,sha256=h(path),rgb_sha256=rgb,master=base if origin=='Fuyume' else master)
pairs=[]
for name in ['Sleeping','Unwrapping','Folded','Young-Leaf','New-Scar','Old-Cane','Scales','New-Stalk']:
 old,new=[proof[a+'-'+name+'.png']for a in ('Fuyume','Sprig')]
 assert all(old[k]==new[k]for k in ['camera','frame','samples','size'])
 assert old['rgb_sha256']!=new['rgb_sha256']
 with Image.open('Fuyume-'+name+'.png')as a,Image.open('Sprig-'+name+'.png')as b:
  diff=np.abs(np.asarray(b.convert('RGB'),dtype=np.int16)-np.asarray(a.convert('RGB'),dtype=np.int16))
  mask=diff.max(axis=-1)>10
  assert mask.any()
  pairs.append(dict(matched=name,frame=new['frame'],changed_pixels_above_10_of_255_on_any_rgb_channel=int(mask.sum()),pixel_count=mask.size))
print('Verified stills:',len(proof))
P('still-check.json').write_text(json.dumps(dict(master_sha256=master,baseline_sha256=base,stills=proof,controls=pairs,note="Matched-view differences include possible Cycles noise. They are not a visual-quality metric."),indent=2,ensure_ascii=False))
