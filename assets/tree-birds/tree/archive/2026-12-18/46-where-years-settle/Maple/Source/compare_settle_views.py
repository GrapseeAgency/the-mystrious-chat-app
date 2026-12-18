"""Matched native pixel checks of actual porosity and untouched seasonal controls."""
from pathlib import Path
from PIL import Image
import numpy as np,json,hashlib,sys
P,Q,out=map(Path,sys.argv[1:4]);role=sys.argv[4];shots=sys.argv[5:]
H=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
assert role in ('trial','after')and len(shots)>0 and not out.exists()
result={}
for s in shots:
 b=[p/(s+'.png')for p in (P,Q)];a,c=[json.loads(x.with_suffix('.json').read_text())for x in b]
 assert a['settings']==c['settings'] and a['role']=='before'and c['role']==role and (a['master_sha256']==c['master_sha256'])==(role=='trial')
 assert all(g['png_sha256']==H(p)for g,p in zip((a,c),b))
 X,Y=[np.asarray(Image.open(p).convert('RGB'),dtype=np.int16)for p in b]
 d=np.abs(X-Y).max(axis=-1);h,w=d.shape;yy,xx=np.where(d>4)
 low={'winter-orchard':.70,'winter-detail':.08,'winter-phone':.57,'young-winter':.52}.get(s)
 floor=np.arange(h)[:,None]>=h*(low or 0.)
 C=[]
 for p in b:
  hue,sat,v=np.asarray(Image.open(p).convert('HSV')).transpose(2,0,1)
  orange=((hue<24)|(hue>=252))&(sat>82)&(v>34)
  C.append(orange)
 A={'before':a,'after':c,'changed_rgb_over_4':len(xx),'exact_pixels':bool(np.array_equal(X,Y)),
    'ground_mask_row_fraction':low,'changed_in_ground':int(((d>4)&floor).sum()),'largest_rgb_change':int(d.max()),
    'changed_bounds':[int(xx.min()),int(yy.min()),int(xx.max()),int(yy.max())]if len(xx)else None,
    'prior_orange_pixels_becoming_turf_or_neutral_in_proxy_region':int((C[0]&~C[1]&(d>4)&floor).sum())}
 if s=='summer-control':assert A['exact_pixels'],A
 else:
  small={'winter-orchard':1200,'winter-detail':4000,'winter-phone':200,'young-winter':30}[s]
  assert A['changed_rgb_over_4']>=small and A['changed_in_ground']/max(1,A['changed_rgb_over_4'])>=.94,A
 result[s]=A
 print('SETTLED OPTICAL CHECK',s,len(xx),'in ground',A['changed_in_ground'],'old bright orange now breaks',A['prior_orange_pixels_becoming_turf_or_neutral_in_proxy_region'],'exact',A['exact_pixels'],flush=True)
with out.open('x')as f:json.dump(dict(role=role,matched_views=result,scope='Native fixed views. Ground and hue masks are optical proxies, not a count of leaves or decomposition measurements.'),f,indent=2,ensure_ascii=False);f.write('\n')
