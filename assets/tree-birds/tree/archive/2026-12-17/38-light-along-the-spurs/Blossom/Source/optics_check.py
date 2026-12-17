"""Validate exact register and make a temporary board, not a publication member."""
import sys,json,hashlib
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
W=Path(sys.argv[1]);A=Path(sys.argv[2]);mode=sys.argv[3]
packs=[('before-garden','trial-garden' if mode=='trial'else'final-garden'),('before-close','trial-close'if mode=='trial'else'final-close')]
body=json.loads((A/'Studio-Build.json').read_text())if mode=='final'else None
board=Image.new('RGB',(850,1070),(31,32,34));draw=ImageDraw.Draw(board)
audit=[]
for type_,(base,current)in zip(('orchard','close'),packs):
 old=json.loads((W/base/'Optics.json').read_text());new=json.loads((W/current/'Optics.json').read_text())
 if body:
  assert body['input_sha256']==old['source_sha256'] and body['output_sha256']==new['source_sha256']
 pairs=list(zip(old['frames'],new['frames'],strict=True));assert len(pairs)==2
 for i,(b,a)in enumerate(pairs):
  z=i if type_=='orchard'else i+2
  for q in ['frame','shot','size','samples','world','optics']:assert b[q]==a[q],q
  data=[]
  for s,(name,t,leg) in enumerate([(base,b,'Published reference'),(current,a,'Light Along the Spurs')]):
   f=W/name/t['filename'];assert hashlib.sha256(f.read_bytes()).hexdigest()==t['sha256']
   im=Image.open(f).convert('RGB');data.append(np.asarray(im,'i2'));im.thumbnail((405,245))
   dx=6+s*425;dy=10+265*z
   board.paste(im,(dx+(405-im.width)//2,dy+15));draw.text((dx+5,dy),f"{t['shot']} / {int(t['frame'])} / {leg}",fill=(243,238,225))
  delta=np.max(np.abs(data[0]-data[1]),axis=-1)
  N=int((delta>=16).sum());fine=int((delta>=8).sum())
  assert N>125,(type_,a['frame'],N)
  row=dict(view=type_,native_frame=a['frame'],shot=a['shot'],rgb_max_delta_ge_16_pixels=N,rgb_max_delta_ge_8_pixels=fine,
   source_camera_world=b['world'],source_optics=b['optics'],source_size=b['size'],rendered_image_hashes=[b['sha256'],a['sha256']])
  audit.append(row)
  print(row['view'],row['native_frame'],row['shot'],N,flush=True)
board.thumbnail((820,1020))
board.save(W/f'Light-Along-the-Spurs-{mode}-review.jpg',quality=91)
if body:
 (A/'Matched-Optics.json').write_text(json.dumps(dict(prior_sha=body['input_sha256'],current_sha=body['output_sha256'],
   matches=audit,purpose='True native matched blossom aperture optics from the sealed Studio. Temporary photos not Git members; no new scene camera.'),indent=2)+'\n')
