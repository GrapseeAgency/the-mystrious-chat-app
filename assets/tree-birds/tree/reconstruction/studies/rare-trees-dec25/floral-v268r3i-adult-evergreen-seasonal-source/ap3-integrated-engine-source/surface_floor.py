"""Source-only small floor-contact refinement: actual curled petal/leaf shells
rest on the already authored metric quad soil, and local grass has real curved
tapered blades, rather than template spikes. No source scene/soil changes.
"""
import math,bisect

def smooth(t):
 t=max(0.,min(1.,t));return t*t*(3.-2.*t)
class MeshGrade:
 """Both possible triangle diagonals of the same native quad terrain grid.
 Conservative lower envelope seats fallen material even if stock renderer chooses
 either valid triangulation of the small nonplanar quad. No extra terrain mesh.
 """
 def __init__(self,grid,vertices):
  self.g=list(grid);N=len(self.g);assert N>=2 and len(vertices)==N*N
  self.n=N;self.z=[float(v[2]) for v in vertices]
 def pair(self,x,y):
  g=self.g;N=self.n;i=max(0,min(N-2,bisect.bisect_right(g,x)-1));j=max(0,min(N-2,bisect.bisect_right(g,y)-1))
  u=max(0.,min(1.,(x-g[i])/(g[i+1]-g[i])));v=max(0.,min(1.,(y-g[j])/(g[j+1]-g[j])))
  a=self.z[i*N+j];b=self.z[(i+1)*N+j];c=self.z[(i+1)*N+j+1];d=self.z[i*N+j+1]
  ac=(a*(1-u)+b*(u-v)+c*v) if u>=v else (a*(1-v)+d*(v-u)+c*u)
  bd=(a*(1-u-v)+b*u+d*v) if u+v<=1 else (c*(u+v-1)+b*(1-v)+d*(1-u))
  return (min(ac,bd),max(ac,bd))
 def low(self,x,y):return self.pair(x,y)[0]

# Shell thickness is a realistic weathered leaf thickness in metres. At midrib
# support points the underside meets the conservative mesh grade with a tiny
# 0.08mm bedding contact; no uniformly suspended 3–12mm pedestal.
LITTER_THICKNESS=.00045

def litter_profile(L,W,oldcurl,theta,u,v):
 # Distinct weathered leaf outlines, no identical oval lozenge. Small curled
 # edges, asymmetric shoulders and an occasional shallow nick, botanical length
 # retained. End tips, edge curl and midrib floor contact coexist.
 phase=theta*2.41
 factor=1+.064*math.sin(4.2*u+phase)*v+.030*math.sin(11.7*u-phase)*abs(v)
 if math.sin(phase)>.32:
  notch=(.10+.075*math.sin(phase)**2)*math.exp(-((u-(.47+.14*math.sin(theta*1.7)))/.12)**2)
  factor-=notch*max(0,v if math.cos(phase)>0 else -v)**2
 across=W*.5*max(.024,math.sin(math.pi*u)**.72)*v*factor
 curl=oldcurl*(.24+.17*(.5+.5*math.sin(theta*3.2)))
 tip=curl*smooth((u-.65)/.35)**1.6;base=curl*.22*smooth((.19-u)/.19)
 edge=curl*(.11+.12*(.5+.5*math.cos(phase)))*abs(v)**1.7*max(.025,math.sin(math.pi*u))
 wrinkle=curl*.055*abs(v)**1.3*math.sin(8*u+3*v+phase)**2
 # Several midrib cross-section vertices have zero lift on actual terrain.
 center_height=LITTER_THICKNESS/2-.00008+tip+base+edge+wrinkle
 return (L*u,across,center_height)

def litter_world(grade,x,y,theta,p):
 xx=x+p[0]*math.cos(theta)-p[1]*math.sin(theta);yy=y+p[0]*math.sin(theta)+p[1]*math.cos(theta)
 lo,hi=grade.pair(xx,yy)
 # True zero-lift underside stays on the lower mesh envelope. Lifted tissue
 # progressively follows the upper envelope, limiting incidental micro clipping
 # caused by a different but valid native quad diagonal.
 mid=LITTER_THICKNESS/2-.00008;lift=max(0.,p[2]-mid+LITTER_THICKNESS/2);z=lo+(hi-lo)*smooth(lift/.003)+p[2]
 return (xx,yy,z)

def grass_vertices(x,y,z,phi,L,w):
 # An arcing leaf blade with physiological taper, slight twist, variable lean
 # instead of two triangles with identical straight tips. Local (not every
 # garden blade), 11 vertices plus five faces, bounded native geometry cost.
 bend=.35+.20*(.5+.5*math.sin(phi*2.3));side=.09*math.sin(phi*3.7);twist=.32*math.sin(phi*.8+1.9)
 ex,ey=math.cos(phi),math.sin(phi);sx,sy=-ey,ex;rows=[]
 for u in (0.,.24,.48,.71,.90):
  xx=x+ex*L*bend*u**1.8+sx*L*side*math.sin(math.pi*u)
  yy=y+ey*L*bend*u**1.8+sy*L*side*math.sin(math.pi*u)
  zz=z+L*(.94*u-.16*u**3)
  angle=phi+math.pi/2+twist*u;half=w*.5*(1-u)**.68*(.86+.14*math.sin(math.pi*u))
  rows.append(((xx+half*math.cos(angle),yy+half*math.sin(angle),zz+.16*half*math.sin(twist*u)),(xx-half*math.cos(angle),yy-half*math.sin(angle),zz-.16*half*math.sin(twist*u))))
 tip=(x+ex*L*bend,y+ey*L*bend,z+L*.78)
 return rows,tip

