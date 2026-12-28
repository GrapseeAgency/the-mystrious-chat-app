"""Dec28 fresh AP3 source correction. Not recovery of the unsaved AP5/Rhodo files.
Proximal root transition uses existing welded collars and distal rings. Insert
two complete grade-following physical rings between existing first and second
root sections, rather than flattening the root or painting out the exposed toe.
No original vertex, site, owner, branch collar, adult ring or life clock moves.
This compact correction is a source candidate, not a native or lifecycle gate.
"""
import math
from collections import defaultdict,Counter
from dataclasses import dataclass
AXES={'camellia-japonica':(4,6),'rhododendron-arboreum':(5,6)}
def smooth(x):
 x=max(0.,min(1.,x));return x*x*(3-2*x)
def lerp(a,b,t):return tuple((1-t)*x+t*y for x,y in zip(a,b))
@dataclass
class Candidate:
 points:list
 faces:list
 removed_face_ids:tuple
 replacements:dict
 new_point_sources:tuple
 doses:dict

def transition(skin,pts,frame,basal,axes=None,strength=1.):
 # No screen-space scaling. Grade derived from the actual source floor.
 # Peak candidate strength is only in the visibly troublesome young age
 # window; the exact established original source is retained after 263.
 assert basal>0 and 0<=strength<=1
 roots=AXES[skin.slug] if axes is None else tuple(axes)
 age=smooth((frame-57)/48)*(1-smooth((frame-140)/123))
 rows=defaultdict(dict)
 for idx,(i,k,j) in enumerate(skin.descriptors):rows[i,k][j]=idx
 out=list(pts);append=[];replacements={};doses={}
 for i in roots:
  assert skin.axes[i].kind=='root'
  n=skin.plans[i]['n'];assert n==16
  r=[rows[i,0][j]for j in range(n)];s=[rows[i,1][j]for j in range(n)]
  # The original first ring is mixed with parent aperture. Protect it and
  # the exact distal ring. Only the new intervening cambial rings descend.
  bands=[]
  for t,crest in ((1/3,.22),(2/3,.025)):
   p=[lerp(pts[a],pts[b],t)for a,b in zip(r,s)]
   e=max(z-skin.root_grade.low(x,y)for x,y,z in p)
   dz=max(0.,e-crest*basal)*age*strength
   # Whole-ring translation preserves actual transverse section, radial
   # phase, X/Y, cross-section widths, and the continuous welded skin.
   ring=[]
   for a,b,q in zip(r,s,p):
    ring.append(len(out));out.append((q[0],q[1],q[2]-dz));append.append((a,b,t))
   bands.append(ring);doses[i,t]=(e,dz,e-dz)
  # Replace exactly the full old first root strip; all other faces remain
  # byte-exact. Avoid using stale skin.rings IDs after compact remapping.
  for j in range(n):
   k=(j+1)%n;f=(r[j],r[k],s[k],s[j])
   matches=[m for m,old in enumerate(skin.faces) if old==f]
   assert len(matches)==1 and skin.face_axis[matches[0]]==i
   d,e=bands
   replacements[matches[0]]=((r[j],r[k],d[k],d[j]),(d[j],d[k],e[k],e[j]),(e[j],e[k],s[k],s[j]))
 faces=[g for j,f in enumerate(skin.faces) for g in replacements.get(j,(f,))]
 assert out[:len(pts)]==list(pts)
 return Candidate(out,faces,tuple(sorted(replacements)),replacements,tuple(append),doses)

def topology(candidate):
 edge=Counter();direct=Counter();adj=defaultdict(set)
 for f in candidate.faces:
  assert len(set(f))==len(f)
  for a,b in zip(f,f[1:]+f[:1]):
   edge[tuple(sorted((a,b)))]+=1;direct[a,b]+=1;adj[a].add(b);adj[b].add(a)
 assert all(c==2 for c in edge.values())
 assert all(direct[a,b]==direct[b,a]==1 for a,b in edge)
 seen={0};stack=[0]
 while stack:
  v=stack.pop()
  for u in adj[v]-seen:seen.add(u);stack.append(u)
 assert len(seen)==len(candidate.points)
 assert len(candidate.points)-len(edge)+len(candidate.faces)==2
 return dict(vertices=len(candidate.points),faces=len(candidate.faces),edges=len(edge),euler=2,connected=True)
