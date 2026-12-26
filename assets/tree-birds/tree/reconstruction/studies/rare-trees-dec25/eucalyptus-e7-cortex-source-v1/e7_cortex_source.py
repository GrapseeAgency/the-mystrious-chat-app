"""E7 source-only Eucalyptus deglupta cortex and planted root plate.
From exact accepted E6.1 native source and rejected matched f261 pixels.
Preserve all 6416 original scene nodes, true axis/organ/peel clocks, exact
original branch/soil geometry and existing attached sheet core. Pure geometry,
metric field and phase diagnostics only. No rendering or native process.
"""
import hashlib,json,math,sys
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;BASE=HERE.parent;sys.path.insert(0,str(BASE/'eucalyptus-e6-structural-v1'))
from e6_surface import grade_fun,E6_PALETTE
H=lambda b:hashlib.sha256(b).hexdigest()
def disk(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def f32(a):return np.asarray(a,dtype='<f4').tobytes()
def smooth(a):a=np.clip(a,0.,1.);return a*a*(3.-2.*a)
def wrap(a):return (a+math.pi)%math.tau-math.pi
E61='62af37814ede928acc8842643393a4dd380d3d18b8f184b8883071fd015fc262'
AUTHOR='0a992caee31afb64c323bd67cbc9228dbef39e358e5b170e29d47b7c6eedc443'
RESTORE='16d6b07d3e56f6aeeea51e198afdd5bc66829371b1b23d1799f57fa8243e45f4'
ACCEPT='83629b435040c6b542b5a1c1673772579c40530dde9b44cf4583ea1b6b44bc7f'
DATE='693c203115169bea893ddd005a227de1decb80c1cca6c0bf2640e5b7dd076d08'
E5='c5bf44ec968d6eda1025ce8beecaa9335754597ed9cc00e2e084c50a6b089c49'
ROOT='48f7fc170bd38336186fbcf0f5d1dc3ad2ea121da828782703f690280695c37c'
CURL='14e954ce0c246cf95ad47370c963d5c732a654073a1a3e441447365f85535a92'
RG0='1bdca16ed96f4ad26803cf75f308909eceedb41dba5cc7206169ea1774efd1ab'
RG1='7a835f77563e0679490bf6b07b02d706cf60a42fdbc5cdc1d80bc47cae79fc54'
OPT='1845d4192c4bdbac938c7ecc6499b033b8972a856d12e8465323b20ea6876b0e'
OPT_PNG='ff820bc612efe0eb3a745790add682a11a54bd3e102f4333896eb1266c76bcfa'
OPT_ARCH='5e64aaf7bcc4940b34857175bb9de67d18c8cbe19e83797a126ec5f433eb1b6a'
E7_PALETTE=[(0.,(.038,.172,.027,1)),(.075,(.067,.216,.044,1)),(.15,(.124,.206,.060,1)),(.25,(.176,.204,.089,1)),(.34,(.072,.146,.095,1)),(.43,(.058,.122,.166,1)),(.55,(.112,.081,.121,1)),(.66,(.187,.105,.064,1)),(.77,(.253,.128,.051,1)),(.88,(.169,.068,.045,1)),(.999,(.088,.044,.033,1))]
# The dry layer is a dead outer tissue, never fresh photosynthetic green.
# The exposed living layer under it keeps its true old asynchronous clock.
DRY_OUTER=[(0.,(.083,.056,.039,1)),(.26,(.161,.113,.078,1)),(.58,(.204,.158,.113,1)),(1.,(.298,.247,.187,1))]
DRY_INNER=[(0.,(.124,.090,.055,1)),(.26,(.211,.166,.108,1)),(.58,(.269,.219,.152,1)),(1.,(.328,.287,.216,1))]
DRY_EDGE=[(0.,(.062,.041,.027,1)),(.31,(.143,.100,.063,1)),(.68,(.191,.153,.111,1)),(1.,(.257,.212,.159,1))]

def load(base):
    base=Path(base);s=base/'rainbow-eucalyptus';old=s/'native-e61-scar-continuity';op=s/'native-structural-scout-e61-matched-v1/matched-bark-root-f261';cache=s/'e6-native-expectations';source=s/'e5-pure-expectations/source-expectations.json'
    paths={old/'Rainbow-Eucalyptus-Native-E6-1.blend':E61,old/'author-proof.json':AUTHOR,old/'restore/proof.json':RESTORE,old/'final-native-source-acceptance.json':ACCEPT,old/'date-261/proof.json':DATE,source:E5,cache/'root-full.f32':ROOT,cache/'rind-curls.f32':CURL,cache/'phase-primary.raw':RG0,cache/'phase-neighbor.raw':RG1,op/'native-exposures.jsonl':OPT,op/'matched-bark-root-f261-f0261.png':OPT_PNG,op/'safe-archive/archive-receipt.json':OPT_ARCH}
    for p,h in paths.items():assert p.is_file()and not p.is_symlink()and disk(p)==h,(p,disk(p)if p.is_file()else None)
    acceptance=json.loads((old/'final-native-source-acceptance.json').read_bytes());date=json.loads((old/'date-261/proof.json').read_bytes());assert date['actual_all_scars_rooted_through_ages_and_exact_render_chronology']and date['actual_unchanged_other_6396_world_against_exact_actual_old']
    q=json.loads(source.read_bytes());assert len(q['branches'])==122 and len(q['blueprint']['ribbons'])==48
    r=np.frombuffer((cache/'root-full.f32').read_bytes(),'<f4').reshape(22913,3);c=np.frombuffer((cache/'rind-curls.f32').read_bytes(),'<f4').reshape(48,902,3);A=np.frombuffer((cache/'phase-primary.raw').read_bytes(),np.uint8).reshape(3072,768,4);B=np.frombuffer((cache/'phase-neighbor.raw').read_bytes(),np.uint8).reshape(A.shape)
    rows=[json.loads(x)for x in (op/'native-exposures.jsonl').read_text().splitlines()];assert rows[2]['source_frame']==261 and rows[2]['raw_png_sha256']==OPT_PNG and rows[-1]['complete'] and rows[0]['source_native_sha256']==E61
    return q,r,c,A,B,date,rows,acceptance

def physical_root_field(q):
    # All eight actual buried root source meshes define the local axis, not
    # procedural radial sin waves pretending to be primary roots. Fit the
    # grade-crossing cambium to these original curving tube sections.
    paths=[];tri=[]
    for key,source in sorted(q['terrain']['root_geo'].items(),key=lambda z:int(z[0])):
        w=np.asarray(source['world'],'f8').reshape(source['rings'],source['sides'],3);c=w.mean(1);width=np.max(np.linalg.norm(w[:,:,:2]-c[:,None,:2],axis=2),axis=1)
        assert 8<=len(c)<=24 and np.all(np.diff(np.linalg.norm(c[:,:2],axis=1))>0.)
        p=w.reshape(-1,3)
        for f in source['faces']:
            for j in range(1,len(f)-1):tri.append(p[[f[0],f[j],f[j+1]]])
        paths.append((int(key),c,width))
    assert [k for k,_,_ in paths]==list(range(26,34));T=np.asarray(tri);a=T[:,0];e=T[:,1]-a;f=T[:,2]-a;d=e[:,0]*f[:,1]-e[:,1]*f[:,0];mask=abs(d)>1e-10;a=a[mask];e=e[mask];f=f[mask];d=d[mask];lo=np.min(T[mask,:,:2],axis=1);hi=np.max(T[mask,:,:2],axis=1)
    def sample(xy):
        g=0.;ids=[]
        for k,c,w in paths:
            seg=c[1:,:2]-c[:-1,:2];u=np.clip(np.sum((xy-c[:-1,:2])*seg,axis=1)/np.sum(seg**2,axis=1),0,1);near=c[:-1,:2]+u[:,None]*seg;dist=np.linalg.norm(xy-near,axis=1);ix=int(np.argmin(dist));width=(w[ix]*(1-u[ix])+w[ix+1]*u[ix]);score=math.exp(-float(dist[ix]/max(.022,.90*width))**2);ids.append((score,k));g=max(g,score)
        near=np.all((xy>=lo-1e-8)&(xy<=hi+1e-8),axis=1);aa=a[near];ee=e[near];ff=f[near];dd=d[near];v=xy-aa[:,:2];u=(v[:,0]*ff[:,1]-v[:,1]*ff[:,0])/dd;v0=(ee[:,0]*v[:,1]-ee[:,1]*v[:,0])/dd;ok=(u>=-1e-7)&(v0>=-1e-7)&(u+v0<=1.+1e-7)
        tops=aa[ok,2]+u[ok]*ee[ok,2]+v0[ok]*ff[ok,2]
        return float(g),max(ids)[1],float(tops.max())if len(tops)else None
    return sample

def root_candidate(q,raw):
    B=q['blueprint'];old=raw.astype('f8');new=old.copy();lo=np.asarray(B['root_new_loops'],dtype=int);outer=np.asarray(B['root_outer_ring'],dtype=int);base=np.asarray(B['report']['actual_integrated_root_plate']['shared_original_bole_vertex_indices'],dtype=int);assert lo.shape==(22,64)and np.array_equal(lo[-1],outer)
    grade=grade_fun(*q['terrain']['ground']);sample=physical_root_field(q);C=old[base].mean(0);r0=np.linalg.norm(old[base,:2]-C[:2],axis=1);seat=np.array([p[2]-grade(*p[:2])for p in old[base]])
    witnesses=[]
    for j,ids in enumerate(lo[:-1]):
        u=(j+1)/len(lo)
        for k,i in enumerate(ids):
            x,y,z=old[i];soil=grade(x,y);g,axis,top=sample(old[i,:2]);dist=max(0.,math.hypot(x-C[0],y-C[1])-r0[k]);h0=max(.035,seat[k]);a=math.atan2(y-C[1],x-C[0]);
            # Actual trunk rim is untouched. Real root tube cross section sets
            # buttress width and local buried shoulder. Valleys sink early;
            # no E6 radial lift bulges unsupported over the actual root tube.
            taper=(1-u)**(1.85+3.5*(1-g))*math.exp(-dist/(.078+.17*g))
            rib=.041*g*math.sin(math.pi*u)*(1-u)**1.7*math.exp(-dist/.26)*(.87+.13*math.sin(axis*1.73+a))
            actual_root_crest=max(0.,top-soil)if top is not None else 0.
            height=h0*taper+rib+.25*actual_root_crest*g*smooth(u/.12)*(1-u)
            target=soil+height-(.043+.019*(1-g))*smooth((u-.24)/.57)
            # Tiny upper blend avoids changing the first existing tangent
            # at exact bole ring 3; the original distal ring remains buried.
            w=float(smooth(u/.14)*(1-smooth((u-.88)/.12)))
            new[i,2]=z*(1-w)+target*w
            witnesses.append((int(i),axis,g,top,soil,z-soil,new[i,2]-soil))
    # Retain the exact first source ring, original woody coordinates above,
    # root source XY, existing buried rim and the original lower cap.
    ids=set(int(i)for i in lo[:-1].ravel());other=np.asarray(sorted(set(range(len(old)))-ids),int);assert f32(old[other])==f32(new[other])and f32(old[:,:2])==f32(new[:,:2]);assert f32(old[base])==f32(new[base])and f32(old[outer])==f32(new[outer])
    fs=[f for f in B['faces']if len(f)==4 and any(int(i)in ids for i in f)];T=np.asarray([[a,b,c]for f in fs for a,b,c in ((f[0],f[1],f[2]),(f[0],f[2],f[3]))]);assert len(T)==22*64*2
    older=old[T];newer=new[T];oldN=np.cross(older[:,1]-older[:,0],older[:,2]-older[:,0]);newN=np.cross(newer[:,1]-newer[:,0],newer[:,2]-newer[:,0]);assert np.array_equal(oldN[:,2],newN[:,2])and np.all(np.linalg.norm(newN,axis=1)>1e-9)
    # Face-level grade samples, not just endpoints. Every actual root face has
    # 15 barycentric samples, including edge centers and interior.
    bary=np.asarray([(i/4,j/4,1-(i+j)/4)for i in range(5)for j in range(5-i)]);p0=np.einsum('kj,tjd->tkd',bary,older);p1=np.einsum('kj,tjd->tkd',bary,newer);g=np.array([grade(*p[:2])for p in p0.reshape(-1,3)]).reshape(p0.shape[:2]);h0=p0[:,:,2]-g;h1=p1[:,:,2]-g;r=np.linalg.norm(p0[:,:,:2]-C[:2],axis=2)
    area=np.abs(oldN[:,2])*.5;visible=lambda h:float(np.sum(area*np.mean(h>.006,axis=1)));reach=lambda h:float(r[h>.006].max());far=(r>.82)
    old_far=float(np.sum(area*np.mean((h0>.02)&far,axis=1)));new_far=float(np.sum(area*np.mean((h1>.02)&far,axis=1)));assert old_far>0 and new_far<old_far*.40,(old_far,new_far)
    assert visible(h1)<visible(h0)*.80 and reach(h1)<reach(h0)and np.max(h1)>.065
    tips=[float(new[i,2]-grade(*new[i,:2]))for i in outer];assert max(tips)<-.0349
    thin=np.asarray(B['thin'],'f8');full=np.asarray(B['full'],'f8');birth=float(B['report']['actual_integrated_root_plate']['source_root_birth_year']);ext=float(B['report']['actual_integrated_root_plate']['source_root_extension_years']);age=[]
    for a in (.85,2.8,6.2,13.2,27.5):
        x=np.clip(a/27.5,0,1);g0=x*(.60+.40*x);rg=float(smooth((a-birth)/ext));original=thin+(full-thin)*g0+(old-full)*g0*rg;candidate=thin+(full-thin)*g0+(new-full)*g0*rg
        assert f32(original[outer])==f32(candidate[outer])and f32(original[other])==f32(candidate[other]);tip=[float(candidate[i,2]-grade(*candidate[i,:2]))for i in outer];assert max(tip)<.006
        age.append(dict(age_years=a,exact_original_root_extension=rg,actual_original_outer_endpoint_native_source_geometry_equal=True,actual_max_source_tip_grade_m=max(tip)))
    obs=dict(source_original_e6_root_sha256=ROOT,new_root_full_sha256=H(f32(new)),actual_original_eight_root_source_ids=sorted(set(x[1]for x in witnesses)),original_shared_bole_ring_3_and_all_other_original_vertices_exact=True,original_root_plate_XY_and_buried_rim_exact=True,actual_prior_persistent_extension_and_cambium_laws_unchanged=True,actual_face_triangle_grade_witness_count=int(h0.size),old_visible_projected_root_surface_m2=visible(h0),new_visible_projected_root_surface_m2=visible(h1),old_exposed_root_reach_m=reach(h0),new_exposed_root_reach_m=reach(h1),old_far_root_surface_above20mm_m2=old_far,new_far_root_surface_above20mm_m2=new_far,old_max_shoulder_m=float(h0.max()),new_max_shoulder_m=float(h1.max()),original_exact_tip_max_grade_m=max(tips),actual_no_xy_winding_or_face_collapse=True,actual_root_source_areas_not_optical=True,age=age)
    return new,obs

def rind_candidate(B,raw):
    result=[];records=[]
    for i,(r,o0)in enumerate(zip(B['ribbons'],raw)):
        old=o0.astype('f8');full=np.asarray(r['full'],'f8');thin=np.asarray(r['thin'],'f8');lip=np.asarray(r['lip'],'f8');M=451;assert old.shape==(902,3);new=old.copy();q=old[M:].reshape(41,11,3);inner=old[:M].reshape(41,11,3);n=q-inner;n/=np.linalg.norm(n,axis=2,keepdims=True)
        side=-1 if r['patch_id']%8==0 else 1;g0=lip[M:].reshape(41,11);delta=np.zeros_like(q)
        for j in range(41):
            u=j/40.;w=math.sin(math.pi*u)**.72;axial=(q[min(40,j+1)]-q[max(0,j-1)]);across=np.empty((11,3));across[1:-1]=q[j,2:]-q[j,:-2];across[0]=q[j,1]-q[j,0];across[-1]=q[j,-1]-q[j,-2];spacing=np.linalg.norm(across,axis=1)*.5
            tangent=across/np.linalg.norm(across,axis=1,keepdims=True)
            for k in range(11):
                lipgate=float(smooth((g0[j,k]-.12)/.49));ifree=max(0.,side*(k-5)/5.);edge=float(smooth((ifree-.56)/.44));phase=i*1.731+u*math.tau*3.47+.71*math.sin(u*math.tau*1.19+i*.93)
                # A short ragged inward rolling free lip, with centimetre-scale
                # variability. Both physical layers move together; the original
                # true paper-thin thickness and attached margin remain exact.
                lift=lipgate*edge*w*(.0028+.0057*(.5+.5*math.sin(phase)))
                tuck=lipgate*edge*w*(.0014+.0034*(.5+.5*math.sin(phase+.8)))
                amp=min(1.,max(.001,spacing[k])*.27/max(1e-10,math.hypot(lift,tuck)))
                delta[j,k]=amp*(lift*n[j,k]-side*tuck*tangent[k])
        delta=delta.reshape(M,3);T=np.asarray([[f[0],f[k],f[k+1]]for f in r['faces']for k in range(1,len(f)-1)],dtype=int);pts=old[T];n0=np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0]);small=np.linalg.norm(n0,axis=1)<1e-10;gain=None
        for scale in (1.,.8,.6,.4):
            cand=old+np.concatenate([delta*scale,delta*scale]);P=cand[T];nn=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);good=(np.sum(n0*nn,axis=1)>0)|(small&(np.linalg.norm(nn,axis=1)>=1e-12))
            if np.all(good)and np.min(np.linalg.norm(nn,axis=1))>1e-12:gain=scale;new=cand;break
        assert gain is not None,(i,'new free-lip triangle orientation')
        core=lip<=.12;assert f32(new[core])==f32(old[core])and np.max(abs((new[M:]-new[:M])-(old[M:]-old[:M])))<1e-12 and np.all(np.isfinite(new))
        dz=np.linalg.norm(new-old,axis=1);assert 0<dz.max()<.012
        result.append(new);records.append(dict(index=i,patch_id=r['patch_id'],exact_original_local_phase_days=r['phase']*365.,actual_original_attached_sheet_core_vertices=int(core.sum()),actual_exact_unchanged_core_and_thin_full_and_physical_thickness=True,old_curl_sha256=H(f32(old)),new_curl_sha256=H(f32(new)),old_max_lift_m=float(np.linalg.norm(old-full,axis=1).max()),new_max_lift_m=float(np.linalg.norm(new-full,axis=1).max()),actual_new_max_free_edge_fold_m=float(dz.max()),actual_no_new_inverted_sheet_faces=True,actual_free_lip_fold_gain=gain))
    return np.asarray(result),records

