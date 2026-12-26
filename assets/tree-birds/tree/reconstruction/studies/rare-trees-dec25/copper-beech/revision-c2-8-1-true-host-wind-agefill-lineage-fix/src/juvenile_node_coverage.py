"""Prior actual woody nodes, ordinary fixed single blades during the missing juvenile coverage."""
import math,random
import numpy as np
from collections import defaultdict
from apical_growth import station_frame,unit
GAP_GROUP='juvenile node leaf'
def add_juvenile_coverage(slug,a,groups,reach,tangents,sample,birth_switch,rad,point,grade):
 bee=slug=='copper-beech';cutoff=160 if bee else 150
 # Physical node spacing in metres. Use the existing single ordinary
 # nursery leaf donor. Do not multiply a tree-sized sprite or change a
 # previous organ clock, woody branch path, host birth or original leaf.
 spacing=(.14,.13,.105,.095,.09,.09) if bee else (.12,.115,.105,.095,.09,.09)
 max_radius=.032 if bee else .017
 rng=random.Random(561441 if bee else 541302)
 old=defaultdict(list)
 for n,rr in groups.items():
  if 'leaf' in n or 'spray' in n or n=='young heart':
   for r in rr:
    if r['birth']<cutoff+50:old[r['owner']].append(r)
 out=[]
 for k,x in a.items():
  if x['root'] or birth_switch(x)>cutoff-2:continue
  lev=x['level'];path=x['path'];u=np.linspace(0.,1.,257)
  t=sample(path,u);arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(t,axis=0),axis=1))]
  def along(v):return float(np.interp(v,u,arc))
  def seat_at(l):return float(np.interp(l,arc,u))
  last=along(reach(x,cutoff-2));sp=spacing[min(lev,5)]
  if last<.055:continue
  ff=np.arange(max(1,birth_switch(x)),cutoff+1);rr=np.array([reach(x,int(f)) for f in ff],float)
  previous=[(along(q['seat']),q['birth'],min(q['drop'],q['end'])) for q in old[k]]
  # Fixed irregular alternate internodes, not a new full canopy per date.
  # Start above the actual branch collar. The old stem donor nodes stay
  # untouched and are not reused while living leaves occupy that site.
  pos=(.065 if lev else .14)+rng.uniform(0.,.24*sp);node_index=0
  while pos<last-.02:
   node_index+=1;seat=seat_at(pos)
   i=int(np.searchsorted(rr,seat,side='left'))
   if i>=len(ff):break
   first=int(ff[i]);born=max(8,first+1+(node_index%2))
   phase=(node_index*2.399963+(sum(map(ord,k))%47)*.171)%math.tau
   life=43.+20.*rng.random()+(8. if born>55 else 0.)
   drop=min(207.,born+life)
   # No duplicate overlapping old physical leaf station in this
   # individual fixed host. An actual separated node is needed.
   sep=.62*sp
   if born<=cutoff and drop-born>=25. and not any(abs(pos-z)<sep and b<drop and e>born for z,b,e in previous):
    r=rad(a,k,seat,born)
    if reach(x,born)+1e-9>=seat and r<=max_radius:
     t0,normal=station_frame(path,seat,phase,tangents)
     heading=unit(.34*t0+.86*normal+np.array((0.,0.,.12)))
     scale=min(.80,max(.40,.44+.30*min(1.,born/140.)+rng.uniform(-.05,.04)))
     row={'owner':k,'seat':seat,'axis':heading.tolist(),'normal':normal.tolist(),'scale':float(scale),'birth':float(born),'drop':float(drop),'flutter':float(phase),
          'sourcePhysicalNodeArcM':float(pos),'sourceActualSeatFirstFrame':first,'sourceNewNodeBarkRadiusAtBirthM':float(r),'sourcePhysicalMinimumSpacingM':float(sep)}
     # Genuine individual leaf release from its same physical node.
     # Native author freezes the actual stored attachment interpolation.
     x0,y0,z0=point(a,row,drop);height=max(.025,float(z0)-grade(slug,float(x0),float(y0)))
     duration=min(26.,max(6.,4.9+5.*math.sqrt(height)+math.sin(phase)))
     drift=.11+.10*math.sqrt(height)
     row['fall']=duration;row['drift']=(drift*math.cos(phase),drift*math.sin(phase),.0035+.0015*rng.random())
     row['end']=min(247.,drop+duration+8.+4.*rng.random())
     if not born<drop<drop+duration<row['end']<=247.:raise ValueError('invalid single juvenile blade lifetime')
     out.append(row);previous.append((pos,born,drop))
   pos+=sp*rng.uniform(.85,1.17)
 if not out or len(out)>3000 or GAP_GROUP in groups:raise ValueError('unexpected new fixed juvenile blade station roster')
 groups[GAP_GROUP]=out
 return out
