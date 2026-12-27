"""Continuous early grounded Jac roots versus all actual non-root wood.
Conservative bilinear world vertex envelopes at every original owner/shape
knot interval. Separately root siblings and parent are held as local basal
root union proof; no full native/optical claim.
"""
from pathlib import Path
import sys,hashlib,json
import numpy as np
import verify_recovered_root_upper_continuous_world_merge_v1 as orig
from verify_recovered_root_upper_continuous_world_merge_v2 import bound
from verify_actual_jac_grounded_early_six_roots_all_wood_halfdate_chunk_v1 import early_repair,tip_repair

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(base,out):
    assert not out.exists()
    E=orig.binding(base,'jac');O={};A={};N={};time={1.,220.}
    owner=orig.owner_path(base,'jac');assert sha(owner)==orig.OWNER_PINS['jac']['owner_archive_sha']
    with np.load(E['arr'],allow_pickle=False)as z,np.load(owner,allow_pickle=False)as q:
        for i in range(orig.RING_PINS['jac']['total_axes']):
            k=f'axis_{i:04d}';d=z[k+'_dates'];v=z[k+'_rings'];v=E['combined'].get(i,v);A[i]=(d,v)
            if 1<=i<=6:
                v=tip_repair(v,i);A[i]=(d,v);N[i]=early_repair(base,v,d,i)
            if i>=7:
                dd=q[k+'_dates'];g=q[k+'_uniform_scale'];l=q[k+'_location'];O[i]=(dd,g,l)
                time.update(float(t)for t in dd if 1<t<220)
            time.update(float(t)for t in d if 1<t<220)
    times=sorted(time);fails=[];rows=[]
    def state(i,f):
        if i<7:return 1.,np.zeros(3)
        d,g,l=O[i];return float(np.interp(f,d,g)),np.array([np.interp(f,d,l[:,j])for j in range(3)])
    # Precompute exact bilinear interval envelope for original/candidate root
    # in both native locked topology fans; all vertices bound every triangle.
    for x,y in zip(times,times[1:]):
        lows=[];highs=[]
        for i in range(1,7):
            d,v=A[i];n=N[i]
            a=E['sample'](d,v,x).reshape(-1,3);b=E['sample'](d,v,y).reshape(-1,3)
            c=E['sample'](d,n,x).reshape(-1,3);e=E['sample'](d,n,y).reshape(-1,3)
            lo,hi=bound(np.concatenate((a,c)),np.concatenate((b,e)),1.,1.,np.zeros(3),np.zeros(3));lows.append(lo);highs.append(hi)
        rl=np.array(lows);rh=np.array(highs);n=0;gapmin=1.e9
        for i,(d,v) in A.items():
            if i<7:continue
            g0,l0=state(i,x);g1,l1=state(i,y)
            if g0==g1==0.:continue
            a=E['sample'](d,v,x).reshape(-1,3);b=E['sample'](d,v,y).reshape(-1,3)
            lo,hi=bound(a,b,g0,g1,l0,l1)
            gap=np.maximum(0.,np.maximum(lo-rh,rl-hi));sep=np.linalg.norm(gap,axis=1)
            n+=6;gapmin=min(gapmin,float(sep.min()))
            for k in np.flatnonzero(sep<=2.e-7):fails.append(dict(interval=[x,y],root_axis=1+int(k),unrelated_wood_axis=i,conservative_bound_separation_m=float(sep[k])))
        rows.append(dict(interval=[x,y],pair_checks=n,minimum_conservative_true_world_separation_m=None if n==0 else gapmin))
    res=dict(scope='Exact actual early Jac six root source old/new surface envelope with every actual non-root woody axis. All true bilinear native owner+shape intervals, every original and candidate vertex, conservative outward-rounded envelope. Parent and same-parent other root basal local contacts separately held.',species='jac',actual_source_interval_count=len(rows),actual_non_root_pair_checks=sum(r['pair_checks']for r in rows),actual_minimum_conservative_world_separation_m=min(r['minimum_conservative_true_world_separation_m']for r in rows if r['pair_checks']),actual_unresolved_interval_pairs=fails,actual_continuous_all_unrelated_axis_separation_pass=not fails,rows=rows)
    out.write_text(json.dumps(res,separators=(',',':'))+'\n');print(json.dumps({k:v for k,v in res.items()if k not in ('rows','actual_unresolved_interval_pairs')}))
    if fails:raise SystemExit(3)
if __name__=='__main__':run(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
