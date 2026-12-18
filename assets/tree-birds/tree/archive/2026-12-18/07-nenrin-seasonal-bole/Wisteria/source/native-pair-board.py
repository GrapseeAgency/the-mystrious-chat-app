"""Assemble stock native before/after optics taken at the same unclipped winter-bole lens."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np,sys,hashlib,json,io
P=Path(sys.argv[1])
f=978
old,new=[P/f'close-{f:04d}-{v}.png'for v in ('old','new')]
I=[Image.open(q).convert('RGB')for q in (old,new)]
before,after=(json.loads(x.with_suffix('.json').read_text())for x in (old,new))
assert before['camera']==after['camera'] and before['resolution']==after['resolution'] and before['root_sample_count']==after['root_sample_count']
assert after['source_variant']=='new' and before['source_variant']=='old'
with (P.parent.parent/'Wisteria-Nenrin-direct.blend').open('rb')as fh:
 assert after['source_sha256']==hashlib.file_digest(fh,'sha256').hexdigest()
a,b=[np.asarray(q,dtype='i')for q in I]
d=np.max(np.abs(a-b),axis=2)
changed=int((d>8).sum());assert changed>350,changed
coords=np.where(d>12)
font=Path('/usr/share/fonts/truetype/dejavu')
ser=lambda size:ImageFont.truetype(str(font/'DejaVuSerif.ttf'),size)
sans=lambda size:ImageFont.truetype(str(font/'DejaVuSans.ttf'),size)
C=Image.new('RGB',(1260,910),'#edeae0')
z=ImageDraw.Draw(C);z.text((42,25),'Nenrin',font=ser(58),fill='#282f28')
z.text((273,49),'The same vine carries more wood into winter',font=sans(26),fill='#323832')
for i,(m,t)in enumerate(zip(I,['Utsuroi | original mature width','Nenrin | the same wood after summer growth'])):
 left=42+600*i
 m.thumbnail((574,684));C.paste(m,(left,122));z.rectangle((left-1,121,left+m.width,122+m.height),outline='#a1a198')
 z.text((left,821),t,font=sans(19),fill='#282f28')
z.text((42,873),'Matched stock Blender frame 978 | identical lighting, camera and wood pigment',font=sans(18),fill='#62685f')
out=P/'Nenrin-Winter-Native-Comparison.jpg'; data=io.BytesIO()
C.save(data,format='JPEG',quality=92,subsampling=0,optimize=True)
if out.exists():assert out.read_bytes()==data.getvalue()
else:
 with out.open('xb')as fh:fh.write(data.getvalue())
def rec(p):
 with p.open('rb')as f:return dict(name=p.name,bytes=p.stat().st_size,sha256=hashlib.file_digest(f,'sha256').hexdigest())
q=dict(source_frame=f,
 exact_published_parent_sha256='58b615e05782fac2f8d203bd7f8de9fd8afab84ee19897d564a2bdd4f4988566',
 exact_new_native_save_sha256=after['source_sha256'],matched_source_actor_inventory_count=after['root_sample_count'],
 old_and_new=[rec(old),rec(new)],identical_lens=json.loads((P/'lens-978.json').read_text()),source_dimensions=[a.shape[1],a.shape[0]],
 distinct_pixels_gt8=changed,max_delta=int(d.max()),
 delta_bounds=[int(coords[1].min()),int(coords[0].min()),int(coords[1].max()),int(coords[0].max())]if len(coords[0])else None,
 temporary_review_comparison=rec(out),scope='Stock Blender native matched optical render; held winter position after earlier real geometry growth in the edit. Not an app capture, measured specimen, or painted overlay.')
(P/'nenrin-optical-checks.json').write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(q,ensure_ascii=False))
