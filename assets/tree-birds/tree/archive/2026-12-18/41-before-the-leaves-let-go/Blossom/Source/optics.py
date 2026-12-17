"""Exact before/after native captures; review images remain outside the published source."""
import hashlib,json,sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
w,a=map(Path,sys.argv[1:3]);orchard=Path(sys.argv[3]) if len(sys.argv)>3 else w/'before-orchard';rows=[]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
sheet=Image.new('RGB',(920,1410),(24,29,23));d=ImageDraw.Draw(sheet)
for group,body in (('ages','Studio'),('orchard','Studio'),('portrait','Profile')):
 p=orchard if group=='orchard' else w/('before-'+group);q=w/('after-'+group)
 source=json.loads((a/f'{body}-Build.json').read_text())
 older=json.loads((p/'Optics.json').read_text())['rows'];newer=json.loads((q/'Optics.json').read_text())['rows']
 old={x['stage']:x for x in older}
 for y in newer:
  name=y['stage'];x=old[name]
  for k in ('stage','frame','camera','world','optics','canvas','samples'):assert x[k]==y[k],k
  assert (x['body_sha256'],y['body_sha256'])==(source['previous_sha256'],source['sha256'])
  ims=[]
  for x0,p0 in ((x,p),(y,q)):
   file=p0/x0['name'];assert sha(file)==x0['sha256'];ims.append(Image.open(file).convert('RGB'))
  dif=np.max(abs(np.asarray(ims[0],'i2')-np.asarray(ims[1],'i2')),axis=2)
  changed=int(np.sum(dif>=16));modest=int(np.sum(dif>=8))
  minimum={'first':8,'scaffold':70,'goldstart':20000,'goldmiddle':85,'portrait':250}[name]
  assert changed>=minimum,(name,changed,minimum)
  row=len(rows);offset=row*282
  for i,(im,label) in enumerate(zip(ims,['Exact previous','Before the Leaves Let Go'],strict=True)):
   im.thumbnail((432,257))
   d.text((i*460+7,offset+4),f'{name.title()} / F{x["frame"]} / {label}',fill='#f0dfbe')
   sheet.paste(im,(i*460+(460-im.width)//2,offset+19))
  rows.append(dict(stage=name,frame=x['frame'],body=body,unchanged_original_camera=x['camera'],canvas=x['canvas'],original_optics=x['optics'],
       exact_same_camera_matrix=x['world'],shooting_samples=x['samples'],original_and_after_master_sha=[x['body_sha256'],y['body_sha256']],
       original_and_after_render_sha=[x['sha256'],y['sha256']],strong_rgb16_delta_pixels=changed,rgb8_delta_pixels=modest))
  print(name,x['frame'],changed,modest,flush=True)
assert len(rows)==5
sheet.save(w/'Before-the-Leaves-Let-Go-native-comparison.jpg',quality=91)
(a/'Native-Optics.json').write_text(json.dumps(dict(native_optics_compared=rows,scope='Actual native rendering before/after exact views. The stills are review-only and not part of the source release.'),indent=2,ensure_ascii=False)+'\n')
