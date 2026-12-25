"""Exact new-leader deck and actual native float32 release-seat interpolation."""
import numpy as np
from apical_growth import LEADER_LEAF, ACTIVE_TIP, REST_TIP
from fast_exact_author import prepare_attachment_data
LEADER_GROUPS=(LEADER_LEAF,ACTIVE_TIP,REST_TIP)
def stored_point_at(poses,dates,f):
 i=max(0,min(len(dates)-1,int(np.searchsorted(dates,float(f),side='right')-1)))
 lo=np.asarray(poses[i],np.float32).astype(float)
 if i==len(dates)-1:return lo
 u=max(0.,min(1.,(float(f)-dates[i])/(dates[i+1]-dates[i])))
 return lo*(1.-u)+np.asarray(poses[i+1],np.float32).astype(float)*u
def frozen_new_leader_release(poses,dates,rows,grade):
 anchors=[];land=[]
 for i,row in enumerate(rows):
  f=float(np.float32(row['drop']))
  x=stored_point_at(poses,dates,f)[i].astype(np.float32)
  dx,dy,dz=np.asarray(row['drift'],np.float32).astype(float)
  anchors.append(x);land.append((dx,dy,grade(float(x[0])+dx,float(x[1])+dy)+dz))
 return np.asarray(anchors,np.float32),np.asarray(land,np.float32)
def prepare_synced_leader_data(a,rows,orig_dates,wood_dates,states,grade):
 old={n:q for n,q in rows.items() if n not in LEADER_GROUPS};new={n:q for n,q in rows.items() if n in LEADER_GROUPS}
 if tuple(new)!=LEADER_GROUPS or sum(map(len,new.values()))!=34 or sum(map(len,old.values()))!=54471:
  raise ValueError('exact unchanged old and new leader tissue station roster')
 # Old source path/point ordering/landing retained exactly, no extra
 # dates or changed shape interpolation for even one old station.
 decks,land=prepare_attachment_data(a,old,orig_dates,states,grade)
 nd,nl=prepare_attachment_data(a,new,wood_dates,states,grade)
 anchors,nl[LEADER_LEAF]=frozen_new_leader_release(nd[LEADER_LEAF],wood_dates,new[LEADER_LEAF],grade)
 decks.update(nd);land.update(nl)
 return decks,land,anchors
