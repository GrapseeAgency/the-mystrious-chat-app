"""Actual new juvenile upper-leader real donor source contact scout.
All old wood exact reconstructed physical candidate rings and actual owner
transforms; actual nursery donor body triangles, both native face fans.
Only true original proximal rachis root-to-parent skin union allowed.
Every other triangle possible contact narrowed by actual exact closest
witness. Source focal only; other original organ surfaces/native optics
separate. No overlay or arbitrary axial-center leaf placement.
"""
from pathlib import Path
from scipy.spatial.transform import Rotation
import sys,json,hashlib
import numpy as np
import verify_recovered_root_upper_continuous_world_merge_v1 as orig
from root_source_triangle_closest_witness_v1 import closest
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def hd(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def main(base,out,start,end):
    assert not out.exists();D=Path(__file__).resolve().parent
    plan=D/'actual-silk-upper-juvenile-leaf-source-v3/actual-silk-upper-juvenile-leaf-source-receipt.json';pn=plan.parent/'actual-silk-upper-juvenile-leaf-source-v1.npz'
    assert sha(plan)=='7a373ecfb032719811520efa03d07e95409b58bdf3e81b0179064f87a71693ea'and sha(pn)=='4186909d7a8499d205f025f64a6eb840ebd108489341a92f7a22e242203295e7'
    P=json.loads(plan.read_bytes());E=orig.binding(base,'silk');K=E['K'];owner=orig.owner_path(base,'silk');assert sha(owner)==orig.OWNER_PINS['silk']['owner_archive_sha']
    exp=D/'actual-silk-native-organ-donor-numeric-pure-v3/actual-silk-organ-donor-source-numeric-receipt.json';ez=exp.parent/'actual-silk-organ-donor-source-numeric.npz';assert sha(exp)=='055261f74962297983f1f8e93fd70f3ffffe64b8e1ee21707e913b20e50c6f23'and sha(ez)=='21d71f6d4172076d386f26510491e493aa5fa8b3f5a1b07d82e043be7a35387d'
    X=json.loads(exp.read_bytes());donors={};A={};O={};T={}
    def faces(c,off,fan):
        rows=[]
        for j in range(len(off)-1):
            q=c[off[j]:off[j+1]].tolist();q=q if fan==0 else q[1:]+q[:1]
            rows.extend((q[0],q[k],q[k+1])for k in range(1,len(q)-1))
        return np.asarray(rows,dtype='i4')
    with np.load(ez,allow_pickle=False)as z:
        for name in ('Native twice-divided compound leaf • 00','Native twice-divided compound leaf • 01'):
            r=next(x for x in X['rows']if x['donor']==name);tag=r['archive_tag'];v=z[tag+'_positions'];c=z[tag+'_corners'];off=z[tag+'_offsets'];assert hd(v)==r['actual_original_position_sha256']
            donors[name]=(v,[faces(c,off,f)for f in(0,1)])
    with np.load(E['arr'],allow_pickle=False)as z,np.load(owner,allow_pickle=False)as o:
        for i in range(orig.RING_PINS['silk']['total_axes']):
            k=f'axis_{i:04d}';d=z[k+'_dates'];v=E['combined'].get(i,z[k+'_rings']);A[i]=(d,v);T[i]=[K['indices'](*v.shape[1:3],f)for f in (0,1)]
            if i>=7:O[i]=(o[k+'_dates'],o[k+'_uniform_scale'],o[k+'_location'])
    leaves=[]
    with np.load(pn,allow_pickle=False)as z:
        for i,r in enumerate(P['rows']):
            tag=f'leaf_{i:02d}';q=z[tag+'_location'];m=z[tag+'_rotation_matrix'];g=z[tag+'_scale']
            assert hd(q)==r['actual_location_sha256']and hd(m)==r['actual_rotation_matrix_sha256']and hd(g)==r['actual_scale_sha256']
            qq=Rotation.from_matrix(m).as_quat().astype('f4')
            for j in range(1,len(qq)):
                if np.dot(qq[j-1],qq[j])<0.:qq[j]*=-1.
            leaves.append((r,q,qq,g))
    def world(i,f):
        d,v=A[i];x=E['sample'](d,v,f).reshape(-1,3)
        if i in O:
            d,g,l=O[i];s=np.interp(f,d,g)
            if s==0:return None
            x=x*s+np.array([np.interp(f,d,l[:,j])for j in range(3)])
        return x
    def contacts(a,b):
        al=a.min(1);ah=a.max(1);bl=b.min(1);bh=b.max(1)
        ai=np.flatnonzero(np.all((al<=bh.max(0)+K['TOL'])&(ah>=bl.min(0)-K['TOL']),axis=1));bi=np.flatnonzero(np.all((bl<=ah.max(0)+K['TOL'])&(bh>=al.min(0)-K['TOL']),axis=1))
        if not len(ai)or not len(bi):return [],0,0
        ii,jj=np.nonzero(np.all((al[ai,None,:]<=bh[bi][None,:,:]+K['TOL'])&(bl[bi][None,:,:]<=ah[ai,None,:]+K['TOL']),axis=2))
        ix=ai[ii];jx=bi[jj]
        if not len(ix):return [],0,0
        hit=K['sat'](a[ix],b[jx]);found=[];separated=0
        for i,j in zip(ix[hit],jx[hit]):
            d,p,q=closest(a[i],b[j])
            if d>K['TOL']+1.e-10:separated+=1;continue
            found.append((int(i),int(j),float(d)))
        return found,len(ix),separated
    assert 115<=start<=end<=364 and end-start<=34
    times=np.arange(start+.5,end+1,.1*10,dtype="f8")
    results=[];held=[]
    for f in times:
        W={i:world(i,f)for i in A};W={i:x for i,x in W.items()if x is not None};bounds={i:(x.min(0),x.max(0))for i,x in W.items()}
        L={};small=0
        for i,(r,q,m,g) in enumerate(leaves):
            j=int(f)-1
            s=float((g[j]+g[j+1])*.5);ifzero=s==0
            if ifzero:continue
            donor,top=donors[r['actual_source_donor']];x=donor.astype('f8')@Rotation.from_quat((m[j].astype('f8')+m[j+1].astype('f8'))*.5).as_matrix().T*s+(q[j].astype('f8')+q[j+1].astype('f8'))*.5
            if s<.03:small+=1;continue
            L[i]=(x,top,r)
        checks=0;separated=0;intended=0;parents={i:0 for i in L};fails=[]
        for fan in (0,1):
            for i,(x,top,r) in L.items():
                lo,hi=x.min(0),x.max(0);a=x[top[fan]]
                for j,(y0,y1) in bounds.items():
                    if np.any(lo>y1+K['TOL'])or np.any(y0>hi+K['TOL']):continue
                    b=W[j][T[j][fan]];pairs,n,s=contacts(a,b);checks+=n;separated+=s
                    for ai,bi,d in pairs:
                        if j==0 and int(np.max(top[fan][ai]))<10:intended+=1;parents[i]+=1;continue
                        fails.append(dict(frame=f,leaf=r['actor'],old_wood_axis=j,fan=fan,actual_triangle_pair=[ai,bi],actual_exact_closest_distance_m=d))
                for j,(y,yidx,yr)in L.items():
                    if j>=i:continue
                    if np.any(lo>y.max(0)+K['TOL'])or np.any(y.min(0)>hi+K['TOL']):continue
                    pairs,n,s=contacts(a,y[yidx[fan]]);checks+=n;separated+=s
                    fails.extend(dict(frame=f,leaf=r['actor'],other_new_leaf=yr['actor'],fan=fan,actual_triangle_pair=[ai,bi],actual_exact_closest_distance_m=d)for ai,bi,d in pairs)
        for i,n in parents.items():
            if n==0:fails.append(dict(frame=f,leaf=L[i][2]['actor'],reason='no actual proximal root-parent skin contact at focal physical donor scale'))
        results.append(dict(frame=f,actual_nontrivial_source_leaves=len(L),actual_small_leaf_primitives_scale_below_point03=small,actual_narrow_triangle_tests=checks,actual_exact_separated_conservative_pairs=separated,actual_intentional_true_parent_skin_contacts=intended,actual_source_failures=fails));held.extend(fails)
    res=dict(scope='Actual nine-actor new Silk juvenile compound-leaf complete interstitial half-date donor source contact check. Real fixed parent side-edge attachment, actual original donor topology/day expansion, true old wood and actual source owners, both face fans, exact closest diagnostic. Nontrivial leaf scale >=.03; smaller leaf primordia and original other organs/full between-date proof separate.',species='silk',actual_source_plan_sha256=sha(plan),actual_source_donor_numeric_receipt_sha256=sha(exp),actual_source_halfdate_range=[start,end],actual_source_halfdates=len(results),actual_narrow_triangle_tests=sum(x['actual_narrow_triangle_tests']for x in results),actual_source_exact_separated_conservative_pairs=sum(x['actual_exact_separated_conservative_pairs']for x in results),actual_source_intentional_parent_skin_contact_pairs=sum(x['actual_intentional_true_parent_skin_contacts']for x in results),actual_source_held_contacts=held,actual_all_source_interstitial_donor_contact_gates_pass=not held,rows=results)
    out.write_text(json.dumps(res,indent=2)+'\n');print(json.dumps({k:v for k,v in res.items()if k not in ('rows','actual_source_held_contacts')}))
    if held:raise SystemExit(3)
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve(),int(sys.argv[3]),int(sys.argv[4]))
