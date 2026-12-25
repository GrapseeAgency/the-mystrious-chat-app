"""Provisional Jacaranda dry-season leaf cohort decline, pure source-only kernel.
Keep real existing leaf mesh, fixed axis/station, original wet flush and dry
endpoint scale vectors, no new leaves, no physical detachment/pollen claim.
Cohort order follows existing leaf age, branch sector, material station and
stable variation. Whole leaves hold size, then short staggered withdrawal with
subtle turgor droop; no canopy-wide simultaneous shrinking pulse.
"""
import hashlib
import numpy as np
WINDOWS=((451,510),(702,774))
def stable(v):
 h=hashlib.sha256(v.encode('utf-8')).digest()
 return int.from_bytes(h[:8],'little')/float(2**64-1)
def smooth(t):
 t=np.clip(t,0.,1.);return t*t*(3.-2.*t)
def interp_dates(f,v,n):
 y=np.column_stack([np.interp(n,f,v[:,j])for j in range(v.shape[1])])
 return y
def windows_plan(rows):
 assert len(rows)>0 and len({r['name']for r in rows})==len(rows)
 result={r['name']:[]for r in rows}
 age0=min(r['first']for r in rows);age1=max(r['first']for r in rows)
 for wi,(lo,hi)in enumerate(WINDOWS):
  items=[]
  for r in rows:
   f=r['dates'];v=r['scale']
   assert lo in f and hi in f and len(f)==len(v)
   start=v[np.flatnonzero(f==lo)[0]].astype('f8');end=v[np.flatnonzero(f==hi)[0]].astype('f8')
   mass=max(0.,float(np.max(start)-np.max(end)))
   age_rank=(r['first']-age0)/max(1.,age1-age0)
   # Branch-level correlated response with distinct second dry return. Older
   # source cohorts generally shed earlier, plus native material station and
   # stable fine variation. No random per-frame flickering.
   b=stable('jac branch '+str(r['axis'])+' season '+str(wi))
   j=stable('jac individual '+r['name']+' season '+str(wi))
   if wi==0:score=.68*age_rank+.22*b+.08*float(r['station'])+.02*j
   else:score=.46*age_rank+.32*b+.17*(1-float(r['station']))+.05*j
   items.append((score,r['name'],mass,start,end,j))
  items.sort(key=lambda x:(x[0],x[1]));total=sum(x[2]for x in items)
  assert total>0.;cum=0.
  for score,name,mass,start,end,j in items:
   # Weighted percentile makes aggregate decline gradual even if the actual
   # native leaf donors differ significantly in scale. Individual leaves
   # remain at original size until their cohort's local release.
   u=(cum+.5*mass)/total;cum+=mass
   center=(lo+6.)+(hi-lo-12.)*u
   half=3.+2.*j
   begin=max(float(lo),center-half);finish=min(float(hi),center+half)
   if mass<1.e-7:begin=float(lo);finish=float(hi)
   assert lo<=begin<finish<=hi
   result[name].append(dict(window=[lo,hi],cohort_order_score=float(score),weighted_release_fraction=float(u),
     baseline_start=start.tolist(),original_dry_endpoint=end.tolist(),declining_scale_mass=mass,release_begin=float(begin),
     release_end=float(finish),droop_radians=float((.065+.10*j)if mass>.05 else 0.),
     roll_radians=float((j-.5)*.09 if mass>.05 else 0.)))
  assert abs(cum-total)<1.e-7*max(1,total)
 return result
