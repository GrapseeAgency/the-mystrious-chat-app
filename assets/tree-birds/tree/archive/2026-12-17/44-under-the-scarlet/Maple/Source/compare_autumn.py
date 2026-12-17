"""Quantify fixed-camera canopy color changes and exact protected optical poses."""
from pathlib import Path
from PIL import Image
import numpy as np,json,hashlib,sys
p,q,r,role,*shots=sys.argv[1:];P=Path(p);Q=Path(q);R=Path(r)
H=lambda x:hashlib.file_digest(x.open('rb'),'sha256').hexdigest()
colors={}
S=[]
def minimum(opt):return 150 if opt=='phone'else 450
for u in shots:
 frame,opt=u.split(':');f=int(frame);n=f'{f}-{opt}.png'
 src=[d/n for d in (P,Q)]
 a,b=[json.loads(x.with_suffix('.json').read_text())for x in src]
 assert all(x['media_sha256']==H(y)for x,y in zip((a,b),src))and a['settings']==b['settings']and a['role']=='before'and b['role']==role
 if role=='trial':assert a['source_sha256']==b['source_sha256']and b['trial_not_saved']
 else:assert role=='after'and a['source_sha256']!=b['source_sha256']and not b['trial_not_saved']
 pix=[np.asarray(Image.open(x).convert('RGB'),dtype='i2')for x in src]
 ch=[np.asarray(Image.open(x).convert('HSV'))for x in src]
 X,Y=pix;h,w,_=X.shape;d=np.abs(X-Y).max(-1);fraction=float((d>4).mean());yy,xx=np.where(d>4)
 roi=np.zeros((h,w),dtype=bool)
 if opt=='phone':r0=(.057,.29,.957,.64)
 else:r0=(.055,.025,.948,.725)
 x0,y0,x1,y1=r0;roi[int(y0*h):int(y1*h),int(x0*w):int(x1*w)]=1
 def bands(e):
  hue,sat,val=e.transpose(2,0,1);m=(sat>76)&(val>37)
  red=m&((hue<19)|(hue>248))
  yellow=m&(hue>=19)&(hue<=49);green=m&(hue>49)&(hue<=115)
  return red,yellow,green
 aa,ap,ag=bands(ch[0]);ba,bp,bg=bands(ch[1]);was=aa&roi
 stays_red=int((was&ba).sum());shifted_yellow=int((was&bp).sum());shifted_green=int((was&bg).sum());prior=int(was.sum())
 k=dict(before=a,after=b,frame=f,optic=opt,changed_pixels_over_threshold_4=len(xx),fraction_over_threshold_4=fraction,
     changed_bounds_px=([int(xx.min()),int(yy.min()),int(xx.max()),int(yy.max())]if len(xx)else None),crown_proxy_roi=r0,before_red_in_region=prior,
     previously_red_now_gold_or_olive_px=shifted_yellow+shifted_green,previously_red_still_red_px=stays_red,
     percent_old_red_retains_old_band=(100*stays_red/max(1,prior)),protected_non_autumn=f in (760,2846,2897,3004,3033),
     original_framing_exact=True,pixel_arrays_exact=bool(np.array_equal(X,Y)))
 print('SCARLET OPTICS',f,opt,'changed',len(xx),'past red',prior,'retained',stays_red,'newly olive/gold',shifted_yellow+shifted_green,'identical',k['pixel_arrays_exact'],flush=True)
 if k['protected_non_autumn']:assert fraction<=.0005,(f,opt,fraction)
 if f==2972:
  assert prior>450 and shifted_yellow+shifted_green>minimum(opt) and stays_red>max(200,.18*prior),(f,opt,prior,shifted_yellow,shifted_green,stays_red)
 S.append(k)
with R.open('x')as z:json.dump(dict(role=role,matched_pairs=S,scope='Actual paired native Blender stills. Hue bands are a fixed image measurement over a crown-region proxy, not literal counts of leaves or a continuous film.'),z,indent=2,ensure_ascii=False);z.write('\n')
