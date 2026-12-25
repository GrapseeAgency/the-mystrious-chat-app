"""Actual persistent leader tissue; no Blender import, changed lifetime or moved earlier leaf seat."""
import math
import numpy as np
LEADER_LEAF='leader juvenile leaf'
ACTIVE_TIP='leader active shoot apex'
REST_TIP='leader terminal winter bud'
LATERAL='leader lateral winter bud'
def unit(q):
 q=np.asarray(q,float);return q/max(1e-12,float(np.linalg.norm(q)))
def station_frame(path,u,th,tangents):
 t=unit(tangents(path,u));ref=np.array((1.,0.,0.)) if abs(t[2])>.85 else np.array((0.,0.,1.))
 v=unit(np.cross(t,ref));w=unit(np.cross(t,v));n=v*math.cos(th)+w*math.sin(th)
 return t,n
def row(seat,axis,normal,scale,birth,end,drop=999.,fall=16.,drift=(0.,0.,.004),phase=0.):
 return {'owner':'stem','seat':float(seat),'axis':np.asarray(axis,float).tolist(),'normal':np.asarray(normal,float).tolist(),'scale':float(scale),'birth':float(birth),'end':float(end),'drop':float(drop),'fall':float(fall),'drift':tuple(float(x) for x in drift),'flutter':float(phase%(2*math.pi))}
def new_leader_tissues(slug,a,g,dates,reach,tangents,sample):
 """Append only. Each new ordinary blade stays on one real fixed node.
 Active tip moves with growth centre, not a sliding full-size leaf.
 Redbud has no true resting terminal bud (NRCan/USU); Fagus does.
 """
 bee=slug=='copper-beech';stem=a['stem'];path=stem['path'];u=np.linspace(0.,1.,4097);q=sample(path,u)
 arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
 along=lambda t:float(np.interp(t,u,arc))
 prior=[along(x['seat']) for name,rr in g.items() for x in rr if x['owner']=='stem' and 'leaf' in name]
 out=[];occupied=prior[:];keys=tuple(dates)
 # Existing first growth year and establishment pulse retained; do not
 # add leaves to the original adult canopy or adult season clock.
 selected=[f for f in keys if f<=119 or 152<=f<=254]
 for f in selected:
  span=along(reach(stem,f));prev=along(reach(stem,max(1,keys[max(0,keys.index(f)-1)])))
  minGap=(.037 if bee else .022)+(min(.065,span*.016) if bee else min(.040,span*.022))
  # Only recently produced upper leader node; no artificial duplicate at
  # an existing leaf scar/seat. More on the very long beech leader.
  lo=max(.019,prev-minGap*.35,span*(.66 if f<=58 else .79))
  hi=span-max(.008,min(.037,span*.043))
  if hi<=lo:continue
  candidates=np.linspace(hi,lo,7)
  accepted=0
  for a0 in candidates:
   if any(abs(a0-x)<minGap for x in occupied):continue
   seat=float(np.interp(a0,arc,u));phase=2.399963*(len(out)+5)
   t,n=station_frame(path,seat,phase,tangents);heading=unit(.36*t+.86*n+np.array((0.,0.,.12)))
   # Existing blade donor actual length is ~8–12cm beech or ~11–14cm
   # redbud. Small nursery leaf—not a giant adult lamina.
   scale=min(.71 if bee else .66,(.25 if bee else .23)+.23*min(1.,span/(.9 if bee else .65))+.14*min(1.,f/170.))
   if f<=119:
    drop=min(132.,max(f+16.,120.+2.4*math.sin(len(out)*1.62)))
    end=min(153.,drop+18.)
   else:
    drop=max(f+10.,min(278.,260.+5.0*math.sin(len(out)*1.36)))
    end=min(294.,drop+15.)
   if drop<=f+6 or end<=drop:continue
   drift=(.036*math.cos(phase),.032*math.sin(phase),.004)
   out.append(row(seat,heading,n,scale,f,end,drop,14.,drift,phase));occupied.append(a0);accepted+=1
   if accepted>=(2 if bee and span>1.1 else 1):break
 if not out:raise RuntimeError('no physically available fixed new leader nodes')
 # Exactly one advancing vegetative apex. Normal ZERO puts its local
 # origin on the genuine woody cap center, not the radial tube wall.
 # A mean growth tangent is appropriate only within the measured angular
 # envelope; actual tangent deviations independently audited.
 t=np.array([tangents(path,reach(stem,f)) for f in keys]);direction=unit(t.mean(axis=0))
 growing=[row(1.,direction,(0.,0.,0.),1.,-10.,282. if not bee else 277.,phase=.31)]
 new={LEADER_LEAF:out,ACTIVE_TIP:growing}
 if bee:
  # Real narrow overlapping-scale resting Fagus terminal bud. Fixed
  # actual fully grown apex once reached, same previous source season.
  d=unit(tangents(path,1.))
  new[REST_TIP]=[row(1.,d,(0.,0.,0.),.67,270.,356.,phase=.7),row(1.,d,(0.,0.,0.),.79,540.,711.,phase=.7)]
 else:
  # Cercis has no true terminal bud: these are 2–3 mm lateral scaly
  # winter buds, on a real distal node rather than an invented terminal.
  side=[]
  for i,distance in enumerate((.013,.041)):
   seat=float(np.interp(arc[-1]-distance,arc,u));phase=2.399963*(i+1);t,n=station_frame(path,seat,phase,tangents);direction=unit(.94*t+.33*n)
   first=next(f for f in keys if reach(stem,f)+1e-10>=seat)
   side.append(row(seat,direction,n,.34,max(270,first),407.,phase=phase))
   side.append(row(seat,direction,n,.38,540.,711.,phase=phase))
  new[LATERAL]=side
 if any(k in g for k in new):raise RuntimeError('new leader station names collide with original')
 return new
