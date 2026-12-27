"""Independent actual young root shape audit. Exact literal delta from V62,
original source faces, source old host IDs. Local 3D orientation and
anatomical root collar metric, not collision/optical acceptance."""
from pathlib import Path
import argparse,json,hashlib
import numpy as np
from positive_root_chart_from_replayed_e5 import actual_grade,triangulate
from derive_v62_young_true_root_foot_source import pose,envelope
def H(x):return hashlib.sha256(x).hexdigest()
def J(x):return (json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def main(cache,chart,variant,out):
    assert not out.exists()
    raw=(cache/'source-expectations.json').read_bytes();old=(chart/'new-root-full.f32').read_bytes();new=(variant/'young-root-foot-target.f32').read_bytes();p=json.load(open(variant/'source-proof.json'));assert p['actual_candidate_ready'] and H(raw)==p['actual_parent_cache_sha256'] and H(old)==p['actual_relative_key_sha256'] and H(new)==p['actual_target_sha256']
    d=json.loads(raw);B=d['blueprint'];grade=actual_grade(d['terrain']);K=[np.asarray(B[k],'<f4').astype('f8')for k in ('thin','full','root_full')]+[np.frombuffer(old,'<f4').reshape(-1,3).astype('f8')];delta=np.frombuffer(new,'<f4').reshape(-1,3).astype('f8')-K[3]
    L=np.asarray([B['report']['actual_integrated_root_plate']['shared_original_bole_vertex_indices']]+B['root_new_loops']);changed=np.flatnonzero(np.any(delta!=0,axis=1));assert set(changed)<=set(L[1:].ravel());assert np.all(np.asarray(B['owner'])[changed]==0);assert not set(changed)&set(range(64*len(B['rings'])))
    F=triangulate(B,set(changed));rows=[]
    for a in [x['age']for x in p['actual_age_rows']]:
        v=pose(K,a);w=v+delta*envelope(a);assert np.array_equal(v[L[0]],w[L[0]])
        n=np.cross(v[F][:,1]-v[F][:,0],v[F][:,2]-v[F][:,0]);m=np.cross(w[F][:,1]-w[F][:,0],w[F][:,2]-w[F][:,0]);N=np.linalg.norm(n,axis=1);M=np.linalg.norm(m,axis=1);dot=np.sum(n*m,axis=1)/(N*M)
        # Local outward 3D normal is the physically relevant witness even
        # where a vertically upright part of a root has negative XY area.
        lo=L[18:];ring=w[lo];center=ring.mean(1);r=ring[:,:,:2]-center[:,None,:2];angular=np.cross(np.dstack((r,np.zeros(r.shape[:2]))),np.dstack((np.roll(r,-1,axis=1),np.zeros(r.shape[:2]))))[:,:,2]
        assert np.min(dot)>.5 and np.min(M)>1e-12 and (np.all(angular>0)or np.all(angular<0))
        j=L[18];h0=v[j,2]-grade(v[j,:2])[1];h1=w[j,2]-grade(w[j,:2])[1]
        rows.append({'age':a,'actual_min_old_new_normal_dot':float(dot.min()),'actual_min_new_triangle_cross_m2':float(M.min()),'actual_low_annulus_original_mean_grade_height_m':float(h0.mean()),'actual_low_annulus_new_mean_grade_height_m':float(h1.mean()),'actual_low_annulus_angular_progression_consistent':True})
    assert np.array_equal(pose(K,12),pose(K,12)+delta*envelope(12))
    final={'scope':'Actual independent source 3D local orientation of every changed triangle (both quad diagonals) and actual low root angular progression across original age witnesses. No collision, native, optical acceptance claim.','actual_candidate_ready':True,'actual_source_receipt_sha256':H((variant/'source-proof.json').read_bytes()),'actual_target_sha256':H(new),'actual_unchanged_original_host_ring_ids':True,'actual_changed_original_root_only_vertices':len(changed),'actual_triangles_per_age':len(F),'actual_age_rows':rows}
    out.write_bytes(J(final));print(json.dumps({k:v for k,v in final.items()if k!='actual_age_rows'},sort_keys=True),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();[a.add_argument(k,type=Path)for k in ('cache','chart','variant','out')];q=a.parse_args();main(q.cache,q.chart,q.variant,q.out)