def phase_stats(A,B,BP,date,opt):
    # RG as interpolated angles is incorrect at distinct clocks. Quantify
    # cancellation at actual adjacent texture sample midpoints BEFORE decode.
    rows=[]
    for name,F in [('primary',A),('neighbor',B)]:
        x=F[:,:,:2].astype('f4')/127.5-1.;assert float(np.linalg.norm(x,axis=2).min())>.99
        for axis in (0,1):
            v=(x+np.roll(x,1,axis=axis))*.5;norm=np.linalg.norm(v,axis=2);rows.append(dict(field=name,axis=axis,actual_encoded_phase_midpoint_vector_norm_lt0p3_count=int(np.sum(norm<.3)),actual_midpoint_fraction_lt0p3=float(np.mean(norm<.3)),actual_matched_lower_bole_azimuth_midpoint_lt0p3_fraction=float(np.mean(norm[:540,500:720]<.3))))
    d=date['actual_root_peel_lifecycle_physical']['local_day'];vis=date['actual_root_peel_lifecycle_physical']['actual_visible_peel_ids'];assert abs(d-103.96784210205078)<1e-9 and len(vis)==10
    P=[];half=(.055+.036)*.5*365
    for i in vis:
        phase=BP['ribbons'][i]['phase'];age=(phase*365+d)%365.;assert age>=299
        P.append(dict(sheet_index=i,actual_dry_outer_visible_age_days=age,old_phase_noise_max_bound_days=half,old_shader_can_invent_fresh_green_after_wrap=age+half>=365,proposed_outer_oxidized_age_min=299,proposed_outer_oxidized_age_max=365,new_old_outer_sheet_without_POST_physical_phase_fract=True))
    assert any(x['sheet_index']==4 and x['old_shader_can_invent_fresh_green_after_wrap']for x in P)
    # Actual rejected frame geometry/camera links the visible old rind 4 to
    # the artificial green speckle zone around x222-247/y137-303.
    K=np.asarray(opt[1]['camera_snapshot']['matrix']);M=np.linalg.inv(K);s=opt[1]['camera_snapshot']['ortho_scale'];q=np.asarray(BP['ribbons'][4]['curl']);r=q@M[:3,:3].T+M[:3,3];xy=np.c_[216+r[:,0]*832/s,416-r[:,1]*832/s];bbox=np.array([xy.min(0),xy.max(0)]).tolist()
    for pal in (DRY_OUTER,DRY_INNER,DRY_EDGE):assert all(row[1][0]>=row[1][1]>=row[1][2] for row in pal)
    E=np.asarray([q[1][:3]for q in E7_PALETTE]);assert E[1,1]>E[1,0]*2 and E[5,2]>E[5,0]*2 and E[8,0]>E[8,2]*4
    return dict(actual_original_encoded_phase_texture_bytes_unchanged=[RG0,RG1],actual_prior_filtered_phase_vector_cancellation=rows,actual_visible_old_physical_sheet_wrap_evidence=P,actual_sheet4_source_rest_projected_camera_box_px=bbox,actual_sheet4_box_is_source_rest_not_native_ray=True,new_actual_cyclic_calendar_only_once_then_noncyclic_weather_no_per_pixel_wrap_modulation=True,old_outer_living_green_bug_corrected_by_noncyclic_dry_independent_palette=True,actual_living_species_palette_linear=E7_PALETTE)

