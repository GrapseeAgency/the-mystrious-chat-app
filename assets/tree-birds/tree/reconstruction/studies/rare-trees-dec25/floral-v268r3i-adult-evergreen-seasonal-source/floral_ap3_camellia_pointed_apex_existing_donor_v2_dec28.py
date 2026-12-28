"""Cam actual pointed apex donor V2: preserve qualified neck/core and
all original three physical petiole base rings, solve measured shell/core
intersections by extending each same finite petiole only as required.
Original source face/role/RNG/clock preserved; no new actors.
"""
import math,bisect
from floral_ap3_camellia_pointed_apex_existing_donor_dec28 import pose,reshape as first_shape
from floral_ap3_source_vector_double_dec28 import Vector as V
def reshape(g,p):
 meta=first_shape(g,p)
 # Exact actual angular core section envelope, conservative radial max
 # at each height. Linear side strips cannot extend beyond this local
 # piecewise-linear enclosing support.
 rows=[(g.v[0][2],0.)]+[(g.v[1+(k-1)*10][2],max(math.hypot(g.v[j][0],g.v[j][1])for j in range(1+(k-1)*10,1+k*10)))for k in range(1,7)]+[(g.v[61][2],0.)]
 zs=[x[0]for x in rows]
 def envelope(z):
  if z<zs[0]or z>zs[-1]:return 0.
  k=max(0,min(len(rows)-2,bisect.bisect_right(zs,z)-1));a,b=rows[k],rows[k+1];t=(z-a[0])/(b[0]-a[0])
  return (1-t)*a[1]+t*b[1]
 moves=[]
 for k,leaf in enumerate(meta['leaves']):
  lo,hi=leaf['lo'],leaf['hi'];X=V((math.cos(k*2.399963),math.sin(k*2.399963),0.))
  # All of the original paired lamina/vein vertices stay as one shape.
  # Keep actual basal ring immersed; stretch actual finite neck of this
  # primordial leaf along its existing radial sector, not body or actor.
  need=max([0.]+[envelope(g.v[j][2])-V(g.v[j]).dot(X)+.000015 for j in range(lo+18,hi)if zs[0]<=g.v[j][2]<=zs[-1]])
  for j in range(lo+6,hi):
   f=.55 if j<lo+12 else 1.
   g.v[j]=tuple(V(g.v[j])+X*(need*f))
  moves.append(dict(lo=lo,actual_measured_radial_extension_m=need,original_basal_ring_untouched=True))
 meta['actual_existing_petiole_extensions']=moves
 return meta