def add_curved_local_grass(geo,x,y,z,phi,L,w,mat):
 rows,tip=grass_vertices(x,y,z,phi,L,w);idx=[tuple(geo.vertex(p) for p in row) for row in rows]
 for a,b in zip(idx,idx[1:]):geo.quad(a[0],a[1],b[1],b[0],mat)
 t=geo.vertex(tip);geo.face((idx[-1][0],idx[-1][1],t),mat)

def root_cylinders(axes):
 # Exact original stable world atlas, conservative projected root corridors.
 # Along the source path radial width can be broad near grade. Protect the
 # full projected root corridor including buried terminal positions.
 out=[]
 for a in axes:
  if a.kind!='root':continue
  for p,q,r0,r1 in zip(a.points,a.points[1:],a.radii,a.radii[1:]):
   out.append((p[:2],q[:2],max(r0,r1)*1.35))
 return out

def root_corridor_distance(x,y,cylinders):
 d=float('inf')
 for (px,py),(qx,qy),r in cylinders:
  dx,dy=qx-px,qy-py;den=dx*dx+dy*dy
  t=max(0.,min(1.,((x-px)*dx+(y-py)*dy)/max(1e-12,den)))
  d=min(d,math.hypot(x-px-t*dx,y-py-t*dy)-r)
 return d

def root_corridor_clear(x,y,cylinders,margin):
 # A point farther than the expanded projected capsule AABB cannot violate
 # the margin. For potential contacts use the same point-segment projection
 # and hypot as original exact distance. No change to accepted candidate.
 for (px,py),(qx,qy),r in cylinders:
  bound=r+margin
  if x<min(px,qx)-bound or x>max(px,qx)+bound or y<min(py,qy)-bound or y>max(py,qy)+bound:continue
  dx,dy=qx-px,qy-py;den=dx*dx+dy*dy
  t=max(0.,min(1.,((x-px)*dx+(y-py)*dy)/max(1e-12,den)))
  if math.hypot(x-px-t*dx,y-py-t*dy)-r<margin:return False
 return True

def shade_blade_rows(cfg,axes,grade,rho):
 # Additional short ecological patches in the true root surround. Structured
 # clustered falloff, separated gaps, no circular lawn or repeated tiny hair.
 # Each real blade has a protected root-footprint clearance including its
 # complete horizontal projected bend/width, not just its attachment point.
 import random
 b=cfg['base_radius'];H=cfg['adult_height_m'];rng=random.Random(cfg['seed']+402261)
 cylinders=root_cylinders(axes);patches=[]
 # Concentrate around the visible tree garden floor, with uneven groundcover
 # clusters rather than a uniform distribution.
 for i in range(34 if rho else 41):
  phi=rng.random()*math.tau
  d=b*rng.uniform(2.3,9.7)
  patches.append((d*math.cos(phi),d*math.sin(phi),b*rng.uniform(.65,2.1)))
 out=[];tuft=0
 for attempt in range(1550 if rho else 1800):
  cx,cy,radius=patches[attempt%len(patches)];phi=rng.random()*math.tau;dist=radius*math.sqrt(rng.random())
  x=cx+dist*math.cos(phi);y=cy+dist*math.sin(phi);d=math.hypot(x,y)
  if d<b*1.75 or d>b*11.2:continue
  field=.52+.23*math.sin(x/b*1.3+y/b*.8)+.21*math.cos(y/b*2.1-x/b*.55)
  if rng.random()>field:continue
  if not root_corridor_clear(x,y,cylinders,b*.11):continue
  tuft+=1;amount=rng.randint(5,9)
  # Slanted leaves vary by local clump rather than independent needle spikes.
  wind=rng.random()*math.tau;L0=rng.uniform(.065,.135)*(1. if rho else .83);w0=rng.uniform(.005,.011)
  for j in range(amount):
   phi=(wind+j*2.399963+rng.uniform(-.72,.72))%math.tau
   px=x+rng.uniform(-.024,.024);py=y+rng.uniform(-.024,.024)
   L=L0*rng.uniform(.65,1.32);w=w0*rng.uniform(.65,1.35)
   z=grade.low(px,py)-.00008
   rows,tip=grass_vertices(px,py,z,phi,L,w)
   pp=[v for row in rows for v in row]+[tip]
   # Conservative full blade footprint clearance margin; locally no vegetation
   # hides the new root-emergence shape or original root top.
   if not all(root_corridor_clear(v[0],v[1],cylinders,.002) for v in pp):continue
   mat=('grass_shadow','grass_shadow','grass_shadow','grass_light','grass_dry')[rng.randrange(5)]
   out.append((tuft,px,py,z,phi,L,w,mat))
 return out


def flight_center(start,landing,t,phase,flutter_m):
 # A deterministic luffing fall: continuous start and end, bounded
 # lateral flutter, gentle gravity-driven descent. Native orientation
 # and actual shell-grade contact evaluated independently by author.
 t=max(0.,min(1.,t));w=math.sin(math.pi*t)
 return (start[0]+(landing[0]-start[0])*t+flutter_m*w*math.sin(3*math.tau*t+phase),
   start[1]+(landing[1]-start[1])*t+flutter_m*.72*w*math.sin(2*math.tau*t+phase+.6),
   start[2]+(landing[2]-start[2])*(t**1.28))

def seated_shell_height(grade,xy,rotated_vertices,depth=.00015):
 # Exact upper envelope of both possible soil triangles, every actual
 # donor shell vertex. A real supporting point touches within 0.15 mm.
 return max(grade.pair(xy[0]+p[0],xy[1]+p[1])[1]-p[2] for p in rotated_vertices)+depth

def shell_grade_min(grade,center,rotated_vertices):
 return min(center[2]+p[2]-grade.pair(center[0]+p[0],center[1]+p[1])[1] for p in rotated_vertices)
