"""E9 root-source after actual E8 narrowed positive grade chart but
uniform broad lower bole remained. Source lower 0.16-0.77m inherited
radial enlargement is much wider than original nominal living ring.
Retain existing true source root/branch/48 old and120 new sheet seats.
Only actual 8 root path-supported basal expansion remains, then positive
root chart follows real terrain/curved root shoulders. Pure no native."""
import sys,json,math,importlib.util
from pathlib import Path
import numpy as np
from scipy.ndimage import distance_transform_edt,gaussian_filter
from scipy.sparse import coo_matrix,diags
from scipy.sparse.linalg import spsolve
HERE=Path(__file__).resolve().parent;BASE=HERE.parent;sys.path.insert(0,str(BASE/'eucalyptus-e9-observed-stratified-bark-authority-v1'));sys.path.insert(0,str(BASE/'eucalyptus-e8-real-attached-laminae-v11'))
import e9_source_authority as E
import derive_actual_small_laminae as L
P=E.P
def load_old_chart():
    p=BASE/'eucalyptus-e8-monotone-root-chart-v42/derive_monotone_physical_root_chart.py';s=importlib.util.spec_from_file_location('exact_old_e8_monotone_chart',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def wrap(a,b):return abs((a-b+math.pi)%math.tau-math.pi)
def normals(p,T):
    a=p[T];n=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);return n,np.linalg.norm(n,axis=1)
def root_metrics(v,T,grade,center,pairs,support_owner=None):
    n,ell=normals(v,T);bary=np.array([(i/4,j/4,1-(i+j)/4)for i in range(5)for j in range(5-i)],'f8');p=np.einsum('ij,tjk->tik',bary,v[T]);z=np.array([grade(*q[:2])for q in p.reshape(-1,3)]).reshape(p.shape[:2]);h=p[:,:,2]-z;rad=np.linalg.norm(p[:,:,:2]-center[:2],axis=2);area=np.abs(n[:,2])*.5;u=n/ell[:,None];adj=np.degrees(np.arccos(np.clip(np.sum(u[pairs[:,0]]*u[pairs[:,1]],axis=1),-1.,1.)))
    out=dict(negative_projected_count=int(np.count_nonzero(n[:,2]<=0)),visible_area_m2=float(np.sum(area*np.mean(h>.006,axis=1))),far_raised_area_m2=float(np.sum(area*np.mean((h>.02)&(rad>.82),axis=1))),visible_reach_m=float(np.max(rad[h>.006])),crest_m=float(np.max(h)),normal_adjacency_p90_deg=float(np.percentile(adj,90)),normal_adjacency_p99_deg=float(np.percentile(adj,99)))
    if support_owner is not None:
        g=np.asarray([support_owner(q[:2])[0]for q in p.reshape(-1,3)]).reshape(h.shape)
        region=(rad>.69)&(h>.006)
        def range_area(lo,hi):return float(np.sum(area*np.mean(region&(g>=lo)&(g<hi),axis=1)))
        out['actual_root_outer_raised_valley_area_m2']=range_area(0.,.30)
        out['actual_root_outer_raised_real_ridge_area_m2']=range_area(.65,1.000001)
        out['actual_root_outer_raised_supported_ridge_to_valley_ratio']=out['actual_root_outer_raised_real_ridge_area_m2']/max(1e-9,out['actual_root_outer_raised_valley_area_m2'])
    return out
