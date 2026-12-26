"""Distinct exact per-module calendar and physical gradual-tip projection.
V2 immutable woody/needle source and real prior native f423 camera retained;
V2 stepping age rounded local lookup and fully opened instant new cohorts.
No native launch. Exact source dates, per-needle growth/retirement without
rounded clock cache; no new geometry or claim of physical render quality.
"""
import sys,json,hashlib,math,importlib.util
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;BASE=HERE.parent
DATA='572d62a43cbd75b98c47110db12986b90cb91e436c7e5f78bd08289cb90d867a'
PROOF='80ea80a903b5e3fa1bb85768a69420bd54c3787f1fb78fc5a46b1fbd085f3172'
PRE='791573d839d007e696f401c7c4a6dfded1a2fa5f881fe1551ebcd8e3f06d1b95'
AGE=34.20000076293945

def disk(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def smooth(a):
    c=np.clip(a,0.,1.);return c*c*(3.-2.*c)

def pack(T):
    # Absolute original tip -> newly formed physical primary/lateral support.
    # All decoded source coordinates remain exact. For a new lateral, its
    # source path follows the same primary expansion instead of floating.
    B=[];E=[];A=[];Y=[];S=[];P=[];L=[]
    for tip in T['actual_distinct_native_original_tip_renewal_recipes']:
        for ky in tip['actual_persistent_new_annual_segments']:
            yr=ky['relative_actual_growth_year'];segments=ky['actual_real_new_annual_woody_segments'];parent=np.array(segments[0]['actual_native_source_parent_terminal_tip_m'],'f8')
            for seg in segments:
                rows=seg['actual_source_individual_needle_rows'];start=np.asarray(seg['actual_native_source_parent_terminal_tip_m'],'f8');end=np.asarray(seg['actual_new_persistent_woody_terminal_tip_m'],'f8')
                assert seg['role']=='primary' or np.linalg.norm(start-(parent+(np.asarray(segments[0]['actual_new_persistent_woody_terminal_tip_m'])-parent)*.70))<1e-12
                for r in rows:
                    slot,yy,role,i=r['needle_identity'];assert yy==yr and role==seg['role'];B.append(r['base_local_m']);E.append(r['tip_local_m']);A.append(parent);Y.append(yr);P.append(.047+.14*(i+.43)/len(rows)+(.04 if role=='lateral' else 0));L.append(r['actual_needle_retirement_after_source_years']);S.append(.028*math.sin(slot*1.71+yr*.79+i*.13))
    return tuple(np.asarray(x,'f8')for x in(B,E,A,Y,P,L,S))
def actual_points(T,site_birth,age,day):
    b,t,parent,yr,offset,lifetime,phase=T
    # Existing independent native age held from frame241 and Day 100-365:
    # growth source ages retain exact initial nursery profiles; at a held
    # mature age, Day advances just that living calendar, not original wood.
    clock=age+(day-100.)/365.;start=math.ceil(site_birth)+yr+.13+phase
    born=start+offset;ret=start+lifetime
    live=(clock>born)&(clock<ret)
    if not np.any(live):return np.zeros((0,3)),np.zeros((0,3)),0,0
    # The terminal segment and its lateral attachments unfold from the actual
    # prior woody node, with own shorter opening rather than full length pop.
    woody=smooth((clock-start[live])/.24);needle=smooth((clock-born[live])/.145)
    # Finite old-needle residence and gradual senescence before abscission.
    fading=1.-smooth((clock-(ret[live]-.28))/.28)
    bases=parent[live]+(b[live]-parent[live])*woody[:,None]
    tips=bases+(t[live]-b[live])*needle[:,None]*fading[:,None]
    assert np.isfinite(bases).all() and np.isfinite(tips).all()
    return bases,tips,int(live.sum()),int(np.sum((needle*fading)>.55))

def old_points(T,age,birth,day):
    b,t,life=T;a=age-birth;clock=a+(day-100.)/365.;alive=clock<life;factor=1.-smooth((clock-(life[alive]-.32))/.32)
    return b[alive],b[alive]+(t[alive]-b[alive])*factor[:,None],int(alive.sum())

def main(out):
    assert not out.exists()
    p=BASE/'colorado-blue-spruce/d12-evergreen-cohort-renewal-study-v2'
    assert disk(p/'source-proof.json')==PROOF and disk(p/'actual-v2-evergreen-cohort-renewal-source.json')==DATA
    d=json.loads((p/'actual-v2-evergreen-cohort-renewal-source.json').read_bytes())
    ref=BASE/'spruce-evergreen-cohort-plan-v1/held-f423-source-projection.json';assert disk(ref)==PRE;before=json.loads(ref.read_bytes())
    s=importlib.util.spec_from_file_location('exact_original_projection',BASE/'spruce-evergreen-cohort-plan-v1/project_held_cohort_source.py');proj=importlib.util.module_from_spec(s);s.loader.exec_module(proj)
    cam=BASE/'colorado-blue-spruce/native-official-film-first-d2-v1/film-0203-0001/native-exposures.jsonl';assert disk(cam)==before['actual_prior_native_camera_receipt_sha256']
    er=[json.loads(x)for x in cam.read_text().splitlines()];assert er[1]['source_frame']==423 and er[1]['age_day_wind']['Years']==AGE
    C=np.linalg.inv(np.asarray(er[1]['camera_matrix']));ortho=er[1]['ortho_scale_m'];W=er[0]['width']//2;HH=er[0]['height']//2;im0=np.zeros((HH,W),'i4');im1=np.zeros_like(im0)
    old={};new={};rows=d['actual_exact_original_site_records_with_v2_local_renewal_plan']
    for T in d['actual_two_exact_original_template_partitions_and_12_real_native_tip_records']:
        q=T['actual_original_individual_needle_rows'];old[T['variant']]=tuple(np.asarray([x[k]for x in q],'f8')for k in('old_base_m','old_tip_m','actual_local_retirement_years'))
    for T in d['actual_new_true_tip_multiannual_woody_and_needle_recipes']:
        k=T['variant'],T['scale_class'],T['vigor_class'];assert k not in new;new[k]=pack(T)
    dates=((2.8,100),(6.2,100),(13.2,100),(23.2,100),(AGE,100),(AGE,105),(AGE,148),(AGE,203),(AGE,253),(AGE,307),(AGE,357),(AGE,365))
    proof=[];ranges=[]
    for age,day in dates:
        counts=[0,0,0,0,0]
        for q in rows:
            birth=q['actual_exact_original_birth']
            if not birth<age<q['actual_exact_original_retire']:continue
            T=old[q['variant']];old_b,old_t=T[:2];b,t,retained=old_points(T,age,birth,day);counts[0]+=1;counts[1]+=len(old_b);counts[2]+=retained
            if q['actual_new_v2_terminal_renewal_eligible']:
                k=q['variant'],q['actual_source_scale_group'],q['actual_renewal_vigor_class'];nb,nt,nn,opened=actual_points(new[k],birth,age,day);counts[3]+=nn;counts[4]+=opened
            else:nn=0
            if age==AGE and day==203:
                loc=np.asarray(q['actual_native_world_rest_position_m']);rot=proj.euler(q['actual_native_original_rotation_euler']);scale=q['actual_exact_original_site_scale'];proj.mark(im0,old_b,old_t,loc,rot,scale,C,ortho);proj.mark(im1,b,t,loc,rot,scale,C,ortho)
                if nn:
                    proj.mark(im1,nb,nt,loc,rot,scale,C,ortho);lengths=np.linalg.norm((nt-nb)*scale,axis=1);assert float(lengths.max())<.031 and float(lengths.min())>=0.;ranges.append([float(lengths.min()),float(lengths.max())])
        if age in (2.8,6.2):assert counts[2]==counts[1] and counts[3]==0
        proof.append(dict(actual_source_plant_age=age,actual_source_day=day,original_live_modules_stems=counts[0],old_complete_source_needles=counts[1],finite_living_original_needle_cohorts=counts[2],new_physical_renewal_needle_count=counts[3],new_individual_needles_more_than_55_percent_open=counts[4],live_evergreen_total=counts[2]+counts[3]))
        print(age,day,counts,flush=True)
    result=proj.compare(im0,im1)
    # Gate absolute original silhouette retention and meaningful increase over
    # held actual-rest source study; rank is not inferred optical acceptance.
    ready=result['new_old_projected_occupancy_ratio']>before['source_comparison']['new_old_projected_occupancy_ratio']+.02 and result['actual_source_envelope_retention_mean']>=.965 and result['actual_source_envelope_retention_p10']>=.92
    q=dict(scope='Exact per-site model year and independent Day annual physical cohort source projection; earlier full-growth/rounded-age study remains distinct. No native pixels or scene mutation.',exact_V2_unchanged_tree_source_sha256=DATA,exact_V2_original_coarse_receipt_sha256=PROOF,exact_previous_f423_camera_sha256=disk(cam),actual_original_young_live_needles_exact=True,actual_existing_5488_sites_and_physical_wind_hosts_unchanged=True,actual_no_rounded_age_or_cell_cache=True,actual_independently_evaluated_source_dates=proof,actual_source_GN_bind_formula_transparent=dict(clock='Years + (Day-100)/365',new_annual_terminal_start='ceil(site birth) + relative source year + .13 + local phase',wood_growth='smoothstep((clock-start)/.24)',needle_growth='smoothstep((clock-born)/.145)',needle_senescence='1-smoothstep((clock-(retire-.28))/.28)'),actual_mature_new_needle_physical_length_m=[min(x[0]for x in ranges),max(x[1]for x in ranges)],actual_source_f423_projection={k:v for k,v in result.items()if k!='source_rows'},actual_offer_for_conditional_native_visual_review=ready,actual_native_artist_acceptance=False)
    with out.open('x')as f:json.dump(q,f,sort_keys=True,indent=2);f.write('\n')
    print(disk(out),out.stat().st_size,json.dumps(q['actual_source_f423_projection']),ready,flush=True)
if __name__=='__main__':assert len(sys.argv)==2;main(Path(sys.argv[1]))
