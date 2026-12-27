"""Rebind true historical rounded lateral root host and full old wood.
First exact whole old 143 and full 199 original source bytes, then exact
candidate 247-point mixed-resolution topology. Test all retained native root
faces and welded sockets, both triangulations, at actual source landmarks, using the original actual two-stage fully buried source topology schedule (old 8-sided body until f245).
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
def verify(base,sp,ax,case):
    assert sp=="silk" and ax==3 and case=="separate_crest_and_cap_source"
    schedule=base/"structural-realism/actual-recovered-lateral-roundness-source-study/physical-switch-v2-source/silk-root3-separate_crest_and_cap_source.json"
    physical=json.loads(schedule.read_bytes())
    assert physical["complete_active_body_exact_ground_and_self_source_gate_pass"] and physical["second_curved_body_resolution_switch_frame"]==245 and physical["initial_lateral_topology_switch_frame"]==220
    assert max(physical["old_body_at_refinement_hidden_grade_upper_m"],physical["rounded_body_at_refinement_hidden_grade_upper_m"])<-.004
    early=Path(__file__).with_name("actual-silk-root3-rounded-focal-whole-wood-v1.json")
    assert sha(early)=="2d2ff65deffc3dc7c548aa8d9d4f5b7120a885b446854e3d4c546cb57fcca83c" and json.loads(early.read_bytes())["held_contact_landmarks"]==[220.,221.]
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
    rounded=candidate(added);new=np.concatenate((old,rounded),axis=1)
    assert np.array_equal(stock,new[:,:199])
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
            other[i]=(d,v,[K['indices'](*v.shape[1:3],m)for m in (0,1)])
            if i>=7:O[i]=(o[key+'_dates'],o[key+'_uniform_scale'],o[key+'_location'])
    dates=np.array([220,221,223,244.5,245,245.5,270,338,401,451,474,506,570,690,738,840],dtype='f8')
    rows=[];held=[]
    for f in dates:
        b=E['sample'](D,stock,f);y=E['sample'](D,new,f);assert np.array_equal(b,y[:199])
        active_rounded=f>=switch
        if not active_rounded:y=b;active_tri=oldtri;active_added=old_added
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
        exact_original_host_143_archive_sha256=hasharray(old),exact_original_complete_199_archive_sha256=hasharray(stock),new_complete_247_archive_sha256=hasharray(new),
        actual_exact_original_old_host_and_stock_body_hashes_reproduced=True,exact_original_active_ground_schedule_sha256=sha(schedule),preserved_held_premature_rounded_source_sha256=sha(early),actual_existing_two_stage_hidden_switch_frame=int(switch),actual_source_landmark_count=len(rows),actual_narrow_checks=sum(x['actual_narrow_checks']for x in rows),
        held_contact_landmarks=held,actual_focal_full_old_wood_and_host_contact_pass=not held,actual_full_subframe_and_native_acceptance_held=True,rows=rows)
    print(json.dumps(result,separators=(',',':')))
    if held:raise SystemExit(3)
if __name__=='__main__':verify(Path(sys.argv[1]).resolve(),sys.argv[2],int(sys.argv[3]),sys.argv[4])
