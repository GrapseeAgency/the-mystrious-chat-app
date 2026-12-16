"""Audit same optics and same native source frames for a private review reel."""
from pathlib import Path
import json,sys,hashlib,numpy as np
from PIL import Image
P,base,refs_dir,out=map(Path,sys.argv[1:5]);F=lambda n: json.loads(n.read_text());S=lambda n:hashlib.sha256(n.read_bytes()).hexdigest()
def pool(k):
 return sorted((P/k).glob('*.png'),key=lambda q: F(q.with_suffix('.json'))['frame'])
def png(q):
 return np.asarray(Image.open(q).convert('RGB'),dtype='i2')
def match(x,y,controls):
 a=F(x.with_suffix('.json'));b=F(y.with_suffix('.json'))
 if controls:
  keys={}
  for j in ('scene','layer','frame','camera','world','width','height','samples','shift_x','shift_y','lens','scale','exposure','focus','aperture'):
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
master=base/'SHA256SUMS';M=S(master)
assert M=='bd28a098a96d01fd247364d2d62222ca23c69be1e1be45329a2e61f37ecabdfc'
refs=dict((p,f)for f,p in (q.split('  ',1)for q in master.read_text().splitlines()))
a=base/'checks'/'matched-review.json'
assert S(a)==refs[a.relative_to(base).as_posix()]
expected={q['frame']:q for q in F(a)['inherited_controls']};cl=[]
for p in pool('control'):
 f=F(p.with_suffix('.json'))['frame'];assert f in expected
 x=refs_dir/p.name
 assert S(x)==expected[f]['after_sha256']
 r=match(x,p,True);r['previous_private_review_source']=x.name;cl.append(r)
assert len(cl)==2 and all(q['pixel_exact']for q in cl)
memo=dict(matched_motion=m,inherited_controls=cl,
 exact_base='3674feef1450254997316415746df4938d2f2c2f',previous_published_checksum_manifest=M,
 preview_exports='The private review files are not part of this source archive.',
 direct_native_control_note='Current native Cycles renders compared to the exact previously rendered native images from Breath in the Crown, using their hashes in the verified published proof ledger. Both are at the exact documented same frame and optics.')
out.write_text(json.dumps(memo,indent=2))
print('MATCHED FORK-WIND REVIEW',[(p['frame'],p['difference_gt3'])for p in m],[(p['frame'],p['pixel_exact'])for p in cl],flush=True)