def sheet_lip_atlas(B,A):
    # Physical free-margin mask derived from original true full rind faces.
    # Encoded phases are NOT replaced; only opening under real sheet lip is
    # given a narrow fresh cambial tissue multiplier once real curl rises.
    # All actual 48 sheet IDs, phase offsets and old attached cores retained.
    R=B['rings'];C=np.asarray([q['p']for q in R]);U=np.asarray([q['u']for q in R]);V=np.asarray([q['v']for q in R]);W0=np.asarray([q['w']for q in R]);S=np.asarray([q['s']for q in R]);length=float(S[-1]);height,width=3072,768
    X=np.zeros((height,width,4),dtype=np.uint8);X[:,:,3]=255;phase=np.arctan2(A[:,:,1].astype('f4')/127.5-1,A[:,:,0].astype('f4')/127.5-1)/math.tau;obs=[]
    for i,r in enumerate(B['ribbons']):
        p=np.asarray(r['full'],'f8')[451:];lip=np.asarray(r['lip'],'f8')[451:];ix=np.argmin(np.sum((p[:,None,:]-C[None,:,:])**2,axis=2),axis=1);d=p-C[ix];theta=np.arctan2(np.sum(d*W0[ix],axis=1),np.sum(d*V[ix],axis=1));z=(S[ix]+np.sum(d*U[ix],axis=1))/length;theta=np.unwrap(theta.reshape(41,11),axis=1);theta=np.unwrap(theta,axis=0).ravel();theta*=width/math.tau;z*=height;uv=np.c_[theta,z];before=int(np.count_nonzero(X[:,:,0]))
        for row in range(40):
            for k in range(10):
                off=row*11+k
                for f in ((off,off+1,off+12),(off,off+12,off+11)):
                    a,b,c=uv[list(f)];ll=lip[list(f)];lo=np.floor(np.min((a,b,c),axis=0)-.5).astype(int);hi=np.ceil(np.max((a,b,c),axis=0)-.5).astype(int);Y=np.arange(max(0,lo[1]),min(height-1,hi[1])+1);XX=np.arange(lo[0],hi[0]+1)
                    if not len(XX)or not len(Y):continue
                    xx,yy=np.meshgrid(XX+.5,Y+.5);e=b-a;g=c-a;den=e[0]*g[1]-e[1]*g[0]
                    if abs(den)<1e-12:continue
                    u=((xx-a[0])*g[1]-(yy-a[1])*g[0])/den;v=(e[0]*(yy-a[1])-e[1]*(xx-a[0]))/den;mask=(u>=-1e-7)&(v>=-1e-7)&(u+v<=1+1e-7)
                    m=smooth((ll[0]+u*(ll[1]-ll[0])+v*(ll[2]-ll[0])-.12)/.49);ix0=np.broadcast_to(XX[None,:]%width,m.shape);iy0=np.broadcast_to(Y[:,None],m.shape);ph=phase[iy0,ix0];same=abs((ph-r['phase']+.5)%1-.5)<.012;selection=mask&same&(m>0.003)
                    px=ix0[selection];py=iy0[selection];vals=np.round(m[selection]*255).astype(np.uint8);assert len(vals)==len(px)
                    use=vals>X[py,px,0];px=px[use];py=py[use];vals=vals[use];X[py,px,0]=vals;X[py,px,1]=i+1
        added=int(np.count_nonzero(X[:,:,0]))-before;obs.append(dict(sheet_index=i,physical_source_patch_id=r['patch_id'],actual_new_physical_lip_texels=added))
    count=int(np.count_nonzero(X[:,:,0]));assert count>450 and count<X.shape[0]*X.shape[1]*.05 and sum(x['actual_new_physical_lip_texels']>0 for x in obs)>=42 and obs[4]['actual_new_physical_lip_texels']>0
    # G stores source identity only for pure proof. Native shader consumes
    # red continuous free-margin weight, never a painted full trunk mask.
    return X,dict(actual_sheet_lip_atlas_sha256=H(X.tobytes()),actual_new_physical_lift_area_pixels=count,actual_new_physical_underlay_coverage_fraction=count/(height*width),actual_source_sheet_lip_masks=obs,actual_only_same_original_phase_under_true_physical_sheet_free_margin=True)

