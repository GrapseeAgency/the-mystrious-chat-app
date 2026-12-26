"""Source-only local phenology, no moved old seats/scales or new flowers."""
import math
from collections import defaultdict
from statistics import median
OPEN_ATTR='measuredGrowthOpenSpan'
def phase(row):return (row['flutter']%(2*math.pi))/(2*math.pi)
def nearest_owner(g,a,row):
 k=row['owner']
 while k is not None:
  if g.get(k):return g[k]
  k=a[k]['host']
 return ()
def apply_season_handoff(slug,a,g,spans):
 bee=slug=='copper-beech'
 if not bee:
  flowers=defaultdict(list)
  for name,rows in g.items():
   if name.startswith('flower cluster '):
    for r in rows:flowers[r['owner']].append((name,r))
  if not flowers:raise ValueError('preserved old cauliflorous flowering absent')
  fallback=median(r['end'] for rows in flowers.values() for _,r in rows)
  for name,rows in g.items():
   if name.startswith('adult leaf '):
    for r in rows:
     # A measured early minority of the original mature leaf cohorts,
     # not a simultaneous whole-crown swap. The peak flower remains bare.
     if r['birth']>409. or phase(r)>=.50:continue
     fam=nearest_owner(flowers,a,r);end=median(x['end'] for _,x in fam) if fam else fallback
     first=max(373.,min(387.,end-16.+9.*phase(r)))
     r['birth']=min(r['birth'],first)
   elif name=='flat pods':
    for r in rows:
     fam=nearest_owner(flowers,a,r);end=median(x['end'] for _,x in fam) if fam else fallback
     old_b=float(r['birth']);u,_=spans(name,r)
     first=max(388.,min(409.,end-1.+5.*phase(r)))
     r['birth']=min(old_b,first);r[OPEN_ATTR]=old_b+u-r['birth']
 else:
  leaves=defaultdict(list)
  for name,rows in g.items():
   if name.startswith('adult spray '):
    for r in rows:leaves[r['owner']].append((name,r))
  if not leaves:raise ValueError('existing Fagus spring leaf-bearing shoots absent')
  for name in ('male catkins','paired female florets'):
   for r in g[name]:
    fam=nearest_owner(leaves,a,r)
    if not fam:raise ValueError('flower lacks existing nearby leaf station')
    ln,l=min(fam,key=lambda z:abs(z[1]['seat']-r['seat']))
    u,_=spans(ln,l);a0,b0=spans(name,r)
    first=l['birth']+.35*u+1.+1.5*phase(r)
    # Flowers follow local expanding leaves, not an independent earlier
    # crown-wide timer. Preserve earlier dates already in correct order.
    if first>r['birth']:
     r['birth']=first
     r['end']=max(r['end'],min(414.,first+a0+.80*b0))
  females=defaultdict(list)
  for r in g['paired female florets']:females[r['owner']].append(('paired female florets',r))
  for r in g['four-valved nut cupule']:
   fam=nearest_owner(females,a,r)
   if not fam:raise ValueError('mast must connect to actual same/ancestral female tissue')
   _,q=min(fam,key=lambda z:abs(z[1]['seat']-r['seat']))
   old_b=float(r['birth']);u,_=spans('four-valved nut cupule',r)
   first=max(q['birth']+12.,q['end']-5.+5.*phase(r))
   r['birth']=min(old_b,first);r[OPEN_ATTR]=old_b+u-r['birth']
def folded_corolla_local(width,height,k,x0,q,t):
 """Cercis unfurl: curve a petal's width around a fine bud arc rather than
 scaling its full open corolla. Open geometry and all peduncles/calyces
 are original. Return local z/u/v only; no geometry or viewport dependency.
 """
 w=width*t*max(.014,math.sin(math.pi*q)**.72)
 open_v=(1 if k==0 else -1 if k==2 else .35)*(height*(.19*q+.42*q*q)+(.0016 if k==0 else .0007)*t*t*math.sin(math.pi*q))
 old=(.003+height*q,x0*(.63+q)+w,open_v)
 if q==0.:return old
 rad=max(.00145,width*.42);theta=w/rad
 transverse=rad*math.sin(theta);wrap=rad*(1.-math.cos(theta))
 direction=1. if k==0 else -1. if k==2 else (.7 if x0>0 else -.7)
 pitch=.39*q
 return (.003+height*q*math.cos(pitch),x0*(.63+.36*q)+transverse,direction*(height*q*math.sin(pitch)+.70*wrap))
