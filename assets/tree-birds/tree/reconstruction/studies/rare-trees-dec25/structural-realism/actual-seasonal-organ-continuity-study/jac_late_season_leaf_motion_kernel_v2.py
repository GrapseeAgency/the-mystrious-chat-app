"""Actual original Jac V33 late decline and next flush scale-only timing.
Preserve first current-season decline, exact existing late dry endpoints,
all existing root/wood/leaf attachment and old motion, same actor and
mesh. A physically conservative illustrative withdrawal/unfold timing,
NOT simulation of detached falling leaf or verified mature foliage optics.
"""
import hashlib,numpy as np
WINDOWS=((702,774),(798,840))
def stable(v):return int.from_bytes(hashlib.sha256(v.encode('utf-8')).digest()[:8],'little')/float(2**64-1)
def smooth(x):
 u=np.clip(x,0.,1.);return u*u*(3.-2*u)
def lerp(k,time):return np.interp(time,k[:,0].astype('f8'),k[:,1].astype('f8'))
def step(k,time):return k[np.clip(np.searchsorted(k[:,0],time,side='right')-1,0,len(k)-1),1]
def coords(k):return np.asarray(k,dtype='f4')
def plan(rows):
 # Weighted actual source cohort ordering, not simultaneous new growth.
 F=np.arange(1,841,dtype='f8');out={r['name']:[]for r in rows}
 for wi,(lo,hi) in enumerate(WINDOWS):
  rr=[]
  for r in rows:
   # Same source interpolation, restricted to exact window samples;
   # no unnecessary 840-date allocation to derive a local midpoint.
   t=np.arange(lo,hi+1,dtype='f8');y=np.column_stack([lerp(k,t)for k in r['scale']]);a=y[0];b=y[-1]
   ak=float(a.max());bk=float(b.max());mass=max(0.,(ak*ak-bk*bk) if wi==0 else(bk*bk-ak*ak))
   # Actual old half-mass crossing from existing source; tie break uses
   # earlier source actor age + existing branch location/station,
   # not time-varying random values or invented actor identities.
   yy=y.max(1)
   midpoint=.5*(ak+bk)
   cross=np.flatnonzero(yy<=midpoint)if wi==0 else np.flatnonzero(yy>=midpoint)
   c=float(t[cross[0]])if len(cross)else .5*(lo+hi)
   j=stable(r['name']+' fixed late seasonal '+str(wi))
   branch=stable(str(r['axis'])+' old branch late seasonal '+str(wi))
   score=c+.19*branch+.04*r['station']+.02*j
   rr.append((score,r['name'],mass,a,b,j,c))
  rr.sort(key=lambda x:(x[0],x[1]));total=sum(x[2]for x in rr);assert total>0
  cum=0.
  for score,name,mass,a,b,j,c in rr:
   quant=(cum+.5*mass)/total;cum+=mass
   # Individual late withdrawal formerly 6–10 source frames; spread
   # actual same cohort across ~22–28. Return occurs over ~18–24 frames
   # inside the source's 798–840 already-flowering-to-green order.
   duration=(22.+6.*j)if wi==0 else(18.+6.*j)
   begin=lo+(hi-lo-duration)*quant;end=begin+duration
   # No change to genuinely nongrowing/no-withdrawal existing site.
   if mass<1.e-9:begin=float(lo);end=float(hi)
   out[name].append(dict(window=[lo,hi],actual_original_endpoint_start=a.tolist(),actual_original_endpoint_end=b.tolist(),actual_original_half_scale_crossing=c,old_scale_squared_cohort_mass=mass,old_source_weighted_cohort_rank=quant,new_begin=float(begin),new_end=float(end),unchanged=mass<1.e-9))
  assert abs(cum-total)<1.e-7*max(total,1.)
 return out
def trajectory(old,oldgate,plans):
 old=[coords(x)for x in old];og=coords(oldgate)
 assert len(old)==3 and all(np.array_equal(x[:,0],old[0][:,0])for x in old)
 F=np.arange(1,841,dtype='f8');g0=step(og,F)>0.5
 # Preserve actual previous source dates and old source values everywhere
 # outside two separate bounded late windows. Add sparse 2-frame
 # interior easing samples, with endpoints at true source integer dates.
 ds=set(old[0][:,0].astype('i4').tolist())
 for p in plans:
  lo,hi=p['window'];assert lo in ds and hi in ds
  if p['unchanged']:continue
  b=p['new_begin'];e=p['new_end']
  ds.update([lo,hi,max(lo,int(np.floor(b))),min(hi,int(np.ceil(e)))])
  ds.update(range(max(lo,int(np.floor(b))),min(hi,int(np.ceil(e)))+1,2))
  ds.add(min(hi,int(np.ceil(e))))
 d=np.array(sorted(ds),dtype='i4')
 y=np.column_stack([lerp(x,d)for x in old])
 for p in plans:
  if p['unchanged']:continue
  lo,hi=p['window'];m=(d>=lo)&(d<=hi);u=smooth((d[m]-p['new_begin'])/(p['new_end']-p['new_begin']))
  a=np.array(p['actual_original_endpoint_start']);b=np.array(p['actual_original_endpoint_end'])
  assert np.array_equal(a,np.array([lerp(k,[lo])[0]for k in old]))and np.array_equal(b,np.array([lerp(k,[hi])[0]for k in old]))
  y[m]=a[None,:]*(1-u[:,None])+b[None,:]*u[:,None]
 y=y.astype('f4')
 # The old exact endpoint knots and all existing untouched knots must be
 # bit-identical float32, not merely close.
 for j,k in enumerate(old):
  f=k[:,0];keep=np.ones(len(f),dtype=bool)
  for p,(lo,hi)in zip(plans,WINDOWS):
   if not p['unchanged']:keep&=~((f>lo)&(f<hi))
  idx=np.searchsorted(d,f[keep].astype('i4'));assert np.array_equal(d[idx],f[keep]);y[idx,j]=k[keep,1]
 g=g0.copy();curves=[np.column_stack([d,y[:,j]]).astype('f4')for j in range(3)]
 actual=np.column_stack([lerp(k,F)for k in curves]);live=actual.max(1)>0
 for p in plans:
  if p['unchanged']:continue
  lo,hi=p['window'];ii=(F>=lo)&(F<hi)
  # Visible gate remains off only when both present and next source
  # integer size are exactly zero. No hidden positive interpolated leaf.
  nextlive=np.r_[live[1:],False];g[ii]=~(live[ii]|nextlive[ii])
 idx=np.r_[0,np.flatnonzero(g[1:]!=g[:-1])+1];ng=np.column_stack([F[idx],g[idx].astype('f4')]).astype('f4')
 assert not np.any(y<0.)and np.isfinite(y).all()
 return curves,ng
