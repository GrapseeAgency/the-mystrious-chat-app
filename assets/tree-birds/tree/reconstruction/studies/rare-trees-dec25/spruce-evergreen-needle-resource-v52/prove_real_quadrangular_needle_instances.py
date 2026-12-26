"""Actual new distal Picea pungens physical needle mesh and source resource
census on immutable V5/V5.1/V4 candidate. Native render guard still required.
Every new actual four-angled needle source has 16 real vertices (same original
botanical template class, no foliage cards), exact V5 support base/tip and
individual true length; small asymmetric curvature and acute taper. Native
instancing plan shares each exact annual prototype, never realized whole crown.
"""
import sys,json,math,hashlib,collections
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;BASE=HERE.parent;V5='57d9c43315b1c5083a0ed8deda27b528c3e9ada3b98ab05866e5e414109c810e';P51='6fc0fe5814aeb2cc8a55dd9f1cb4bd010352571ed84ec278aad5f84c162e7f48';E51='4c6d527346256ee11c0f40e3e1f2a52daba1bc58057d6299b8ddbbb63c780786';V4='d6f0242a5f58632399936d92b2a233854ed0d382f51c8fad82cdb346600606d3';E4='05396cf2af224945a009bd1ceffb00334b28bfa3d64f02ce20729ea7b71f9dc7';V2='572d62a43cbd75b98c47110db12986b90cb91e436c7e5f78bd08289cb90d867a';AGE=34.20000076293945
def H(x):return hashlib.sha256(x).hexdigest()
def disk(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def unit(v):
    a=np.asarray(v,'f8');assert np.linalg.norm(a)>1.e-12;return a/np.linalg.norm(a)
def shape(n):
    b=np.asarray(n['base_local_m'],'f8');t=np.asarray(n['tip_local_m'],'f8');d=t-b;L=float(np.linalg.norm(d));assert abs(L-n['actual_physical_length_module_m'])<1e-12
    u=unit(d);ref=np.asarray(n['source_radial_unit_vector'],'f8');v=ref-u*np.dot(ref,u)
    if np.linalg.norm(v)<.001:v=np.cross(u,(0,0,1) if abs(u[2])<.9 else (0,1,0))
    v=unit(v);w=unit(np.cross(u,v));slot,year,role,i=n['needle_identity'];phase=slot*1.723+year*.787+i*1.673+(.9 if role=='lateral'else 0.)
    # No enlarged or artificial uniformly straight spikes; old actual
    # botanical needle class uses 4 tapered quadrangular growth rings.
    bending=L*(.012+.033*(.5+.5*math.sin(phase)))*(v*math.cos(phase)+w*math.sin(phase));r=float(n['original_exact_needle_radius_module_m']);out=[]
    prev=v
    for x in (0.,1/3,2/3,1.):
        c=d*x+bending*math.sin(math.pi*x);tang=unit(d+bending*math.pi*math.cos(math.pi*x));a=unit(prev-tang*np.dot(prev,tang));z=unit(np.cross(tang,a));prev=a
        rho=r*((1.-x)**.48*.96+.04);angles=np.arange(4)*math.tau/4+.77
        out.extend(c+rho*(a*math.cos(ph)+z*math.sin(ph))for ph in angles)
    q=np.asarray(out,'f8');assert np.linalg.norm(np.mean(q[:4],axis=0))<1e-12 and np.linalg.norm(np.mean(q[-4:],axis=0)-d)<1e-12
    return q
def census(T,events,clock):
    needles=T['actual_individual_new_needles_physical_face_seats'];n=collections.Counter((r['old_true_stem_index'],r['relative_year'],r['role'])for r in needles);live=0
    for r in needles:
        s,y,k,i=r['needle_identity'];phase=.13+.028*math.sin(s*1.71+y*.79+i*.13);born=y+phase+.047+.14*(i+.43)/n[s,y,k]+(.04 if k=='lateral'else 0.);ret=y+phase+r['exact_original_local_retirement_years'];live+=int(born<clock<ret)
    v=288;f=240;active_tips=set();annual=0
    for e in events:
        s=e['old_tip'];y=e['relative_year'];birth=y+.10+.01*math.sin(s*1.71+y*.79)
        if clock<=birth:continue
        active_tips.add(s);v+=len(e['exact_new_source_vertex_ids']);f+=e['face_count'];annual+=1
    # Active renewal tip has one old cap removed and one true current cap,
    # same count; all old other woody stems remain exact.
    return live,v,f,annual,len(active_tips)
def main(out):
    assert not out.exists()
    p=BASE/'spruce-evergreen-continuous-wood-v5/exact-welded-source-proof/welded-tip-source-recipes.json';assert disk(p)==V5
    p51=BASE/'spruce-evergreen-welded-growth-clock-v51/exact-growth-proof';assert disk(p51/'source-proof.json')==P51 and disk(p51/'exact-final-face-growth-owner-events.json')==E51
    p4=BASE/'spruce-evergreen-cohort-calendar-groups-v4/exact-calendar-group-proof';assert disk(p4/'source-proof.json')==V4 and disk(p4/'exact-annual-group-membership.json')==E4
    p2=BASE/'colorado-blue-spruce/d12-evergreen-cohort-renewal-study-v2/actual-v2-evergreen-cohort-renewal-source.json';assert disk(p2)==V2
    q=json.loads(p.read_bytes());ev=json.loads((p51/'exact-final-face-growth-owner-events.json').read_bytes());mem=json.loads((p4/'exact-annual-group-membership.json').read_bytes());old=json.loads(p2.read_bytes());pri=json.loads((p4/'source-proof.json').read_bytes())
    src={};facts={};buf=[];offset=0;all_max_chord=0.;all_min_area=1.e100;max_curve_ratio=0.;old_coh={}
    faces=[tuple((j*4+k,j*4+(k+1)%4,(j+1)*4+(k+1)%4,(j+1)*4+k))for j in range(3)for k in range(4)]+[tuple(reversed(range(4))),tuple(range(12,16))]
    tri=np.array([(f[0],f[j],f[j+1])for f in faces for j in range(1,len(f)-1)],'i4')
    for T,E in zip(q,ev):
        k=T['variant'],T['scale_class'],T['vigor_class'];assert k==(E['variant'],E['scale_class'],E['vigor_class']);src[k]=T,E['exact_source_events'];rows=T['actual_individual_new_needles_physical_face_seats'];v=np.asarray([shape(r)for r in rows],'f8')
        centers=v.reshape(-1,4,4,3).mean(2);length=np.linalg.norm(centers[:,3]-centers[:,0],axis=1);arc=np.linalg.norm(np.diff(centers,axis=1),axis=2).sum(1);assert np.max(np.abs(length-np.asarray([r['actual_physical_length_module_m']for r in rows])))<1e-12
        t=v[:,tri,:];N=.5*np.linalg.norm(np.cross(t[:,:,1]-t[:,:,0],t[:,:,2]-t[:,:,0]),axis=2);assert np.isfinite(N).all() and float(N.min())>1e-13
        actual=v.astype('<f4');assert np.max(abs(actual.astype('f8')-v))<2e-8
        raw=actual.tobytes();facts[k]=dict(variant=k[0],scale_class=k[1],vigor_class=k[2],exact_individual_needle_count=len(rows),exact_real_needle_vertices=16*len(rows),exact_real_needle_faces=14*len(rows),local_f32_offset_bytes=offset,local_f32_bytes=len(raw),local_f32_sha256=H(raw),max_arc_chord_ratio=float(np.max(arc/length)),min_triangle_area_m2=float(N.min()));offset+=len(raw);buf.append(raw)
        max_curve_ratio=max(max_curve_ratio,float(np.max(arc/length)));all_max_chord=max(all_max_chord,float(length.max()));all_min_area=min(all_min_area,float(N.min()))
    assert len(facts)==44
    for T in old['actual_two_exact_original_template_partitions_and_12_real_native_tip_records']:old_coh[T['variant']]=np.asarray([r['actual_local_retirement_years']for r in T['actual_original_individual_needle_rows']])
    site={ (r['axis'],r['site']):r for r in old['actual_exact_original_site_records_with_v2_local_renewal_plan']};assert len(site)==5488
    dates=[]
    # Resource accounting actual source group/camera age and day; not a
    # simulated memory usage or Cycles render acceptance. Shared geometry
    # so only one active data representation per exact biological group.
    for R in pri['actual_source_date_census']:
        age,day=R['age'],R['day'];now=age+(day-100.)/365.;old_unique=old_physical=0;new_unique=new_physical=0;uv=uf=pv=pf=0;active_old=active_new=0;year_shells=0
        for r in mem['old_existing_needle_group_ids']:
            ids=[tuple(k)for k in r['same_exact_sites']];alive=[k for k in ids if site[k]['actual_exact_original_birth']<age<site[k]['actual_exact_original_retire']]
            if not alive:continue
            active_old+=1;y=r['absolute_tree_birth_year'];l=old_coh[r['variant']];n=int(np.sum(now<y+np.floor(l)+.70+.07*(l-np.floor(l))))
            old_unique+=n;old_physical+=n*len(alive)
        for r in mem['new_real_tip_renewal_shared_prototypes']:
            ids=[tuple(k)for k in r['same_exact_sites']];alive=[k for k in ids if site[k]['actual_exact_original_birth']<age<site[k]['actual_exact_original_retire']]
            if not alive:continue
            active_new+=1;k=r['variant'],r['scale_class'],r['vigor_class'];T,E=src[k]
            n,v,f,years,tips=census(T,E,now-r['absolute_tree_birth_year']);new_unique+=n;new_physical+=n*len(alive);uv+=v;uf+=f;pv+=v*len(alive);pf+=f*len(alive);year_shells+=years
        assert old_physical==R['new_finite_old_needle_count'] and new_physical==R['new_distal_live_needles']
        unique_vertices=(old_unique+new_unique)*16+uv+576;unique_faces=(old_unique+new_unique)*14+uf+480
        actual_instanced_source_vertices=(old_physical+new_physical)*16+pv+R['live_original_woody_module_count']*288
        dates.append(dict(age=age,day=day,active_old_shared_groups=active_old,active_new_shared_groups=active_new,exact_old_needle_physical_instances=old_physical,exact_new_needle_physical_instances=new_physical,actual_shared_old_needle_geometry_count=old_unique,actual_shared_new_needle_geometry_count=new_unique,actual_shared_welded_new_wood_vertices=uv,actual_shared_welded_new_wood_faces=uf,actual_source_unique_physical_vertices=unique_vertices,actual_source_unique_physical_faces=unique_faces,actual_source_instanced_vertex_upper_bound=actual_instanced_source_vertices,actual_source_unique_position_bytes_lower_bound=12*unique_vertices,actual_source_annual_wood_shells_unique=year_shells))
        print(age,day,active_old,active_new,old_physical,new_physical,unique_vertices,flush=True)
    blob=b''.join(buf);assert len(blob)==offset
    q=dict(scope='D12 V5.2 source-only actual quadrangular curved needle source geometry and rigorous grouped physical resource census. Actual native instancing/material source fidelity and resource/visual gate still required; no claim actual memory or render complete.',source_V5_exact_real_wood_and_needle_seats_sha256=V5,source_V51_exact_true_growth_proof_sha256=P51,source_V4_exact_old_new_calendar_sha256=V4,actual_individual_new_physical_needle_recipe_count=sum(x['exact_individual_needle_count']for x in facts.values()),actual_each_needle_exact_16_vertex_14_face_quadrangular_mesh=True,actual_all_original_needle_chord_and_real_tip_root_identity=True,actual_all_exact_original_V5_barycentric_physical_source_seats_preserved=True,actual_exact_V4_current_old_new_needle_population_each_date_preserved=True,actual_max_physical_arc_to_chord_ratio=max_curve_ratio,actual_min_source_needle_triangle_area_m2=all_min_area,actual_actual_shared_calendar_group_source_census=dates,actual_one_exact_prototype_per_real_variant_and_calendar_group_required=True,actual_actual_native_instancing_and_per_site_original_tint_transfer_must_be_proved_before_author=True,actual_no_whole_crown_realization_or_per_site_unique_GN=True,actual_native_resource_or_artistic_acceptance=False,actual_recipe_rows=[facts[k]for k in sorted(facts)],actual_source_needle_local_topology=faces,local_exact_source_cache=dict(name='new-real-needle-local-positions.f32',bytes=len(blob),sha256=H(blob)))
    out.mkdir(mode=0o700)
    with (out/q['local_exact_source_cache']['name']).open('xb')as f:f.write(blob)
    dst=out/'source-proof.json'
    with dst.open('x')as f:json.dump(q,f,sort_keys=True,indent=2);f.write('\n')
    print(disk(dst),dst.stat().st_size,q['local_exact_source_cache'],flush=True)
if __name__=='__main__':assert len(sys.argv)==2;main(Path(sys.argv[1]))
