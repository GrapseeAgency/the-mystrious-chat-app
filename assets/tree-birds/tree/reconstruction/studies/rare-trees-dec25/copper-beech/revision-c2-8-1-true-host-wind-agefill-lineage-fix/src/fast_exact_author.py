"""Batched exact author computations; no bpy; preserve full stored float32 decks."""
import math
import numpy as np
from cambial_wood import sample,reach,organ_point,organ_point_cached

class AttachmentBatch:
 def __init__(self,a,rows):
  self.keys=tuple(a);self.index={k:i for i,k in enumerate(self.keys)};self.rows=rows
  self.length=np.asarray([len(a[k]['path']) for k in self.keys],np.int64)
  self.offset=np.r_[0,np.cumsum(self.length[:-1])]
  self.path=np.concatenate([a[k]['path'] for k in self.keys]).astype(float,copy=False)
  self.power=np.asarray([.78 if k=='stem' else .94 if a[k]['root'] else 1.12 if a[k]['level']<=2 else 1.36 for k in self.keys],float)
  self.endR=np.asarray([a[k]['endR'] for k in self.keys],float)
  self.owner=np.asarray([self.index[q['owner']] for q in rows],np.int64)
  self.seat=np.asarray([q['seat'] for q in rows],float)
  self.normal=np.asarray([q['normal'] for q in rows],float)
  self.a=a
 def coords(self,st,indices=None):
  owner=self.owner if indices is None else self.owner[indices]
  seat=self.seat if indices is None else self.seat[indices]
  normal=self.normal if indices is None else self.normal[indices]
  # Reproduce the original scalar Catmull-Rom and radius algebra in
  # identical operation order for the actual per-row owners. Native
  # storage uses float32; exact paired proof checks every stored row.
  st_reach=np.array([st.reach[k] for k in self.keys],float)
  st_base=np.array([st.base[k] for k in self.keys],float)
  st_root=np.array([st[k] for k in self.keys],float)
  u0=np.minimum(seat,st_reach[owner]);length=self.length[owner];offset=self.offset[owner]
  z=np.clip(u0,0.,1.)*(length-1);i=np.minimum(length-2,z.astype(int));u=(z-i)[:,None]
  a=self.path[offset+np.maximum(0,i-1)];b=self.path[offset+i];c=self.path[offset+i+1];d=self.path[offset+np.minimum(length-1,i+2)]
  p=.5*((2*b)+(-a+c)*u+(2*a-5*b+4*c-d)*u*u+(-a+3*b-3*c+d)*u*u*u)
  pos=st_root[owner]+p-self.path[offset]
  r=np.maximum(st_reach[owner],1e-7);t=np.clip(u0/r,0,1);base=st_base[owner];endR=self.endR[owner];pow0=self.power[owner]
  tip=np.minimum(base*.23,np.maximum(.00014,endR*(.12+.88*np.minimum(1.,r))))
  radius=tip+(base-tip)*np.power(1.-t,pow0)
  return pos+normal*radius[:,None]*.97

def prepare_attachment_data(a,rows,frames,rootposes,grade):
 keys=list(rows);flat=[];slices={};early_index=[];early_slices={}
 for name in keys:
  start=len(flat);rr=rows[name];flat.extend(rr);end=len(flat);slices[name]=slice(start,end)
  if min(q['birth'] for q in rr)<frames[-1]:
   es=len(early_index);early_index.extend(range(start,end));early_slices[name]=slice(es,len(early_index))
 plan=AttachmentBatch(a,flat);mature=plan.coords(rootposes[frames[-1]])
 early_index=np.asarray(early_index,np.int64);early={}
 for f in frames[:-1]:
  early[f]=plan.coords(rootposes[f],early_index)
 decks={}
 for name in keys:
  m=mature[slices[name]]
  decks[name]=[early[f][early_slices[name]] for f in frames[:-1]]+[m] if name in early_slices else [m]*len(frames)
 # Original landing grade uses true release seat, even for mature-only
 # groups with no detach date. All common key-date coordinates are
 # reused in double precision, and unique fractional dates retain the
 # exact original scalar ancestor calculation, never snapped.
 release=np.asarray([max(1.,min(q['drop'],282.)) for q in flat],float)
 landxyz=np.empty_like(mature);common=np.zeros(len(flat),bool)
 for f in frames:
  ii=np.flatnonzero(release==f)
  if len(ii):
   landxyz[ii]=mature[ii] if f==frames[-1] else plan.coords(rootposes[f],ii);common[ii]=True
 for ix in np.flatnonzero(~common):
  row=flat[int(ix)];landxyz[ix]=organ_point(a,row,float(release[ix]))
 landing=np.asarray([(q['drift'][0],q['drift'][1],grade(float(x)+q['drift'][0],float(y)+q['drift'][1])+q['drift'][2]) for q,(x,y,_) in zip(flat,landxyz)],float)
 return decks,{name:landing[slices[name]] for name in keys}

class CachedAbsolutePoints:
 """Memoize actual recursive parent bases. No recomposition or pose snap."""
 def __init__(self,a,f):
  self.a=a;self.f=f;self.reaches={k:reach(x,f) for k,x in a.items()};self.parentbase={}
 def point(self,k,u):
  x=self.a[k];offset=sample(x['path'],min(u,self.reaches[k]))-x['path'][0]
  if x['host'] is None:return x['path'][0]+offset
  base=self.parentbase.get(k)
  if base is None:
   base=self.point(x['host'],x['seat']);self.parentbase[k]=base
  return base+offset
