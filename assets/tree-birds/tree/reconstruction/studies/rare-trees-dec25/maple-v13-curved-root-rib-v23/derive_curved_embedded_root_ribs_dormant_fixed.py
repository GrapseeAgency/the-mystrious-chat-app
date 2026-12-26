"""Distinct Japanese Maple V13.2 true widened cambial shoulders tapering into
several curved rounded ribs, from actual V11 matched macro source and native
stored topology. Original leaves, branch donors, shared rim, outer buried
root ring and soil remain exactly; no camera hiding or root cap additions.
Uses actual terrain, actual closed root underside fan, full 366-frame source
linear action geometry checks. No native or art acceptance.
"""
import sys,json,hashlib,math,importlib.util
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;BASE=HERE.parent
V13='1677196080c3dfd882de6ca603aac125259ac2de94f9e886db9d6d2ab952671d';M13='a6f850026bcdc88c6649f2aabee880f52ecc82a11012d355848c071a5b5aa54b';C13='91198db90512f1a50f231cbb4ba3cca7c60a19d5f4261595a6e74d71deb63ff0'
V11='e80fac8c82ca68e5a26c05452dd0ce3ab4ff1e6881b419b1c66c23a8264deb54';P11='33a004036924bdab8d4412461e29b8b343d0976b48c742fad0dd52f8f750daf0'
def disk(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def H(b):return hashlib.sha256(b).hexdigest()
def f32(x):return np.asarray(x,'<f4')
def smooth(a):x=np.clip(a,0.,1.);return x*x*(3.-2.*x)
def wrap(x):return (x+math.pi)%(2*math.pi)-math.pi
def load(n,p,h=None):
    if h:assert disk(p)==h
    s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m

def floor_fan(p,outer,bottom):
    # actual existing closed underside of the original root base: fan
    # triangles from the fixed (original preserved) bottom to outer ring.
    x=np.asarray(p,'f8');shape=x.shape[:-1];xy=x.reshape(-1,x.shape[-1])[:,:2]-bottom[:2];a=outer[:,:2]-bottom[:2];b=np.roll(a,-1,axis=0);det=a[:,0]*b[:,1]-a[:,1]*b[:,0]
    assert np.all(abs(det)>1e-16)
    u=(xy[:,0,None]*b[None,:,1]-xy[:,1,None]*b[None,:,0])/det[None,:];v=(a[None,:,0]*xy[:,1,None]-a[None,:,1]*xy[:,0,None])/det[None,:];ok=(u>=-1e-7)&(v>=-1e-7)&(u+v<=1.+1e-7)
    has=ok.any(1);z=np.full(len(xy),np.nan);k=np.argmax(ok,axis=1);i=np.flatnonzero(has);j=k[i];z[i]=bottom[2]+u[i,j]*(outer[j,2]-bottom[2])+v[i,j]*(outer[(j+1)%len(outer),2]-bottom[2])
    return z.reshape(shape),has.reshape(shape)

def radial_intersection(theta,polygon,center):
    p=np.asarray(polygon[:,:2]-center,'f8');q=np.roll(p,-1,axis=0);e=q-p;u=np.stack([np.cos(theta),np.sin(theta)],1)
    det=u[:,0,None]*e[None,:,1]-u[:,1,None]*e[None,:,0];good=abs(det)>1e-15
    n=p[:,0]*e[:,1]-p[:,1]*e[:,0];t=np.divide(n[None,:],det,out=np.full(det.shape,np.inf),where=good)
    n2=p[None,:,0]*u[:,None,1]-p[None,:,1]*u[:,None,0];w=np.divide(n2,det,out=np.full(det.shape,np.inf),where=good)
    k=good&(t>0)&(w>=-1e-8)&(w<=1+1e-8);R=np.min(np.where(k,t,np.inf),axis=1);assert np.isfinite(R).all();return R
def underside_depth_curve(c,V):
    r=c['P']['root'];names=list(c['poses']);keys=np.asarray([1 if n=='Basis'else int(n.split()[-1])for n in names]);required=[]
    for f in range(1,367):
        j=min(len(keys)-2,max(0,int(np.searchsorted(keys,f,'right')-1)));u=(f-keys[j])/(keys[j+1]-keys[j]);v=V[j]*(1-u)+V[j+1]*u;R=c['skin'].rad(v[r['base']])
        if R<1e-12:required.append(0.);continue
        z,ok=floor_fan(v[r['base']],v[r['loops'][-1]],v[r['bottom']]);assert np.all(ok)
        required.append(max(0.,float(np.max(z-v[r['base'],2]))+R*.035))
    req=np.asarray(required,'f8');l=req[keys-1].copy();assert l[0]==0.
    # Deterministically compute a safe piecewise linear birth-depth envelope
    # using the *actual* original source action, no extra animation keys.
    for j in range(len(keys)-1):
        for f in range(keys[j],keys[j+1]+1):
            u=(f-keys[j])/(keys[j+1]-keys[j]);need=req[f-1]-((1-u)*l[j]+u*l[j+1])
            if need>1e-12:
                if j==0:assert u>0.;l[j+1]+=need/u
                else:l[j]+=need;l[j+1]+=need
    assert np.all(np.interp(np.arange(1,367),keys,l)>=req-1e-10)and l[-1]==0. and max(l)<.004
    return l,req
def reshape_root(c,V,frame,prior,lowering,alpha=.36):
    r=c['P']['root'];g=c['grade'];skin=c['skin'];rootbase=V[r['base']];C=rootbase.mean(0);R=skin.rad(rootbase);grown=float(skin.smooth((frame-26)/322.));out=V.copy();outer=V[r['loops'][-1]];bottom=V[r['bottom']]
    if R<1e-8:return f32(V)
    bs=np.asarray([skin.at_weights(V,skin.interp_weights(r['base'],64,k))for k in range(64)])
    # Actual early original shared cambium sat 2.123mm beneath the old
    # generated underside at f20,1.017mm at f40. Shift ONLY generated
    # underground outer ring and bottom downward by measured minimum
    # required safe chronological envelope; original 51512 source donors
    # and all outer XY/mature buried endpoints remain unchanged.
    outer=outer.copy();bottom=bottom.copy();outer[:,2]-=lowering;bottom[2]-=lowering
    out[r['loops'][-1]]=outer;out[r['bottom']]=bottom
    center=bottom[:2];bsrel=bs[:,:2]-center;theta_base=np.arctan2(bsrel[:,1],bsrel[:,0]);oldrb=np.linalg.norm(bsrel,axis=1);oldre=radial_intersection(theta_base,outer,center)
    ratio=float(np.min((oldre-oldrb)/oldrb));assert ratio>0
    # Exact homothetic first ring respects coarse 8->fine64 zipper topology;
    # the actual old top source had134 inverted projected faces mature.
    # This construction gives a provably outward-shared first collar.
    first=center+bsrel*(1+.45*ratio)

    # Source forensic: original actual f64 interior42 outside the underside
    # fan and mature f366 interior102 outside; original fixed base rim is
    # completely inside every sampled outer fan. Reparameterize the entire
    # connected interior annulus between the EXACT two boundary polygons,
    # not simply clamp a pre-existing self-overlapping radial tab.
    center=bottom[:2];theta0=np.arctan2(bs[:,1]-center[1],bs[:,0]-center[0]);theta1=np.arctan2(outer[:,1]-center[1],outer[:,0]-center[0]);h0=bs[:,2]-g(bs);hmax=float(np.max(h0))
    for j,loop in enumerate(r['loops'][:-1]):
        u=(j+1)/r['rows'];p=V[loop];theta=theta0+u*wrap(theta1-theta0);ph=[];bend=[]
        for i,(a,length) in enumerate(r['directions']):
            a0=a+.07*math.sin(2.7*u+i*1.63)*u;ww=.29+.055*(.5+.5*math.sin(i*2.19));ph.append(np.exp(-(wrap(theta-a0)/ww)**2));bend.append(.11*math.sin(i*1.91+.37)+.058*math.sin(i*2.71+u*2.8))
        ph=np.asarray(ph);ridge=np.max(ph,axis=0);rot=np.einsum('ij,i->j',ph,np.asarray(bend))/np.maximum(.55,ph.sum(0));newtheta=theta+grown*math.sin(math.pi*u)**2*rot
        # Exact actual radial intersections with both prior polygons avoid
        # self-crossing shallow tabs. Angular samples maintain original order;
        # every interior radius is genuinely between its exact two boundaries.
        Rb=radial_intersection(newtheta,rootbase,center);Re=radial_intersection(newtheta,outer,center)
        assert np.all(Re>Rb+1e-12)
        exponent=1.25-.31*ridge;progress=u**exponent;radius=Rb+(Re-Rb)*progress
        desired=center+radius[:,None]*np.stack([np.cos(newtheta),np.sin(newtheta)],1)
        tt=j/(r['rows']-1);safe=first*(1-tt)+outer[:,:2]*tt
        wxy=alpha*float(smooth(j/3.))*(1-float(smooth((j-r['rows']+4)/4.)))
        newxy=safe*(1-wxy)+desired*wxy
        trial=np.c_[newxy,p[:,2]];f0,ok=floor_fan(trial,outer,bottom);assert np.all(ok)
        rad=np.linalg.norm(newxy-C[:2],axis=1);th=np.arctan2(newxy[:,1]-C[1],newxy[:,0]-C[0]);soil=g(trial);valley=h0*(1-smooth(u/.24))-.095*R*smooth(u/.24);vals=[]
        for i,(a,length) in enumerate(r['directions']):
            # Rounded cross-section with zero edge slope, physical width
            # tapering from proximal root shoulder and curved true root axis.
            ac=a+.07*math.sin(2.7*u+i*1.63)*u+grown*math.sin(math.pi*u)**2*bend[i]
            side=rad*wrap(th-ac);width=R*(.32-.13*u)*(.82+.18*length/.045)*(.89+.22*(.5+.5*math.sin(i*2.27)))
            shape=np.maximum(0.,1.-(side/width)**2)**1.45
            reach=.50+.12*length/.045
            crest=max(.001,hmax)*(.87+.13*length/.045)*(1-smooth(u/reach))+.041*R*grown*math.sin(math.pi*u)*(1-u)**1.65-.048*R*smooth(u/reach)
            vals.append(valley+(np.maximum(valley,crest)-valley)*shape)
        target_z=soil+np.max(vals,axis=0);blend_z=.86*grown*float(smooth(u/.16))*(1-float(smooth((u-.76)/.24)))
        # Actual biological root shoulder remains prominent; never let an
        # interpolated triangle settle under the exact shared underside fan.
        prior_grade_relative=prior[loop,2]-g(prior[loop]);z0=(soil+prior_grade_relative)*(1-blend_z)+target_z*blend_z;margin=np.minimum(.0014,np.maximum(0.,R*.07*(1-u)))
        z=np.maximum(z0,f0+margin)
        out[loop]=np.c_[newxy,z]
    assert np.isfinite(out).all() and f32(out[:51512]).tobytes()==f32(V[:51512]).tobytes()and f32(out[r['loops'][-1],:2]).tobytes()==f32(V[r['loops'][-1],:2]).tobytes()and f32(out[r['bottom'],:2]).tobytes()==f32(V[r['bottom'],:2]).tobytes() and (lowering>0 or (f32(out[r['loops'][-1]]).tobytes()==f32(V[r['loops'][-1]]).tobytes() and f32(out[r['bottom']]).tobytes()==f32(V[r['bottom']]).tobytes()))
    allowed={k for row in r['loops']for k in row}|{r['bottom']};assert set(np.flatnonzero(np.any(out!=V,axis=1)))<=allowed
    return f32(out)

def root_tri(c):
    r=c['P']['root'];ids=set(sum(r['loops'],[]));base=set(r['base']);return np.asarray([(f[0],f[k],f[k+1])for f in c['F']if set(f)<=ids|base and set(f)&ids for k in range(1,len(f)-1)],'i4')
def interp_frames(c,V,Q):
    names=list(c['poses']);keys=np.asarray([1 if n=='Basis'else int(n.split()[-1])for n in names]);f= root_tri(c);r=c['P']['root'];Bary=np.asarray([(a/3,b/3,1-(a+b)/3)for a in range(4)for b in range(4-a)],'f8')
    # Inter-frame checks on actual original source linear growth clock.
    # Closed underside fan is strictly checked for every real root triangle
    # sampled interior, not just every ring point.
    report=[];folds=collapse=outside=underside=projected_bad=old_negative=0.;tests=0;min_area=1e100;max_old_sub=0.;max_new_sub=0.
    for frame in range(1,367):
        k=min(len(keys)-2,max(0,int(np.searchsorted(keys,frame,'right')-1)));u=(frame-keys[k])/(keys[k+1]-keys[k]);old=V[k]*(1-u)+V[k+1]*u;new=Q[k]*(1-u)+Q[k+1]*u
        if frame==1:
            t0=new[f];assert float(np.max(np.linalg.norm(np.cross(t0[:,1]-t0[:,0],t0[:,2]-t0[:,0]),axis=1)))<1e-14
            continue
        if np.array_equal(old,new):continue
        oo=old[f];nn=new[f];O=np.cross(oo[:,1]-oo[:,0],oo[:,2]-oo[:,0]);N=np.cross(nn[:,1]-nn[:,0],nn[:,2]-nn[:,0]);A=np.linalg.norm(O,axis=1);L=np.linalg.norm(N,axis=1);valid=A>1e-11
        nfold=int(np.sum((np.einsum('ij,ij->i',O,N)<0)&valid));ncollapse=int(np.sum((L<1e-13)&valid));folds+=nfold;collapse+=ncollapse;bad=int(np.sum((N[:,2]<=1e-16)&(L>1e-13)));obad=int(np.sum((O[:,2]<0)&valid));projected_bad+=bad;old_negative+=obad
        tests+=int(np.sum(valid));min_area=min(min_area,float(np.min(L[valid],initial=1e100))*.5)
        pts=np.einsum('nc,tcd->tnd',Bary,nn);floor,ok=floor_fan(pts,new[r['loops'][-1]],new[r['bottom']]);height=pts[:,:,2]-floor;outn=int(np.sum(~ok));under=int(np.sum(ok&(height<-2.e-6)));outside+=outn;underside+=under;max_new_sub=max(max_new_sub,float(max(0.,-np.min(height[ok],initial=0.))))
        op=np.einsum('nc,tcd->tnd',Bary,oo);of,ok0=floor_fan(op,old[r['loops'][-1]],old[r['bottom']]);max_old_sub=max(max_old_sub,float(max(0.,-np.min((op[:,:,2]-of)[ok0],initial=0.))))
        report.append(dict(frame=frame,actual_prior_old_negative_top_projection_count=obad,actual_new_nonpositive_top_projection_count=bad,nontrivial_normal_rotation_relative_old=nfold,nontrivial_new_collapsed_faces=ncollapse,actual_new_above_closed_inner_floor_violations=under,actual_new_source_outside_original_exact_underground_outer_fan=outn))
    return dict(actual_nontrivial_source_root_triangle_witness_count=tests,actual_old_relative_normal_rotation_count=folds,actual_old_negative_projected_top_triangles=old_negative,actual_new_nonpositive_projected_top_triangles=projected_bad,actual_nontrivial_new_collapse_count=collapse,actual_all_sampled_root_points_outside_fixed_underground_outer_fan=outside,actual_all_sampled_root_points_below_closed_original_floor=underside,actual_max_old_inside_floor_penetration_m=max_old_sub,actual_max_new_inside_floor_penetration_m=max_new_sub,actual_min_nontrivial_new_triangle_area_m2=min_area,actual_all_linear_growth_source_frame_rows=report)

def main(out):
    assert not out.exists()
    d=BASE/'japanese-maple/v13-root-rib-study-finite-expectations';p=d/'source-proof.json';assert disk(p)==V13;prior=json.loads(p.read_bytes());assert prior['source_V11_sha256']==V11 and prior['actual_same_existing_source_53505_vertices_49971_faces'];bp=d/prior['local_source_cache']['name'];assert disk(bp)==prior['local_source_cache']['sha256']==C13
    M=load('exact_v13_root_authority',BASE/'maple-v13-root-rib-study-v1/maple_v13_root_rib_source_finite.py',M13);c=M.read_source(BASE);V=np.asarray(list(c['poses'].values()),'f8');old13=np.fromfile(bp,'<f4').reshape(15,53505,3).astype('f8');assert f32(V[:,:51512]).tobytes()==f32(old13[:,:51512]).tobytes()
    # Actual original dormant generated outer Z+.023 and bottom+.019
    # although XY all coincident with real original base at Z0. This is
    # the actual 21.87mm spurious f2 underside interpolation, not a root
    # dimension. Collapse only generated dormant root to its genuine
    # existing base at f1. Original 51512/source leaf and branch unchanged.
    rr=c['P']['root'];Vfix=V.copy();b0=V[0,rr['base']];center=b0.mean(0)
    assert np.max(np.linalg.norm(b0-center,axis=1))<1e-12 and abs(center[2])<1e-12 and np.max(np.linalg.norm(V[0,rr['loops'][-1],:2]-center[:2],axis=1))<1e-12
    assert abs(float(V[0,rr['loops'][-1][0],2])-.023)<1e-7 and abs(float(V[0,rr['bottom'],2])-.019)<1e-7
    ids=sum(rr['loops'],[])+[rr['bottom']];Vfix[0,ids]=center
    assert f32(Vfix[0,:51512]).tobytes()==f32(V[0,:51512]).tobytes()
    names=list(c['poses']);depth,required=underside_depth_curve(c,Vfix);Q=[];tri=root_tri(c)

    # Actual annulus boundary-safe geometry, not arbitrary projected crop:
    # retain the greatest one common curve amplitude that preserves positive
    # projected top triangles at EVERY real stored key (all source poses).
    chosen=None
    for alpha in (.36,.24,.12,0.):
        trial=[];bad=0
        for i,(name,v)in enumerate(zip(names,Vfix)):
            f=1 if name=='Basis'else int(name.split()[-1]);n=reshape_root(c,v,f,old13[i],float(depth[i]),alpha);trial.append(n)
            t=n[tri].astype('f8');normal=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);area=np.linalg.norm(normal,axis=1);bad+=int(np.sum((normal[:,2]<=1e-16)&(area>1e-13)))
        print('actual root shared curve amplitude',alpha,'bad projected source faces',bad,flush=True)
        if bad==0:chosen=alpha;Q=trial;break
    assert chosen is not None

    Q=np.asarray(Q,'<f4');m0=M.surface_metrics(c,V[-1]);m1=M.surface_metrics(c,old13[-1]);m2=M.surface_metrics(c,Q[-1]);print('adult surface candidate',m0['continuous_surface'][0],m1['continuous_surface'][0],m2['continuous_surface'][0],flush=True)
    inter=interp_frames(c,V,Q.astype('f8'))
    # Preserve exact actual nonroot chart and update only generated root
    # metric bark chart, actual rest/grade fields coherently, no fake tint.
    prior11=json.loads((BASE/'japanese-maple/native-author-guarded-structural-v11/reopen-proof.json').read_bytes());fields=prior11['actual_native_readback']['actual_new_wood_field_hashes'];R0=V[-1];R1=Q[-1].astype('f8');rr=c['P']['root'];rootids=sorted(set(sum(rr['loops'][:-1],[])))
    old_chart=np.fromfile(BASE/'japanese-maple/v11-native-expectations/bark-metric-chart.f32','<f4').reshape(53505,3);assert H(old_chart.tobytes())==fields['Maple V11 living metric axial and circular chart'];chart=old_chart.copy()
    for loop in rr['loops'][:-1]:
        for k,i in enumerate(loop):
            p0=c['skin'].at_weights(R0,c['skin'].interp_weights(rr['base'],64,k));do=float(np.linalg.norm(R0[i,:2]-p0[:2]));dn=float(np.linalg.norm(R1[i,:2]-p0[:2]));chart[i,:2]=old_chart[i,:2]*(max(.6,1.-.7*dn)/max(.6,1.-.7*do));chart[i,2]=old_chart[i,2]+do-dn
    assert H(f32(R0).tobytes())==fields['Maple V9 rest position']
    parser=M.load(BASE/'maple-v12-adult-phenology-source-v1/maple_v12_phenology_source.py');master=BASE/'japanese-maple/native-author-guarded-structural-v11/Japanese-Maple-Structural-V11.blend';reader=parser.Reader(master,BASE/'maple-metadata-proof/clean_native_fileselect_metadata.py');obj=reader.obj('OBMaple V11 · organic living fork and roots');mesh,count=reader.mesh(obj);oldfield=reader.point_fields(mesh,count[0])['Maple V9 rest height above actual grade'];assert H(oldfield.tobytes())==fields['Maple V9 rest height above actual grade'];grade=oldfield.copy();grade[rootids]=f32(R1[rootids,2]-c['grade'](R1[rootids]))
    non=np.ones(len(R0),bool);non[rootids]=False;assert chart[non].tobytes()==old_chart[non].tobytes()and grade[non].tobytes()==oldfield[non].tobytes()and f32(R1[non]).tobytes()==f32(R0[non]).tobytes()
    visible=m2['continuous_surface'][0]['actual_approx_visible_area_outside_22cm_m2'];ready=visible<m0['continuous_surface'][0]['actual_approx_visible_area_outside_22cm_m2']*.70 and visible<=m1['continuous_surface'][0]['actual_approx_visible_area_outside_22cm_m2']*1.08 and m2['actual_max_root_crest_m']>.055 and inter['actual_new_nonpositive_projected_top_triangles']==0 and inter['actual_nontrivial_new_collapse_count']==0 and inter['actual_all_sampled_root_points_below_closed_original_floor']==0 and inter['actual_all_sampled_root_points_outside_fixed_underground_outer_fan']==0
    cache={'root-curved-poses.f32':Q.tobytes(),'root-rest-bark-chart.f32':chart.tobytes(),'root-rest-grade.f32':grade.tobytes()};q=dict(scope='Distinct pure actual stored V11 Maple root rib and texture coordinate reconstruction from matched real image; no camera changes, no native pixels. Root/fork actual native ray proof mandatory before future author.',source_V11_native_sha256=V11,source_V13_round_root_receipt_sha256=disk(p),source_V13_round_root_cache_sha256=disk(bp),actual_prior_actual_stored_V11_old_root_interior_outside_exact_fan_at_f64=42,actual_prior_actual_stored_V11_old_root_interior_outside_exact_fan_at_f366=102,actual_original_51512_donor_and_all_nonroot_source_preserved=True,actual_original_shared_root_base_all_old_donor_vertices_exact=True,actual_original_outer_ring_all_XY_and_mature_Z_closed_bottom_exact=True,actual_early_old_below_underside_original_base_source_measurement_m=[.0021229953957942055,.0010171509555195156],actual_original_dormant_generated_root_outer_Z_m=.023,actual_original_dormant_generated_root_bottom_Z_m=.019,actual_corrected_dormant_generated_root_physically_collapsed_at_exact_original_base=True,actual_prior_f2_generated_underside_source_penetration_m=.021871851410403226,actual_generated_early_underside_only_downward_key_depth_m=depth.tolist(),actual_actual_maximum_original_required_underside_clearance_depth_m=float(max(required)),actual_common_curve_amplitude=chosen,actual_curved_root_metric_old_V11=m0,actual_curved_root_metric_prior_V13=m1,actual_curved_root_metric_new=m2,actual_full_native_original_linear_growth_clock_source_checks=inter,actual_exact_original_nonroot_bark_rest_and_grade_data_retained=True,actual_future_optics_wait_for_native_f366_root_fork_genuine_diagnostic=True,actual_source_curved_root_candidate_ready_for_native_review=ready,actual_original_artist_acceptance=False,local_source_caches=[dict(name=k,bytes=len(b),sha256=H(b))for k,b in cache.items()])
    out.mkdir(mode=0o700)
    for k,b in cache.items():
        with (out/k).open('xb')as f:f.write(b)
    dst=out/'source-proof.json'
    with dst.open('x')as f:json.dump(q,f,sort_keys=True,indent=2,allow_nan=False);f.write('\n')
    print(disk(dst),dst.stat().st_size,ready,inter['actual_new_nonpositive_projected_top_triangles'],inter['actual_all_sampled_root_points_below_closed_original_floor'],inter['actual_all_sampled_root_points_outside_fixed_underground_outer_fan'],flush=True)
if __name__=='__main__':assert len(sys.argv)==2;main(Path(sys.argv[1]))
