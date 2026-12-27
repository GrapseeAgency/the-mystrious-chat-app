"""Rebind true historical rounded lateral root host and full old wood.
Jac subset root1/2/5/6 with distinct existing six original root terminal spacing source and measured root6 lateral distal bend. First exact whole old 143 and full 199 original source bytes, then exact
candidate 247-point mixed-resolution topology. Test all retained native root
faces and welded sockets, both triangulations, at actual source landmarks.
Test new body/collar vs all actual old wood in world space (all root, trunk,
branch axes), using exact retained owner transforms; no hidden old contacts
are waived. Native/optical and full subframe coverage remain separate.
"""
from pathlib import Path
import sys,json,hashlib
import numpy as np
import verify_recovered_root_upper_continuous_world_merge_v1 as original
R=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(R/'actual-recovered-lateral-roundness-source-study'))
from recovered_exact_lateral_curved_sections_v1 import read_source,candidate,hasharray,topology,body_8
TIP_PINS={1: '2458356b17d423b71ad4db32b0a93b4afd71b7a42eb51db9000e472f65e97bfa', 2: '7956c6e9c295831df41a3000c294d6539d23fd86b40ad934cbe319fa9c63efd1', 3: '077fd41b74c246fcc2820c880f25ffcac7dfb8b69c937fc999d383fa1cab62f0', 4: '5934f8067f41855ffa5c9c46d176615b1a3d1e22f25aea06aae7bd17d49176a8', 5: '26a5e9959282853d7f55543f2afc8ec29ad9d89d5b5527597caec7d62591ed55', 6: 'cdc1c8aa112c58923028c96c631b8415fad71d15489842fab0a489cde55735a7'}
SCHEDULE_PINS={1: '9e1ba08ea860d956611960f46fb10994d3762a64b1b044f2dfa29660d18438ee', 2: '4a80d2f2cbd017fdbabcfc9ed1591f7b700d0ea2ba62552116f8e09476ac6310', 5: '6695341552a18ba5fc6492a901278996ef31e4fa49f83744076271a95cb42cef', 6: '19248277e67ff1f941eda20cfab90aee190e417442743e6665d223f8bc10c8fb'}
SAT_PIN="17b95395a1586686540a28f63b55c351223caee70cf9e685e61095cfe864d2b8"
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def fan(faces,method):
    arr=[]
    for f in faces:
        f=tuple(f);q=f if method==0 else f[1:]+f[:1]
        arr.extend((q[0],q[j],q[j+1])for j in range(1,len(q)-1))
    return np.asarray(arr,dtype='i4')
def broad_sat(x,ta,y,tb,sat,same=False,mode="all"):
    A=x[ta];B=y[tb]
    eps=sat['TOL'];tiny=sat['EPS']
    la=A.min(1);ha=A.max(1);lb=B.min(1);hb=B.max(1)
    active=np.all((la[:,None,:]<=hb[None,:,:]+eps)&(lb[None,:,:]<=ha[:,None,:]+eps),axis=2)
    validA=np.linalg.norm(np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]),axis=1)>tiny
    validB=np.linalg.norm(np.cross(B[:,1]-B[:,0],B[:,2]-B[:,0]),axis=1)>tiny
    active&=validA[:,None]&validB[None,:]
    if same:
        ia,ib=np.nonzero(active);k=(ia<ib)&~np.any(ta[ia,:,None]==tb[ib,None,:],axis=(1,2));ia=ia[k];ib=ib[k]
    else:ia,ib=np.nonzero(active)
    if not len(ia):return 0,[]
    hit=sat['sat'](A[ia],B[ib])
    return len(ia),np.column_stack((ia[hit],ib[hit])).tolist()
def tip_repair(v,a):
    p=Path(__file__).resolve().parent/"actual-jac-distal-existing-root-tip-spacing-v1"/f"root-{a}.json"
    assert sha(p)==TIP_PINS[a]
    q=json.loads(p.read_bytes())
    assert q["axis"]==a and q["actual_f220_270_active_old_host_candidate_self_contact_pass"] and q["actual_f220_270_active_candidate_fully_buried_terminal_pass"]
    assert hasharray(v)==q["exact_original_crest_case_root_archive_sha256"]
    target=v.copy()
    for r in q["actual_changed_keys"]:
        i=r["key_index"]
        assert hasharray(v[i])==r["exact_old_full_key_sha256"] and r["frame"]<245
        target[i,11:]=np.asarray(r["actual_new_11_12_xyz_m"],dtype="f4")
        assert hasharray(target[i])==r["exact_new_full_key_sha256"]
    assert hasharray(target)==q["exact_candidate_root_archive_sha256"] and np.array_equal(v[:,:11],target[:,:11])
    return target
