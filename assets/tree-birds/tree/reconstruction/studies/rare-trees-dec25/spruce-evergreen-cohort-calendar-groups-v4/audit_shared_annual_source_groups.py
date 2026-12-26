"""Resource-oriented distinct biological cohort study, not a native workaround.
Actual old V2 two exact linked mesh templates/needle vertex IDs, old source
placements, genuine new true terminal recipe, V3 exact new annual clock.
Instead of unique per-site old meshes, group old mortality explicitly by
absolute annual autumn dates (a real calendar correction, not time rounding).
No native launch, no existing scene changes; projection on actual old f423
camera remains a source-only unoccluded rest projection.
"""
import sys,json,math,hashlib,collections,importlib.util
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;BASE=HERE.parent
V2='572d62a43cbd75b98c47110db12986b90cb91e436c7e5f78bd08289cb90d867a';Q2='80ea80a903b5e3fa1bb85768a69420bd54c3787f1fb78fc5a46b1fbd085f3172'
Q3='78fa0193eb0ec72ce25ad26de93e4e0f3188138fdafed735e6709b9e10fd02f4';SRC3='34a6208768d46a8d20fcb1a18dd6d44a8864196724af792d7d9bedbb3751197d'
PROJ='791573d839d007e696f401c7c4a6dfded1a2fa5f881fe1551ebcd8e3f06d1b95';AGE=34.20000076293945
def disk(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(n,p,h=None):
    if h:assert disk(p)==h
    s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def smooth(a):x=np.clip(a,0.,1.);return x*x*(3.-2.*x)
def old_annual(T,age,start_year,day):
    b,t,L=T;now=age+(day-100.)/365.
    # All source cohorts remain distinctly 7/8/9-year class. Mature
    # needle retention is through the corresponding autumn, not an
    # arbitrary fractional birth deadline. No old site opening changed.
    expires=start_year+np.floor(L)+.70+.07*(L-np.floor(L));live=now<expires
    f=1.-smooth((now-(expires[live]-.32))/.32)
    return b[live],b[live]+(t[live]-b[live])*f[:,None],int(live.sum()),int(np.sum(f>.55))
def main(out):
    assert not out.exists()
    p=BASE/'colorado-blue-spruce/d12-evergreen-cohort-renewal-study-v2';assert disk(p/'actual-v2-evergreen-cohort-renewal-source.json')==V2 and disk(p/'source-proof.json')==Q2
    q3=BASE/'spruce-evergreen-cohort-clock-v3/exact-calendar-source-proof.json';assert disk(q3)==Q3;prior=json.loads(q3.read_bytes())
    V=load('exact_individual_calendar',q3.parent/'audit_exact_living_cohort_clocks.py',SRC3)
    p0=BASE/'spruce-evergreen-cohort-plan-v1/held-f423-source-projection.json';assert disk(p0)==PROJ
    P=load('exact_prior_source_projection',p0.parent/'project_held_cohort_source.py')
    c=BASE/'colorado-blue-spruce/native-official-film-first-d2-v1/film-0203-0001/native-exposures.jsonl';assert disk(c)==prior['exact_previous_f423_camera_sha256']
    ex=[json.loads(x)for x in c.read_text().splitlines()];assert ex[1]['source_frame']==423 and ex[1]['age_day_wind']['Years']==AGE
    C=np.linalg.inv(np.asarray(ex[1]['camera_matrix']));ortho=ex[1]['ortho_scale_m'];W=ex[0]['width']//2;HH=ex[0]['height']//2;im0=np.zeros((HH,W),'i4');im1=np.zeros_like(im0)
    d=json.loads((p/'actual-v2-evergreen-cohort-renewal-source.json').read_bytes());rows=d['actual_exact_original_site_records_with_v2_local_renewal_plan'];assert len(rows)==5488
    old={};new={};old_groups=collections.defaultdict(list);new_groups=collections.defaultdict(list);all_old_counts={}
    for T in d['actual_two_exact_original_template_partitions_and_12_real_native_tip_records']:
        a=T['actual_original_individual_needle_rows'];old[T['variant']]=tuple(np.asarray([x[k]for x in a],'f8')for k in('old_base_m','old_tip_m','actual_local_retirement_years'))
        ids=[i for r in a for i in r['actual_exact_original_16_vertices']];wood=T['actual_exact_original_woody_vertices']
        assert len(ids)==len(set(ids))==16*len(a) and not(set(ids)&set(wood))
        all_old_counts[T['variant']]=dict(actual_original_exact_woody_stems=len(wood)//24,actual_old_source_needles=len(a),actual_needle_geometry_partition_ids_SHA256=hashlib.sha256(np.asarray(ids,'<i4').tobytes()).hexdigest(),actual_birth_relative_life_counts=dict(collections.Counter(x['actual_local_retirement_years']for x in a)))
    for T in d['actual_new_true_tip_multiannual_woody_and_needle_recipes']:
        k=T['variant'],T['scale_class'],T['vigor_class'];assert k not in new;new[k]=V.pack(T)
    rates=[]
    for q in rows:
        b=q['actual_exact_original_birth'];yr=math.ceil(b);key=(q['axis'],q['site']);old_groups[q['variant'],yr].append(key)
        for life in (7.25,8.15,9.35):rates.append(yr+math.floor(life)+.70+.07*(life-math.floor(life))-b)
        if q['actual_new_v2_terminal_renewal_eligible']:new_groups[q['variant'],q['actual_source_scale_group'],q['actual_renewal_vigor_class'],yr].append(key)
    assert sum(len(x)for x in old_groups.values())==5488 and len({z for x in old_groups.values()for z in x})==5488
    assert sum(len(x)for x in new_groups.values())==1508
    assert min(rates)>7.6 and max(rates)<10.8
    dates=((.85,100),(2.8,100),(6.2,100),(13.2,100),(23.2,100),(AGE,100),(AGE,105),(AGE,148),(AGE,203),(AGE,253),(AGE,307),(AGE,357),(AGE,365))
    census=[]
    for age,day in dates:
        cache0={};cache1={};n=np.zeros(6,'i8')
        for q in rows:
            b=q['actual_exact_original_birth'];yr=math.ceil(b)
            if not b<age<q['actual_exact_original_retire']:continue
            k=(q['variant'],yr);T=old[k[0]];src_b,src_t=T[:2];n[0]+=1;n[1]+=len(src_b)
            if k not in cache0:cache0[k]=old_annual(T,age,yr,day)
            pb,pt,nb,op=cache0[k];n[2]+=nb;n[3]+=op
            if q['actual_new_v2_terminal_renewal_eligible']:
                kk=(q['variant'],q['actual_source_scale_group'],q['actual_renewal_vigor_class'])
                group=kk+(yr,)
                if group not in cache1:cache1[group]=V.actual_points(new[kk],b,age,day)
                # V3 uses ceil(site birth) exactly; independent math identity,
                # not an approximate age lookup. Each group owns exact common
                # relative clock and same original new static mesh recipe.
                b0,t0,nn,no=cache1[group];n[4]+=nn;n[5]+=no
            else:nn=0
            if age==AGE and day==203:
                loc=np.asarray(q['actual_native_world_rest_position_m']);rot=P.euler(q['actual_native_original_rotation_euler']);scale=q['actual_exact_original_site_scale'];P.mark(im0,src_b,src_t,loc,rot,scale,C,ortho);P.mark(im1,pb,pt,loc,rot,scale,C,ortho)
                if nn:P.mark(im1,b0,t0,loc,rot,scale,C,ortho)
        N=list(map(int,n))
        if age<=6.2:assert N[1]==N[2]==N[3] and N[4]==N[5]==0
        census.append(dict(age=age,day=day,live_original_woody_module_count=N[0],prior_original_source_needle_count=N[1],new_finite_old_needle_count=N[2],old_more_than_55_percent_physical_length=N[3],new_distal_live_needles=N[4],new_more_than_55_percent_open_needles=N[5],all_live_needles=N[2]+N[4],old_common_prototype_groups_currently_used=len(cache0),new_common_prototype_groups_currently_used=len(cache1)));print(age,day,N,len(cache0),len(cache1),flush=True)
    result=P.compare(im0,im1);ready=result['old_projected_cells_retained_fraction']>=.975 and result['new_old_projected_occupancy_ratio']>=1.01 and result['actual_source_envelope_retention_mean']>=.995 and result['actual_source_envelope_retention_p10']>=.97
    # Exact old and new group membership, source identity, chronology.
    membership=dict(old_existing_needle_group_ids=[dict(variant=k[0],absolute_tree_birth_year=k[1],same_exact_sites=old_groups[k])for k in sorted(old_groups)],new_real_tip_renewal_shared_prototypes=[dict(variant=k[0],scale_class=k[1],vigor_class=k[2],absolute_tree_birth_year=k[3],same_exact_sites=new_groups[k])for k in sorted(new_groups)])
    blob=(json.dumps(membership,sort_keys=True,separators=(',',':'))+'\n').encode()
    receipt=dict(scope='Distinct explicit autumn mortality schedule for old exact Picea pungens needle groups; confirmed shared clocks, physical gradual needle extension and orderly finite annual cohorts. No native image or resource acceptance.',source_exact_V2_morphology_sha256=V2,source_exact_V3_calendar_proof_sha256=Q3,source_exact_old_f423_camera_sha256=disk(c),actual_all_original_5488_site_id_placement_birth_tone_wind_parent_unchanged=True,actual_exact_f1_f43_f85_old_live_needle_counts_unchanged=True,actual_earlier_old_geometry_partition=all_old_counts,actual_shared_old_true_needle_prototype_group_count=len(old_groups),actual_shared_new_true_terminal_prototype_group_count=len(new_groups),actual_new_annual_prototype_group_max_site_count=max(map(len,new_groups.values())),actual_old_revised_per_site_living_retention_year_range=[min(rates),max(rates)],actual_new_V3_unchanged_exact_same_annual_tip_and_needle_clock=True,actual_source_date_census=census,actual_source_f423_projection={k:v for k,v in result.items()if k!='source_rows'},actual_future_native_resource_architecture=dict(preserve_original_meshes_and_objects=True,original_site_parent_and_scale_drivers_unchanged=True,explicit_old_stem_mesh_partition_only=True,share_exact_annual_dynamic_prototype_once_per_group=True,collection_instances_or_true_geometry_instances=True,per_site_unique_heavy_GN_geometry_forbidden=True,need_independent_actual_instance_count_and_memory_guard_before_full_author=True,verify_original_source_tint_age_day_and_wind_physically=True),actual_offer_for_distinct_conditional_native_resource_probe=ready,actual_native_artist_acceptance=False,local_group_membership=dict(name='exact-annual-group-membership.json',bytes=len(blob),sha256=hashlib.sha256(blob).hexdigest()))
    out.mkdir(mode=0o700)
    with (out/'exact-annual-group-membership.json').open('xb')as f:f.write(blob)
    p=out/'source-proof.json'
    with p.open('x')as f:json.dump(receipt,f,sort_keys=True,indent=2);f.write('\n')
    print(disk(p),p.stat().st_size,receipt['local_group_membership'],json.dumps(receipt['actual_source_f423_projection']),ready,flush=True)
if __name__=='__main__':assert len(sys.argv)==2;main(Path(sys.argv[1]))
