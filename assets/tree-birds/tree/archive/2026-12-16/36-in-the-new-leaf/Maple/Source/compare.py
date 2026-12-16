"""Matched optical and pixel proof ledger, with proof-only preview contact sheet."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import hashlib,json,sys
import numpy as np
before,after,ledger,board=map(Path,sys.argv[1:])
matches=sorted({p.stem for p in before.glob('*.png')}&{p.stem for p in after.glob('*.png')})
assert matches
h=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
def mask(P):
    r,g,b=np.moveaxis(P.astype('f'),-1,0)
    return (g>r*1.08)&(g>b*1.16)&(g>39)
rows=[]
for name in matches:
    p=before/(name+'.png');q=after/(name+'.png')
    a=json.loads(p.with_suffix('.json').read_text());b=json.loads(q.with_suffix('.json').read_text()); assert a==b
    A=np.asarray(Image.open(p).convert('RGB')); B=np.asarray(Image.open(q).convert('RGB'))
    d=np.abs(B.astype('i2')-A.astype('i2'));active=d.max(axis=-1)>3; old_green=mask(A)
    delta=(B.astype('f')-A.astype('f'))[active]
    hit=old_green&active
    samples=np.where(active)
    r=dict(key=name,setting=a,old_sha256=h(p),new_sha256=h(q),pixel_exact=not bool(np.any(d)),mean_abs_difference=float(d.mean()),
        peak_abs_difference=int(d.max()),pixel_count=int(active.size),pixels_changed_more_than_three=int(active.sum()),
        changed_old_green_pixels=int(hit.sum()),rgb_mean_delta_over_changed=list(map(float,delta.mean(0)))if len(delta)else[0.,0.,0.],
        bbox_xyxy=[int(samples[1].min()),int(samples[0].min()),int(samples[1].max()),int(samples[0].max())]if active.any()else None)
    rows.append(r)
ledger.write_text(json.dumps(rows,indent=2))
items=sorted([r for r in rows if not r['pixel_exact']],key=lambda v:v['setting']['frame'])
if not items:sys.exit(0)
W,H=510,415
im=Image.new('RGB',(W*2,H*len(items)+66),'#f1ede1');d=ImageDraw.Draw(im)
font='/usr/share/fonts/truetype/dejavu/'
ttl=ImageFont.truetype(font+'DejaVuSerif.ttf',29); cap=ImageFont.truetype(font+'DejaVuSans-Bold.ttf',14); body=ImageFont.truetype(font+'DejaVuSans.ttf',15)
d.text((22,16),'Maple  /  In the New Leaf',font=ttl,fill='#232f25')
d.text((588,29),'DIRECT  BLENDER  •  MATCHED  CAMERA',font=cap,fill='#805643')
for i,r in enumerate(items):
    name=r['key'];y=66+i*H
    for x,folder,label in ((0,before,'PUBLISHED BASELINE'),(W,after,'SAME LEAF · ITS OWN OPENING')):
        d.text((x+24,y+8),label,font=cap,fill='#805643')
        f=Image.open(folder/(name+'.png')).convert('RGB')
        f.thumbnail((W-48,H-68),Image.Resampling.LANCZOS)
        im.paste(f,(x+(W-f.width)//2,y+37))
        v=r['setting']
        d.text((x+24,y+H-27),f"{name.replace('-',' ').title()}  ·  Blender frame {v['frame']:04d}",font=body,fill='#31392e')
im.save(board)
