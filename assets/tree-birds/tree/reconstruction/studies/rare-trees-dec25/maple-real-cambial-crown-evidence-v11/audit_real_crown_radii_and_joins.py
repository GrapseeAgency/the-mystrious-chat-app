"""Read-only pure actual same-maple native stored lineage evidence. Diagnose
remaining source stem thickness/continuation curvature and real canopy shape
from V15 exact merged root/growth candidate, not pixel/artist acceptance.
"""
import sys,json,hashlib,math,bisect,collections
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;BASE=HERE.parent;W='f0d8461bda7a45198c55a0e486c380fe08e254259a0bc506ab63d1a56cbd3e84';P='a856456324e693de777035444f0a1a3c8ddc03b0ed9fad24839f022e95fd4bdb';C='90c2b4597a218f131fe5c4b85de7c6cee87396b60e3f9b9aa8c2cd8f3a767e45';D='d736387b4351199787e559cde7b13ef6c6ee1ee411cbbf667b8545fa3ec5892b'
def disk(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def unit(a):n=np.linalg.norm(a);return a/max(n,1e-15)
def main(out):
    assert not out.exists()
    q=BASE/'japanese-maple/root-and-growth-combined-source-v15-expectations';assert disk(q/'source-proof.json')==P and disk(q/'root-and-persistent-growth-combined-wood-poses.f32')==W
    V=np.fromfile(q/'root-and-persistent-growth-combined-wood-poses.f32','<f4').reshape(15,53505,3).astype('f8')
    p=BASE/'maple-persistent-growth-native-v1/native-contract.json';assert disk(p)==C;cn=json.loads(p.read_bytes());L=cn['actual_1040_original_axis_layout'];anc=cn['actual_1040_original_axis_ancestry'];assert len(L)==len(anc)==1040
    a=BASE/'japanese-maple/maple-native-author-input.json';assert disk(a)==D;donor=json.loads(a.read_bytes())['stems'];keys=[1 if n=='Basis'else int(n.split()[-1])for n in cn['actual_original_15_wood_key_names']]
    assert len(donor)==980 and len({d['id']for d in donor})==980
    byid={d['id']:d for d in donor};assert all(byid[z[0]]['pa']==z[1] and byid[z[0]]['attach']==z[2] for z in anc[:980]);assert all(z[0]not in byid for z in anc[980:]);assert all(x.get('leader') in (None,True) for x in donor)
    child=collections.defaultdict(list)
    centers=[];radii=[];arcs=[];owners=[]
    for i,(off,n,s)in enumerate(L):
        p=V[:,off:off+n*s].reshape(15,n,s,3);c=p.mean(2);r=np.linalg.norm(p-c[:,:,None,:],axis=3).mean(2);arc=np.linalg.norm(np.diff(c,axis=1),axis=2).sum(1);centers.append(c);radii.append(r);arcs.append(arc)
        if anc[i][1]>=0:child[anc[i][1]].append(i)
        owners.extend([i]*n)
    A=np.concatenate(radii,axis=1);chg=np.diff(A,axis=0);own=np.asarray(owners);assert A.shape[1]==len(own)
    bad=[]
    for i in range(14):
        for k in np.flatnonzero(chg[i]<-.00025):
            ax=int(own[k]);bad.append(dict(axis=ax,old_key_frame=keys[i],new_key_frame=keys[i+1],actual_ring_radius_before_m=float(A[i,k]),actual_ring_radius_after_m=float(A[i+1,k]),actual_cambial_radius_contraction_m=float(-chg[i,k]),actual_ring_mature_source_radius_m=float(A[-1,k])))
    # Actual original physical continuation, not treating all source piece
    # IDs as unrelated structural branch order. Use old explicit leader flag,
    # actual end socket source, true centre line/radius/tangent.
    join=[];major=[];severe=[];depth=[]
    for i,(id,p,u) in enumerate(anc):
        if p<0:depth.append(0);continue
        q=centers[p][-1];j=min(len(q)-2,int(u*(len(q)-1)));t=u*(len(q)-1)-j
        parentR=(1-t)*radii[p][-1,j]+t*radii[p][-1,j+1];childR=radii[i][-1,0];dp=unit(q[j+1]-q[j]);db=unit(centers[i][-1,1]-centers[i][-1,0]);angle=math.degrees(math.acos(float(np.clip(np.dot(dp,db),-1,1))))
        leader=bool(byid.get(id,{}).get('leader',False));cont=bool(leader and u>=.96 and angle<80.)
        depth.append(depth[p]+(not cont))
        row=dict(child=i,parent=p,actual_parent_source_socket_u=u,actual_old_explicit_leader_flag=leader,actual_continuation_class=cont,actual_child_radius_m=float(childR),actual_parent_radius_at_socket_m=float(parentR),actual_child_parent_radius_ratio=float(childR/max(parentR,1e-12)),actual_center_tangent_from_parent_deg=angle,actual_attach_height_m=float(((1-t)*q[j]+t*q[j+1])[2]),actual_child_local_arclength_m=float(arcs[i][-1]),actual_source_child_terminal_height_m=float(centers[i][-1,-1,2]))
        join.append(row)
        if childR>.006 and arcs[i][-1]>.08:major.append(row)
        if cont and childR>.003 and (angle>45 or childR/parentR>1.2):severe.append(row)
    # Actual V11 matched upper-fork source pixel face IDs kept to root/branch
    # axes, not identifying any foreground leaf/twig as a trunk hole.
    off=[k[0]for k in L];pixel_vertices=[543,536,544,551,542,529,530,538,537,6804,6805,6809,6808];axes={v:bisect.bisect_right(off,v)-1 for v in pixel_vertices};pixelrows=[x for x in join if x['child']in set(axes.values())]
    m=V[-1,:51512];bbox=[m.min(0).tolist(),m.max(0).tolist()]
    by=collections.Counter(x['axis']for x in bad);main=[]
    # Main longest high-reaching continuation lineage; actual other forks
    # remain distinct, no replacing branch IDs.
    k=0
    while True:
        main.append(k);choices=[i for i in child[k] if any(z['child']==i and z['actual_continuation_class']for z in join)]
        if not choices:break
        k=max(choices,key=lambda j:float(centers[j][-1,-1,2]))
        assert k not in main
    root_axis_radius=[float(radii[0][i].max())for i in range(15)];high=[x for x in join if x['parent']in main and x['child']not in main and x['actual_child_radius_m']>.004]
    r=dict(scope='Exact stored merged Maple root/growth source structural morphology audit only; no native or image acceptance. Measured real radius growth evidence and potential mature branch socket issues.',source_exact_V15_combined_source_sha256=P,actual_body_original_51512_donor_bbox_m=bbox,actual_original_axis_count=len(L),actual_actual_cambial_ring_count=len(own),actual_source_major_branch_count=len(major),actual_source_actual_continuation_count=sum(x['actual_continuation_class']for x in join),actual_continuation_large_angle_or_radius_jump_count=len(severe),actual_continuation_large_angle_or_radius_jump_rows=severe,actual_native_prior_matched_upper_fork_stored_face_axis_map=axes,actual_source_fork_axis_join_rows=pixelrows,actual_original_main_leader_path=main,actual_source_major_side_limbs_near_main_leader=high,actual_root_trunk_base_radius_per_real_source_key_m=root_axis_radius,actual_cambial_radius_contraction_over_0p25mm_count=len(bad),actual_cambial_distinct_contraction_axis_count=len(by),actual_max_source_radius_contraction_m=float(max((x['actual_cambial_radius_contraction_m']for x in bad),default=0.)),actual_source_contraction_rows=bad,actual_source_axis_cambial_radius_contraction_counts=dict(by),actual_native_artist_acceptance=False)
    with out.open('x')as f:json.dump(r,f,sort_keys=True,indent=2);f.write('\n')
    print(disk(out),out.stat().st_size,'major',len(major),'severe',len(severe),'radius contractions',len(bad),'axes',len(by),'max',r['actual_max_source_radius_contraction_m'],'main',main,flush=True)
if __name__=='__main__':assert len(sys.argv)==2;main(Path(sys.argv[1]))
