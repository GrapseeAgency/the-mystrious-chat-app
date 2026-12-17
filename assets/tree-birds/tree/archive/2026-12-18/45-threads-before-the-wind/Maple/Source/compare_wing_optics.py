"""Compare matched native fruit photographs, not synthetic or display-colour proxy renders."""
from pathlib import Path
from PIL import Image
import numpy as np,json,hashlib,sys
left,right,out=map(Path,sys.argv[1:4]);role=sys.argv[4];modes=sys.argv[5:]
assert role in ('trial','after')and modes and not out.exists()
H=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
R={}
for m in modes:
 a,b=[json.loads((p/(m+'.json')).read_text())for p in (left,right)]
 assert a['role']=='before'and b['role']==role and a['settings']==b['settings']
 assert (a['source_sha256']==b['source_sha256'])==(role=='trial')
 fn=[p/(m+'.png')for p in (left,right)]
 assert all(H(v)==x['png_sha256'] for v,x in zip(fn,(a,b)))
 X,Y=[np.asarray(Image.open(f).convert('RGB'),dtype='i2')for f in fn]
 d=np.abs(X-Y).max(axis=2);j,i=np.where(d>5)
 s=np.any(X!=Y,axis=2);ys,xs=np.where(s)
 box=[int(i.min()),int(j.min()),int(i.max()),int(j.max())]if len(i)else None
 roi={'fresh':(163,186,438,380),'fresh_oblique':(157,147,470,404)}.get(m)
 if roi:
  x,y,u,v=roi;word=d[y:v,x:u];inside=int((word>5).sum());assert inside>=55 if m=='fresh'else inside>=12
  assert inside/max(1,len(i))>.79,(m,inside,len(i))
 else:
  inside=None;assert np.array_equal(X,Y),(m,int(s.sum()),int(d.max()))
 R[m]=dict(before=a,after=b,exact_pixel_match=bool(np.array_equal(X,Y)),above_five_rgb_px=len(i),any_rgb_change_px=len(xs),
   crop_for_fruit_check=roi,within_fruit_crop_above_five_rgb_px=inside,changed_bounding_box_at_five=box,
   pixel_max_channel_shift=int(d.max()))
 print('EXACT WING OPTICS',m,len(i),inside,'maximum difference',d.max(),'bit-identical',R[m]['exact_pixel_match'],flush=True)
with out.open('x')as f:json.dump(dict(role=role,native_matched_poses=R,scope='Measured native Blender pixels at fixed original lenses. Bounds and counts are optical evidence, not an object/wing census.'),f,ensure_ascii=False,indent=2);f.write('\n')
