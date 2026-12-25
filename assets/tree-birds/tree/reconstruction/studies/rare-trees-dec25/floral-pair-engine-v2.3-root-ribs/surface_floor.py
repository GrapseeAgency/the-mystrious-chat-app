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
