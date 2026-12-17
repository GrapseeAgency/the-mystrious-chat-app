"""Registered image pairs and small review board, kept separate from source assets."""
from PIL import Image,ImageDraw
import numpy as np
import hashlib,json,sys
from pathlib import Path
D=Path(sys.argv[1]);A=Path(sys.argv[2])
rd=lambda p:json.loads(p.read_text())
p=rd(D/'before'/'before-patch-1447.json')
q=rd(D/'after'/'after-patch-1447.json')
old=rd(A/'Studio-Build.json')
assert old['input_sha256']==p['initial_body_sha256'] and old['output_sha256']==q['initial_body_sha256']
lm=Image.new('RGB',(820,600),(31,33,35));dr=ImageDraw.Draw(lm)
R=[]
for i,(a,b) in enumerate(zip(p['frames'],q['frames'],strict=True)):
 for key in ['frame','shot','width','height','samples','matrix','optics']:assert a[key]==b[key],key
 fields=[]
 for j,(meta,name,leg) in enumerate([(a,'before','Leaf Yield'),(b,'after','Reconstructed')]):
  path=D/name/meta['filename'];assert hashlib.sha256(path.read_bytes()).hexdigest()==meta['sha256']
  im=Image.open(path).convert('RGB');fields.append(np.asarray(im,dtype=np.int16));im.thumbnail((398,263))
  lm.paste(im,(5+410*j+(398-im.width)//2,26+294*i))
  dr.text((11+410*j,8+294*i),f'{int(a["frame"])}  {leg}',fill=(235,236,231))
 comp=np.max(np.abs(fields[0]-fields[1]),axis=2)
 f=int(a['frame']); prior={1447:7112,1688:7882}[f]
 pixels=int((comp>=16).sum()); assert pixels>200
 R.append(dict(frame=f,rgb_peak_delta_16_count=pixels,retained_previous_delta_count=prior,
      matches_retained_delta_count=pixels==prior,source_image_sha256=[a['sha256'],b['sha256']],
      camera_world=a['matrix'],optics=a['optics'],size=[a['width'],a['height']],cycles_samples=a['samples']))
(A/'Matched-Optics.json').write_text(json.dumps(dict(old_sha256=p['initial_body_sha256'],revision_sha256=q['initial_body_sha256'],frames=R,media_included=False),ensure_ascii=False,indent=2)+'\n')
lm.save(D/'What-Spring-Leaves-Reconstructed-Pocket.jpg',quality=92)
print([r['rgb_peak_delta_16_count'] for r in R])
