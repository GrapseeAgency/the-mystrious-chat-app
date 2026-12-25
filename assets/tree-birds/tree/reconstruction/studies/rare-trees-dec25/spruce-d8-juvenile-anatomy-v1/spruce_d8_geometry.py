"""D8 juvenile Colorado Blue Spruce anatomy source.
Preserves exact 3110 source axes, parent seats, old D7 shape keys and all mature
geometry. Age-weighted additive radial/tip/grade corrections make the genuine
young shoot thin instead of rendering the adult radius on a short post.
Supplementary direct single needles occupy real existing woody edge sites.
No Blender execution, source modification or transfer here.
"""
import sys,json,hashlib,math,random,collections
from pathlib import Path
import numpy as np
sys.dont_write_bytecode=True
AGES=(.08,.85,1.35,1.75,2.10,2.80,3.15,3.75,4.50,5.20,6.20,7.50,9.50,12.,15.,18.,19.50)
D7='4c822d0acfe5e0c898023b991cdb7cf75991fd0dc034c4e75ca678f3f58884e3'
D7BASE='6962724a56d040441783ed50845c2de19738130fd0348a9e11ee299210cd4926'
D7JUV='317940917662bd5f8ae1e7e82c546147e90454d019ffe65eec1a95120cbe866c'
D7OPTIC='a9c6c3880a0e144f57a0c37cf73ba7f6bd274148c46703b60bf083f1ba6cba50'
D7PNG='902709f5c5ec253dde9df770c121e313835c2a7f62b6a510da40c7d2ffc53a7d'
ROOT='a2471ee6afadc08a8c82ac6ada71f9aa1569afd34d0300fc3034f00432b967cf'
CACHE='8ec617390c2a30d5d51a8b940ebdc80447e7b32257190f607ed51f6792082801'
MANIFEST='4064163478fd96a444014caab92fc9b41f0da30331f42b1a208e7c9ff318c794'
def H(x):return hashlib.sha256(x).hexdigest()
def disk(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def f32(x):return np.asarray(x,dtype='<f4').tobytes()
def smooth(a):
    a=min(1.,max(0.,float(a)));return a*a*(3-2*a)
def child_gain(b,age):return .26+.74*min(1.,max(0.,(age-b.birth)/8.))
def radial_gain(age):
    x=min(1.,max(0.,age/34.2));return x*(.60+.40*x)
def radial_factors(age):
    base=.22+.78*smooth((age-.35)/4.45);ret=.04+.96*smooth((age-5.)/14.5)
    return base,ret
def juvenile_release(age):return 1-smooth((age-5.)/14.5)
def extension(b,age):return max(.000035,smooth((age-b.birth)/b.extension))
def world_scales(P,age):
    out={}
    for b in P.axes:out[b.id]=extension(b,age)*(out[b.parent]if b.parent>=0 else 1.)
    return out
def weight(idx,age):
    a=AGES[idx];n=AGES[idx+1]
    if idx==0:return min(1.,max(0.,(n-age)/(n-a)))
    p=AGES[idx-1];return min(1.,max(0.,(age-p)/(a-p)))*min(1.,max(0.,(n-age)/(n-a)))
def expr(idx):
    a=AGES[idx];n=AGES[idx+1]
    if idx==0:return f'min(1,max(0,({n:.5f}-a)/{n-a:.5f}))'
    p=AGES[idx-1]
    return f'min(1,max(0,(a-{p:.5f})/{a-p:.5f}))*min(1,max(0,({n:.5f}-a)/{n-a:.5f}))'
def trunk_pose(P,B,age):
    F=np.asarray(B['full'],'f8');T=np.asarray(B['thin'],'f8');C=np.repeat(np.asarray([q['p']for q in B['rings']],'f8'),32,axis=0)
    g=radial_gain(age);old=T+(F-T)*g
    if age>=AGES[-1]:return old,old
    base,ret=radial_factors(age);new=C+(T-C)*base+(F-T)*(g*ret)
    pos={i:j for j,i in enumerate(P.main)}
    for j,r in enumerate(B['rings']):
        i=r['owner'];k=pos[i]
        next_birth=P.axes[P.main[k+1]].birth if k+1<len(P.main)else 99.
        # The current live upper leader is a genuine narrowing growing tip.
        # As the next real persistent shoot extends, the former terminal ring
        # gradually thickens. Existing axial centers and Hook owners unchanged.
        w=(1-smooth((age-next_birth)/.35))*(1-smooth((age-15.)/4.5))
        taper=1-.80*w*smooth((float(r['t'])-.36)/.64)
        a=j*32;center=old[a:a+32].mean(0);r0=new[a:a+32];r0=r0-r0.mean(0);new[a:a+32]=center+r0*taper
    assert float(np.max(np.linalg.norm(new.reshape(-1,32,3).mean(1)-old.reshape(-1,32,3).mean(1),axis=1)))<2e-7
    return old,new
def old_branch_pose(b,branch,Q,rootrow,age,P):
    T=np.asarray(Q['thin'],'f8');F=np.asarray(Q['full'],'f8');n=Q['sides'];continuation=b.parent in branch
    if b.role=='root':
        assert not continuation and rootrow is not None
        Z=np.asarray(rootrow['new_key'],'f8');return T+(F-T)*radial_gain(age)+(Z-T)*(1-smooth((age-2.8)/16.7))
    g=child_gain(b,age)
    if continuation:
        a=T.copy();a[n:]=F[n:];z=T.copy();z[:n]=F[:n]
        return T+(a-T)*g+(z-T)*child_gain(P.axes[b.parent],age)
    return T+(F-T)*g
def branch_taper(P,b,age,t,next_by):
    release=juvenile_release(age);ret=.13+.87*(1-release)
    successor=next_by.get(b.id,99.)
    tipwindow=release*(1-smooth((age-successor)/.4))
    return ret*(1-.70*tipwindow*smooth((t-.24)/.76))
def root_grade_pose(P,b,Q,old,age,scales,grade):
    out=old.copy();n=Q['rings'];s=Q['sides'];release=1-smooth((age-4.)/15.5);parent=P.axes[b.parent];orig=np.asarray(P.xyz(b.id),'f8')*scales[parent.id];sc=max(1e-12,scales[b.id]);tip=-1.;visible=[];shoulder=-1.
    for j in range(n):
        a=j*s;z=old[a:a+s];c=z.mean(0);u=j/(n-1);r=.66+.34*(1-release)
        # Keep actual root socket center and current D7 distal reach. A thin
        # near-bole crest leads down toward grade; no unsupported radial rods.
        out[a:a+s]=c+(z-c)*r
        if j:
            wp=out[a:a+s]*sc+orig;hmax=max(float(p[2]-grade(p[0],p[1])[0])for p in wp)
            r_world=float(np.linalg.norm((c*sc+orig)[:2]));target=-.004+.009*(1-smooth((r_world-.008)/.022));drop=max(0.,hmax-target)*smooth(u/.06)*release/sc
            out[a:a+s,2]-=drop
        wp=out[a:a+s]*sc+orig
        for p in wp:
            h=float(p[2]-grade(p[0],p[1])[1]);shoulder=max(shoulder,h)
            if h>.002:visible.append(float(np.linalg.norm(p[:2])))
        if j==n-1:tip=max(float(p[2]-grade(p[0],p[1])[0])for p in wp)
    assert float(np.linalg.norm(old[:s].mean(0)-out[:s].mean(0)))<1e-10
    return out,dict(maximum_exposed_radius_m=max(visible,default=0.),highest_crest_above_grade_m=shoulder,highest_tip_above_grade_m=tip)
def branch_pose(P,branch,b,rootrow,age,scales,grade,next_by):
    Q=branch[str(b.id)];old=old_branch_pose(b,{int(k)for k in branch},Q,rootrow,age,P)
    if age>=AGES[-1]:return old,old,None
    if b.role=='root':
        out,report=root_grade_pose(P,b,Q,old,age,scales,grade);return old,out,report
    out=old.copy();n=Q['rings'];s=Q['sides'];continuation=str(b.parent)in branch
    for j in range(n):
        a=j*s;z=old[a:a+s];c=z.mean(0);u=j/(n-1)
        # A continuation starts with the same exact radius factor as its
        # actual parent endpoint. No artificial step at original attachment.
        factor=branch_taper(P,P.axes[b.parent],age,1.,next_by)if continuation and j==0 else branch_taper(P,b,age,u,next_by)
        out[a:a+s]=c+(z-c)*factor
    assert np.max(np.linalg.norm(out.reshape(-1,s,3).mean(1)-old.reshape(-1,s,3).mean(1),axis=1))<1e-9
    return old,out,None
def supplementary(P,B,W,JR,b,old):
    leader=b.role=='leader';origin=np.asarray(P.xyz(b.id),'f8');L=sum(float(np.linalg.norm(np.asarray(a)-np.asarray(z)))for a,z in zip(b.points,b.points[1:]))
    if leader:
        side=32;rr=[j for j,r in enumerate(B['rings'])if r['owner']==b.id];ts=[B['rings'][j]['t']for j in rr];full=B['full'];thin=B['thin'];centers=[B['rings'][j]['p']for j in rr]
        local=lambda v:np.asarray(v,'f8')-origin;kind=0
    else:
        Q=W.branch_geometry(P,'spruce',B,b);side=Q['sides'];rr=list(range(Q['rings']));ts=[j/(len(rr)-1)for j in rr];full=Q['full'];thin=Q['thin'];centers=Q['centers'];local=lambda v:np.asarray(v,'f8');kind=1
    rng=random.Random(866107+b.id*93097);count=max(0,min(240,round(L/.0012))-len(old));rows=[]
    if not count:return rows
    first=max(.12 if b.id==0 else .085,ts[0]+.013);last=min(.985,ts[-1])
    assert first<last
    old_sites={(q['wood_index0'],q['wood_index1'],round(q['edge_fraction'],7))for q in old}
    for j in range(count):
        t=first+(last-first)*(j+.52+rng.uniform(-.19,.19))/count
        i=max(0,min(len(ts)-2,next((k for k in range(len(ts)-1)if ts[k]<=t<=ts[k+1]),len(ts)-2)));u=(t-ts[i])/(ts[i+1]-ts[i]);assert 0<=u<=1
        tangent=JR.unit(np.asarray(b.at(min(.999,t+.013)))-np.asarray(b.at(max(0,t-.013))))
        v=JR.unit(np.cross(tangent,(0.,0.,1.)if abs(tangent[2])<.89 else (0.,1.,0.)));w=JR.unit(np.cross(tangent,v));ph=j*2.399963229728653+b.id*.76491+1.18+rng.uniform(-.17,.17);seek=v*math.cos(ph)+w*math.sin(ph)
        center=JR.mix(centers[i],centers[i+1],u)
        def radial(k):return JR.mix(full[rr[i]*side+k],full[rr[i+1]*side+k],u)-center
        k=max(range(side),key=lambda k:float(JR.unit(radial(k))@seek));ix=rr[i]*side+k;iy=rr[i+1]*side+k
        a=local(JR.mix(thin[ix],thin[iy],u));z=local(JR.mix(full[ix],full[iy],u));direction=JR.unit(JR.unit(radial(k))*.96+tangent*rng.uniform(.10,.44))
        size=rng.uniform(.0135,.0265)*(1-.19*max(0.,(t-.83)/.17));birth=b.birth+b.extension*(.11+.74*t)+rng.uniform(.014,.052);end=min(b.retirement,birth+rng.uniform(4.7,8.1))
        key=(ix,iy,round(float(u),7));assert key not in old_sites;old_sites.add(key)
        rows.append(dict(index=len(rows),axis=b.id,kind=kind,wood_index0=ix,wood_index1=iy,edge_fraction=float(u),source_site_t=float(t),thin=a.tolist(),full=z.tolist(),direction=direction.tolist(),length=size,birth=birth,retire=end,tone=rng.uniform(.49,.81),axis_birth=b.birth))
    return rows

def derive(base):
    base=Path(base);r=base/'colorado-blue-spruce/revision-d6';manifest=r/'checks/source-checkpoint.json';assert disk(manifest)==MANIFEST
    z=json.loads(manifest.read_bytes());assert len(z['paths'])==15
    for q in z['paths']:
        path=r/q['path'];assert path.is_file()and not path.is_symlink()and path.stat().st_size==q['bytes']and disk(path)==q['sha256']
    sys.path.insert(0,str(r/'Source'));from architecture import build
    import continuity_wood as W,spruce_juvenile_d6 as JR
    helper=base/'spruce-d7-root-continuity-v1/d7_root_source.py';assert disk(helper)=='22ff03a4548e7dc29b6c020eb0a6922ea4aebb0bb32720ea787046efac83dcfb'
    sys.path.insert(0,str(helper.parent));import d7_root_source as R
    P=build('spruce');assert len(P.axes)==3110 and len(P.main)==32
    prior=base/'colorado-blue-spruce/native-author-guarded-d7'
    assert disk(prior/'Colorado-Blue-Spruce-Native-D7.blend')==D7 and disk(prior/'native-reopen-base.json')==D7BASE and disk(prior/'juvenile-native-proof.json')==D7JUV and disk(prior/'source-root-proof.json')==ROOT
    assert disk(prior/'continuity-receipt.json')=='5e0483dbd28dd993cfc0c119ace96287c16ebb9ce22d72bfd0780ea9349c16f4'
    optic=base/'colorado-blue-spruce/native-structural-scout-d7/young-physically-rooted-whole-f43/native-exposures.jsonl'
    assert disk(optic)==D7OPTIC and disk(optic.parent/'young-physically-rooted-whole-f43-f0043.png')==D7PNG
    oldproof=json.loads((prior/'native-reopen-base.json').read_bytes());juv=json.loads((prior/'juvenile-native-proof.json').read_bytes())
    assert oldproof['verified']and oldproof['sha256']==D7 and oldproof['persistent_timed_axes']==3110 and oldproof['linked_distal_shoot_objects']==5488
    assert juv['verified']and juv['actual_verified_new_single_needle_sites']==744 and juv['actual_existing_linked_sprays']==5488
    optical=[json.loads(x)for x in optic.read_text().splitlines()];assert optical[-1]['complete']and optical[-2]['source_frame']==43
    actual=optical[-2]['native_proof'];assert actual['actual_direct_visible_needle_count']==166 and actual['actual_whole_young_tree_framed']and actual['actual_D7_real_root_grade_pre_post_equal']
    c=base/'colorado-blue-spruce/native-reopen-clean-d5-1-cached-v1/source-expectations.json';assert disk(c)==CACHE;Q=json.loads(c.read_bytes());B=Q['blueprint'];branches=Q['branches'];assert len(B['rings'])==306 and len(branches)==281
    assert B['report']['geometry_sha256']=='65421a994fa57605676a74f84980d86cf3ec974c4e7f773517891e816e90cd5f'
    root=json.loads((prior/'source-root-proof.json').read_bytes())['source_root_new_key_data'];assert set(root)==set(map(str,range(32,39)))
    grade=R.grade_fun(*Q['terrain']['ground'])
    B0=W.blueprint(P,'spruce');assert B0['report']['geometry_sha256']==B['report']['geometry_sha256']
    oldrows=JR.prepare(P,B0,W.branch_geometry);oldsource=JR.pure_proof(P,B0,W.branch_geometry,oldrows)
    assert oldsource==json.loads((r/'checks/juvenile-source-proof.json').read_bytes())['juvenile_actual_source_proof']and sum(map(len,oldrows.values()))==744
    next_by={b.parent:b.birth for b in P.axes if str(b.id)in branches and str(b.parent)in branches and b.role==P.axes[b.parent].role and abs(b.socket-1.)<1e-8}
    ids=sorted(int(i)for i in branches if P.axes[int(i)].birth<AGES[-1]);assert set(range(32,39))<=set(ids) and all(i in ids or P.axes[i].birth>=AGES[-1]for i in map(int,branches))
    target={i:supplementary(P,B0,W,JR,P.axes[i],rows)for i,rows in oldrows.items()}
    assert set(target)==set(oldrows)
    supplement_bytes=(json.dumps({str(i):x for i,x in target.items()},sort_keys=True,separators=(',',':'))+'\n').encode()
    samples=[];scales=[world_scales(P,a)for a in AGES]
    # Store all exact additive key coordinates in one deterministic binary cache
    # generated locally from the source. Every original D7 key is left intact.
    data=[];records=[];offset=0
    def keys_for(name,basis,poses):
        nonlocal offset
        arr=[]
        for i,(old,new)in enumerate(poses[:-1]):
            key=(basis+(new-old)).astype('<f4');blob=key.tobytes();data.append(blob)
            arr.append(dict(age=AGES[i],index=i,key_name=f'D8 living cambium correction {AGES[i]:05.2f}',driver_expression=expr(i),offset_bytes=offset,bytes=len(blob),sha256=H(blob)));offset+=len(blob)
        assert f32(poses[-1][0])==f32(poses[-1][1])
        records.append(dict(native_object=name,original_basis_sha256=H(f32(basis)),vertices=len(basis),keys=arr))
    trunks=[trunk_pose(P,B,a)for a in AGES]
    keys_for('Wood continuous bole · shared annual rings',np.asarray(B['thin'],'f8'),trunks)
    branchposes={}
    for i in ids:
        b=P.axes[i];q=branches[str(i)];ps=[];rr=[]
        for age,scale in zip(AGES,scales):
            old,new,report=branch_pose(P,branches,b,root.get(str(i)),age,scale,grade,next_by);ps.append((old,new));rr.append(report)
        keys_for(f'Wood seamless proximal support {i:04d}',np.asarray(q['thin'],'f8'),ps);branchposes[i]=(ps,rr)
    for index,(age,sc)in enumerate(zip(AGES,scales)):
        old,new=trunks[index];active=[i for i in P.main if P.axes[i].birth<age];i=active[-1];rings=[j for j,q in enumerate(B['rings'])if q['owner']==i];tip=rings[-1];centers=[B['rings'][0]['p'],B['rings'][tip]['p']]
        def radius(v,j):return float(np.linalg.norm(v[j*32]-np.asarray(B['rings'][j]['p']))*sc[B['rings'][j]['owner']])
        basold,basnew=radius(old,0),radius(new,0);tipold,tipnew=radius(old,tip),radius(new,tip)
        acts=[j for j in ids if P.axes[j].birth<age<P.axes[j].retirement and P.axes[j].role!='root']
        arm=[]
        for j in acts:
            b=P.axes[j];q=branches[str(j)];ss=q['sides'];a,z=branchposes[j][0][index]
            da=float(np.linalg.norm(a[0]-a[:ss].mean(0))*sc[j]);dz=float(np.linalg.norm(z[0]-z[:ss].mean(0))*sc[j]);tb=float(np.linalg.norm(z[-1]-z[-ss:].mean(0))*sc[j])
            arm.append(dict(axis=j,old_base_radius_m=da,new_base_radius_m=dz,new_tip_radius_m=tb))
        roots=[branchposes[i][1][index]for i in range(32,39)if branchposes[i][1][index]is not None]
        def needle_counts(rows):
            active=[(r,JR.state(r,age))for rr in rows.values()for r in rr if JR.state(r,age)[2]]
            return len(active),sum(s[1]>.006 for r,s in active)
        oc,ov=needle_counts(oldrows);nc,nv=needle_counts(target)
        sample=dict(age_years=age,source_current_original_leading_axis=i,actual_old_base_radius_m=basold,new_base_radius_m=basnew,actual_old_live_tip_radius_m=tipold,new_live_tip_radius_m=tipnew,source_actual_active_supports=len(arm),source_support_radius_witnesses=arm,source_old_direct_needles=oc,source_old_visible_needles=ov,new_supplementary_active_needles=nc,new_supplementary_opened_needles=nv,total_actual_source_active_direct_needles=oc+nc,total_actual_source_opened_direct_needles=ov+nv)
        if roots:sample['source_new_early_root_grade']=dict(maximum_exposed_radius_m=max(q['maximum_exposed_radius_m']for q in roots),highest_tip_above_grade_m=max(q['highest_tip_above_grade_m']for q in roots),highest_crest_above_grade_m=max(q['highest_crest_above_grade_m']for q in roots))
        samples.append(sample)
    young=next(q for q in samples if q['age_years']==2.8);baby=next(q for q in samples if q['age_years']==.85)
    assert abs(young['actual_old_base_radius_m']-.02315166563607385)<3e-7 and abs(young['actual_old_live_tip_radius_m']-.017878722506196734)<3e-7
    assert .003<young['new_base_radius_m']<.008 and .0004<young['new_live_tip_radius_m']<.002 and baby['new_base_radius_m']<.003
    assert young['source_old_direct_needles']==166 and young['total_actual_source_active_direct_needles']>460 and young['total_actual_source_opened_direct_needles']>420
    assert all(q['new_base_radius_m']<.007 and q['new_tip_radius_m']<.003 for q in young['source_support_radius_witnesses'])
    assert young['source_new_early_root_grade']['maximum_exposed_radius_m']<.035 and young['source_new_early_root_grade']['highest_tip_above_grade_m']<-.08
    assert samples[-1]['new_base_radius_m']==samples[-1]['actual_old_base_radius_m']and samples[-1]['new_live_tip_radius_m']==samples[-1]['actual_old_live_tip_radius_m'] and samples[-1]['total_actual_source_active_direct_needles']==0
    blob=b''.join(data);assert len(blob)==offset and all(abs(sum(weight(i,a)for i in range(len(AGES)-1))-1.)<1e-10 for a in AGES[:-1])and all(weight(i,AGES[-1])==0 for i in range(len(AGES)-1))
    receipt=dict(scope='D8 source-only actual D7 juvenile bad-post correction: real per-age tapered wood, existing true direct needle surfaces plus additive physical needle cohorts; no native acceptance.',source_D7_native_sha256=D7,source_D7_actual_base_sha256=D7BASE,source_D7_actual_juvenile_sha256=D7JUV,source_D7_actual_failed_art_exposures_sha256=D7OPTIC,source_D7_actual_failed_art_png_sha256=D7PNG,source_D7_exact_root_key_source_sha256=ROOT,source_D6_exact_manifest_sha256=MANIFEST,source_D51_cached_geometry_sha256=CACHE,source_original_3110_axes_exact=True,source_all_original_D7_shape_key_data_retained=True,source_original_5488_linked_sprays_unchanged=True,source_original_744_D6_direct_sites_retained=True,source_same_normal_needle_prototypes=True,source_selected_early_arms_and_roots=len(ids),new_source_additive_actual_single_needles=sum(map(len,target.values())),new_source_shape_age_samples=list(AGES),actual_source_all_early_cambial_keys_zero_from_age_19p5=True,source_actual_additive_key_records=records,actual_source_anatomical_witnesses=samples,local_cache=[dict(name='juvenile-shape-keys.f32',bytes=len(blob),sha256=H(blob)),dict(name='additive-single-needle-sites.json',bytes=len(supplement_bytes),sha256=H(supplement_bytes))])
    return receipt,{'juvenile-shape-keys.f32':blob,'additive-single-needle-sites.json':supplement_bytes}
if __name__=='__main__':
    assert len(sys.argv)in (2,3)
    base=Path(sys.argv[1]);p,cache=derive(base)
    if len(sys.argv)==3:
        o=Path(sys.argv[2]);assert o==base/'colorado-blue-spruce/d8-native-expectations'and not o.exists();o.mkdir(mode=0o700)
        for n,b in cache.items():
            with (o/n).open('xb')as f:f.write(b)
            assert disk(o/n)==H(b)
    print(json.dumps(p,sort_keys=True,indent=2))
