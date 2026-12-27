"""Pointed living Camellia apical vegetative meristem, not a flower/dormant bud.
Applied only to the EXACT existing meristem Geo after its original 3 miniature
leaf calls (same random consumption). Keep original apex object origin,
tangent, scale and native growth clocks. No new graph site, flower, time event
or material. Original body + three individual leaf shells/veins stay editable.
Separate from matched AP4 collar candidate; no native integration.
"""
import math
# Calibrated source dimensions: living pointed core ~10mm, three individually
# folded existing inner primordia ~7–8mm, not the ~19–23mm floral bud.
# Virginia Tech Dendrology C. japonica: 'vegetative buds much smaller' than
# ~3/4-inch imbricate flower buds; C. wabisuke microscopy gives distinct inner
# scales and leaf primordia, not exact numerical counts for C. japonica.
CORE_BASE=-.00045
CORE_HEIGHT=.0099
TARGET_LENGTHS=(.0077,.0074,.0069)
FOLD_DEGREES=(72.,78.,82.)
BASE_HEIGHTS=(.00125,.00245,.00360)
BASE_RADII=(.00060,.00055,.00045)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def mul(a,b):return tuple(x*b for x in a)
def cross(a,b):return(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def unit(a):
 n=math.sqrt(dot(a,a));assert n>1e-12;return mul(a,1/n)
def transform(q,base,old_axis,newbase,new_axis,scale):
 w=sub(q,base);X,Y,Z=old_axis;A,B,C=new_axis;return add(newbase,add(add(mul(A,dot(w,X)*scale),mul(B,dot(w,Y)*scale)),mul(C,dot(w,Z)*scale)))
def refine_camellia_vegetative_apex(g):
 """Mutate the original meristem donor only, before original actor creation.
 Exact 3 local primordia (not independent established branch leaf stations).
 The original recipient's world apex pivot and growth schedule are untouched.
 """
 assert g.leaf_count==3 and len(g.leaf_pivots)==3
 p=sorted(g.leaf_pivots);assert set(g.cam_leaf_frames)=={q[0]for q in p}
 # Exact old ellipsoid is 10 azimuths, 7 vertical divisions: 62 vertices.
 body=p[0][0];assert body==62
 assert abs(min(q[2]for q in g.v[:body])+.001)<1e-8 and abs(max(q[2]for q in g.v[:body])-.025)<1e-8
 for i in range(body):
  x,y,z=g.v[i];u=max(0.,min(1.,(z+.001)/.026));a=math.atan2(y,x)
  # A quiet cross-sectional angularity, narrower toward the pointed roof.
  radial=(.35-.067*u)*(1+.055*math.cos(4*a+.21)*math.sin(math.pi*u))
  g.v[i]=(x*radial,y*radial,CORE_BASE+CORE_HEIGHT*u)
 new_pivots=[]
 for k,(first,last,base) in enumerate(p):
  X,Y,Z,L,W,phase=g.cam_leaf_frames[first];X,Y,Z=tuple(X),tuple(Y),tuple(Z)
  assert abs(L-(.018+.003*k))<1e-12 and abs(W-.007)<1e-12
  radial=unit((X[0],X[1],0.));B=unit(tuple(Y));angle=math.radians(FOLD_DEGREES[k]);A=add(mul(radial,math.cos(angle)),(0.,0.,math.sin(angle)));C=unit(cross(A,B))
  newbase=add(mul(radial,BASE_RADII[k]),(0.,0.,BASE_HEIGHTS[k]));factor=TARGET_LENGTHS[k]/L
  for j in range(first,last):
   g.v[j]=transform(g.v[j],base,(X,Y,Z),newbase,(A,B,C),factor)
   # UV and phase remain exact; metric field follows same uniform tissue scaling.
   g.cam_leaf_metres[j]=mul(g.cam_leaf_metres[j],factor)
  g.cam_leaf_frames[first]=(A,B,C,L*factor,W*factor,phase)
  new_pivots.append((first,last,newbase))
 g.leaf_pivots=new_pivots
 return g
