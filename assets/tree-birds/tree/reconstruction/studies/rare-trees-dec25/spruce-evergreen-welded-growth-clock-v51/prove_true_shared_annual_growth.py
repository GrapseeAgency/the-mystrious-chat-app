"""Distinct pure V5.1 true shared cambial growth and exact live needle seats.
V5 immutable final physical geometry, V4 immutable per-needle birth/life
calendar. Correct persisted event face offsets shifted by later old cap
removals; derive exact final owner rows and one wood growth phase per true
tip/year. Needle seat samples its actual deforming support triangle, never
independent radial position or per-needle imaginary wood time. No native.
"""
import sys,json,hashlib,math,collections,importlib.util
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;BASE=HERE.parent
V5='57d9c43315b1c5083a0ed8deda27b528c3e9ada3b98ab05866e5e414109c810e';P5='6d472c5af2735216209c49134377bdd5e9922950dbbe4d02fb4c20cc15b1c5de';SRC5='f2644306c8348830f3385717885a216110ea1c01cbbf5414cd96cc2f0ddf58be';V4='d6f0242a5f58632399936d92b2a233854ed0d382f51c8fad82cdb346600606d3';SRC4='ced8cfcd5bc62fa1f47ea0f9f9d1e35f9c062f5c051b38d17bbd27ed58c6b3eb';V2='572d62a43cbd75b98c47110db12986b90cb91e436c7e5f78bd08289cb90d867a';AGE=34.20000076293945
def H(x):return hashlib.sha256(x).hexdigest()
def disk(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(n,p,h):
    assert disk(p)==h;s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def sm(a):x=np.clip(a,0.,1.);return x*x*(3.-2.*x)

def pack(R,G):
    V=np.asarray(R['actual_exact_full_wood_vertices'],'f8');A=np.asarray(R['actual_exact_per_year_growth_anchor_vertices'],'f8');F=[tuple(f)for f in R['actual_exact_full_wood_faces']];assert V.shape==A.shape
    N=len(V);own=np.full((N,2),-1,'i4');covered=set();events=[];min_area=1e100;min_cos=1.;reverse=0;trials=0
    tipOrder=[r['old_tip_idx']for r in R['actual_exact_true_tip_continuous_taper_rings']];seq={v:i for i,v in enumerate(tipOrder)}
    exact_old_faces=240-len(tipOrder)
    for e in R['actual_annual_manifold_cap_events']:
        slot=e['old_tip'];year=e['relative_year'];later=len(tipOrder)-1-seq[slot]
        st=e['actual_full_new_shell_first_face']-later;n=e['actual_full_new_shell_face_count'];ff=F[st:st+n]
        assert st>=exact_old_faces and len(ff)==n and not covered&set(range(st,st+n));covered.update(range(st,st+n))
        proximal=e['remove_cap_exact_previous_ring'];distal=e['active_new_terminal_cap_exact_new_ring'];assert G.boundary(ff)==G.ringedge(proximal)|G.ringedge(distal)
        ids=sorted({i for f in ff for i in f}-set(proximal));assert len(ids)>0 and min(ids)>=288 and np.all(own[ids]==-1)
        own[ids]=[slot,year];assert all(i<288 or own[i,0]==slot and own[i,1]==year-1 for i in proximal)
        T=np.asarray(G.triangle_ids(ff),'i4');base=V[T];anchor=A[T];owner=own[T];mask=(owner[:,:,0]==slot)&(owner[:,:,1]==year)
        # Current newly born shell shares old full proximal ring, no earlier
        # wood ever shrinks. At all positive growth witnesses, verify finite
        # true triangles and inspect normals versus full-grown source.
        normal=np.cross(base[:,1]-base[:,0],base[:,2]-base[:,0]);lens=np.linalg.norm(normal,axis=1)
        for f in (.006,.025,.10,.35,.70,1.):
            v=np.where(mask[:,:,None],anchor+(base-anchor)*f,base);norm=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]);L=np.linalg.norm(norm,axis=1);assert np.isfinite(L).all()and float(L.min())>1e-16
            cos=np.einsum('ij,ij->i',normal,norm)/(lens*L);trials+=len(T);min_area=min(min_area,float(L.min())*.5);min_cos=min(min_cos,float(cos.min()));reverse+=int(np.sum(cos<0.))
        events.append(dict(old_tip=slot,relative_year=year,actual_final_face_start=st,face_count=n,actual_recorded_pre_later_cap_removal_start=e['actual_full_new_shell_first_face'],later_old_cap_removed_count=later,exact_new_source_vertex_ids=ids))
    assert np.all(own[:288]==-1) and np.all(own[288:,0]>=0)
    expected=set(range(exact_old_faces,len(F)));final_cap_ids=expected-covered;assert len(final_cap_ids)==len(tipOrder)
    final_caps=[tuple(F[i])for i in sorted(final_cap_ids)];assert set(final_caps)=={tuple(x['actual_final_terminal_quad_or_hex_cap'])for x in R['actual_exact_true_tip_continuous_taper_rings']}
    ns=R['actual_individual_new_needles_physical_face_seats'];N0=len(ns);count=collections.Counter((n['old_true_stem_index'],n['relative_year'],n['role'])for n in ns)
    ids=np.asarray([n['source_triangle_vertex_ids']for n in ns],'i4');w=np.asarray([n['source_triangle_barycentric']for n in ns],'f8');S=np.asarray([n['source_radial_unit_vector']for n in ns],'f8');peg=np.asarray([n['source_surface_radial_peg_m']for n in ns],'f8')
    b=np.asarray([n['base_local_m']for n in ns],'f8');t=np.asarray([n['tip_local_m']for n in ns],'f8');P=np.einsum('ij,ijk->ik',w,V[ids]);assert np.max(np.linalg.norm(P-S*peg[:,None]-b,axis=1))<1e-10
    slots=np.asarray([n['old_true_stem_index']for n in ns],'i4');years=np.asarray([n['relative_year']for n in ns],'i4');i=np.asarray([n['needle_identity'][3]for n in ns],'i4');sizes=np.asarray([count[n['old_true_stem_index'],n['relative_year'],n['role']]for n in ns],'i4')
    lateral=np.asarray([n['role']=='lateral'for n in ns]);needle_start=years+.13+.028*np.sin(slots*1.71+years*.79+i*.13);born=needle_start+.047+.14*(i+.43)/sizes+.04*lateral;ret=needle_start+np.asarray([n['exact_original_local_retirement_years']for n in ns]);needle_wood_start=years+.10+.01*np.sin(slots*1.71+years*.79)
    assert np.all(born>needle_wood_start)
    so=own[ids];assert np.all((so[:,:,0]<0)|((so[:,:,0]==slots[:,None])&(so[:,:,1]<=years[:,None])&(so[:,:,1]>=years[:,None]-1)))
    # Each needle's actual support face belongs to its own shell, or its
    # shared previous ring. At future native evaluation physical seat is
    # the exact shared interpolated point plus its 25um embedded peg.
    rec=dict(actual_event_face_offset_corrected_rows=len(events),actual_old_terminal_cap_shifted_face_rows=sum(e['later_old_cap_removed_count']>0 for e in events),actual_full_exact_event_coverage=True,actual_new_source_vertex_growth_owner_sha256=H(own.tobytes()),actual_dynamic_positive_shell_triangle_witnesses=trials,actual_min_positive_animated_triangle_area_m2=min_area,actual_min_final_relative_normal_cosine=min_cos,actual_animated_face_normal_opposite_full_orientation_witnesses=reverse,actual_exact_needle_support_barycentric_rows=N0,actual_new_needle_birth_after_true_wood_start_min_years=float(np.min(born-needle_wood_start)))
    T=dict(V=V,A=A,own=own,ids=ids,w=w,sd=S,peg=peg,delta=t-b,born=born,ret=ret,slots=slots,years=years)
    return T,rec,events

