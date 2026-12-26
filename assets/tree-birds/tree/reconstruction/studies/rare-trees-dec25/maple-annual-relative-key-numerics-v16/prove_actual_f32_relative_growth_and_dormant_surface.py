"""Pure exact source model of future Blender relative shape-key F32
evaluation. Audit all original intermediate source frames and all adult
year: quantify original dormant host surface deviations due true stored
float32 operations and evaluate tiny new shell triangles and petiole seats.
No native execution, not a substitute for actual native readback."""
import sys,json,hashlib,math
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;BASE=HERE.parent
T='8f6b80f92e13e9206bbe166e9ad9ef0103e2c2ded8926ba61b0cc919b5f8389f';G='595ec7c31d3bd6b99daf31a65dc1f6db208b75916cf99f1b42ba575d9d004b30';O='f88b4b3cc071c87ef7925ae10c2909b3e1fc0351af201b2385878ae0a8b092ac';CAL='b635607a1d69e689dc0fd01bb1340a5ab59d12aa8f935ef853c727b10f4e88f7'
def H(b):return hashlib.sha256(b).hexdigest()
def rd(p,h):b=p.read_bytes();assert H(b)==h;return b
def tri(f):return [(f[0],f[i],f[i+1])for i in range(1,len(f)-1)]
def crossnorm(v):
    return np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
