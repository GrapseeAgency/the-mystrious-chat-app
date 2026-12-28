"""Fresh Dec28 Rhododendron terminal-vegetative source candidate.
Uses the actual original AP3 young lateral centerlines and cap rings.
No camera-facing ornaments, added mature leaves or independent clock.
The small donor is borrowed from the original main meristem anatomy; it
does not change that main donor, old RNG, graph, roots, or original leaf
scales. Source draft until actual paired surface contacts qualify it.
"""
import math,random
from collections import defaultdict
TARGETS=(3448,3449)
def center(points,ids):return tuple(sum(points[i][k]for i in ids)/len(ids)for k in range(3))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def mul(a,k):return tuple(x*k for x in a)
def norm(a):return math.sqrt(sum(x*x for x in a))
def unit(a):
 n=norm(a);assert n>1e-10;return mul(a,1/n)
def smooth(x):
 t=max(0.,min(1.,x));return t*t*(3-2*t)
def live_tip_poses(skin,points,frame):
 from plant_graph import length_fraction
 assert skin.slug=='rhododendron-arboreum'
 rings=defaultdict(list)
 for i,(a,k,j) in enumerate(skin.descriptors):
  if a in TARGETS:rings[a,k].append(i)
 out=[]
 for i in TARGETS:
  a=skin.axes[i];assert a.kind=='wood' and a.parent==0 and hasattr(a,'_living_parent_support')
  front=length_fraction(a,frame)
  if not(a.birth<frame<a.end and .025<front<.985):continue
  order=sorted(k for aa,k in rings if aa==i)
  cap=rings[i,order[-1]];assert len(cap)==skin.plans[i]['n']
  q=center(points,cap)
  # Use original advancing actual physical terminal ring and the truly
  # exposed preceding cambial ring, never a future dormant ring radius.
  live=[k for k in order if skin.plans[i]['us'][k]<=front]
  if not live:continue
  ref=max(live)
  c=center(points,rings[i,ref]);d=sub(q,c)
  if norm(d)<1e-6:continue
  tangent=unit(d)
  radius=sum(norm(sub(points[j],c))for j in rings[i,ref])/len(rings[i,ref])
  # Living shoot calibre governs actual meristem size; gradual emergence
  # begins after physical extension, then fades before the original
  # terminal mature tissue is established.
  scale=min(.88,max(.18,radius/.0035))*smooth((front-.025)/.11)*(1-smooth((front-.86)/.125))
  if scale<=1e-4:continue
  cap_radius=sum(norm(sub(points[j],q))for j in cap)/len(cap)
  inset=min(.00048,max(.00006,cap_radius*.5))
  seat=sub(q,mul(tangent,inset))
  out.append(dict(axis=i,stage_front=front,center=seat,cap_center=q,tangent=tangent,scale=scale,live_radius_m=radius,cap_radius_m=cap_radius,seat_inset_m=inset,donor_seed=skin.cfg['seed']+i*12407))
 return out
def terminal_donor(cfg,M,seed):
 # Isolated RNG: identical original main meristem remains unaffected.
 # Compact vegetative core and three miniature folding primordial
 # blades, not flower anatomy and not full-size early leaves.
 from organs import Geo,ellipsoid,leaf
 rng=random.Random(seed);g=Geo()
 ellipsoid(g,(0,0,.0065),(.00265,.00250,.0075),M['leaf_new'],10,7)
 for k in range(3):
  leaf(g,True,(0,0,.0035+k*.00115),k*2.399963,
       .0105+.0014*k,.0036,.0011,rng.uniform(1.0,1.22),rng,M,True)
 return g
