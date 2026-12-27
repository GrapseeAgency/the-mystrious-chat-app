"""Independent source envelope implication. New V63 triangles and closed
side walls use convex combinations of exactly one original paired V61
triangle. Old V61 swept source proof bounds both layers identically by
the wider outer offset/lift, so every new face is inside its actual old
source envelope for all original age/day witnesses; original disjoint
clocks remain conservative. Does not claim independent native stock."""
import argparse,hashlib,json,collections
from pathlib import Path
import numpy as np
M=17*7
def H(x):return hashlib.sha256(x).hexdigest()
def J(x):return(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def main(src,ref,fib,sweep,out):
    assert not out.exists();a=(src/'new-host-bound-cortical-shell-source.json').read_bytes();b=(ref/'actual-refined-real-shell-source.json').read_bytes();c=(fib/'actual-refined-metric-fibre-fields.json').read_bytes()
    p=json.load(open(src/'source-proof.json'));q=json.load(open(ref/'source-proof.json'));m=json.load(open(fib/'source-proof.json'));s=json.load(open(sweep))
    assert H(a)==p['actual_geometry_source_sha256']==q['actual_parent_source_sha256']==m['actual_parent_geometry_source_sha256'] and H(b)==q['actual_refined_source_sha256']==m['actual_refined_source_sha256'] and H(c)==m['actual_refined_chart_sha256'];assert H((src/'source-proof.json').read_bytes())==s['actual_v61_source_receipt_sha256'] and s['actual_candidate_ready'];assert s['actual_min_cyclic_old_new_visibility_gap_days']>=2.-1e-8
    rows=[]
    for old,new,chart in zip(json.loads(a),json.loads(b),json.loads(c)):
        assert old['patch_id']==new['patch_id']==chart['patch_id'] and new['actual_original_phase']==old['phase'] and new['actual_original_intervals']==old['actual_global_nonoverlap_visibility_intervals']
        I=np.asarray(new['actual_original_source_indices'],'i4');W=np.asarray(new['actual_convex_source_weights'],'f8');n=len(I)//2;assert np.array_equal(I[:n]+M,I[n:])and np.array_equal(W[:n],W[n:]);assert W.min()>=0. and np.max(abs(W.sum(1)-1.))<1e-12
        original_triangles=[]
        for j in range(16):
            for k in range(6):
                x=j*7+k;original_triangles.extend((frozenset((x,x+1,x+8)),frozenset((x,x+8,x+7))))
        lookup=collections.defaultdict(set)
        for z,t in enumerate(original_triangles):
            for i in t:lookup[i].add(z)
        # New exterior/underside/swept side wall support is a subset of
        # one exact old paired triangle. Old source old quad proof used
        # both possible triangulations and identical wider layer bounds.
        support=[set((I[j][W[j]>1e-10]%M).tolist())for j in range(len(I))]
        allfaces=new['actual_refined_closed_faces'];roles=new['actual_face_roles'];count=collections.Counter(roles);assert len(roles)==len(allfaces)
        for f,role in zip(allfaces,roles):
            x=set.union(*(support[i]for i in f));candidate=set.intersection(*(lookup[i]for i in x));assert candidate,(new['patch_id'],f,x)
            if role==2:assert len(f)==4 and f[2]-n==f[1] and f[3]-n==f[0]
            else:assert len(f)==3 and (all(j<n for j in f)if role==1 else all(j>=n for j in f))
        # Measure actual metric inset physical width and exact old .36mm
        # surface thickness (source actual rest/curl source positions).
        V=np.asarray(old['actual_preview_full']);L=np.asarray(old['actual_preview_lifted'])
        xyz=lambda v:np.einsum('ijk,ij->ik',v[I],W)
        A=xyz(V);B=xyz(L);assert np.array_equal(A,np.asarray(new['actual_preview_full_refined']))and np.array_equal(B,np.asarray(new['actual_preview_lift_refined']))
        # Actual original free margin cell width, scaled by literal cut
        # fractions; physical maximum visible notch width is metric.
        P=(V[:M]+V[M:]).reshape(17,7,3)/2;side=1 if old['patch_id']%2 else -1
        width=np.linalg.norm(P[:,-1]-P[:,-2],axis=1)if side>0 else np.linalg.norm(P[:,1]-P[:,0],axis=1);u=np.linspace(0,16,65);cut=np.asarray(new['actual_source_boundary_notch_depth_grid_units']);inset=cut*np.interp(u,np.arange(17),width)
        thickness=np.linalg.norm(A[:n]-A[n:],axis=1);assert thickness.min()>.00030 and thickness.max()<.000361
        C=np.asarray(chart['metric_chart']);assert len(C)==len(I) and np.array_equal(C[:n],C[n:])
        rows.append({'patch_id':old['patch_id'],'actual_new_face_support_count':len(allfaces),'actual_outer_triangle_count':count[0],'actual_inner_triangle_count':count[1],'actual_new_closed_paired_rim_count':count[2],'actual_max_metric_torn_inset_m':float(inset.max()),'actual_refined_physical_thickness_m':[float(thickness.min()),float(thickness.max())],'actual_exact_original_visibility_intervals':True,'actual_existing_swept_triangle_envelopes_contain_new_faces':True})
    fact={'scope':'Actual independent source exact convex face support within one original paired V61 triangle. All new faces in old swept source bounds and original visibility clocks exact; old 69,915,136 pair checks inherited conservatively, no native, independent host-ray or art acceptance.','actual_candidate_ready':True,'actual_old_swept_proof_sha256':H(sweep.read_bytes()),'actual_old_swept_pair_checks_inherited':s['actual_all_swept_triangle_pair_checks'],'actual_old_min_cyclic_clock_gap_days':s['actual_min_cyclic_old_new_visibility_gap_days'],'actual_refined_source_sha256':H(b),'actual_fibre_source_sha256':H(c),'actual_all_new_face_supports_checked':sum(x['actual_new_face_support_count']for x in rows),'actual_source_shell_rows':rows}
    out.write_bytes(J(fact));print(json.dumps({k:v for k,v in fact.items()if k!='actual_source_shell_rows'},sort_keys=True),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();[a.add_argument(k,type=Path)for k in ('src','ref','fib','sweep','out')];q=a.parse_args();main(q.src,q.ref,q.fib,q.sweep,q.out)
