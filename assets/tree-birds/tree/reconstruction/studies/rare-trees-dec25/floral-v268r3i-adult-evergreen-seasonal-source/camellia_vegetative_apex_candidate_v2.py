"""Pointed living Camellia apical vegetative meristem, not a flower/dormant bud.
Applied only to the EXACT existing meristem Geo after its original 3 miniature
leaf calls (same random consumption). Keep original apex object origin,
tangent, scale and native growth clocks. No new graph site, flower, time event
or material. Original body + three individual leaf shells/veins stay editable.
V2 exact small-core external seats instead of buried primordia (V1 hold). Separate from matched AP4 collar candidate; no native integration.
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
FOLD_DEGREES=(64.,70.,76.)
BASE_HEIGHTS=(.00125,.00245,.00360)
CORE_SEAT_DEPTH=.00012
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def mul(a,b):return tuple(x*b for x in a)
def cross(a,b):return(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def unit(a):
 n=math.sqrt(dot(a,a));assert n>1e-12;return mul(a,1/n)
def transform(q,base,old_axis,newbase,new_axis,scale):
 w=sub(q,base);X,Y,Z=old_axis;A,B,C=new_axis;return add(newbase,add(add(mul(A,dot(w,X)*scale),mul(B,dot(w,Y)*scale)),mul(C,dot(w,Z)*scale)))
def actual_core_radial_exterior(g,body,origin,d):
 """Nearest true body triangle radial intersection, both quad diagonals."""
 hits=[]
 for diag in (0,1):
  ds=[]
  for f in g.f:
   if max(f)>=body:continue
   tri=[(f[0],f[1],f[3]),(f[1],f[2],f[3])]if len(f)==4 and diag else [(f[0],f[k],f[k+1])for k in range(1,len(f)-1)]
   for aa,bb,cc in tri:
    a,b,c=g.v[aa],g.v[bb],g.v[cc];e1=sub(b,a);e2=sub(c,a);h=cross(d,e2);den=dot(e1,h)
    if abs(den)<1e-15:continue
    q=sub(origin,a);u=dot(q,h)/den;r=cross(q,e1);v=dot(d,r)/den;t=dot(e2,r)/den
    if u>=-1e-10 and v>=-1e-10 and u+v<=1+1e-10 and t>0:ds.append(t)
  assert ds
  hits.append(min(ds))
 return min(hits)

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
  origin=(0.,0.,BASE_HEIGHTS[k]);radius=actual_core_radial_exterior(g,body,origin,radial);assert radius>CORE_SEAT_DEPTH
  newbase=add(mul(radial,radius-CORE_SEAT_DEPTH),origin);factor=TARGET_LENGTHS[k]/L
  for j in range(first,last):
   g.v[j]=transform(g.v[j],base,(X,Y,Z),newbase,(A,B,C),factor)
   # UV and phase remain exact; metric field follows same uniform tissue scaling.
   g.cam_leaf_metres[j]=mul(g.cam_leaf_metres[j],factor)
  g.cam_leaf_frames[first]=(A,B,C,L*factor,W*factor,phase)
  new_pivots.append((first,last,newbase))
 g.leaf_pivots=new_pivots
 return g
