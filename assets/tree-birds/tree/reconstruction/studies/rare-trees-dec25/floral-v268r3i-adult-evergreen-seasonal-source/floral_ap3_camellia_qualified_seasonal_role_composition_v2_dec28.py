"""Exact vectorized original piecewise-linear clock sampling; avoids repeated
quadratic source search under held 120s scalar assembly. No dates/tolerance
changes; original role partitions and held paths unchanged."""
from floral_ap3_camellia_qualified_seasonal_role_composition_dec28 import *
def vector_clock(keys,frames):
 K=np.asarray(keys,dtype=np.float64);a=np.clip(np.searchsorted(K[:,0],frames,side='left')-1,0,len(K)-2)
 lo,x=K[a].T;hi,y=K[a+1].T
 values=x+(y-x)*(frames-lo)/(hi-lo)
 values=np.where(frames<K[0,0],K[0,1],np.where(frames>K[-1,0],K[-1,1],values))
 # Independent original scalar interpolation at knot, boundary and staggered dates.
 for f in sorted({1,85,115,145,188,351,413,529,558,596,720,*[int(v)for v in K[:,0]]}):
  if 1<=f<=720:assert values[f-1]==evaluated_scalar_rows(keys,f)
 return values
def site_rows(i,s):
 a=second_year_reproductive_plan(i,s,False);assert s['flower']and s['phase']<.32 and not a['selected']
 e=a['actual_first_end'];drop=member_detachment_date(flower_senescence_rows(s,False),.64)
 fr0=scale_rows(a['old_flower']);fr1=scale_rows(a['fruit']);mat=fruit_maturity_rows(s,False);op=capsule_dehiscence_rows(s,False)
 releases=[member_detachment_date(mat,t)for t in THRESHOLDS];frames=np.arange(1,721,dtype=np.float64)
 old,fruit,m,d=(vector_clock(k,frames)for k in(fr0,fr1,mat,op))
 seat=np.array([smooth((f-drop)/max(1,e-1-drop))for f in frames]);scale=np.where(frames<=e-1,old,1.)
 mask=sum((1<<j)*(m<=t).astype(np.int32)for j,t in enumerate(THRESHOLDS))
 assert not np.any((d>0)&((fruit!=1)|(mask!=0)))
 rows=np.column_stack((frames,old,fruit,m,d,scale,seat,mask))
 assert np.array_equal(rows[e-2,5:],rows[e-1,5:])
 for j,r in enumerate(releases):assert int(rows[r-2,-1])&(1<<j) and not int(rows[r-1,-1])&(1<<j)
 return rows,releases
