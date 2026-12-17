"""Matched exact reopened Studio and Profile evidence, private contact sheet and small manifest only."""
from pathlib import Path
import json,sys,hashlib
import numpy as np
from PIL import Image,ImageDraw
w,a=map(Path,sys.argv[1:3]);rows=[]
sheet=Image.new('RGB',(820,1070),(28,32,29));d=ImageDraw.Draw(sheet)
for group,b in [('nursery','Studio'),('canopy','Studio'),('return','Profile')]:
 before=w/f'before-{group}';after=w/f'after-{group}'
 anchor=json.loads((a/f'{b}-Build.json').read_text())
 q=json.loads((before/'Optics.json').read_text())['rows']
 p=json.loads((after/'Optics.json').read_text())['rows']
 for x,y in zip(q,p,strict=True):
  for k in ('stage','frame','camera','world','optics','canvas','samples'):assert x[k]==y[k],k
  assert x['body_sha256']==anchor['input_sha256']and y['body_sha256']==anchor['output_sha256']
  us=[];data=[]
  for z,m,title in ((before,x,'Published source'),(after,y,'The Last Drift')):
   f=z/m['name'];assert hashlib.sha256(f.read_bytes()).hexdigest()==m['sha256']
   im=Image.open(f).convert('RGB');data.append(np.asarray(im,dtype='i2'));im.thumbnail((396,241));us.append((im,title))
  count=np.max(np.abs(data[0]-data[1]),axis=-1)
  emitted=int(np.sum(count>=16))
  assert emitted>85,(x['stage'],emitted)
  pos=len(rows)*266
  for i,(im,title) in enumerate(us):
   hit=i*410+7
   d.text((hit+4,pos+3),f'{x["stage"].title()} / F{x["frame"]} / {title}',fill='#ecdac2')
   sheet.paste(im,(hit+(393-im.width)//2,pos+18))
  rows.append(dict(body=b,stage=x['stage'],native_frame=x['frame'],unchanged_optics=x['optics'],
    same_original_scene_camera=x['camera'],exact_same_world_camera=x['world'],canvas=x['canvas'],both_input_masters=[x['body_sha256'],y['body_sha256']],
    source_png_sha256s=[x['sha256'],y['sha256']],cpu_render_threads=[x.get('render_threads',4),y.get('render_threads',4)],rgb_delta16_pixels=emitted,rgb_delta8_pixels=int(np.sum(count>=8))))
  print(x['stage'],x['frame'],emitted,int(np.sum(count>=8)),flush=True)
assert len(rows)==4
sheet.save(w/'The-Last-Drift-native-comparison.jpg',quality=92)
r=dict(title='The Last Drift / exact native before and after',views=rows,
 scope='Actual native editable Studio and Profile rendered with exactly the same original optics. Image differences are a comparison guide, not a measured mass or climate rate.')
(a/'Matched-Optics.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
