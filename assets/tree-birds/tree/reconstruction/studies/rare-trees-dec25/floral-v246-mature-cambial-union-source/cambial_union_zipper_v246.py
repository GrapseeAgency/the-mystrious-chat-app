"""V246 source candidate: shape-aware oriented cambial junction zipper.
Actual V244.1 native-source f365 proof revealed adjacent one-level limit
surface turns >90 degrees on many original root/primary mixed seam patches.
The original equal-index zipper aligns unlike shaped loops by vertex count.
Retain exact parent hole boundaries, first child ring, axial graph, cambial
coordinates, growth and all non-target seams; choose a geometrically
coherent monotone original-winding triangulation/quad zipper with measured
actual-coordinate edge continuity and near-edge normal coherence.
No Blender, no new points, no detached collars, no shape scaling.
"""
import math,collections
from plant_graph import norm,sub,add,dot,cross,unit
from vascular_skin_final import Skin
# Only specific source unions identified by current exact stock-bound
# mature source proof, not every source geometry changed speculatively.
TARGETS={'camellia-japonica':(1,2,3,4,5,6,7,160,313,466,619,1078,1231,1384,1537,1843,1996,2149,2302,2455),
'rhododendron-arboreum':(1,2,3,4,5,6,7,314,467,773,1844,2303,2456,2609)}
MOVES=((1,0),(0,1),(1,1))
def edge(a,b):return (a,b)if a<b else(b,a)
def clampdot(a,b):return max(-1.,min(1.,dot(a,b)))
def normal(points):
 a=points[0];n=(0.,0.,0.)
 for x,y in zip(points[1:],points[2:]):n=add(n,cross(sub(x,a),sub(y,a)))
 size=norm(n)
 return (tuple(v/size for v in n)if size>1e-15 else (0.,0.,0.)),size*.5
def tri_quality(a,b,c):
 l=dot(sub(a,b),sub(a,b))+dot(sub(b,c),sub(b,c))+dot(sub(c,a),sub(c,a))
 area=norm(cross(sub(b,a),sub(c,a)))*.5
 return min(1.,4*math.sqrt(3)*area/max(l,1e-18))
def turn_penalty(v,w):
 d=clampdot(v,w)
 # Continuous smooth tissue has gradual orientation variation. Strong
 # penalty beyond 90 degrees prevents inverting adjacent seam panels.
 return 1.25*(1-d)+10*max(0.,-d)**2
def transition(n1,n2):
 if norm(n1)<.5 or norm(n2)<.5:return 50.
 return turn_penalty(n1,n2)