def apex_mesh(bee):
 """Millimetre-scale genuine 3D young cap continuation and narrow folded
 leaf primordia, not a permanent terminal winter bud. Native geometry
 is derived directly from these pure source arrays, early and late.
 """
 p=[];q=[];tri=[];colors=[]
 L0=.0085 if bee else .0058;L1=.019 if bee else .0128
 R0=.0012 if bee else .00072;R1=.0035 if bee else .00190
 def point(x,y,z,c):
  ix=len(p);p.append((x*R0,y*R0,z*L0));q.append((x*R1,y*R1,z*L1));colors.append(c);return ix
 rings=[]
 for k,(z,r) in enumerate(((-.18,1.),(.03,1.03),(.24,.85),(.47,.55),(.66,.24),(.74,.035))):
  rings.append([point(r*math.cos(j*math.tau/12),r*math.sin(j*math.tau/12),z,('84634b','967b54','899354','9bac70','b6bd77','b6bd77')[k]) for j in range(12)])
 tri.append(tuple(reversed(rings[0])));tri.append(tuple(rings[-1]))
 for a,b in zip(rings[:-1],rings[1:]):
  for j in range(12):tri.append((a[j],a[(j+1)%12],b[(j+1)%12],b[j]))
 # Two unequal alternate folded primordia, no oversized mature leaf
 # or artificial globular flower bud on a vegetative growing tip.
 for j in range(2):
  th=.45+j*2.399963;d=np.array((math.cos(th),math.sin(th)));n=np.array((-d[1],d[0]));g=[]
  for i in range(9):
   s=i/8.;s0=max(.001,min(.999,s));w=(.50 if bee else .65)*math.sin(math.pi*s0)**.65
   line=[]
   for v in (-1.,-.5,0.,.5,1.):
    xy=d*(.59+.72*s+.34*v*v*math.sin(math.pi*s))+n*(w*v)
    z=.11+.19*j+(.78-.13*j)*s-.045*v*v*math.sin(math.pi*s)
    line.append(point(xy[0],xy[1],z,'a5ae75' if v==0 else '8e7356' if not bee else '9b9865'))
   g.append(line)
  for i in range(8):
   for k in range(4):tri.append((g[i][k],g[i][k+1],g[i+1][k+1],g[i+1][k]))
 return np.array(p),np.array(q),tri,colors
