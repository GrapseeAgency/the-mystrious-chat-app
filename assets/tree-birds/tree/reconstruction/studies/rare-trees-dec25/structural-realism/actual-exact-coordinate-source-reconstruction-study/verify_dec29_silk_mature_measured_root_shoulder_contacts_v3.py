"""Actual changed basal collar/roof source candidate strict local nonincident
self and all original live branch axes at f451. Exact prior root/wood
unchanged, original intended source upper branch seams not retested."""
import json,sys
from pathlib import Path
import numpy as np
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd
from compose_dec28_silk_fresh_epigeal_to_alternate_juvenile_stages_v2 import pairs,K as CK
from compose_dec28_jac_fresh_mature_static_canopy_seasonal_v3 import wire
def nonincident_unique(tri,T,ix,K):
 # EXACT same broad interval and strict SAT kernel as previous.
 # Skip incident pairs (already explicitly exempt) and deduplicate
 # symmetric changed-vs-changed checks before SAT; no tolerance change.
 lo=tri.min(1);hi=tri.max(1);tol=K['TOL'];changed=np.zeros(len(tri),dtype=bool);changed[ix]=True;nc=0;hit=[]
 for start in range(0,len(ix),96):
  ids=ix[start:start+96];a=lo[ids].min(0);b=hi[ids].max(0);j0=np.flatnonzero(np.all((hi>=a-tol)&(lo<=b+tol),axis=1))
  i,j=np.nonzero(np.all((lo[ids,None]<=hi[j0][None]+tol)&(hi[ids,None]>=lo[j0][None]-tol),axis=2));i=ids[i];j=j0[j]
  f=(i<j)|~changed[j];i=i[f];j=j[f];f=~np.any(T[i,:,None]==T[j,None,:],axis=(1,2));i=i[f];j=j[f];nc+=len(i)
  r=K['sat'](tri[i],tri[j]);hit.extend(zip(i[r],j[r]))
 return nc,np.asarray(hit,dtype='i4').reshape(-1,2)
def main(out):
 H=D/'dec29-silk-mature-measured-root-shoulder-v3';h=need(H/'silk-mature-measured-root-shoulder.npz','9b93a6db25ec4c7f6fa1b40cc4e8f490c0f337f16fd7ffee1d548db878b3a95a');hr=need(H/'silk-mature-measured-root-shoulder-receipt.json','1e2c679bf70d856f4738b1aa2440f5d8bfaad48768093722c70e6ce59887c39d')
 C=D/'dec28-silk-fresh-adult-canopy-original-terminal-recovery-v1';c=need(C/'fresh-silk-adult-canopy-original-terminal-recovery.npz','ace1c6a06327d3a08828ec56fd2bdae58639cfb405370f1bd6e9aaf5ff7d45b9')
 Z=np.load(h,allow_pickle=False);W=np.load(c,allow_pickle=False);V=Z['vertices'].astype('f8');off=Z['face_offsets'];F=[Z['faces_flat'][s:t].tolist()for s,t in zip(off[:-1],off[1:])];U=12*11;old=W['actual_wood_ring_world'][0];o=W['actual_wood_ring_offsets'];sh=W['actual_wood_ring_shapes'];assert np.array_equal(V[:U].astype('f4'),old[o[0]:o[1]].reshape(*sh[0],3)[1:].reshape(-1,3))
 K={};exec(compile(CK.read_bytes(),CK.name,'exec'),K);rows=[]
 for fan in(0,1):
  tt=[]
  for f in F:
   f=f[fan:]+f[:fan];tt.extend((f[0],f[j],f[j+1])for j in range(1,len(f)-1))
  T=np.asarray(tt,dtype='i4');tri=V[T];ix=np.flatnonzero(np.any(T>=U,axis=1));A=tri[ix];lo=A.min((0,1));hi=A.max((0,1))
  # unchanged old upper stem faces need not be audited against each
  # other; all newly authored triangles against actual candidate host.
  n,non=nonincident_unique(tri,T,ix,K)
  other=[];culled=0
  for ax in range(7,len(sh)):
   vv=old[o[ax]:o[ax+1]].astype('f8')
   if not np.all((vv.max(0)>=lo-K['TOL'])&(vv.min(0)<=hi+K['TOL'])):culled+=1;continue
   t0=vv[wire(*sh[ax],fan)];nn,p1=pairs(A,t0,K);other.append(dict(actual_old_axis=ax,actual_broad_pairs=nn,actual_strict_contacts=len(p1),actual_first_pairs=p1[:24].tolist()))
  rows.append(dict(fan=fan,actual_changed_triangle_count=len(ix),actual_self_nonincident_unique_candidate_pairs=n,actual_nonincident_strict_self_contacts=len(non),actual_first_self_pairs=non[:48].tolist(),actual_old_other_axes_broad_culled=culled,actual_old_other_axis_rows=other))
 assert not out.exists();out.mkdir();r=out/'silk-mature-measured-root-shoulder-contact-receipt.json';r.write_text(json.dumps(dict(scope='Actual mature f451 changed basal physical candidate only, strict both-fan nonincident own geometry + all prior external original branch axes. No original old contact weakening. Actual terrain intentionally intersects buried roots and not included as unintended contact; full between-date/native/optic and previous integrated source and previous root holds preserved.',source_hashes={str(x.relative_to(R)):sha(x)for x in(h,hr,c,CK)},actual_changed_basal_scope_pass=all(x['actual_nonincident_strict_self_contacts']==0 and all(y['actual_strict_contacts']==0 for y in x['actual_old_other_axis_rows'])for x in rows),actual_rows=rows),indent=2)+'\n');print(sha(r),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