def evaluate(T,year,age,day):
    now=age+(day-100.)/365.-year
    live=(now>T['born'])&(now<T['ret'])
    if not np.any(live):return np.empty((0,3)),np.empty((0,3)),0,0
    own=T['own'];active=own[:,0]>=0;v=T['V'].copy();s=own[active,1]+.10+.01*np.sin(own[active,0]*1.71+own[active,1]*.79);growth=sm((now-s)/.24);v[active]=T['A'][active]+(T['V'][active]-T['A'][active])*growth[:,None]
    b=np.einsum('ij,ijk->ik',T['w'][live],v[T['ids'][live]])
    g=sm((now-(T['years'][live]+.10+.01*np.sin(T['slots'][live]*1.71+T['years'][live]*.79)))/.24);b-=T['sd'][live]*(T['peg'][live]*g)[:,None]
    f=sm((now-T['born'][live])/.145)*(1.-sm((now-(T['ret'][live]-.28))/.28));t=b+T['delta'][live]*f[:,None]
    assert np.isfinite(b).all()and np.isfinite(t).all()
    return b,t,int(live.sum()),int(np.sum(f>.55))
def main(out):
    assert not out.exists()
    p=BASE/'spruce-evergreen-continuous-wood-v5/exact-welded-source-proof';assert disk(p/'source-proof.json')==P5 and disk(p/'welded-tip-source-recipes.json')==V5
    p4=BASE/'spruce-evergreen-cohort-calendar-groups-v4/exact-calendar-group-proof/source-proof.json';assert disk(p4)==V4;prev=json.loads(p4.read_bytes())
    p2=BASE/'colorado-blue-spruce/d12-evergreen-cohort-renewal-study-v2/actual-v2-evergreen-cohort-renewal-source.json';assert disk(p2)==V2
    G=load('exact_welded_geometry',p.parent/'audit_welded_annual_cambium.py',SRC5);C4=load('exact_old_annual_group',p4.parent.parent/'audit_shared_annual_source_groups.py',SRC4)
    doc=json.loads((p/'welded-tip-source-recipes.json').read_bytes());old=json.loads(p2.read_bytes());templates={};rec=[];corrected=[]
    for i,t in enumerate(doc):
        k=t['variant'],t['scale_class'],t['vigor_class'];cache,q,e=pack(t,G);templates[k]=cache;rec.append(dict(variant=k[0],scale_class=k[1],vigor_class=k[2],**q));corrected.append(dict(variant=k[0],scale_class=k[1],vigor_class=k[2],exact_source_events=e));print('actual source event dynamic witnesses',i+1,q['actual_animated_face_normal_opposite_full_orientation_witnesses'],flush=True)
    prior_cam=BASE/'colorado-blue-spruce/native-official-film-first-d2-v1/film-0203-0001/native-exposures.jsonl';assert disk(prior_cam)==prev['source_exact_old_f423_camera_sha256']
    s=importlib.util.spec_from_file_location('prior_projection',BASE/'spruce-evergreen-cohort-plan-v1/project_held_cohort_source.py');P=importlib.util.module_from_spec(s);s.loader.exec_module(P)
    er=[json.loads(x)for x in prior_cam.read_text().splitlines()];assert er[1]['source_frame']==423 and er[1]['age_day_wind']['Years']==AGE
    C=np.linalg.inv(np.asarray(er[1]['camera_matrix']));ortho=er[1]['ortho_scale_m'];W=er[0]['width']//2;HH=er[0]['height']//2;im0=np.zeros((HH,W),'i4');im1=np.zeros_like(im0)
    prior_source={};rows=old['actual_exact_original_site_records_with_v2_local_renewal_plan']
    for T in old['actual_two_exact_original_template_partitions_and_12_real_native_tip_records']:
        q=T['actual_original_individual_needle_rows'];prior_source[T['variant']]=tuple(np.asarray([x[k]for x in q],'f8')for k in('old_base_m','old_tip_m','actual_local_retirement_years'))
    dates=[]
    for p in prev['actual_source_date_census']:
        age,day=p['age'],p['day'];cache={};cache0={};counts=[0,0,0]
        for q in rows:
            birth=q['actual_exact_original_birth'];yr=math.ceil(birth)
            if not birth<age<q['actual_exact_original_retire']:continue
            k=(q['variant'],yr);T0=prior_source[k[0]]
            if k not in cache0:cache0[k]=C4.old_annual(T0,age,yr,day)
            pb,pt,n0,_=cache0[k];counts[0]+=n0;nn=0
            if q['actual_new_v2_terminal_renewal_eligible']:
                m=(q['variant'],q['actual_source_scale_group'],q['actual_renewal_vigor_class']);g=m+(yr,)
                if g not in cache:cache[g]=evaluate(templates[m],yr,age,day)
                nb,nt,nn,no=cache[g];counts[1]+=nn;counts[2]+=no
            if age==AGE and day==203:
                loc=np.asarray(q['actual_native_world_rest_position_m']);rot=P.euler(q['actual_native_original_rotation_euler']);scale=q['actual_exact_original_site_scale'];P.mark(im0,T0[0],T0[1],loc,rot,scale,C,ortho);P.mark(im1,pb,pt,loc,rot,scale,C,ortho)
                if nn:P.mark(im1,nb,nt,loc,rot,scale,C,ortho)
        assert counts==[p['new_finite_old_needle_count'],p['new_distal_live_needles'],p['new_more_than_55_percent_open_needles']],(age,day,counts,p)
        dates.append(dict(age=age,day=day,actual_exact_V4_needle_open_retire_counts=counts))
        print('actual full calendar',age,day,counts,flush=True)
    projected=P.compare(im0,im1);ready=projected['old_projected_cells_retained_fraction']>=.975 and projected['new_old_projected_occupancy_ratio']>=1.01 and projected['actual_source_envelope_retention_mean']>=.995 and projected['actual_source_envelope_retention_p10']>=.97
    event_blob=(json.dumps(corrected,sort_keys=True,separators=(',',':'))+'\n').encode();reverse=sum(x['actual_animated_face_normal_opposite_full_orientation_witnesses']for x in rec)
    proof=dict(scope='V5.1 distinct source-only exact annual cambium face ownership, physical growth and immutable prior individual needle birth/life schedule; matched old native camera rest source projection distinct from native art.',source_V5_final_geometry_sha256=V5,source_V5_pure_receipt_sha256=P5,source_V4_exact_annual_chronology_sha256=V4,actual_44_shared_recipe_count=len(rec),actual_corrected_final_annual_face_event_count=sum(x['actual_event_face_offset_corrected_rows']for x in rec),actual_original_removed_cap_shifted_event_count=sum(x['actual_old_terminal_cap_shifted_face_rows']for x in rec),actual_all_old_wood_and_recent_real_needle_source_geometry_retained=True,actual_dynamic_shell_triangle_trial_count=sum(x['actual_dynamic_positive_shell_triangle_witnesses']for x in rec),actual_dynamic_min_positive_face_area_m2=min(x['actual_min_positive_animated_triangle_area_m2']for x in rec),actual_dynamic_opposite_full_normal_witness_count=reverse,actual_exact_live_default_wood_clock_per_tip_year=True,actual_all_new_needles_birth_and_retire_exact_V4_counts_all_dates=True,actual_true_needle_normalized_barycentric_source_pose=True,actual_all_exact_V4_calendar_date_counts=dates,actual_same_f423_camera_unoccluded_source_projection={k:v for k,v in projected.items()if k!='source_rows'},actual_candidate_source_density_gate_pass=ready,actual_native_resource_and_artist_acceptance=False,actual_dynamic_fold_gate_pass=reverse==0,actual_offer_for_future_native_only_if_all_physical_gates=ready and reverse==0,actual_recipe_witnesses=rec,local_source_event_cache=dict(name='exact-final-face-growth-owner-events.json',bytes=len(event_blob),sha256=H(event_blob)))
    out.mkdir(mode=0o700)
    with (out/proof['local_source_event_cache']['name']).open('xb')as f:f.write(event_blob)
    f=out/'source-proof.json'
    with f.open('x')as x:json.dump(proof,x,sort_keys=True,indent=2);x.write('\n')
    print(disk(f),f.stat().st_size,proof['local_source_event_cache'],json.dumps(proof['actual_same_f423_camera_unoccluded_source_projection']),reverse,flush=True)
if __name__=='__main__':assert len(sys.argv)==2;main(Path(sys.argv[1]))
