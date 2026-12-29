"""Actual source cohort-edge living cortex refinement after V745 wide
29mm blend looked watercolor-like. Real irregular tissue labels and weather
channels retained. Physical edge narrowness reflects actual exposure phase
contrast; soft chemical transition for similar cohorts, thin optical lip for
older cortex edge only. No manufactured pigments, stripe/noise, native/art
or complete lifecycle claim. Current material relief is day203 diagnostic."""
import argparse,hashlib,json,math,sys
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def sm(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def mix(x):return .94*sm((x-.43)/.14)+.06*x
def main(cache,prior,wide,out):
 root=Path(__file__).resolve().parent.parent;sys.path.insert(0,str(root/'next'));from eucalyptus_actual_exposure_edge_metric_v7371 import metric_chart
 receipt=(cache.parent/'fresh-source-reconstruction-complete.json').read_bytes();assert H(receipt)=='e292b0b9c12c1678d3f4d9f6c5b4f3c975b776b9006acf9fbb53c07394ce16c7';rows={q['stage']+'/'+q['filename']:q for q in json.loads(receipt)['actual_outputs_exact']}
 def get(k):b=(cache/k).read_bytes();assert H(b)==rows[k]['sha256'];return b
 B=json.loads(get('cache/source-expectations.json'))['blueprint'];S0=np.frombuffer(get('cache/phase-primary.raw'),'u1').reshape(3072,768,4);S1=np.frombuffer(get('cache/phase-neighbor.raw'),'u1').reshape(3072,768,4)
 e0=(prior/'eucalyptus-coherent-living-cortex-v738-primary.raw').read_bytes();e1=(prior/'eucalyptus-coherent-living-cortex-v738-neighbor.raw').read_bytes();assert H(e0)=='524d38020ba5129f7acb022f3b85c55ec9901a75d88017ed2c9aafd0d81a906c'and H(e1)=='8873f2372f92b30d4f652a491ddbb4bcbdaed6537d78d7db007b9b8dc8ff02d7';A=np.frombuffer(e0,'u1').reshape(3072,768,4);Q=np.frombuffer(e1,'u1').reshape(3072,768,4);h,w=A.shape[:2]
 p=(wide/'eucalyptus-actual-age-edge-continuity-v745-proof.json').read_bytes();P=json.loads(p);b0=(wide/'eucalyptus-age-edge-continuity-v745-primary.raw').read_bytes();b1=(wide/'eucalyptus-age-edge-continuity-v745-neighbor.raw').read_bytes();assert H(b0)==P['actual_primary_sha256']and H(b1)==P['actual_neighbor_sha256'];W0=np.frombuffer(b0,'u1').reshape(h,w,4);W1=np.frombuffer(b1,'u1').reshape(h,w,4)
 code=lambda q:q[:,:,0].astype('i4')*256+q[:,:,1].astype('i4');sourcecodes=np.unique(np.r_[code(S0).ravel(),code(S1).ravel()]);phases=np.asarray([q['phase']for q in B['ribbons']]);sheet=np.rint(127.5+127.5*np.cos(math.tau*phases)).astype('i4')*256+np.rint(127.5+127.5*np.sin(math.tau*phases)).astype('i4');lock=np.isin(code(S0),sheet)|np.isin(code(S1),sheet);assert lock.sum()==372310 and len(sheet)==48;dom=np.where(A[:,:,2]>=128,code(Q),code(A));assert np.array_equal(dom[~lock],code(W0)[~lock]);edge=dom!=np.roll(dom,1,axis=1);edge|=np.roll(edge,-1,axis=1);v=dom[1:]!=dom[:-1];edge[1:]|=v;edge[:-1]|=v;ss,arc,L,dy=metric_chart(B,h,w)
 # Metric nearest tissue boundary. All physically relevant periodic chart
 # neighbors within max18mm searched; no artificial seam or stripe.
 limit=.018;ny=math.ceil(limit/dy);distance=np.full((h,w),np.inf);neighbor=dom.copy()
 for y in range(h):
  best=distance[y];bestcode=neighbor[y]
  for yy in range(max(0,y-ny),min(h,y+ny+1)):
   dz=abs(yy-y)*dy
   if dz>limit:continue
   e=np.flatnonzero(edge[yy])
   if not len(e):continue
   xp=arc[y,e];z=arc[y];k=np.searchsorted(xp,z)
   for j in ((k-1)%len(e),k%len(e)):
    i=e[j];dx=np.minimum(np.abs(xp[j]-z),L[y]-np.abs(xp[j]-z));dist=np.hypot(dx,dz)
    for c in (dom[yy,i],dom[yy,(i-1)%w],dom[yy,(i+1)%w],dom[max(0,yy-1),i],dom[min(h-1,yy+1),i]):
     good=(c!=dom[y])&(dist<best);best[good]=dist[good];bestcode[good]=c[good]
  if y%512==0:print('actual tissue edge row',y,flush=True)
 phase=lambda c:np.arctan2((c%256)*2.-255.,(c//256)*2.-255.)/math.tau
 a=phase(dom);b=phase(neighbor);delta=np.abs((a-b+.5)%1-.5);contrast=sm((delta-.015)/.28);margin=np.maximum(dy*1.10,.017-.011*contrast);f=.5*(1-sm(distance/margin));f[~np.isfinite(distance)]=0.;lut=mix(np.arange(256)/255);idx=np.clip(np.searchsorted(lut,f),1,255);idx=np.where(np.abs(lut[idx-1]-f)<np.abs(lut[idx]-f),idx-1,idx)
 C=W0.copy();D=W1.copy();sel=~lock;C[:,:,2][sel]=idx[sel].astype('u1');D[:,:,0][sel]=(neighbor[sel]//256).astype('u1');D[:,:,1][sel]=(neighbor[sel]%256).astype('u1');assert np.array_equal(C[lock],S0[lock])and np.array_equal(D[lock],S1[lock])and np.array_equal(C[:,:,3],W0[:,:,3])and np.array_equal(D[:,:,2:],W1[:,:,2:])and np.array_equal(code(C),code(W0))and np.all(np.isin(code(D),sourcecodes))
 # Optical lip microfield tied to actual exposure contact age ordering,
 # not generic noise or vertical watercolor. 0.18mm actual old rind scale.
 age=(a+203/365)%1;age_neighbor=(b+203/365)%1;older=sm((age-age_neighbor-.03)/.22);ridge=(1-sm(distance/np.maximum(.005,dy*.9)))*contrast*older;ridge[~np.isfinite(distance)]=0.;ridge[lock]=0.;weather=S0[:,:,3].astype(float)/255;dry=sm((age-.38)/.54)*weather;dry[lock]=0.;rough=np.clip(.30+.33*dry+.15*ridge,0,1);rough[lock]=0.;T=np.empty_like(C);T[:,:,0]=np.rint(ridge*255).astype('u1');T[:,:,1]=np.rint(dry*255).astype('u1');T[:,:,2]=np.rint(rough*255).astype('u1');T[:,:,3]=np.where(lock,0,255).astype('u1');assert np.all(T[lock]==0)
 low=(ss<=6.5)[:,None]&sel;old=mix(W0[:,:,2].astype(float)/255);new=mix(C[:,:,2].astype(float)/255);q=dict(scope='Actual V738/V745 fixed same irregular cohort labels and locked 48 source original paper clock fields. V772 variable physical actual exposure edge transition, plus current day203 optical relief/roughness diagnostic (0.18mm existing physical rind scale). No new colors/no scene or artist claim.',actual_prior_V745_phase_hashes=[H(b0),H(b1)],actual_original_locked_cells=int(lock.sum()),actual_old_paper_and_weather_exact=True,actual_source_dominant_labels_exact=True,actual_physical_axial_texel_m=dy,actual_variable_margin_m=[float(margin.min()),float(margin.max())],actual_affected_lower_bole_cells=int(low.sum()),actual_old_lower_bole_blend_fraction=float(np.mean(old[low]>.05)),actual_new_lower_bole_blend_fraction=float(np.mean(new[low]>.05)),actual_old_lower_bole_mix_mean=float(old[low].mean()),actual_new_lower_bole_mix_mean=float(new[low].mean()),actual_new_older_edge_microrelief_nonzero=int(np.count_nonzero(T[:,:,0])),actual_max_optical_microrelief_m=float(T[:,:,0].max()/255*.00018),actual_source_primary_sha256=H(C.tobytes()),actual_source_neighbor_sha256=H(D.tobytes()),actual_source_day203_cortex_relief_sha256=H(T.tobytes()),prior_global_hold_preserved=True)
 out.mkdir(exist_ok=False);(out/'eucalyptus-v772-primary.raw').write_bytes(C.tobytes());(out/'eucalyptus-v772-neighbor.raw').write_bytes(D.tobytes());(out/'eucalyptus-v772-current-day203-optical-relief.raw').write_bytes(T.tobytes());(out/'eucalyptus-v772-actual-exfoliation-edge-proof.json').write_bytes(raw(q));print(json.dumps(q,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();[p.add_argument(x,type=Path)for x in ('cache','prior','wide','out')];a=p.parse_args();main(a.cache,a.prior,a.wide,a.out)