def main(out):
    assert not out.exists();z=E.load();c=z['c'];q=c['c']['source'];B=c['c']['blueprint'];F0=c['root'][1].astype('f8');T0=c['root'][0].astype('f8');R0=c['root'][2].astype('f8');Q=np.asarray(B['rings'],object);S=np.asarray([r['s']for r in Q]);center=np.asarray([r['p']for r in Q]);V=np.asarray([r['v']for r in Q]);W=np.asarray([r['w']for r in Q]);U=np.asarray([r['u']for r in Q]);grade=c['c']['source']['terrain']['ground'];old=P.e7module();G=old.physical_root_field(q);grade=old.grade_fun(*grade)
    protect=np.zeros((336,64),bool);protected_old=[];protected_branch=[]
    # Exact prior old48 actual source strip envelope and moved free curl
    # region. Protect every nearby body triangle sector and adjacent
    # corner. No dependent earlier physical peeling seat may move.
    for i,r in enumerate(B['ribbons']):
        src=np.concatenate((np.asarray(r['full'],'f8'),c['c']['old_rind'][i].astype('f8')));idx=np.argmin(np.sum((src[:,None,:]-center[None,:,:])**2,axis=2),axis=1);d=src-center[idx];a=np.arctan2(np.sum(d*W[idx],axis=1),np.sum(d*V[idx],axis=1));s=S[idx]+np.sum(d*U[idx],axis=1)
        j=np.clip(np.searchsorted(S,s,'right')-1,3,334);k=np.floor((a%math.tau)*64/math.tau).astype(int)
        for dj in (-2,-1,0,1,2,3):
            for dk in (-3,-2,-1,0,1,2,3,4):protect[np.clip(j+dj,3,335),(k+dk)%64]=True
        if j.min()<17:protected_old.append(dict(old_sheet=i,source_host_ring_low=int(j.min()),source_host_ring_high=int(j.max())))
    # New same 120 exact real sheet native host corner IDs, not a rough
    # envelope. Every actual prior body support tuple stays exact.
    I=z['b']['I'];protect.flat[I.ravel()]=True
    # Real nonroot living branch proximal first two native source rings.
    # Protect source original branch sockets if any intersect this new
    # small lower-bole study, not an arbitrary source branch count.
    for k,r in q['branches'].items():
        i=int(k)
        if i in range(26,34):continue
        src=np.asarray(r['world'],'f8')[:2*r['sides']]
        if src[:,2].min()>1.1:continue
        idx=np.argmin(np.sum((src[:,None,:]-center[None,:,:])**2,axis=2),axis=1);d=src-center[idx];a=np.arctan2(np.sum(d*W[idx],axis=1),np.sum(d*V[idx],axis=1));j=np.clip(idx,3,335);k=np.floor((a%math.tau)*64/math.tau).astype(int)
        for dj in (-2,-1,0,1,2):
            for dk in (-4,-3,-2,-1,0,1,2,3,4):protect[np.clip(j+dj,3,335),(k+dk)%64]=True
        if j.min()<17:protected_branch.append(i)
    protect[17:]=True;protect[:3]=True
    # Exact known old footprint corner stays unchanged. A genuine smooth
    # axial/azimuth transition in neighboring unprotected vertices.
    small=protect[:22];tiled=np.concatenate((small,small,small),axis=1);d=distance_transform_edt(~tiled,sampling=(.050,.040))[:,64:128];fade=P.smooth(d/.076);fade[small]=0.
    Lo=np.asarray(B['root_new_loops'],'i4');base=np.asarray(B['report']['actual_integrated_root_plate']['shared_original_bole_vertex_indices'],'i4');outer=Lo[-1];ids=np.asarray(sorted(set(map(int,Lo[:-1].ravel()))),'i4');lookup={int(i):j for j,i in enumerate(ids)};T=np.asarray([p for f in B['faces']if len(f)==4 and any(v in lookup for v in f)for p in ((f[0],f[1],f[2]),(f[0],f[2],f[3]))],'i4');assert len(T)==2816
    es={}
    for i,f in enumerate(T):
        for j in range(3):e=tuple(sorted((int(f[j]),int(f[(j+1)%3]))));es.setdefault(e,[]).append(i)
    pairs0=[(k,v)for k,v in es.items()if len(v)==2];pairs=np.asarray([v for k,v in pairs0],'i4')
    prev_center=R0[base].mean(0);oldmetric=root_metrics(R0,T,grade,prev_center,pairs,G)
    # Existing actual radial flare excess around old lower bole. Compare
    # to own inherited upper natural irregular cross-section (not a
    # perfectly cylindrical new trunk). Only old unsupported excess is
    # reduced, never new artificial root bulges fabricated.
    rr=R0[:336*64].reshape(336,64,3);rxy=rr[:,:,:2]-center[:,None,:2];rad=np.linalg.norm(rxy,axis=2);ref=rad[20]/float(Q[20]['r']);nominal=np.array([float(x['r'])for x in Q])[:,None]*ref
    support=np.zeros((17,64));axis=np.zeros((17,64),'i4')
    for j in range(3,17):
        for k,v in enumerate(rr[j]):support[j,k],axis[j,k],_=G(v[:2])
    assert float(support[3:17].max())>.65 and float(support[3:17].min())<.3
    original_extra=np.maximum(rad[:17]-nominal[:17],0.);A=load_old_chart();variants=[];best=None
    for strength in (.70,.85,1.0):
        target=rad[:17].copy();axial=1.-P.smooth((S[:17]-.32)/(.80-.32));loss=original_extra*(1.-support**1.45)*fade[:17]*axial[:,None]*strength
        target[3:]-=loss[3:]
        # Existing anatomical circumference stays monotonically tapered
        # within each radial sector. Do not force a new radius lower
        # than its own adjacent upper radius.
        for j in range(16,2,-1):
            next0=rad[j+1] if j==16 else target[j+1]
            target[j]=np.where(protect[j],rad[j],np.minimum(rad[j],np.maximum(target[j],next0+.0007)))
        assert np.array_equal(target[protect[:17]],rad[:17][protect[:17]])
        vf=F0.copy();vr=R0.copy()
        for j in range(3,17):
            for k in range(64):
                if target[j,k]==rad[j,k]:continue
                i=j*64+k;xy=center[j,:2]+rxy[j,k]*(target[j,k]/rad[j,k]);vf[i,:2]=vr[i,:2]=xy
        # Root plate inner shared rim changes with actual living taper.
        # Every old true root distal endpoint and all prior physical sheet
        # support corners remain EXACT source data.
        vf=A.chart(vf,base,Lo);vr=A.chart(vr,base,Lo);root=vr.copy();ctr=vr[base].mean(0);r0=np.linalg.norm(vr[base,:2]-ctr[:2],axis=1);bh=np.asarray([p[2]-grade(*p[:2])for p in vr[base]])
        gmap={}
        for j,row in enumerate(Lo[:-1]):
            u=(j+1)/22.
            for k,i in enumerate(row):
                xy=vr[i,:2];soil=grade(*xy);dist=max(0.,float(np.linalg.norm(xy-ctr[:2])-r0[k]));g,id,top=G(xy);gmap[int(i)]=g
                tube=max(0.,top-soil)if top is not None else 0.;near=.015+.108*g
                bole=bh[k]*math.exp(-(dist/near)**1.22)
                rib=(.024+.065*min(1.,tube/.10))*g*g*math.exp(-dist/(.19+.18*g))*float(P.smooth((dist-.002)/.046))*(1-float(P.smooth((u-.77)/.23)))
                under=(.040+.035*(1-g))*float(P.smooth((dist-.010)/(.10+.16*g)))
                h=bole+rib-under
                if j==0:
                    frac=float(P.smooth(u/.09));h=bh[k]*(1-frac)+h*frac
                root[i,2]=soil+h
        n,ell=normals(root,T)
        if np.count_nonzero(n[:,2]<=1e-11):variants.append(dict(strength=strength,held='root chart projection'));continue
        xy=root[T,:2];m=np.stack([xy[:,1]-xy[:,0],xy[:,2]-xy[:,0]],axis=1);grad=np.linalg.inv(m)@np.array([[-1.,1.,0.],[-1.,0.,1.]])
        rr0=[];cc=[];vv=[];const=[];rowi=0
        for edge,(p0,p1)in pairs0:
            wt=math.sqrt(max(.0001,np.linalg.norm(root[edge[1],:2]-root[edge[0],:2]))/.025)
            for k in range(2):
                terms={}
                for sign,j in ((1.,p0),(-1.,p1)):
                    for n0,v in enumerate(T[j]):terms[int(v)]=terms.get(int(v),0.)+sign*float(grad[j,k,n0])*wt
                fixed=0.
                for v,w in terms.items():
                    if v in lookup:rr0.append(rowi);cc.append(lookup[v]);vv.append(w)
                    else:fixed+=w*root[v,2]
                const.append(-fixed);rowi+=1
        MAT=coo_matrix((vv,(rr0,cc)),shape=(rowi,len(ids))).tocsr();AT=MAT.T@MAT;rhs0=MAT.T@np.asarray(const);wt=np.asarray([.65+.85*gmap[int(i)]**2 for i in ids]);wmat=diags(wt**2);rhs=wt**2*root[ids,2]
        for lam in (5e-5,1e-4,2e-4,3e-4):
            v=vr.copy();v[ids,2]=spsolve(wmat+lam*AT,rhs+lam*rhs0);met=root_metrics(v,T,grade,ctr,pairs,G)
            # Body bark source real E8 thin remains exact. All old 120
            # physical host corners and old protected physical tissue
            # area still exact. Strong but not inflated root profile.
            newroot=np.asarray(v,'<f4').astype('f8');newfull=np.asarray(vf,'<f4').astype('f8');newthin=T0
            mask=np.asarray(sorted(set(range(len(R0)))-set(ids)-set(np.flatnonzero(~protect[:17].reshape(-1)) )),'i4')
            if not np.array_equal(newfull[mask],F0[mask])or not np.array_equal(newroot[mask],R0[mask]):raise AssertionError('unapproved native source position changed')
            assert np.array_equal(newfull[I],F0[I])and np.array_equal(newroot[I],R0[I])and np.array_equal(newroot[outer],R0[outer])
            # Same existing lower body topology, real surface normals and
            # taper, no doubled skin or sudden change. Note old 26 Hook
            # animation is still exact and later independently native.
            body=np.asarray([t for f in B['faces']if max(f)<22*64 and min(f)>=3*64 for t in ((f[0],f[1],f[2]),(f[0],f[2],f[3]))],'i4')
            n0,l0=normals(R0,body);n1,l1=normals(newroot,body);d0=np.sum(n0*n1,axis=1)/(l0*l1);assert l1.min()>1e-10 and d0.min()>.10
            loss2=rad[:17]-target;valid=(~protect[:17])&(np.arange(17)[:,None]>=3)&(original_extra>1e-4);lo=valid&(support<.30);hi=valid&(support>.65)
            valley=float(np.sum(loss2[lo])/np.sum(original_extra[lo]))if np.any(lo)else 0.;ridge=float(np.sum(loss2[hi])/np.sum(original_extra[hi]))if np.any(hi)else 0.
            bodychange=float(np.max(loss2));met.update(strength=strength,smooth_weight=lam,actual_unprotected_valley_flare_excess_reduction=valley,actual_real_root_supported_flare_excess_reduction=ridge,actual_max_radial_unsupported_bole_change_m=bodychange,actual_original_body_normal_min_dot=float(d0.min()))
            ok=met['negative_projected_count']==0 and .09<met['visible_area_m2']<oldmetric['visible_area_m2']*.95 and met['far_raised_area_m2']<oldmetric['far_raised_area_m2']*.90 and met['visible_reach_m']<oldmetric['visible_reach_m'] and met['crest_m']>.13 and met['normal_adjacency_p99_deg']<oldmetric['normal_adjacency_p99_deg']+7 and met['normal_adjacency_p90_deg']<oldmetric['normal_adjacency_p90_deg']+4 and valley>.12 and ridge<.17 and bodychange>.030 and met['actual_root_outer_raised_valley_area_m2']<oldmetric['actual_root_outer_raised_valley_area_m2']*.65 and met['actual_root_outer_raised_real_ridge_area_m2']>oldmetric['actual_root_outer_raised_real_ridge_area_m2']*.55
            variants.append(met)
            if ok and (best is None or met['visible_area_m2']<best[0]['visible_area_m2']):
                best=(met,newfull,newroot,target,mask)
    if best is None:
        out.mkdir(mode=0o700);p=out/'held-proof.json';p.write_text(json.dumps(dict(actual_candidate_ready=False,old=oldmetric,variants=variants,actual_old48_protected_lower_sheets=protected_old,actual_other_original_low_branch_socket_ids=protected_branch),sort_keys=True,indent=2)+'\n');print(P.disk(p),len(variants),oldmetric,variants[:2],flush=True);return
    met,newF,newR,target,mask=best;ctr=newR[base].mean(0);obs=[]
    for age in sorted(set([0.,.15,.4,.8,.85,1.,1.5,2.,2.8,4.4,6.2,13.2,27.5]+list(np.linspace(0.,27.5,56)))):
        x=np.clip(age/27.5,0.,1.);g=x*(.60+.40*x);r=float(P.smooth((age-.8)/3.6));v=T0+(newF-T0)*g+(newR-newF)*g*r
        n,ell=normals(v,T);assert n[:,2].min()>0 and ell.min()>1e-12
        tip=max(float(v[i,2]-grade(*v[i,:2]))for i in outer);assert tip<.006
        obs.append(dict(age_years=float(age),actual_2816_positive_top_projection=True,actual_root_tip_max_grade_m=tip))
    oldroot=q['terrain']['root_geo'];assert set(map(int,oldroot))==set(range(26,34))
    # All true real eight underlying root mesh payloads remain untouched;
    # new basal shared shoulder aligned to these actual paths. Original
    # lower root mouths remain inside living bole projection.
    root_mouth=[]
    for key,r0 in oldroot.items():
        w=np.asarray(r0['world'],'f8').reshape(r0['rings'],r0['sides'],3)
        first=w[0];dist=np.linalg.norm(first[:,:2]-ctr[:2],axis=1)
        assert float(dist.max())<float(np.min(target[3]))+.02
        root_mouth.append(dict(axis=int(key),actual_old_root_mouth_max_radius_m=float(dist.max()),actual_new_shared_bole_min_radius_m=float(np.min(target[3])),actual_old_root_geometry_source_unchanged=True))
    out.mkdir(mode=0o700);files=[]
    for nm,v in (('same-thin-root-source.f32',T0),('new-root-supported-lower-bole-full.f32',newF),('new-root-supported-bole-rootfull.f32',newR)):
        p=out/nm;p.write_bytes(v.astype('<f4').tobytes());files.append(dict(name=nm,bytes=p.stat().st_size,sha256=P.disk(p)))
    q0=dict(scope='E9 true root-supported cambial shoulder candidate from exact E8 actual lower-bole image and source. Same existing original eight root meshes and true source old/new sheet attachments and all source above lower 0.77m, same growth g and root extension clocks. Mature source actual unsupported flare valleys reduced. Native source/attachment and actual same-lens art proof remain pending.',source_actual_E8_native_sha256=E.MP,source_actual_E8_f261_contact_sha256=E.DATE,source_E8_actual_native_early_image_archive_sha256=E.ARCH,actual_source_candidate_ready=True,actual_old_E8_source_metrics=oldmetric,actual_new_root_source_metrics=met,actual_old48_lower_affected_source_protected=protected_old,actual_existing_nonroot_low_branch_protected_source_ids=protected_branch,actual_all_new120_host_triangle_indices_exact=True,actual_old_sheet_original_host_protected_points_count=int(np.count_nonzero(protect[:17])),actual_exact_original_root_mouths_inside_new_bole_projection=root_mouth,actual_same_all_eight_original_root_sources_untouched=True,actual_all_source_root_valleys_distinctly_lowered_and_true_root_ridges_retained=True,actual_source_all_age_root_pose_witnesses=obs,actual_other_old_native_source_vertices_exact_count=len(mask),actual_old_root_buried_outer_ring_exact_and_thin_all_source_unchanged=True,actual_native_or_artistic_acceptance=False,local_source_files=files)
    p=out/'source-proof.json';p.write_text(json.dumps(q0,sort_keys=True,indent=2)+'\n');print(P.disk(p),p.stat().st_size,met,flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