class SkinV246(Skin):
 def __init__(self,cfg,axes,slug,enabled=None):
  self.slug=slug;self.enabled=set(TARGETS[slug]if enabled is None else enabled);assert self.enabled<=set(TARGETS[slug])
  self.v246_seam_rows=[];self.v246_coordinates=None;self.v246_boundary_normals=None
  super().__init__(cfg,axes,slug)
  assert self.enabled=={x['child_axis']for x in self.v246_seam_rows}
 def setup(self):
  if self.v246_coordinates is not None:return
  # Actual exact unchanged source shape at the mature f365 key. This
  # loop closure depends only on source coordinates, never render pixels.
  self.v246_coordinates=self.positions(365)
  wanted=set()
  for i in self.enabled:
   parent,h=self.holes[i];p=self.hole_boundary(parent,h);q=self.rings[i][0]
   wanted.update(edge(a,b)for row in (p,q)for a,b in zip(row,row[1:]+row[:1]))
  normals=collections.defaultdict(list)
  for f in self.faces:
   es=[edge(a,b)for a,b in zip(f,f[1:]+f[:1])if edge(a,b)in wanted]
   if not es:continue
   n,area=normal([self.v246_coordinates[v]for v in f]);assert area>1e-15
   for e in es:normals[e].append(n)
  # Every actual oriented boundary is just one existing native side face
  # before its one bridge. No guessed parent radial or fake support normal.
  assert set(normals)==wanted and all(len(v)==1 for v in normals.values())
  self.v246_boundary_normals={e:v[0]for e,v in normals.items()}
 def stitch(self,i):
  if i not in self.enabled:return super().stitch(i)
  self.setup();coords=self.v246_coordinates;bnd=self.v246_boundary_normals
  parent,h=self.holes[i];p=self.hole_boundary(parent,h);q=self.rings[i][0];m=len(p);n=len(q)
  # Prior point-based old rotation, plus direct measured shape alignment
  # candidate shifts. We do not reverse a loop's proven source orientation.
  c0=self.paths[i].at(self.start[i])[0];target=self.adult_point(self.descriptors[p[0]]);direction=unit(sub(target,c0))
  oldshift=max(range(n),key=lambda k:dot(unit(sub(self.adult_point(self.descriptors[q[k]]),c0)),direction))
  plen=sum(norm(sub(coords[a],coords[b]))for a,b in zip(p,p[1:]+p[:1]))
  clen=sum(norm(sub(coords[a],coords[b]))for a,b in zip(q,q[1:]+q[:1]))
  seat_scale=max(.0005,self.axes[i].radii[0],(plen/m+clen/n))
  # Cyclic correspondence priors (only search priority; DP is free to
  # change the actual local edge pairing).
  ranks=sorted(range(n),key=lambda s:sum(norm(sub(coords[v],coords[q[(s+round(k*n/m))%n]]))**2 for k,v in enumerate(p)))
  shifts=sorted(set(ranks[:6])|{(oldshift+x)%n for x in (-2,-1,0,1,2)})
  cache={}
  def data(a,b,k):
   aa=a%m;bb=b%n;key=(aa,bb,k)
   if key in cache:return cache[key]
   di,dj=MOVES[k];x=p[aa];xx=p[(aa+1)%m];y=q[bb];yy=q[(bb+1)%n]
   f=(x,xx,y)if k==0 else(x,yy,y)if k==1 else(x,xx,yy,y)
   points=[coords[v]for v in f];no,area=normal(points)
   quals=[tri_quality(points[0],points[t],points[t+1])for t in range(1,len(points)-1)]
   # Shape regularity plus boundary normals from actual adjacent native
   # source faces. Penalize twisted quads as two real triangles.
   quality=sum(min(20.,1/max(.045,x)-1)for x in quals)
   cost=.45*quality
   if di:
    cost+=1.1*turn_penalty(no,bnd[edge(x,xx)])
   if dj:
    cost+=1.1*turn_penalty(no,bnd[edge(y,yy)])
   if k==2:
    a0,_=normal(points[:3]);a1,_=normal((points[0],points[2],points[3]))
    cost+=transition(a0,a1)
   # Near correspondence cost scaled by actual local source wood radius.
   # Local physical gaps are retained; no coordinate movement.
   cost+=(.07*(norm(sub(coords[x],coords[y]))/seat_scale)**2)*(.5*(di+dj))
   if area<1e-15:cost+=100
   d=(cost,no,f);cache[key]=d;return d
  best=None
  for shift in shifts:
   for first,(di0,dj0) in enumerate(MOVES):
    d0=data(0,shift,first)
    prev={};values={};values[(di0,dj0,first)]=d0[0];prev[(di0,dj0,first)]=None
    for a in range(m+1):
     for b in range(n+1):
      for last,(ld,le) in enumerate(MOVES):
       state=(a,b,last);old=values.get(state)
       if old is None:continue
       old_normal=data(a-ld,shift+b-le,last)[1]
       for nxt,(di,dj) in enumerate(MOVES):
        na=a+di;nb=b+dj
        if na>m or nb>n:continue
        now=data(a,shift+b,nxt);value=old+now[0]+transition(old_normal,now[1]);key=(na,nb,nxt)
        if value<values.get(key,float('inf')):
         values[key]=value;prev[key]=state
    for last,(ld,le)in enumerate(MOVES):
     end=(m,n,last)
     if end not in values:continue
     total=values[end]+transition(data(m-ld,shift+n-le,last)[1],d0[1])
     if best is not None and total>=best[0]:continue
     path=[];k=end
     while k is not None:
      a,b,t=k;di,dj=MOVES[t];path.append(data(a-di,shift+b-dj,t)[2]);k=prev[k]
     best=(total,shift,list(reversed(path)))
  assert best and all(len(f)in (3,4)for f in best[2])
  # Preserve original exact orientation and all same perimeter edges.
  bridge=best[2]
  for f in bridge:self.face(f,i)
  self.v246_seam_rows.append(dict(child_axis=i,parent_axis=parent,old_child_rotation_index=oldshift,new_child_rotation_index=best[1],parent_boundary_vertices=m,child_boundary_vertices=n,source_candidate_face_count=len(bridge),source_candidate_geometric_cost=best[0],source_new_points=0))
