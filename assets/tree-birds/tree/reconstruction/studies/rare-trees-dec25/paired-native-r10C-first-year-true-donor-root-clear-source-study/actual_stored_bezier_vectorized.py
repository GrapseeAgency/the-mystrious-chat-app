"""Vectorized pure source evaluation of original saved Bezier clock handles.
Same exact mathematical curve as the independently validated scalar clock.
Neither arbitrary-time native float-bit equality nor a native evaluation claim."""
import numpy as np

def layout(rows):
 v=np.asarray([q['actual_native_bezier_vec']for q in rows],float)
 assert v.ndim==3 and v.shape[1]==3 and np.all(np.diff(v[:,1,0])>0) and np.all(np.diff(v[:,1,1])>=0)
 assert all(q['ipo']==2 for q in rows)
 p=np.stack((v[:-1,1,:2],v[:-1,2,:2],v[1:,0,:2],v[1:,1,:2]),axis=1)
 assert np.all(np.diff(p[:,:,0],axis=1)>=0)and np.all(np.diff(p[:,:,1],axis=1)>=0)
 return v[:,1,:2],p
def evaluate(segments,values,dim):
 keys,curves=segments;v=np.asarray(values,float);x=keys[:,dim]
 assert np.all(v>=x[0]-1e-10)and np.all(v<=x[-1]+1e-10)
 assert np.all(np.diff(x)>0)or dim==0
 i=np.clip(np.searchsorted(x,v,side='right')-1,0,len(x)-2);p=curves[i];lo=np.zeros(v.shape,float);hi=np.ones(v.shape,float)
 def cubic(t,k):
  q=1.-t;return q*q*q*p[...,0,k]+3*q*q*t*p[...,1,k]+3*q*t*t*p[...,2,k]+t*t*t*p[...,3,k]
 for _ in range(60):
  mid=(lo+hi)*.5;ok=cubic(mid,dim)<v;lo=np.where(ok,mid,lo);hi=np.where(ok,hi,mid)
 out=cubic((lo+hi)*.5,1-dim);out=np.where(v<=x[0],keys[0,1-dim],out);out=np.where(v>=x[-1],keys[-1,1-dim],out);return out
def clock_vectors(doc,stock,scalar):
 curves=doc['actual_native_growth_season_fcurves'];g=layout(curves['["Growth age"]']['actual_native_key_rows']);s=layout(curves['["Season clock"]']['actual_native_key_rows']);assert doc['actual_native_master_sha256']==stock['master_sha256']
 frames=np.asarray([q['frame']for q in stock['frames']],float);errors=[]
 for a,key in ((g,'growth_age'),(s,'season_clock')):
  b=evaluate(a,frames,0);e=float(np.max(np.abs(b-np.asarray([q[key]for q in stock['frames']],float))));assert e<=3e-7;errors.append(e)
 tests=np.linspace(float(s[0][0,1]),float(s[0][-1,1]),41)
 f=evaluate(s,tests,1);v=evaluate(g,f,0);old=np.asarray([scalar(float(q))for q in tests]);assert np.max(np.abs(v-old))<5e-14
 def inverse(t):
  fs=evaluate(s,t,1);return fs,evaluate(g,fs,0)
 return inverse,{'actual_original_native_evaluated_date_max_age_error':errors[0],'actual_original_native_evaluated_date_max_season_error':errors[1],'actual_independent_41_scalar_bezier_numeric_agreement':float(np.max(np.abs(v-old)))}