def verify(base,sp,ax,case):
    assert sp=="jac" and ax in (1,2,5,6) and case=="separate_crest_and_cap_source"
    folder=base/"structural-realism/actual-recovered-lateral-roundness-source-study"
    schedule=folder/("physical-switch-v3-root6-source" if ax==6 else "physical-switch-v2-source")/f"jac-root{ax}-{case}.json"
    schedule_pins=SCHEDULE_PINS
    assert sha(schedule)==schedule_pins[ax]
    physical=json.loads(schedule.read_bytes())
    assert physical["complete_active_body_exact_ground_and_self_source_gate_pass"] and physical["second_curved_body_resolution_switch_frame"]==245 and physical["initial_lateral_topology_switch_frame"]==220
    assert max(physical["old_body_at_refinement_hidden_grade_upper_m"],physical["rounded_body_at_refinement_hidden_grade_upper_m"])<-.0003
    switch=physical["second_curved_body_resolution_switch_frame"]
    E=original.binding(base,sp);assert ax in E['lo'] and ax<7
    p=base/'structural-realism/native-upper-cambium-source-study/native_changed_triangle_collision_kernel.py'
    assert sha(p)==SAT_PIN
    K={};exec(compile(p.read_bytes(),str(p),'exec'),K)
    D,raw=E['original'][ax];doc,added=read_source(base/'structural-realism',sp,ax,case)
    # Exactly original source host, or exact separate root crest plan.
    old=(E['lo'][ax] if case!='original'else raw).reshape(-1,143,3)
    assert D.tolist()==doc['actual_old_original_native_source_key_dates']
    assert hasharray(old)==doc['exact_old_original_root_vertices_float32_archive_sha256']
    stock=np.concatenate((old,added),axis=1);assert hasharray(stock)==doc['exact_new_native_full_absolute_key_vertex_payload_sha256']
    target=added
    if ax==6:
        from calculate_recovered_root6_distal_bend_v3 import corrected_root6_source
        proof=folder/"ACTUAL-JAC-ROOT6-DISTAL-BEND-SOURCE-v3.json";assert sha(proof)=="ebccaa1dd1c8db6e18932efbb6825c77c7cadb7f7dc7b54ee930a9efcf05a7ef"
        bend=json.loads(proof.read_bytes())
        d,v,target,i=corrected_root6_source(folder.parent,case,bend["common_actual_f245_terminal_ring_down_m"])
        assert d==doc and np.array_equal(v,added) and hasharray(target)==physical["corrected_candidate_body_sha256"]
        assert hasharray(added)==physical["archived_old_candidate_body_sha256"]
    rounded=candidate(target)
    assert hasharray(rounded)==physical["corrected_rounded_body_sha256" if ax==6 else "rounded_body_sha256"]
    repaired=tip_repair(old.reshape(-1,13,11,3),ax).reshape(-1,143,3)
    new=np.concatenate((repaired,rounded),axis=1);small=np.concatenate((repaired,target),axis=1)
    assert np.array_equal(small,new[:,:199]) and np.array_equal(stock[:,:121],new[:,:121])
    stockfaces=doc['actual_native_exact_root_helper_face_lists'];newfaces=topology(doc)
    oldtri=[fan(stockfaces,m)for m in (0,1)];newtri=[fan(newfaces,m)for m in (0,1)]
    # Every added socket/body triangle, including those sharing old host IDs.
    old_added=[t[(t>=143).any(1)]for t in oldtri];new_added=[t[(t>=143).any(1)]for t in newtri]
    root=original.owner_path(base,sp);assert sha(root)==original.OWNER_PINS[sp]['owner_archive_sha']
    orig=E['arr'];assert sha(orig)==original.RING_PINS[sp]['expected_ring_archive']
    other={};O={}
    with np.load(orig,allow_pickle=False)as z,np.load(root,allow_pickle=False)as o:
        for i in range(original.RING_PINS[sp]['total_axes']):
            if i==ax:continue
            key=f'axis_{i:04d}';d=z[key+'_dates'];v=z[key+'_rings']
            if case!='original':
                if i in E['combined']:v=E['combined'][i]
                if 1<=i<=6:v=tip_repair(v,i)
            other[i]=(d,v,[K['indices'](*v.shape[1:3],m)for m in (0,1)])
            if i>=7:O[i]=(o[key+'_dates'],o[key+'_uniform_scale'],o[key+'_location'])
    dates=np.array([220,221,223,244.5,245,245.5,270,338,401,451,474,506,570,690,738,840],dtype='f8')
    rows=[];held=[]
    for f in dates:
        b=E['sample'](D,stock,f);y=E['sample'](D,new,f);assert np.array_equal(b[:121],y[:121])
        active_rounded=f>=switch
        if not active_rounded:y=E["sample"](D,small,f);active_tri=oldtri;active_added=old_added
        else:active_tri=newtri;active_added=new_added
        src_body=np.unique(active_added[0].reshape(-1));p0=y[src_body].min(0);p1=y[src_body].max(0)
        oldhits=0;newhits=0;oldself=0;newself=0;checks=0;inter=[];selfdetail=[]
        for m in (0,1):
            c,h=broad_sat(b,oldtri[m],b,oldtri[m],K,True);oldself+=len(h);checks+=c
            c,h2=broad_sat(y,active_tri[m],y,active_tri[m],K,True);newself+=len(h2);checks+=c
            if h or h2:selfdetail.append(dict(fan=m,old=h[:20],new=h2[:20],old_count=len(h),new_count=len(h2)))
        for i,(d,v,tf) in other.items():
            # Actual all old wood geometry, complete exact source transform.
            x=E['sample'](d,v,f).reshape(-1,3)
            if i in O:
                dd,g,l=O[i];scale=np.interp(f,dd,g);loc=np.array([np.interp(f,dd,l[:,j])for j in range(3)])
                if scale==0.:continue
                x=x*scale+loc
            if not np.all((x.min(0)<=p1+K['TOL'])&(p0<=x.max(0)+K['TOL'])):continue
            for m in (0,1):
                c,h=broad_sat(b,old_added[m],x,tf[m],K);oldhits+=len(h);checks+=c
                c,h2=broad_sat(y,active_added[m],x,tf[m],K);newhits+=len(h2);checks+=c
                if h or h2:inter.append(dict(owner=i,fan=m,old_count=len(h),new_count=len(h2),old=h[:20],new=h2[:20]))
        row=dict(frame=float(f),actual_active_rounded_topology=bool(active_rounded),actual_retained_host_and_rounded_full_self_contact_count=newself,actual_exact_old_welded_host_self_contact_count=oldself,
            actual_rounded_socket_body_other_wood_contact_count=newhits,actual_exact_old_socket_body_other_wood_contact_count=oldhits,
            actual_narrow_checks=checks,actual_self_details=selfdetail,actual_other_wood_details=inter)
        rows.append(row)
        # No unverified count comparison accepts an intersection. No hidden
        # collision waived merely because new root starts below soil.
        if newself or newhits:held.append(float(f))
    result=dict(scope='Exact actual reconstructed old host key, exact old complete lateral geometry, mixed root body candidate and old all wood source focal collision checks. Existing contacts not waived; no native scene/optics or full continuous proof.',species=sp,axis=ax,source_case=case,
        exact_original_host_143_archive_sha256=hasharray(old),exact_original_complete_199_archive_sha256=hasharray(stock),actual_repaired_root_tip_host_archive_sha256=hasharray(repaired),new_complete_247_archive_sha256=hasharray(new),
        actual_exact_original_old_host_and_stock_body_hashes_reproduced=True,actual_all_six_root_tip_source_receipt_pins=TIP_PINS,exact_original_active_ground_schedule_sha256=sha(schedule),actual_existing_two_stage_hidden_switch_frame=int(switch),actual_source_landmark_count=len(rows),actual_narrow_checks=sum(x['actual_narrow_checks']for x in rows),
        held_contact_landmarks=held,actual_focal_full_old_wood_and_host_contact_pass=not held,actual_full_subframe_and_native_acceptance_held=True,rows=rows)
    print(json.dumps(result,separators=(',',':')))
    if held:raise SystemExit(3)
if __name__=='__main__':verify(Path(sys.argv[1]).resolve(),sys.argv[2],int(sys.argv[3]),sys.argv[4])
