"""Fixed-petiole local juvenile blade angle refinement.
Pitch and torsion vary gradually along real leaf tissue, leaving the entire
three-ring petiole and proximal lamina unchanged. No host rotation, new
actors, root seat, branch geometry, growth clock or size changes.
"""
import math
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def unit(q):
 n=math.sqrt(dot(q,q));return tuple(x/n for x in q)
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def smooth(t):
 t=max(0.,min(1.,t));return t*t*(3.-2*t)
def flex_upper_blade(g,pitch,roll):
 assert g.leaf_count==1 and len(g.leaf_pivots)==1
 lo,hi,base=g.leaf_pivots[0];assert lo==0
 a=tuple(sum(g.v[i][j]for i in range(6))/6 for j in range(3))
 b=tuple(sum(g.v[i][j]for i in range(12,18))/6 for j in range(3))
 X=unit(tuple(b[j]-a[j]for j in range(3)));Y=unit((-X[1],X[0],0.));Z=cross(X,Y)
 q=[tuple(g.v[i][j]-b[j]for j in range(3))for i in range(18,hi)]
 L=max(dot(p,X)for p in q)
 for i,p in enumerate(q,18):
  x,y,z=dot(p,X),dot(p,Y),dot(p,Z);u=x/L
  t=smooth((u-.12)/.88)
  if not t:continue
  # Gentle continuous pitch about transverse leaf axis and torsion about
  # actual longitudinal petiole frame. No rigid relocation of attachment.
  aa=pitch*t;bb=roll*t
  xx=x*math.cos(aa)-z*math.sin(aa);zz=x*math.sin(aa)+z*math.cos(aa)
  yy=y*math.cos(bb)-zz*math.sin(bb);zz=y*math.sin(bb)+zz*math.cos(bb)
  g.v[i]=tuple(b[j]+xx*X[j]+yy*Y[j]+zz*Z[j]for j in range(3))
 return g
# Set only after actual source arrangement probe; all other sites use the
# unmodified AM donor and prior exact attachment/clock.
JUVENILE_ARRANGEMENT={'camellia-japonica': {3753: (0, 0.24, 0.0), 3754: (4, -0.6, 0.0), 3757: (0, -0.6, 0.0), 3802: (1, 0.24, 0.0)}, 'rhododendron-arboreum': {4666: (0, -0.24, 0.0), 4685: (6, -0.24, 0.0)}}
# Bounded f115 source stage leaves residual contacts; no full collision certification.
