"""Distinct exact source correction of V63 shared-edge floating weights.
The earlier mathematical edge coefficient check used >1e-10, not strict
positive support. Snap only tiny positive coefficients below 1e-10 to
literal zero, renormalize, recompute actual source rest/lift vertices,
preserve physical source topology, exact prior clocks and old V63 source.
No native use of earlier nonexact envelope assertion."""
import argparse,json,hashlib,collections
from pathlib import Path
import numpy as np
M=119
def H(x):return hashlib.sha256(x).hexdigest()
def J(x):return(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def main(src,prior,out,held):
    assert not out.exists()and not held.exists();a=(src/'new-host-bound-cortical-shell-source.json').read_bytes();b=(prior/'actual-refined-real-shell-source.json').read_bytes();p=json.load(open(prior/'source-proof.json'));assert H(a)==p['actual_parent_source_sha256']and H(b)==p['actual_refined_source_sha256']
    lookup=collections.defaultdict(set);t=[]
    for j in range(16):
      for k in range(6):
        x=j*7+k;t.extend(((x,x+1,x+8),(x,x+8,x+7)))
    for z,f in enumerate(t):
        for x in f:lookup[x].add(z)
    rows=json.loads(b);old=json.loads(a);bad=0;fixed=0;worst=0.
    for x,y in zip(rows,old):
        assert x['patch_id']==y['patch_id']
        i=np.asarray(x['actual_original_source_indices'],'i4');w=np.asarray(x['actual_convex_source_weights'],'f8');n=len(i)//2;assert np.array_equal(w[:n],w[n:]);s=[set((i[j][w[j]>0]%M).tolist())for j in range(len(i))]
        for face in x['actual_refined_closed_faces']:
            u=set.union(*(s[i]for i in face));bad+=not bool(set.intersection(*(lookup[k]for k in u)))
        tiny=(w>0)&(w<1e-10);fixed+=int(tiny.sum());w[tiny]=0.;w/=w.sum(1)[:,None];assert np.array_equal(w[:n],w[n:])and w.min()>=0.
        s=[set((i[j][w[j]>0]%M).tolist())for j in range(len(i))]
        for face in x['actual_refined_closed_faces']:
            u=set.union(*(s[i]for i in face));assert set.intersection(*(lookup[k]for k in u)),(x['patch_id'],face)
        for oldname,newname in (('actual_preview_full','actual_preview_full_refined'),('actual_preview_lifted','actual_preview_lift_refined')):
            v=np.asarray(y[oldname]);z=np.einsum('ijk,ij->ik',v[i],w);delta=float(np.linalg.norm(z-np.asarray(x[newname]),axis=1).max());worst=max(worst,delta);assert delta<1e-10;x[newname]=z.tolist()
        x['actual_convex_source_weights']=w.tolist()
    assert bad>0 and fixed>0
    held.write_bytes(J({'scope':'Exact positive source support failure on original V63 tiny shared-edge float weights; original geometry preserved.','actual_original_source_sha256':H(b),'actual_original_tiny_nonzero_weights':fixed,'actual_original_exact_support_failed_faces':bad,'actual_candidate_ready':False}))
    out.mkdir(mode=0o700);r=J(rows);(out/'actual-refined-real-shell-source.json').write_bytes(r)
    p.update(actual_refined_source_sha256=H(r),actual_refined_source_bytes=len(r),actual_prior_v63_geometry_source_sha256=H(b),actual_original_failed_positive_support_receipt_sha256=H(held.read_bytes()),actual_exact_zero_weight_canonicalizations=fixed,actual_original_exact_support_failed_faces=bad,actual_corrected_exact_positive_support_failed_faces=0,actual_source_geometry_max_change_m=worst,scope='Distinct V631 actual exact positive source support correction; original V63 physical topology/source clocks preserved, exact zero boundary weights, no native/art acceptance.')
    (out/'source-proof.json').write_bytes(J(p));print(json.dumps({k:v for k,v in p.items()if k!='actual_rows'},sort_keys=True),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();[a.add_argument(k,type=Path)for k in ('src','prior','out','held')];q=a.parse_args();main(q.src,q.prior,q.out,q.held)
