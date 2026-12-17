"""Check exact saved Studio at registered old before optics; external review art is temporary."""
import sys,json,hashlib
from PIL import Image,ImageDraw
import numpy as np
from pathlib import Path
W=Path(sys.argv[1]);A=Path(sys.argv[2])
base=W/'before';later=W/sys.argv[3]
J=lambda p:json.loads(p.read_text())
st=J(base/'Optics.json');nt=J(later/'Optics.json')
if A.is_dir():
 orig=J(A/'Studio-Build.json')
 assert orig['published_input']==st['sourced_body_sha256'] and orig['output_sha256']==nt['sourced_body_sha256']
n=len(st['frames']);assert n==len(nt['frames'])
board=Image.new('RGB',(860,292*n),(32,33,35));draw=ImageDraw.Draw(board)
summary=[]
for i,(old,new) in enumerate(zip(st['frames'],nt['frames'],strict=True)):
 for key in ('frame','shot','size','samples','projection','optics'):assert old[key]==new[key],key
 views=[]
 for j,(root,p,label)in enumerate(((base,old,'Published control'),(later,new,'Under the Young Wood'))):
  f=root/p['filename'];assert hashlib.sha256(f.read_bytes()).hexdigest()==p['sha256']
  im=Image.open(f).convert('RGB');views.append(np.asarray(im,dtype=np.int16));im.thumbnail((417,260))
  board.paste(im,(7+430*j+(417-im.width)//2,26+292*i));draw.text((11+430*j,8+292*i),f'{int(p["frame"])}  {label}',fill=(235,234,230))
 pix=np.abs(views[0]-views[1]).max(axis=-1)
 strong=int((pix>=16).sum());frame=int(old['frame'])
 # The exact handoff should be visually stable; later ground photos must show actual change.
 if frame==58: assert strong < .008*pix.size and float(pix.mean()) < .4,(frame,strong,float(pix.mean()))
 else: assert strong>110,(frame,strong)
 row=dict(frame=frame,shot=old['shot'],RGB_peak_delta_ge_16=strong,RGB_mean_peak_delta=float(pix.mean()),
        max_RGB_delta=int(pix.max()),source_image_sha256=[old['sha256'],new['sha256']],
        matched_projection=old['projection'],matched_optics=old['optics'],size=old['size'])
 summary.append(row)
 print(frame,strong,flush=True)
if A.is_dir():
 (A/'Matched-Optics.json').write_text(json.dumps(dict(parent_sha256=st['sourced_body_sha256'],current_sha256=nt['sourced_body_sha256'],
   captures=summary,visuals_permanently_archived=False,scope='Temporary macro camera is not part of either source file; same lens matrix at both sides.'),indent=2)+'\n')
board.thumbnail((840,876))
board.save(W/f'Young-Wood-{sys.argv[3]}-review.jpg',quality=90)