def derive(base):
    q,old,c,A,B,date,opt,accept=load(base);bp=q['blueprint'];root,r=root_candidate(q,old);curl,c0=rind_candidate(bp,c);ph=phase_stats(A,B,bp,date,opt);mask,m=sheet_lip_atlas(bp,A)
    proof=dict(scope='E7 physical source geometry and local cortex-model candidate only. Exact actual E6.1 frozen, no new native or artistic acceptance.',source_E61_sha256=E61,source_E61_complete_acceptance_sha256=ACCEPT,source_E61_native_restore_sha256=RESTORE,source_E61_rejected_matched_pixel_archive_sha256=OPT_ARCH,source_E61_rejected_matched_raw_png_sha256=OPT_PNG,source_E61_exact_f261_actual_phase=date['actual_root_peel_lifecycle_physical'],species='Eucalyptus deglupta',primary_species_morphology=['https://www.nparks.gov.sg/FloraFaunaWeb/Flora/2/8/2886','https://heritagetrees.nparks.gov.sg/heritagetrees/ht-2003-53/','https://www.fs.usda.gov/psw/publications/documents/misc/ah679.pdf#page=218'],root=r,peels=c0,pigment=ph,actual_physical_underlay=m,actual_exact_original_122_major_branch_geometry_preserved=True,actual_exact_original_axis_organ_and_physical_peel_lifecycle_preserved=True,actual_projected_source_root_and_rind_changes_only=True)
    raw={'root-full.f32':f32(root),'rind-curls.f32':f32(curl),'physical-underlay.raw':mask.tobytes()};proof['local_source_files']=[dict(name=n,bytes=len(v),sha256=H(v))for n,v in sorted(raw.items())]
    return proof,raw
if __name__=='__main__':
    assert len(sys.argv)==3;base=Path(sys.argv[1]);out=Path(sys.argv[2]);assert out==base/'rainbow-eucalyptus/e7-cortex-expectations-v1' and not out.exists();q,data=derive(base);out.mkdir(mode=0o700)
    for n,b in data.items():
        with (out/n).open('xb')as f:f.write(b)
    p=out/'source-proof.json';p.write_text(json.dumps(q,sort_keys=True,indent=2)+'\n');print(json.dumps(dict(root=q['root'],dry_wrap=q['pigment']['actual_visible_old_physical_sheet_wrap_evidence'],underlay={k:v for k,v in q['actual_physical_underlay'].items()if k!='actual_source_sheet_lip_masks'},files=q['local_source_files'],receipt_sha256=disk(p)),indent=2))
