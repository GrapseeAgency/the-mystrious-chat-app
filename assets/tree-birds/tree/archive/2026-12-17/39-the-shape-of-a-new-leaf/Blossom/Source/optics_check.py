"""Verify both exact native bodies' same registered camera shots; preserve only a small receipt."""
import sys,json,hashlib
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
w=Path(sys.argv[1]);a=Path(sys.argv[2]);phase=sys.argv[3]
current=phase=='after'
board=Image.new('RGB',(840,1270),(29,31,28));d=ImageDraw.Draw(board);rows=[]
for group in ('growth','close','return'):
 body='Profile'if group=='return'else'Studio'
 old=w/f'before-{group}';new=w/f'{phase}-{group}'
 prev=json.loads((old/'Optics.json').read_text());nxt=json.loads((new/'Optics.json').read_text())
 if current:
  stamp=json.loads((a/f'{body}-Build.json').read_text())
  assert stamp['input_sha256']==prev['input_sha'] and stamp['output_sha256']==nxt['input_sha']
 else:assert prev['input_sha']==nxt['input_sha']
 for before,after in zip(prev['frames'],nxt['frames'],strict=True):
  for q in ('shot','frame','native_cam','world','optics','size','samples'):assert before[q]==after[q],(group,q,before[q],after[q])
  ims=[];small=[]
  for path,m in ((old,before),(new,after)):
   f=path/m['filename'];assert hashlib.sha256(f.read_bytes()).hexdigest()==m['sha256']
   img=Image.open(f).convert('RGB');ims.append(np.asarray(img,dtype='i2'));img.thumbnail((409,225));small.append(img)
  diff=np.max(np.abs(ims[0]-ims[1]),axis=2);shot=before['shot']
  obvious=int(np.sum(diff>=16));moderate=int(np.sum(diff>=8))
  if shot=='scaffold':
   # Full old camera is distant. Confirm a real distributed difference within the registered plant region
   # rather than calling one high-contrast pixel or low-level scene-wide noise a pass.
   inside=int(np.sum(diff[80:552,90:391]>=8))
   assert obvious>=25 and moderate>=500 and inside>=.97*moderate,(shot,obvious,moderate,inside)
  else:assert obvious>=({'graft':24,'detail':60,'orchard':140,'portrait':120}[shot]),(shot,obvious)
  y=len(rows)*252+8
  for i,(img,label) in enumerate(zip(small,('Published original','The Shape of a New Leaf'))):
   x=i*420+5;d.text((x+4,y),f'{shot} f{before["frame"]:g} / {label}',fill='#f3eedb')
   board.paste(img,(x+(410-img.width)//2,y+16))
  rows.append(dict(view=body,frame=before['frame'],shot=shot,original_native_camera=before['native_cam'],
   native_optics=before['optics'],exact_world_camera=before['world'],size=before['size'],strong_rgb_delta_pixels=obvious,
   near_rgb_delta_pixels=int(np.sum(diff>=8)),original_canonical_input=prev['input_sha'],comparison_input=nxt['input_sha'],
   image_hashes=[before['sha256'],after['sha256']]))
  print(shot,before['frame'],obvious,flush=True)
assert len(rows)==5
p=w/f'The-Shape-of-a-New-Leaf-{phase}-checked.jpg';board.save(p,quality=91)
if current:
 j=json.loads((w/'close-site.json').read_text())
 destination=a/'Matched-Viewing.json'
 payload=json.dumps(dict(exact_views=rows,temporary_original_leaf_anchor=j,
   scope='Both exact shipped Blender bodies reopened. Original cameras unchanged; temporary macro registered actual original leaf pivot and not saved. Image deltas are descriptive, not canopy area or physical-device claims.'),ensure_ascii=False,indent=2)+'\n'
 if destination.exists():assert destination.read_text()==payload
 else:destination.write_text(payload)