def main(out):
    assert not out.exists();p=BASE/'japanese-maple';t=p/'annual-topology-attribute-continuity-v16-expectations';g=p/'adult-vegetative-renewal-v164-expectations';q=json.loads(rd(t/'source-proof.json',T));S=json.loads(rd(g/'annual-shoot-grafts-and-seats.json',G));cal=json.loads(rd(p/'adult-vegetative-calendar-v165-expectations/source-proof.json',CAL));cache={x['name']:x for x in q['local_source_caches']};z=cache['all-15-old-and-new-dormant-coordinates.f32'];A=np.frombuffer(rd(t/z['name'],z['sha256']),'<f4').reshape(15,56001,3);D=np.frombuffer(rd(g/'annual-shoot-new-full-mature-offsets.f32',O),'<f4').reshape(2496,3)
    K=[1,20,40,64,88,112,140,168,196,224,250,280,312,340,366];Q=S['exact_new_dormant_source_barycentric_rows'];ids=np.asarray([x['source_old_triangle_vertex_ids']for x in Q]);bary=np.asarray([x['source_exact_barycentric']for x in Q],'f8');faces={int(k):v for k,v in S['exact_original_face_replacements'].items()};oldquads=np.asarray([x['source_old_quad_vertices']for x in S['shoots']]);tris=np.asarray([x['source_old_triangle_indices']for x in S['shoots']]);newT=np.asarray([t for f in faces.values()for p in f for t in tri(p)if any(v>=53505 for v in t)],'i4');assert len(newT)*365==cal['actual_all_new_woody_surface_triangle_growth_witnesses'];basis=A[0];native_delta=(A[-1,53505:]+D)-A[-1,53505:]
    max_dorm=0.;max_planarity=0.;max_old_surface_area_error=0.;max_old_surface_plane_error=0.;active_patch_witness=0;collapsed_patch_witness=0;old_witness=0;minpositive=1.;old_deviation=[]
    for f in range(1,367):
        j=min(13,max(0,int(np.searchsorted(K,f,'right'))-1));u=np.float32((f-K[j])/(K[j+1]-K[j]));B=basis+(A[j]-basis)*np.float32(1.-u)+(A[j+1]-basis)*u
        # Exact source physical original body never altered by added relative
        # annual shape, dormant until real year-two buds. New patch is old
        # native primitive barycentric subdivision up to stored f32 encoding.
        pred=np.einsum('ij,ijk->ik',bary,B[ids].astype('f8'));err=np.linalg.norm(B[53505:].astype('f8')-pred,axis=1);max_dorm=max(max_dorm,float(err.max()));old_witness+=len(err)
        a=B[oldquads].astype('f8');n=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);l=np.linalg.norm(n,axis=1);active=l>1e-10
        if np.any(active):
            pm=np.abs(np.einsum('ij,ij->i',n[active],a[active,3]-a[active,0])/l[active]);max_planarity=max(max_planarity,float(pm.max()))
            if pm.max()>3e-6:old_deviation.append((f,float(pm.max())))
        for i,s in enumerate(S['shoots']):
            tr=B[tris[i]].astype('f8');n0=np.cross(tr[1]-tr[0],tr[2]-tr[0]);den=np.linalg.norm(n0);row=np.arange(s['actual_new_source_vertex_start'],s['actual_new_source_vertex_start']+39)
            if den<=1e-11:collapsed_patch_witness+=1;continue
            active_patch_witness+=1;plane=np.abs((B[row].astype('f8')-tr[0])@(n0/den));max_old_surface_plane_error=max(max_old_surface_plane_error,float(plane.max()))
            tf=np.asarray([a for p in faces[s['source_old_quad_id']]for a in tri(p)if any(v>=53505 for v in a)]);a=B[tf].astype('f8');n1=crossnorm(a);area=.5*np.linalg.norm(n1,axis=1).sum();max_old_surface_area_error=max(max_old_surface_area_error,float(abs(area-.5*den)))
    M=basis+(A[-1]-basis);prev=None;new_min=1.;new_mismatch=0.;new_step=0.;new_count=0;max_baseerr=0.;critical=[];rows=[]
    for s in S['shoots']:
        at=s['actual_new_source_vertex_start']-53505;rows.append((at,s['actual_living_new_annual_shoot_birth'],s['actual_living_new_annual_shoot_full']))
    for f in range(721,1086):
        cur=M.copy();pure=A[-1].astype('f8').copy()
        for at,b,e in rows:
            x=np.clip((f-b)/(e-b),0.,1.);u=x*x*x*(x*(6*x-15)+10.);cur[53505+at:53505+at+39]+=native_delta[at:at+39]*np.float32(u);pure[53505+at:53505+at+39]+=D[at:at+39].astype('f8')*u
        assert np.array_equal(cur[:53505],M[:53505]);gap=np.linalg.norm(cur[53505:].astype('f8')-pure[53505:],axis=1);new_mismatch=max(new_mismatch,float(gap.max()));max_baseerr=max(max_baseerr,float(np.max(abs(M[:53505]-A[-1,:53505]))))
        n=crossnorm(cur[newT].astype('f8'));ar=.5*np.linalg.norm(n,axis=1);new_min=min(new_min,float(ar.min()));new_count+=len(ar)
        if np.any(ar<=1e-15):critical.append((f,int(np.count_nonzero(ar<=1e-15))))
        if prev is not None:new_step=max(new_step,float(np.max(np.linalg.norm(cur[53505:].astype('f8')-prev.astype('f8'),axis=1))))
        prev=cur[53505:].copy()
    # Honest source numerical checks; source old quads may not be planar
    # at all inter-key dates even if old key poses met the original bound.
    # If actual planarity exceeds meaningful source tolerance, hold V16
    # topology until a runtime triangle-plane proof or revised socket.
    r=dict(scope='Pure actual native F32 relative-key model numerical audit, no Blender. Actual original old faces are untouched except selected source annual sockets; native source evaluation still mandatory.',source_exact_native_topology_sha256=T,source_exact_annual_source_proof_sha256=CAL,actual_original_366_source_frame_dormant_barycentric_witnesses=old_witness,actual_old_visible_host_triangle_patch_sample_count=active_patch_witness,actual_old_collapsed_latent_source_patch_count=collapsed_patch_witness,actual_max_prior_interpolated_source_barycentric_vertex_error_m=max_dorm,actual_max_prior_native_quad_planarity_deviation_m=max_planarity,actual_old_interpolated_quad_dates_above3um=old_deviation,actual_max_old_active_dormant_source_patch_plane_error_m=max_old_surface_plane_error,actual_max_old_active_dormant_source_patch_area_error_m2=max_old_surface_area_error,actual_all365_future_adult_native_f32_source_triangle_witnesses=new_count,actual_min_future_native_f32_surface_triangle_area_m2=new_min,actual_future_native_f32_collapsed_triangle_dates=critical,actual_max_future_mature_body_Basis_add_subtract_error_m=max_baseerr,actual_exact_old_53505_vertices_unchanged_against_same_original_native_f32_evaluation=True,actual_max_future_native_model_new_geometry_error_vs_pure_source_m=new_mismatch,actual_max_consecutive_new_annual_source_vertex_step_m=new_step,actual_source_only_numerical_candidate_ready=not critical and not old_deviation and max_dorm<2e-6 and max_old_surface_plane_error<2e-6 and new_mismatch<2e-6,actual_native_acceptance=False)
    with out.open('x')as f:json.dump(r,f,sort_keys=True,indent=2);f.write('\n')
    print(H(out.read_bytes()),out.stat().st_size,r,flush=True)
if __name__=='__main__':assert len(sys.argv)==2;main(Path(sys.argv[1]))
