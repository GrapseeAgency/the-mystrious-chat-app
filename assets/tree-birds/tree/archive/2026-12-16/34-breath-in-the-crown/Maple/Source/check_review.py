"""Audit same optics and same native source frames for a private review reel."""
from pathlib import Path
import json,sys,hashlib,numpy as np
from PIL import Image
P,base,out=map(Path,sys.argv[1:4]);F=lambda n: json.loads(n.read_text());S=lambda n:hashlib.sha256(n.read_bytes()).hexdigest()
def pool(k):
 return sorted((P/k).glob('*.png'),key=lambda q: F(q.with_suffix('.json'))['frame'])
def png(q):
 return np.asarray(Image.open(q).convert('RGB'),dtype='i2')
def match(x,y,controls):
 a=F(x.with_suffix('.json'));b=F(y.with_suffix('.json'))
 if controls:
  keys={'fstop':'aperture'}
  for j in ('scene','layer','frame','camera','world','width','height','samples','shift_x','shift_y','lens','scale','exposure','focus','fstop'):
   assert a[j]==b[keys.get(j,j)],(j,a[j],b[keys.get(j,j)])
 else:
  assert a==b,(x.name,y.name,[(k,a[k],b[k])for k in a if a[k]!=b[k]])
 p,q=png(x),png(y)
 z=np.abs(p-q);ys,xs=np.where(z.max(axis=2)>3);span=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())]if len(xs)else[]
 return dict(frame=a['frame'],camera=a['camera'],before_sha256=S(x),after_sha256=S(y),pixel_exact=not z.any(),
       difference_gt3=int(len(xs)),peak_difference=int(z.max()),mean_difference=float(z.mean()),bbox_gt3=span,identical_native_optics=True)
before=pool('before');after=pool('after')
assert [p.name for p in before]==[p.name for p in after]and len(before)==12
m=[match(x,y,False)for x,y in zip(before,after)]
for k in ('YG','SW'):
 az=[q for q in m if q['camera']==k]
 assert len(az)==6 and sum(q['difference_gt3']>=45 for q in az)>=4,(k,az)
 assert [q['frame']for q in az]==list(range(az[0]['frame'],az[0]['frame']+6))
master=base/'SHA256SUMS'; M=S(master)
assert M=='2d8d80e4e9b64a89d14b1f34d9876f72ff1d5b1a00db4dfe07f87c714307e46c'
refs=dict((p,f)for f,p in (q.split('  ',1)for q in master.read_text().splitlines()))
cl=[]
for old,new in zip(('cycle-02-MC2982','cycle-03-MC3004'),('controls-00-MC2982','controls-01-MC3004')):
 x=base/'Proof'/'Portrait'/(old+'.png');y=P/'control'/(new+'.png')
 for d in (x,x.with_suffix('.json')):assert S(d)==refs[d.relative_to(base).as_posix()]
 r=match(x,y,True);r['published_reference']='Proof/Portrait/'+x.name;cl.append(r)
assert all(q['pixel_exact']for q in cl)
memo=dict(matched_motion=m,inherited_controls=cl,
 exact_base='38c066b04b01bfd49e6fee9009138f3b169c609e',previous_published_checksum_manifest=M,
 preview_exports='Only temporary private review outputs; pixel files are not stored in the release archive.',
 direct_native_control_note='Current Cycles renders compared with same-frame published A Leaf Seat controls after checking the original PNG and optics receipt against its signed main archive manifest.')
out.write_text(json.dumps(memo,indent=2))
print('MATCHED BREATH REVIEW',[(p['frame'],p['difference_gt3'])for p in m],[(p['frame'],p['pixel_exact'])for p in cl],flush=True)
