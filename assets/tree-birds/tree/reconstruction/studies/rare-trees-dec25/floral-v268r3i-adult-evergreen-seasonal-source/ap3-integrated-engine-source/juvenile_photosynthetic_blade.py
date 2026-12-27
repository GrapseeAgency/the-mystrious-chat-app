"""Physical juvenile evergreen blade flex and species-specific silhouette.
Keep full three-ring petiole, near-base blade, original host points,
variants, leaf counts and biological growth clocks. Same shell thickness
and actual vein meshes transform together using leaf-local coordinate."""
import math
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def smooth(t):
 t=max(0.,min(1.,t));return t*t*(3.-2*t)
def shape_juvenile_leaf(g,first,last,rho,phi,L,W,petiole,tilt,variant,member=0):
 inv=1/math.sqrt(1+tilt*tilt)
 X=(math.cos(phi)*inv,math.sin(phi)*inv,tilt*inv);Y=(-math.sin(phi),math.cos(phi),0.)
 Z=(-tilt*math.cos(phi)*inv,-tilt*math.sin(phi)*inv,inv)
 phase=variant*2.399963229728653+member*2.07
 for i in range(first+18,last):
  p=g.v[i];x,y,z=dot(p,X),dot(p,Y),dot(p,Z);u=max(0.,min(1.,(x-petiole)/L))
  t=smooth((u-.12)/.88)
  if t==0:continue
  # Rhodo pioneer leaves become broader irregular leathery laminae with
  # varied downward arcs. Cam keeps broad elliptic serrulate blade, a
  # quiet small surface cup and slightly uneven left/right distal twist.
  width=(.10+.075*(.5+.5*math.sin(phase)) if rho else .018+.028*(.5+.5*math.sin(phase)))
  dy=y*width*t*math.sin(math.pi*u)**.55
  cross=min(1.,abs(y)/max(.001,W*.5))
  sag=L*(.075+.032*(.5+.5*math.sin(phase+.7)) if rho else .032+.022*(.5+.5*math.sin(phase+.7)))*t**1.35
  twist=W*.032*math.sin(phase)*math.sin(math.pi*u)*t
  cup=W*(.038 if rho else .026)*cross*cross*math.sin(math.pi*u)*t
  y1=y+dy+twist;z1=z-sag-cup+W*.020*math.sin(phase+u*4)*(y/(W*.5))*t
  # Only modify blade and vein local coordinates, not the originating
  # host or its complete finite petiole. Stable original UV follows tissue.
  g.v[i]=tuple(p[j]+(y1-y)*Y[j]+(z1-z)*Z[j]for j in range(3))
 return g
