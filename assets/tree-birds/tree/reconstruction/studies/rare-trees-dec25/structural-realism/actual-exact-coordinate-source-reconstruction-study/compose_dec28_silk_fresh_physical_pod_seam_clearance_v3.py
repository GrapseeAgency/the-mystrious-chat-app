"""Fresh dry pod physical valve seam opening corrected using actual
opposite valve surface row envelopes. Prior curled stage crossed and is
retained. Actual base unchanged; no increased collision tolerance."""
from pathlib import Path
import json,sys
import numpy as np
from compose_dec28_silk_fresh_epigeal_to_alternate_juvenile_stages_v2 import D,need,sha,hd,pairs,K
def main(out):
 B=D/'dec28-silk-fresh-reproductive-continuity-source-v1';b=need(B/'fresh-silk-reproductive-continuity-source.npz','1f9eb1cf77f32b68d07219e9c7c387dbe3794cdca1c150bcf17972bf7929f478');r=need(D/'DEC28-SILK-FRESH-PHYSICAL-POD-VALVE-CLEARANCE-v1.json','f2759a47a69b6ab9b1fe0aed9ed85037669443820a660ff46e8b52f1e8a575cf');Z=np.load(b,allow_pickle=False);J=json.loads(r.read_bytes());assert not J['actual_source_pass'];Q={};exec(compile(K.read_bytes(),K.name,'exec'),Q);rows=[];held=[];arr={}
 N,M=25,15;n=N*M
 for k in range(4):
  for s in range(3):
   names=[f'pod_{k}_valve_{s}_{q:+d}'for q in(1,-1)];V=[Z[t+'_vertices'].astype('f8')for t in names];F=[Z[t+'_triangles']for t in names];old=[x.copy()for x in V]
   # The actual upper inner and lower inner row extrema establish the
   # minimum opening translation needed for a noncrossing split.
   # Keep exact first and last rows as original closed seam endpoints.
   low=np.minimum(V[0][:n,2].reshape(N,M).min(1),V[0][n:,2].reshape(N,M).min(1));high=np.maximum(V[1][:n,2].reshape(N,M).max(1),V[1][n:,2].reshape(N,M).max(1));delta=np.maximum(0,(high-low+.000025)*.5)
   if s==0:delta[:]=0
   else:
    # Smooth envelope without reducing the required physical opening.
    # Adjacent row maxima permit a gradual split at the two sutures.
    for _ in range(2):delta[1:-1]=np.maximum(delta[1:-1],.24*delta[:-2]+.52*delta[1:-1]+.24*delta[2:])
   delta[0]=delta[-1]=0
   for i,x in enumerate(V):
    x[:,2]+=(1 if i==0 else -1)*np.tile(np.repeat(delta,M),2);x=x.astype('f4');assert np.array_equal(x[np.r_[0:M,n:n+M]],old[i].astype('f4')[np.r_[0:M,n:n+M]])
    V[i]=x;arr[names[i]+'_vertices']=x;arr[names[i]+'_triangles']=F[i]
   tri=[x.astype('f8')[f]for x,f in zip(V,F)];rr=[]
   for i,(T,f)in enumerate(zip(tri,F)):
    nn,h=pairs(T,T,Q);aa,bb=h[:,0],h[:,1];bad=(aa<bb)&~np.any(f[aa,:,None]==f[bb,None,:],axis=(1,2));rr.append([nn,int(bad.sum())])
    if bad.any():held.append([k,s,i,'self',int(bad.sum())])
   nn,h=pairs(*tri,Q)
   if len(h):held.append([k,s,'cross',len(h)])
   rows.append(dict(donor=k,selected_opening_stage=s,actual_added_half_opening_max_m=float(delta.max()),actual_each_valve_self_narrow_and_strict=rr,actual_two_valves_cross_narrow=nn,actual_two_valves_cross_strict=len(h)))
 result=dict(scope='Actual both thin physical valves, corrected previous cross using measured row minimum/maximum and unchanged existing strict triangle kernel. Both basal valve rows unchanged; all selected static states. True seed reserve and eventual release trajectory/contact remain separate.',source_hashes={str(p.relative_to(D)):sha(p)for p in(b,r)},actual_source_pass=not held,actual_held=held,rows=rows)
 assert not out.exists();out.mkdir()
 if not held:
  a=out/'fresh-silk-physical-pod-seam-clearance-source.npz';np.savez_compressed(a,**arr);result.update(actual_archive_sha256=sha(a),actual_archive_bytes=a.stat().st_size,actual_array_hashes={k:hd(v)for k,v in arr.items()})
 r=out/'fresh-silk-physical-pod-seam-clearance-source-receipt.json';r.write_text(json.dumps(result,indent=2)+'\n');print(sha(r),held)
if __name__=='__main__':main(Path(sys.argv[1]))
