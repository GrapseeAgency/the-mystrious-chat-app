"""Independent literal packed source-age binary-search float32 candidate.
A single editable shared native field replaces thousands of relative keys.
All original sampled source targets, source scales and exact old thresholds."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from derive_d6_actual_juvenile_cambium_r5 import build,world_scales
def H(x):return hashlib.sha256(x).hexdigest()
def J(x):return(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def main(cache,source,schedule,out):
 assert not out.exists();raw=(cache/'source-expectations.json').read_bytes();D=json.loads(raw);p=json.loads((source/'derived-only-proof.json').read_bytes());q0=(schedule/'source-proof.json').read_bytes();q=json.loads(q0);buf=(schedule/'bounded-native-relative-keys.f32').read_bytes();assert H(raw)==p['actual_original_d6_source_sha256']and H(buf)==q['actual_native_relative_key_source_sha256']and q['actual_parent_r52_derivation_sha256']==H((source/'derived-only-proof.json').read_bytes())
 A=np.array(p['actual_age_rows']);end=int(np.where(A==19.5)[0][0]);ages=A[:end+1];dates=np.array([a+(b-a)*u for a,b in zip(ages[:-1],ages[1:])for u in(0.,.25,.5,.75)]+[ages[-1]]);d32=dates.astype('f4');oldidx=np.minimum(np.arange(len(dates))//4,end-1);fraction=((dates-ages[oldidx])/(ages[oldidx+1]-ages[oldidx]))
 src=(source/'trunk-cambial-targets.f32').read_bytes();other=(source/'support-cambial-targets.f32').read_bytes();assert H(src)==p['actual_trunk_key_data_sha256']and H(other)==p['actual_support_key_data_sha256'];T=np.frombuffer(src,'<f4').reshape(len(A),-1,3)[:end+1];P=build('spruce');owners=np.repeat(np.array([x['owner']for x in D['blueprint']['rings']]),32);rec={-1:(T,owners)};by={int(x['axis']):x for x in p['actual_support_records']}
 for i,r in by.items():
  k=np.frombuffer(other[r['offset']:r['offset']+r['bytes']],'<f4').reshape(len(A),-1,3)[:end+1];rec[i]=(k,np.full(k.shape[1],i))
 axis=np.unique(np.concatenate([x[1]for x in rec.values()]));ix={i:j for j,i in enumerate(axis)};sc=np.asarray([[v[int(i)]for i in axis]for v in (world_scales(P,a)for a in dates)])
 result=[];ma=0.;bad=[]
 for r in q['actual_source_object_rows']:
  i=r['axis'];orig,own=rec[i];key=r['actual_source_keys'];ak=np.asarray([x['age']for x in key],'f4');n=orig.shape[1];K=np.stack([np.frombuffer(buf[x['offset']:x['offset']+x['bytes']],'<f4').reshape(n,3)for x in key]);assert all(H(k.tobytes())==x['sha256']for k,x in zip(K,key)) and H(K[-1].tobytes())==r['actual_native_basis_sha256'] and len(K)<=256
  # Exact integer binary search through literal age field: max 8 iterations.
  lo=np.zeros(len(dates),'i4');hi=np.full(len(dates),len(K)-1,'i4')
  for z in range(8):
   mid=(lo+hi)//2;advance=ak[mid]<=d32;lo=np.where(advance,mid,lo);hi=np.where(advance,hi,mid)
  a0=np.minimum(lo,len(K)-2);a1=a0+1;assert np.array_equal(a0,np.clip(np.searchsorted(ak,d32,'right')-1,0,len(K)-2))
  u=np.clip((d32-ak[a0])/(ak[a1]-ak[a0]),0,1).astype('f4');s=sc[:,[ix[j]for j in own]];worst=0.;extra=0.;basis=K[-1]
  for t in range(len(dates)):
   old=orig[oldidx[t]].astype('f8')*(1-fraction[t])+orig[oldidx[t]+1].astype('f8')*fraction[t]
   delta=(K[a0[t]]-basis)*(np.float32(1)-u[t])+(K[a1[t]]-basis)*u[t];actual=basis.astype('f8')+delta.astype('f8');e=float(np.max(np.linalg.norm(old-actual,axis=1)*s[t]));worst=max(worst,e)
   zz=K[a0[t]].astype('f8')*(1-float(u[t]))+K[a1[t]].astype('f8')*float(u[t]);extra=max(extra,float(np.max(np.linalg.norm(actual-zz,axis=1)*s[t])))
  limit=.000015 if i==-1 or i in range(32,39)else .000020;ok=worst<=limit+1e-9 and np.array_equal((K[-1]-basis),np.zeros_like(basis));ma=max(ma,worst);result.append(dict(axis=i,actual_literal_packed_rows=len(K),actual_binary_search_iterations=8,actual_source_quarter_samples=len(dates),actual_worst_world_error_m=worst,actual_packed_float32_additional_error_m=extra,actual_exact_unchanged_mature_delta=True,actual_candidate_ready=ok))
  if not ok:bad.append(i)
  if len(result)%20==0:print('actual packed source rows',len(result),len(q['actual_source_object_rows']),len(bad),flush=True)
 z=dict(scope='R54 same literal R52 source targets through one packed binary-search float32 interpolation field, real original world owner scale and all original quarter-date thresholds unchanged. No native run.',actual_input_schedule_sha256=H(q0),actual_raw_packed_source_target_sha256=H(buf),actual_source_object_count=len(result),actual_source_rows=result,actual_candidate_ready=not bad,actual_held_objects=bad,actual_worst_world_interpolation_error_m=ma);out.write_bytes(J(z));print({k:v for k,v in z.items()if k!='actual_source_rows'},flush=True)
if __name__=='__main__':
 a=argparse.ArgumentParser();[a.add_argument(k,type=Path)for k in('cache','source','schedule','out')];q=a.parse_args();main(q.cache,q.source,q.schedule,q.out)
