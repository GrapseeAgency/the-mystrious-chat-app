"""Source-only distinct earlier-growth transport study. Correct real V11
centerline overshoots while retaining stable original donor axes and mature
native wood/leaf source. Parent-child and existing leaf hosts are moved
coherently, not arbitrary nearest-branch reassignment. Native author and
visual acceptance separate, only if strict geometry/source gates warrant.
"""
import sys,json,hashlib,math,collections,bisect,importlib.util,runpy
from pathlib import Path
import numpy as np
sys.dont_write_bytecode=True
BASE=Path(__file__).resolve().parent.parent;V11='e80fac8c82ca68e5a26c05452dd0ce3ab4ff1e6881b419b1c66c23a8264deb54';STOCK='b8cbaca95a32075f175aeda15a3da69cf49b31cd80e9d9ed91801a64f84c6f20';V13SOURCE='a6f850026bcdc88c6649f2aabee880f52ecc82a11012d355848c071a5b5aa54b';AUDIT='e79eb003b968d2d466c26105d1d85e7436b0eb3c4e46f5d8d353d5e5804781f0';ADULT='32180123ce81470958adbe442de90957b90e15e79e56a93280c9bb5f172287e8';P12='9e897e2ebd1c21c625deb73b01bf07fe8b6e64da8a724c89efe60b821f63491f';D='d736387b4351199787e559cde7b13ef6c6ee1ee411cbbf667b8545fa3ec5892b';SEAT_SRC='d64ed42bc6bc805c3cf5ddc175195ec6501e6c0ee241ecfb9ec61da3dc4089f5'
def H(q):return hashlib.sha256(q).hexdigest()
def disk(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def f32(q):return np.asarray(q,dtype='<f4').tobytes()
def js(q):return json.dumps(q,sort_keys=True,separators=(',',':')).encode()
def load(n,p):
    s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m

def authority():
    p=BASE/'maple-v13-root-rib-study-v1/maple_v13_root_rib_source_finite.py';assert disk(p)==V13SOURCE;c=load('exact_V11',p).read_source(BASE);L=c['L'];V=c['poses'];P=c['P'];F=c['F'];assert len(L)==1040 and len(V)==15
    q=BASE/'japanese-maple/growth-source-arc-evidence-v1/source-proof.json';assert disk(q)==AUDIT;growth=json.loads(q.read_bytes());assert growth['source_V11_native_sha256']==V11 and growth['actual_distinct_axis_ids_with_local_contractions']==35
    ac=BASE/'japanese-maple/growth-source-arc-evidence-v1/all-1040-axis-growth.json';assert disk(ac)==growth['local_exact_source_observations']['sha256'];data=json.loads(ac.read_bytes());affected={r['stable_axis_index']for r in data['actual_all_source_growth_shrink_rows']};assert len(affected)==35
    root=BASE/'japanese-maple/native-author-guarded-structural-v11';master=root/'Japanese-Maple-Structural-V11.blend';assert disk(master)==V11 and disk(root/'reopen-proof.json')==STOCK
    helper=BASE/'maple-metadata-proof/clean_native_fileselect_metadata.py';p=BASE/'maple-v12-adult-phenology-source-v1/maple_v12_phenology_source.py';assert disk(p)==P12;M=load('actual_old_leaf',p);R=M.Reader(master,helper);leaf=M.leaf_authority(R)
    donor=BASE/'japanese-maple/maple-native-author-input.json';assert disk(donor)==D;d=json.loads(donor.read_bytes());F7=runpy.run_path(str(BASE/'japanese-maple-structural-v8-1/maple_v8_forensic.py'),run_name='verified_native_source_v7');d0,anc,L0,_,_,_,_,_,_=F7['load'](BASE/'japanese-maple/native-author-structural-v7-neutral/Japanese-Maple-Structural-V7.blend',donor,helper,BASE/'japanese-maple-structural-v7/author_structural_maple.py');assert d0==d and L0==L and len(anc)==1040
    e=BASE/'japanese-maple/adult-leaf-source-seat-evidence-verified-v1';assert disk(e/'source-proof.json')==ADULT;pr=json.loads((e/'source-proof.json').read_bytes());assert disk(e/'all-source-seat-distance-records.json')==pr['local_all_exact_triangle_correspondences']['sha256'];nearest=json.loads((e/'all-source-seat-distance-records.json').read_bytes())
    sl=BASE/'maple-adult-leaf-seat-evidence-v1/leaf_source_surface_diagnostic.py';assert disk(sl)==SEAT_SRC;closest=load('exact_triangle_surface',sl).closest_tri
    return dict(c=c,L=L,P=P,F=F,poses=V,anc=anc,leaf=leaf,donor=d,nearest=nearest,growth=growth,affected=affected,closest=closest)

def source_leaf_identity(x):
    d=x['donor']['stations'];phase={np.float32(q['phase']).item():i for i,q in enumerate(d)};assert len(phase)==len(d);native=x['leaf']['fields'];offs=[r[0]for r in x['L']];out=[];new=collections.Counter();exact=0;adj=0
    for i,q in enumerate(x['nearest']):
        p=native['leaf_phase'][i].item();j=phase.get(p);ids=q['actual_source_triangle_vertex_ids'];ax=[bisect.bisect_right(offs,k)-1 for k in ids if k<51512]
        if j is not None:
            st=d[j];a=st['i'];u=st['u'];exact+=1;adj+=int(a not in ax);out.append(dict(index=i,axis=a,actual_source_identity='exact unique donor phase',donor_station_id=j,source_axis_u=u,actual_nearest_mature_triangle_contains_intended_axis=a in ax))
        else:
            assert len(ax)==3 and ax[0]==ax[1]==ax[2]and ax[0]>=980;h=ax[0];off,n,s=x['L'][h];u=sum(((k-off)//s)/(n-1)*v for k,v in zip(ids,q['actual_source_barycentric']));new[h]+=1;out.append(dict(index=i,axis=h,actual_source_identity='actual retained appended source surface triangle',source_axis_u=u))
    assert exact==2706 and adj==20 and len(new)==60 and all(v==10 for v in new.values())and len(out)==3306
    return out

def correction(x):
    L,P,F,anc=x['L'],x['P'],x['F'],x['anc'];V=list(x['poses'].values());names=list(x['poses']);N=len(L);coords=[];arc=[]
    for q in V:
        C=[q[off:off+n*s].reshape(n,s,3).astype('f8').mean(1)for off,n,s in L];coords.append(C);arc.append([float(np.linalg.norm(np.diff(a,axis=0),axis=1).sum())for a in C])
    A=np.array(arc,'f8');target=A.copy();mask=sorted(x['affected']);target[:,mask]=np.minimum.accumulate(A[::-1,mask],axis=0)[::-1];assert np.array_equal(target[-1],A[-1]);assert np.all(np.diff(target[:,mask],axis=0)>=-1e-12)
    parents=[];moved=set(mask)
    for i,(_,p,u)in enumerate(anc):
        assert p<i and -1<=p<1040 and (p<0 or 0<=float(u)<=1);parents.append((p,float(u)))
        if p in moved:moved.add(i)
    assert 0 not in moved and len(moved)>len(mask)
    delta=[];Q=[];report=[];weights=P['weights'];assert len(weights)==53505
    for j,(name,old,cs)in enumerate(zip(names,V,coords)):
        z=old.astype('f8').copy();d=np.zeros((len(old),3),'f8');cent=[];parent_witness=0.
        for i,((off,n,s),C,(p,u))in enumerate(zip(L,cs,parents)):
            pd=np.zeros(3)
            if p>=0:
                k=min(L[p][1]-2,int(u*(L[p][1]-1)));t=u*(L[p][1]-1)-k;pd=(1-t)*cent[p][k]+t*cent[p][k+1]
            length=A[j,i];want=target[j,i];ratio=want/length if length>1e-14 else 1.;assert 0<=ratio<=1+1e-12;dC=pd+(C-C[0])*(ratio-1.);cent.append(dC);d[off:off+n*s]=np.repeat(dC,s,axis=0)
            if i not in moved:assert np.array_equal(dC,np.zeros_like(dC))
            if p>=0:parent_witness=max(parent_witness,float(np.linalg.norm(dC[0]-pd)))
        assert parent_witness<1e-12
        for i in range(51512,len(old)):
            w=weights[i];assert all(0<=k<51512 for k,v in w)and abs(sum(v for k,v in w)-1)<1e-9;d[i]=sum((d[k]*v for k,v in w),np.zeros(3))
        zz=(z+d).astype('<f4');assert np.isfinite(zz).all();r=P['root'];assert f32(zz[r['base']])==f32(old[r['base']])and f32(zz[sum(r['loops'],[])])==f32(old[sum(r['loops'],[])])and f32(zz[r['bottom']])==f32(old[r['bottom']])
        maxrad=0.;maxseat=0.;ar=[]
        for i,(off,n,s)in enumerate(L):
            before=old[off:off+n*s].reshape(n,s,3).astype('f8');after=zz[off:off+n*s].reshape(n,s,3).astype('f8');C0=before.mean(1);C1=after.mean(1);maxrad=max(maxrad,float(np.max(np.abs((after-C1[:,None,:])-(before-C0[:,None,:])))));ar.append(float(np.linalg.norm(np.diff(C1,axis=0),axis=1).sum()));p,u=parents[i]
            if p>=0:
                o0,nn,ss=L[p];C2=old[o0:o0+nn*ss].reshape(nn,ss,3).astype('f8').mean(1);C3=zz[o0:o0+nn*ss].reshape(nn,ss,3).astype('f8').mean(1);k=min(nn-2,int(u*(nn-1)));t=u*(nn-1)-k;oldseat=C0[0]-((1-t)*C2[k]+t*C2[k+1]);newseat=C1[0]-((1-t)*C3[k]+t*C3[k+1]);maxseat=max(maxseat,float(np.linalg.norm(oldseat-newseat)))
        tri=np.asarray([(q[0],q[k],q[k+1])for q in F for k in range(1,len(q)-1)],'i4');t0=old[tri].astype('f8');t1=zz[tri].astype('f8');n0=np.cross(t0[:,1]-t0[:,0],t0[:,2]-t0[:,0]);n1=np.cross(t1[:,1]-t1[:,0],t1[:,2]-t1[:,0]);b=np.linalg.norm(n0,axis=1);a=np.linalg.norm(n1,axis=1);dot=np.sum(n0*n1,axis=1);m=b>1e-9;changed=np.any(t0!=t1,axis=(1,2));flips=(dot<0)&m&changed;newzero=(a<1e-12)&m&changed
        assert maxrad<3e-7 and maxseat<5e-7 and np.max(np.abs(np.array(ar)-target[j]))<2e-5
        report.append(dict(frame=1 if name=='Basis'else int(name.split()[-1]),actual_previous_exact_pose_sha256=H(old.tobytes()),actual_candidate_pose_sha256=H(zz.tobytes()),actual_original_ring_shape_relative_error_m=maxrad,actual_all_original_parent_child_socket_relative_error_m=maxseat,actual_changed_original_vertices=int(np.sum(np.any(zz[:51512]!=old[:51512],axis=1))),actual_changed_generated_vertices=int(np.sum(np.any(zz[51512:]!=old[51512:],axis=1))),actual_nontrivial_old_surface_normal_flip_count=int(flips.sum()),actual_largest_old_triangle_area_among_flips_m2=float(b[flips].max(initial=0.)*.5),actual_new_nontrivial_collapsed_triangle_count=int(newzero.sum()),actual_root_and_mature_endpoints_exact=True,actual_corrected_axis_arclength=ar))
        Q.append(zz);delta.append(zz.astype('f8')-old.astype('f8'))
    assert np.array_equal(Q[-1],V[-1]);length=np.asarray([r['actual_corrected_axis_arclength']for r in report]);assert np.max(np.abs(length-target))<2e-5;assert int(np.sum(np.diff(length,axis=0)<-.001))<int(np.sum(np.diff(A,axis=0)<-.001))
    return Q,delta,report,A,target,moved

def leaf_transport(x,ident,Q,delta,moved):
    L=x['L'];F=x['F'];V=list(x['poses'].values());names=list(x['poses']);leaf=x['leaf'];fields=leaf['fields'];old_leaf=leaf['poses'];tri=np.asarray([(f[0],f[k],f[k+1])for f in F for k in range(1,len(f)-1)],'i4');offs=[a[0]for a in L];orig=np.full(len(V[0]),-1,'i4')
    for i,(off,n,s)in enumerate(L):orig[off:off+n*s]=i
    sets={i:[]for i in moved}
    for j,t in enumerate(tri):
        for i in set(orig[t]):
            if i in sets:sets[i].append(j)
    sets={i:np.asarray(v,'i4')for i,v in sets.items()};assert all(len(v)>0 for v in sets.values());leaf_out=[];obs=[];seats=[]
    for name,p in old_leaf.items():
        new=p.astype('f8').copy();frame=1 if name=='Basis'else int(name.split()[-1]);active_old=0;unconfirmed=[];changed=0;maxerr=0.;actual_old=0.;maxshift=0.
        if name in names:
            j=names.index(name);D=delta[j];T=V[j][tri].astype('f8');
            for idn,r in enumerate(ident):
                i=r['axis']
                if i not in moved:continue
                S=sets[i];old=p[idn].astype('f8');k,near,dist,bar=x['closest'](old,T[S]);triid=int(S[k]);vid=tri[triid];d=(D[vid]*bar[:,None]).sum(0);new[idn]+=d;shift=float(np.linalg.norm(d));is_active=(frame>float(fields['leaf_open'][idn]) and frame<356)
                if shift>1e-8:
                    changed+=1;maxshift=max(maxshift,shift)
                    if is_active:
                        active_old+=1;actual_old=max(actual_old,float(dist))
                        if dist>.005:unconfirmed.append(dict(index=idn,axis=i,old_native_source_gap_m=dist,prior_native_open_clock=float(fields['leaf_open'][idn])))
                    target=near+d;err=float(np.linalg.norm((new[idn]-target)-(old-near)));maxerr=max(maxerr,err)
                    if j==0 or is_active:seats.append(dict(frame=frame,index=idn,original_axis_identity=i,actual_source_triangle_indices=vid.tolist(),actual_barycentric=bar.tolist(),actual_same_source_relative_seat_error_m=err,actual_original_witness_surface_gap_m=dist,actual_source_translation_m=shift))
            assert maxerr<2e-10
        new=new.astype('<f4');assert np.isfinite(new).all();assert all(np.array_equal(new[i],p[i])for i,r in enumerate(ident)if r['axis']not in moved)
        if frame>=366:assert np.array_equal(new,p)
        leaf_out.append(new.tobytes());obs.append(dict(shape_key=name,frame=frame,actual_old_native_pose_sha256=H(p.tobytes()),actual_candidate_same_native_point_order_sha256=H(new.tobytes()),actual_changed_existing_leaf_sites_at_source_pose=changed,actual_source_active_leaf_contact_rows=active_old,actual_old_active_host_surface_max_distance_m=actual_old,actual_unconfirmed_old_active_same_host_surface_rows=unconfirmed,actual_same_source_offset_error_m=maxerr,actual_max_same_host_translation_m=maxshift))
    return b''.join(leaf_out),obs,seats

def derive():
    x=authority();ids=source_leaf_identity(x);Q,delta,report,A,target,moved=correction(x);leaf,leafobs,seats=leaf_transport(x,ids,Q,delta,moved);L=np.asarray([r['actual_corrected_axis_arclength']for r in report]);oldbad=int(np.sum(np.diff(A,axis=0)<-.001));newbad=int(np.sum(np.diff(L,axis=0)<-.001));flips=sum(r['actual_nontrivial_old_surface_normal_flip_count']for r in report);unconfirmed=sum(len(r['actual_unconfirmed_old_active_same_host_surface_rows'])for r in leafobs);collapsed=sum(r['actual_new_nontrivial_collapsed_triangle_count']for r in report)
    # Source candidate only. A real geometry inversion or a previously
    # unconfirmed active same-host seat holds it, never a weaker gate.
    source_ready=(flips==0 and collapsed==0 and unconfirmed==0 and newbad==0)
    # Full readable evidence even if held. Retain candidate coordinates only
    # if completely verified by the pure gate; no later native author may
    # take a held source-only study as accepted.
    data=(json.dumps(dict(actual_all_existing_leaf_host_identities=ids,actual_existing_leaf_transport_seats=seats),sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode();out=dict(source_V11_sha256=V11,source_V11_stock_sha256=STOCK,source_growth_audit_sha256=AUDIT,source_original_adult_leaf_surface_sha256=ADULT,scope='Pure distinct coherent hierarchical earlier growth overshoot correction. Only source-ready if full existing physical parent/leaf and surface tests hold; no native/art claim.',actual_source_correction_ready_for_native_review=source_ready,original35_axis_corrections=sorted(x['affected']),actual_translated_axes_including_exact_descendants=sorted(moved),actual_original_71_key_contractions=oldbad,actual_candidate_remaining_key_contractions=newbad,actual_geometry_nontrivial_normal_flip_count=flips,actual_new_nontrivial_collapsed_triangle_count=collapsed,actual_old_active_same_host_surface_unconfirmed_count=unconfirmed,actual_all_original_and_appended_leaf_hosts_exactly_identified=True,actual_mature_original_all_53505_wood_vertices_and_3306_leaf_poses_exact=True,actual_all_original_root_geometry_unchanged=True,actual_native_original_leaf_source_identity_not_remapped=True,actual_wood_source_pose_reports=report,actual_leaf_source_pose_reports=leafobs,local_actual_leaf_identity_and_support_witness=dict(name='actual-leaf-host-and-transport-witness.json',bytes=len(data),sha256=H(data)))
    coords={'actual-leaf-host-and-transport-witness.json':data}
    if source_ready:
        wood=b''.join(q.tobytes()for q in Q);coords.update({'wood-poses.f32':wood,'original-leaf-poses.f32':leaf});out['local_exact_verified_candidate_geometry']=[dict(name=n,bytes=len(b),sha256=H(b))for n,b in coords.items()if n!='actual-leaf-host-and-transport-witness.json']
    else:out['actual_candidate_geometry_not_sealed_for_native_due_to_held_gate']=True
    return out,coords
if __name__=='__main__':
    assert len(sys.argv)==2;out=Path(sys.argv[1]);assert not out.exists();q,b=derive();out.mkdir(mode=0o700)
    for n,v in b.items():
        with (out/n).open('xb')as f:f.write(v)
    with (out/'source-proof.json').open('x')as f:json.dump(q,f,sort_keys=True,indent=2,allow_nan=False);f.write('\n')
    print(json.dumps(dict(source_sha256=disk(out/'source-proof.json'),actual_ready=q['actual_source_correction_ready_for_native_review'],source_affected_descendants=len(q['actual_translated_axes_including_exact_descendants']),remaining_contractions=q['actual_candidate_remaining_key_contractions'],actual_flips=q['actual_geometry_nontrivial_normal_flip_count'],actual_new_collapses=q['actual_new_nontrivial_collapsed_triangle_count'],actual_old_active_unconfirmed=q['actual_old_active_same_host_surface_unconfirmed_count']),indent=1))