def leaf_trajectory(row,plans):
 f=np.asarray(row['dates'],dtype='i4');scale=np.asarray(row['scale'],dtype='f4');rot=np.asarray(row['rotation'],dtype='f4')
 assert np.array_equal(f,np.sort(np.unique(f)))and scale.shape==rot.shape==(len(f),3)
 assert np.isfinite(scale).all()and np.min(scale)>=0 and np.isfinite(rot).all()
 extra=set()
 for q in plans:
  lo,hi=q['window'];begin=q['release_begin'];finish=q['release_end']
  # Sparse actual source-date knots around actual individual withdrawal,
  # not a global dense actor-by-frame bake of every old source channel.
  if q['declining_scale_mass']<1.e-7:
   extra.update(int(round(lo+(hi-lo)*u))for u in (.25,.5,.75))
  else:
   b=max(lo,int(np.floor(begin-7.)));e=min(hi,int(np.ceil(finish)))
   extra.update(range(b,e+1))
  extra.update((lo,hi))
 dates=np.asarray(sorted(set(f.tolist())|extra),dtype='<i4')
 sv=interp_dates(f,scale,dates);rv=interp_dates(f,rot,dates)
 for q in plans:
  lo,hi=q['window'];begin=q['release_begin'];finish=q['release_end']
  mask=(dates>=lo)&(dates<=hi);n=dates[mask].astype('f8')
  hold=1-smooth((n-begin)/max(1.e-8,finish-begin))
  a=np.asarray(q['baseline_start'],dtype='f8');b=np.asarray(q['original_dry_endpoint'],dtype='f8')
  sv[mask]=b+hold[:,None]*(a-b)
  # Subtle actual local hinge droop before withdrawal. Existing wind and
  # petiole action stay, no attachment translation, no leaf mesh deformation
  # or per-object material/field change. Returns to original pose at endpoint.
  wilt=smooth((n-(begin-7.))/7.)*(1-smooth((n-begin)/max(1.e-8,finish-begin)))
  fadein=smooth((n-lo)/3.);fadeout=1-smooth((n-(hi-3.))/3.)
  wilt*=fadein*fadeout
  rv[mask,0]-=q['droop_radians']*wilt
  rv[mask,1]+=q['roll_radians']*wilt
 sv=sv.astype('<f4');rv=rv.astype('<f4')
 for j,q in enumerate(f):
  if not any(lo<q<hi for lo,hi in WINDOWS):
   i=int(np.flatnonzero(dates==q)[0]);sv[i]=scale[j];rv[i]=rot[j]
 assert np.isfinite(sv).all()and np.min(sv)>=0 and np.isfinite(rv).all()
 return dates,sv,rv
def visibility_points(dates,sv,birth,old_gate):
 # Preserve the actual previously verified owner gate outside the two
 # changed seasons. Do not recompute juvenile hidden history from local scale.
 old=np.asarray(old_gate,dtype='f4');assert old.ndim==2 and old.shape[1]==2 and int(old[0,0])==1
 assert np.all(np.diff(old[:,0])>0)and np.all(np.isin(old[:,1],[0.,1.]))
 union=np.asarray(sorted(set(dates.tolist())|set(old[:,0].astype('i4').tolist())),dtype='i4')
 local=interp_dates(dates,sv,union);live=np.max(local,axis=1)>0.
 old_hide=old[np.clip(np.searchsorted(old[:,0],union,side='right')-1,0,len(old)-1),1].astype(bool)
 hidden=old_hide.copy()
 new_on=(live|np.r_[live[1:],False])&(union>=birth)
 windows=np.zeros(len(union),dtype=bool)
 for lo,hi in WINDOWS:windows|=(union>=lo)&(union<hi)
 hidden[windows]=~new_on[windows]
 points=[(int(union[0]),float(hidden[0]))]+[(int(union[i]),float(hidden[i]))for i in range(1,len(union))if hidden[i]!=hidden[i-1]]
 for i in range(1,len(union)):
  if hidden[i]!=hidden[i-1]and windows[i]and union[i]>birth:assert np.max(local[i])==0.,(int(union[i]),local[i])
 # Prove exact integer gate identity outside changed dry seasons, and that
 # no hidden finite leaf is fabricated inside the modified periods.
 f=np.arange(1,841,dtype='i4');a=np.asarray(points,dtype='f4')
 prior=old[np.clip(np.searchsorted(old[:,0],f,side='right')-1,0,len(old)-1),1].astype(bool)
 now=a[np.clip(np.searchsorted(a[:,0],f,side='right')-1,0,len(a)-1),1].astype(bool)
 mask=np.zeros(len(f),dtype=bool)
 for lo,hi in WINDOWS:mask|=(f>=lo)&(f<hi)
 assert np.array_equal(prior[~mask],now[~mask])
 positive=np.max(interp_dates(dates,sv,f),axis=1)>0.
 assert not np.any(mask&now&positive&(f>=birth))
 return points
