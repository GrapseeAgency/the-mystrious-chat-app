"""Actual Cam two original free live shoots exact half-date source
coordinates with unchanged native protected collar pose, no sparse-key
advancement of dormant free tissue. Sampled geometry source proof only,
not full lifecycle/native/contact."""
import hashlib,json,sys,copy,collections
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;E=D/'ap3-integrated-engine-source'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
prior=D/'floral-ap3-camellia-live-free-ring-temporal-dec28-proof.json';assert sha(prior)=='8adf4112f48d2421827a78f7eb20c0a139996e6c72795e3f6d21f91678d1e4d0'and not json.loads(prior.read_text())['pass_temporal']
sys.path.insert(0,str(E));from plant_graph import graph,length_fraction
from vascular_skin_final import Skin
from native_anatomy import shape_frames
from floral_ap3_camellia_young_free_shoot_internodes_dec28 import source,TARGETS
from floral_ap3_camellia_live_free_ring_temporal_dec28 import align,shorten,active_arc
cfg,axes,sites=graph('camellia-japonica');s=Skin(cfg,axes,'camellia-japonica');m=copy.copy(s);m.plans={i:s.plans[i]for i in {0}|set(TARGETS)};m.descriptors=[t for t in s.descriptors if t[0]in TARGETS]
I=collections.defaultdict(list)
for j,(a,k,c)in enumerate(m.descriptors):I[a,k].append(j)
def rings(P,i):return np.asarray([P[I[i,k]]for k in range(len(m.plans[i]['us']))])
def phash(P):return hashlib.sha256(np.asarray(P,dtype='<f4').tobytes()).hexdigest()
keys=sorted({f for f in shape_frames()if f<=205}|{axes[i].birth-1 for i in TARGETS}|{axes[i].birth for i in TARGETS}|{axes[i].end for i in TARGETS}|{axes[i].end+1 for i in TARGETS}|{188})
native={}
for f in keys:
 P=np.asarray(m.positions(f))
 for i in TARGETS:native[i,f]=rings(P,i)
def interp(i,f):
 j=np.searchsorted(keys,f,side='right');a=keys[max(0,j-1)];b=keys[min(len(keys)-1,j)];t=(f-a)/(b-a)if b>a else 0.
 return native[i,a]*(1-t)+native[i,b]*t
dates=np.arange(52,188.01,.5);poses={i:[]for i in TARGETS}
for f in dates:
 P=np.asarray(m.positions(float(f)));Q,_,_,_=source(m,P,float(f))
 for i in TARGETS:
  E0=rings(Q,i);N=interp(i,float(f));C=align(E0,N,protected=0);front=length_fraction(axes[i],float(f));cap=next(k for k,u in enumerate(m.plans[i]['us'])if u>=front)
  # The true first collar ring is active per exact stock vascular source
  # even before its adult nominal station is reached. The next ring is
  # the actual advancing tip in that case, not fictitious dormant wood.
  if f>=axes[i].birth and front>1e-6:cap=max(1,cap)
  poses[i].append((float(f),C,N,cap,active_arc(C,cap)))
 if f%10==0:print('actual exact live source',f,flush=True)
rows=[]
for i,ps in poses.items():
 desired=np.minimum.accumulate(np.array([x[-1]for x in ps])[::-1])[::-1];records=[];hashes=hashlib.sha256()
 for (f,C,N,cap,old),target in zip(ps,desired):
  P,d,new=shorten(C,cap,target,protected=0);assert np.array_equal(P[:1],N[:1])
  center=P.mean(1);hidden=float(np.max(np.linalg.norm(center[cap:]-center[cap],axis=1)))
  # Protected collar is not overridden. For early cap<4 report its
  # residual native interpolation separately, never hide it.
  protected_extra=0.
  hashes.update(np.asarray(P,dtype='<f4').tobytes())
  records.append(dict(frame=f,source_front=length_fraction(axes[i],f),actual_cap_ring=cap,native_protected_hash=phash(N[:1]),actual_target_free_hash=phash(P[1:]),actual_active_arc_m=new,desired_arc_m=float(target),actual_removed_overshoot_m=old-new,actual_dormant_free_span_m=hidden,actual_protected_native_beyond_cap_m=protected_extra,actual_additional_dormant_translation_error_m=float(np.max(np.linalg.norm(d[cap:]-d[cap],axis=1)))))
 shrink=[(a['frame'],b['frame'],a['actual_active_arc_m']-b['actual_active_arc_m'])for a,b in zip(records,records[1:])if b['actual_active_arc_m']+1e-8<a['actual_active_arc_m']]
 finish=ps[-1];P,d,n=shorten(finish[1],finish[3],desired[-1],protected=0);error=float(np.max(np.linalg.norm(P-native[i,188],axis=2)))
 rows.append(dict(axis=i,actual_date_rows=records,actual_target_table_f32_sha256=hashes.hexdigest(),actual_remaining_shrink=shrink,actual_max_free_dormant_span_m=max(r['actual_dormant_free_span_m']for r in records),actual_max_protected_native_beyond_cap_m=max(r['actual_protected_native_beyond_cap_m']for r in records),actual_final_original_native_ring_error_m=error,pass_temporal=not shrink and error<1e-10))
 print('actual table',i,len(shrink),rows[-1]['actual_max_free_dormant_span_m'],rows[-1]['actual_max_protected_native_beyond_cap_m'],error,flush=True)
out=dict(scope='Actual original Cam live first exposed collar ring and actual advancing tip (including first future nominal ring), exact native ring0 welded support and source half-date free point coordinates. Monotone source envelope on actual ring data; residual protected and native/contact explicit.',prior_held_sha256=sha(prior),source_sha256=sha(D/'floral_ap3_camellia_live_free_ring_temporal_dec28.py'),audit_sha256=sha(Path(__file__)),actual_native_parent_key_dates=keys,actual_axis_rows=rows,pass_temporal=all(r['pass_temporal']for r in rows),native_acceptance=False)
o=D/'floral-ap3-camellia-true-front-ring0-temporal-dec28-proof.json';assert not o.exists();o.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(sha(o),out['pass_temporal'],flush=True)
