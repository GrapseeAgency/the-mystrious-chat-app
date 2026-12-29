"""Existing Cam juvenile upper secondary extension axis 2614, six original
alternate blade stations. Only five already opening leaves receive same
qualified Camellia preformed development curve, birth-frame 3798 unchanged.
This is a distinct source candidate, not retroactive growth timestamps."""
from floral_ap3_camellia_young_alternate_blade_unfold_dec28 import factors,smooth
from floral_ap3_source_vector_double_dec28 import Vector as V
TARGETS={3793,3794,3795,3796,3797}
def apply(g,i,s,w,frame):
 if i not in TARGETS:return g
 assert s.get('individual_upper')and s['axis']==2614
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
