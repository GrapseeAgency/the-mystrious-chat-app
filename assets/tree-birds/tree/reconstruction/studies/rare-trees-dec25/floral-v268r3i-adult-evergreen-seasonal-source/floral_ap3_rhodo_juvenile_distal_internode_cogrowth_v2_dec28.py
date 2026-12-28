"""Physical juvenile Rhodo distal internode co-growth V2; new source only.
Shorten the currently advancing free shaft, not the tree's silhouette.
Root/proximal collars stay exact; existing actor clocks and donor meshes unchanged.
No added leaves, no visibility tricks. Adult target geometry is unchanged.
"""
import math,bisect
from collections import defaultdict
from plant_graph import length_fraction
# Protected last real collar upper boundary, and last born real upper leaf
# on each of the two living current terminal laterals. These are actual
# stations read from AP3 source graph, not percentages chosen by camera.
START={0:.1535815211,3448:.4,3449:.49}
STRENGTH={0:.48,3448:.46,3449:.44}
def smooth(x):
 x=max(0.,min(1.,x));return x*x*(3-2*x)
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def mul(a,s):return tuple(x*s for x in a)
def vlen(a):return math.sqrt(sum(v*v for v in a))
def mix(a,b,t):return add(mul(a,1-t),mul(b,t))
def source(skin,raw,frame):
 assert skin.slug=='rhododendron-arboreum' and len(raw)==len(skin.descriptors)
 ring=defaultdict(list)
 for j,(i,k,_) in enumerate(skin.descriptors):
  if i in START:ring[i,k].append(j)
 # Reach conserved f115 young form gradually; extend to old adult source
 # by first original fully matured scaffold interval, no clock mutation.
 envelope=smooth((frame-100)/15)*(1-smooth((frame-115)/48))
 centers={i:[]for i in START}
 for i in START:
  for k,u in enumerate(skin.plans[i]['us']):
   ids=ring[i,k];assert ids
   centers[i].append(tuple(sum(raw[j][t]for j in ids)/len(ids)for t in range(3)))
 def interp(i,u,values):
  us=skin.plans[i]['us'];k=max(0,min(len(us)-2,bisect.bisect_right(us,u)-1))
  return mix(values[k],values[k+1],max(0.,min(1.,(u-us[k])/(us[k+1]-us[k]))))
 motions={}
 for i,start in START.items():
  us=skin.plans[i]['us'];front=length_fraction(skin.axes[i],frame)
  anchor=interp(i,start,centers[i]);end=centers[i][-1]
  if front<=start or envelope==0 or vlen(sub(end,anchor))<1e-6:
   motions[i]=[(0.,0.,0.)]*len(us);continue
  # Smoothly varying displacement along the true current distal
  # centreline, preserving every raw ring's local 3-D cross-section.
  # For any unformed distal ring, use its current collapsed raw centre
  # (not adult position); no future point is brought to life.
  motions[i]=[mul(sub(c,anchor),-STRENGTH[i]*envelope*smooth((min(u,front)-start)/max(1e-9,min(.018,front-start)))) if u>start else (0.,0.,0.)for u,c in zip(us,centers[i])]
  # The first ring at or beyond the live current front is the actual
  # advancing cap. All later raw rings encode microscopic dormant
  # future geometry; there is no internode there to shorten. Carry the
  # entire future geometry and its descendant supports by the same
  # rigid cap motion, not a scaled micro-axis.
  cap=min(k for k,u in enumerate(us) if u>=front)
  for k in range(cap+1,len(us)):motions[i][k]=motions[i][cap]

 # All other axes move rigidly with their exact parent articulation.
 # For protected collar patch boundaries, use zero offset if no local
 # change; otherwise use interpolated common centre motion. Active upper
 # child attachment seats are below the protected leader interval.
 inherited={0:(0.,0.,0.)}
 for a in skin.axes[1:]:
  if a.id not in skin.plans:continue
  parent=a.parent;delta=inherited[parent]
  if parent in motions:delta=add(delta,interp(parent,a.station,motions[parent]))
  inherited[a.id]=delta
 def station(i,u):
  d=inherited[i]
  return add(d,interp(i,u,motions[i]))if i in motions else d
 out=[]
 for j,(i,k,col) in enumerate(skin.descriptors):
  d=inherited[i]
  if i in motions:d=add(d,motions[i][k])
  out.append(add(raw[j],d)if vlen(d)>0 else raw[j])
 return out,station,dict(envelope=envelope,original_raw_topology_unchanged=True,old_rings_radius_vectors_preserved=True,old_donor_geometry_untouched=True,old_clocks_untouched=True,root_grade_unchanged=True,dormant_future_rings_common_cap_displacement=True)
