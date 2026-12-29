"""Actual existing Camellia alternate evergreen juvenile blade expansion.
Leaf primordia develop inside vegetative Camellia buds, unfold along the
existing leafy shoot (Camellia horticultural primary research). Early
elliptic preformed lamina extends longitudinally and across breadth,
without changing original leaf birth/scale/fade/site or actual petiole.
No new leaves, no camera-facing aim, no Rhodo whorl logic.
"""
import math
from floral_ap3_source_vector_double_dec28 import Vector as V
TARGETS={3758,3759,3760,3799,3761,3800,3808,3777}
def smooth(t):t=max(0.,min(1.,t));return t*t*(3-2*t)
def factors(s,w,frame):
 if frame<s['birth']or frame>s['birth']+17 or not(.06<w<1):return 1.,1.
 dose=math.sin(math.pi*w)*smooth((w-.06)/.12)
 # Camellia elliptic leaf breadth follows shortly; retain broad oval
 # outline rather than early Rhododendron elongated narrow blade.
 return min(1.,w+.18*dose)/w,min(1.,w+.12*dose)/w
def apply(g,i,s,w,frame):
 if i not in TARGETS:return g
 assert s.get('individual_upper')and s['axis']in(0,2610,2611)
 L,W=factors(s,w,frame)
 if L==W==1:return g
 old=list(g.v[:18]);faces=list(g.f)
 a=sum((V(v)for v in g.v[:6]),V((0,0,0)))/6
 pivot=sum((V(v)for v in g.v[12:18]),V((0,0,0)))/6
 X=(pivot-a).normalized();Y=V((-X[1],X[0],0.)).normalized()
 extent=max((V(v)-pivot).dot(X)for v in g.v[18:]);assert extent>.02
 for j in range(18,len(g.v)):
  p=V(g.v[j]);d=p-pivot;x=d.dot(X);y=d.dot(Y)
  t=smooth(x/max(.003,.14*extent))
  g.v[j]=tuple(p+X*(x*(L-1)*t)+Y*(y*(W-1)*t))
 assert g.v[:18]==old and g.f==faces
 return g
