"""Attach the existing paired Redbud pods to unique actual old flowering nodes."""
from collections import defaultdict
import math
import numpy as np
from season_handoff import OPEN_ATTR,phase
GROUP_ATTR='fruitSourceFlowerCohort'
INDEX_ATTR='fruitSourceFlowerRow'
def connect_pods(slug,a,g,spans,roots,point):
 if slug!='rising-sun-redbud':return []
 # Source time 410 is mature wood, so each physical candidate is the same
 # fixed live flower base that existed through real spring. Old wood state,
 # bloom rows, and fruit sizes/counts/late dates are preserved.
 st=roots(a,410);flowers=[]
 for k in sorted(g):
  if k.startswith('flower cluster '):
   for i,q in enumerate(g[k]):
    flowers.append((k,i,q))
 if not flowers:raise ValueError('actual redbud flowering nodes absent')
 fpos=np.asarray([point(a,st,q,410) for _,_,q in flowers])
 used=np.zeros(len(flowers),bool);notes=[]
 for i,r in enumerate(g['flat pods']):
  before=np.asarray(point(a,st,r,410));d=np.linalg.norm(fpos-before,axis=1);nearest0=float(d.min())
  # The old paired fruit event is matched to a unique real pre-existing
  # fascicle, closest physically to the old pod seat. No invented flowers,
  # no duplicating a flower node as another independent pollination event.
  d[used]=np.inf;j=int(d.argmin());used[j]=True
  if not np.isfinite(d[j]):raise ValueError('unique real flowering source exhausted')
  k,idx,q=flowers[j];b=float(r['birth']);u,_=spans('flat pods',r);full=b+u
  # Beginning of a tiny ovary overlaps the final fading petal interval
  # rather than inventing another season. Keep exact original full-size
  # maturity, original winter/persistence exit and same pod pigment/size.
  start=q['end']-1.25+1.5*phase(r)
  if not (q['birth']<start<full<r['end']):raise ValueError('invalid local fruit/full timing')
  old_owner=r['owner'];old_seat=r['seat'];n=np.asarray(q['normal'],float)
  v=.16*n+np.asarray((0.,0.,-1.));v=v/np.linalg.norm(v)
  r.update(owner=q['owner'],seat=q['seat'],normal=list(q['normal']),axis=v.tolist(),birth=start)
  r[OPEN_ATTR]=full-start;r[GROUP_ATTR]=int(k[-1]);r[INDEX_ATTR]=idx
  now=np.asarray(point(a,st,r,410));err=float(np.linalg.norm(now-fpos[j]))
  if err>1e-12:raise ValueError('actual fruit node differs from flower base')
  notes.append(dict(podRow=i,oldOwner=old_owner,oldSeat=old_seat,previousNearestM=nearest0,relocationM=float(np.linalg.norm(now-before)),targetGroup=k,targetRow=idx,actualOwner=q['owner'],actualSeat=q['seat'],actualFlowerEnd=q['end'],newFruitBirth=start,oldFullSizeFrame=full,sourceBaseGapM=err))
 return notes
