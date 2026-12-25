"""E6 read-only restore discrepancy forensic, not a native acceptance gate.
After actual strict aggregate restore assertion failure, isolate all three
components against accepted per-row baseline and all nine real date receipts.
Second independent scope captures exact fresh initial values only for observed
differing rows, not rerunning the failed proof. No save/render/author.
"""
import sys,json,math,collections
from pathlib import Path
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;BASE=HERE.parent
sys.path.insert(0,str(BASE/'e6-saved-source-per-date-v1'))
import e6_per_date_reopen as Q
R=Q.R;E=Q.E
ROOT=BASE/'rainbow-eucalyptus/native-e6-restore-discrepancy-v2'
OLD=BASE/'rainbow-eucalyptus/native-e6-per-date-reopen-v1'
LAST='840775a9fc888d8b727d05b53676442c2301eea9251456ca6eafeac9b6665f14'
FAIL='f77ef7df385e8822c09cefc22c7488f8a935477ff4fc91fc474922a194f41ee6'
HELD='d1e4a249d5f04358c90ee8c60cdeddd4a3be104f7accec73310956255df7e6b5'
def sha(p):return E.disk(p)
def accepted():
    assert sha(OLD/'restore/native.log')==FAIL and sha(OLD/'restore/Root-Actual-Final-Restore-Held.json')==HELD and not(OLD/'restore/proof.json').exists() and not(OLD/'native-reopen.json').exists()
    prior=Q.prior('restore',LAST);h=json.loads((OLD/'restore/Root-Actual-Final-Restore-Held.json').read_bytes())
    assert h['actual_restore_exit']==17 and not h['actual_restore_proof_present'] and h['actual_restore_log_sha256']==FAIL
    assert h['actual_passed_date_receipts']=={m:sha(OLD/m/'proof.json')for m in Q.DATES[:-1]}
    return prior,h
def final(bpy,before,a):
    S,C,t,p,A,z,az=a;b=before['baseline'];assert b['initial_full_author_ledger']==z['actual_same_original_all_other_native_data']
    first,_=R.evaluated(bpy,A,bpy.context.evaluated_depsgraph_get());assert first==b['same_age_frame43_world_basis_proof']
    for f in Q.FRAMES:
        S.frame_set(f);bpy.context.evaluated_depsgraph_get();print('E6 forensic exact chronological traversal',f,flush=True)
    S.frame_set(43);bpy.context.evaluated_depsgraph_get();print('E6 forensic exact full final snapshot only',flush=True)
    last=R.snapshot(bpy,t,{o.name for o in p},A);oldraw=b['initial_full_author_ledger']
    raw_equal={k:v for k,v in oldraw.items()if k!='same_scene_object_and_action_ledger_sha256'}=={k:v for k,v in last['raw'].items()if k!='same_scene_object_and_action_ledger_sha256'}
    assert oldraw['frame_current']==last['raw']['frame_current']==43
    comp={'source_excluding_only_derived_matrix_local_sha256':(b['source_excluding_only_derived_matrix_local_sha256'],last['source_excluding_only_derived_matrix_local_sha256']),'source_persistent_transform_RNA_and_basis_sha256':(b['source_persistent_transform_RNA_and_basis_sha256'],last['source_persistent_transform_RNA_and_basis_sha256']),'same_age_frame43_world_basis_proof':(b['same_age_frame43_world_basis_proof'],last['phase'])}
    verdict={k:v[0]==v[1]for k,v in comp.items()};phase_diff={k:[b['same_age_frame43_world_basis_proof'].get(k),last['phase'].get(k)]for k in set(b['same_age_frame43_world_basis_proof'])|set(last['phase'])if b['same_age_frame43_world_basis_proof'].get(k)!=last['phase'].get(k)}
    rows=Q.rows_digest(last);olds=b['actual_6416_initial_row_digests'];assert len(rows)==len(olds)==6416 and set(rows)==set(olds)
    known=set(json.loads(Q.RESTORE.read_bytes())['actual_changed_object_names']);assert len(known)==100
    changes={};census=collections.Counter();matrix_anomaly=[]
    for n in sorted(rows):
        x,y=olds[n],rows[n];w=last['world'][n];status='live'if w['actual_source_live']else'dormant_or_render_hidden'
        diff=[a!=b for a,b in zip(x[:3],y[:3])]
        if not x[4]or not y[4]or x[3]!=y[3]:matrix_anomaly.append([n,bool(x[4]),bool(y[4]),bool(x[3]!=y[3]),n in known,status])
        if not any(diff):continue
        r=dict(actual_initial_component_sha256=x[:3],actual_restored_component_sha256=y[:3],actual_changed_components=[a for a,b in zip(('source_fields_except_only_derived_matrix_local','persistent_RNA_transform_and_basis','complete_evaluated_world_and_basis_parent_condition'),diff)if b],actual_live_status=status,actual_axis=w['actual_axis'],actual_hidden=w['actual_render_hidden'],actual_axis_unborn=w['actual_axis_unborn'],actual_axis_retired=w['actual_axis_retired'],actual_previous_dormant_matrix_local_catalog=n in known)
        for name,flag in zip(('source','persistent_transform','evaluated_world'),diff):
            if flag:census[name+'_'+status]+=1
        if diff[0]:r['actual_final_source_fields']={k:v for k,v in last['rows'][n].items()if k!='matrix'}
        if diff[1]:r['actual_final_persistent_RNA_transform_and_basis']=last['transforms'][n]
        if diff[2]:r['actual_final_complete_evaluated_world_row']=w
        changes[n]=r
    reproduced=not all(verdict.values())or not raw_equal or any(x[:3]!=rows[n][:3]for n,x in olds.items())
    print('E6 aggregate components',verdict,'row change census',dict(census),flush=True)
    return dict(scope='Actual restore difference diagnostic only; final native source acceptance still held.',actual_prior_strict_failure_reproduced_in_this_diagnostic=reproduced,actual_all_nine_dates_traversed=list(Q.FRAMES),actual_fresh_initial_world_matched_accepted_baseline=True,actual_raw_source_mesh_and_group_ledger_equal_except_derived_matrix_local_digest=raw_equal,actual_full_initial_raw=oldraw,actual_full_final_raw=last['raw'],actual_aggregate_equality=verdict,actual_aggregate_initial_final={k:list(v)for k,v in comp.items()},actual_phase_summary_differences=phase_diff,actual_per_row_change_census=dict(census),actual_changed_source_transform_or_world_rows=len(changes),actual_changed_rows=changes,actual_derived_matrix_local_anomalies=matrix_anomaly,actual_all_changed_row_names_count=len(changes),actual_native_acceptance=False)
def leaves(a,b,path,out):
    if Q.js(a)==Q.js(b):return
    if isinstance(a,dict)and isinstance(b,dict):
        for k in sorted(set(a)|set(b)):
            if k not in a or k not in b:out.append(dict(field=path+[k],kind='discrete_missing_field',initial=a.get(k),final=b.get(k)));continue
            leaves(a[k],b[k],path+[k],out)
    elif isinstance(a,list)and isinstance(b,list):
        if len(a)!=len(b):out.append(dict(field=path,kind='discrete_length',initial_length=len(a),final_length=len(b)))
        for i,(x,y)in enumerate(zip(a,b)):leaves(x,y,path+[i],out)
    elif isinstance(a,(float,int))and isinstance(b,(float,int))and not isinstance(a,bool)and not isinstance(b,bool):
        if math.isfinite(a)and math.isfinite(b):
            if a==b:
                kind='signed_zero_only'if a==b==0 and math.copysign(1.,a)!=math.copysign(1.,b)else'equal_numeric_representation_only'
                out.append(dict(field=path,kind=kind,initial=a,final=b,absolute_difference=0.))
            else:out.append(dict(field=path,kind='actual_finite_numeric_difference',initial=a,final=b,absolute_difference=abs(float(a)-float(b))))
        else:out.append(dict(field=path,kind='actual_nonfinite_difference',initial=a,final=b))
    else:out.append(dict(field=path,kind='actual_discrete_difference',initial=a,final=b))
def counterpart(bpy,before,a,finalpath,expected):
    assert sha(finalpath)==expected;f=json.loads(finalpath.read_bytes());assert f['actual_native_acceptance']==False and f['native_sha256']==Q.MASTER_SHA and f['actual_all_nine_dates_traversed']==list(Q.FRAMES)
    S,C,t,p,A,z,az=a;b=before['baseline'];phase,world=R.evaluated(bpy,A,bpy.context.evaluated_depsgraph_get(),True);assert phase==b['same_age_frame43_world_basis_proof']
    old=b['actual_6416_initial_row_digests'];ng={};details={};cnt=collections.Counter();maxdiff=collections.defaultdict(float)
    for n,r in sorted(f['actual_changed_rows'].items()):
        o=bpy.data.objects[n];current={}
        if 'actual_final_source_fields'in r:current['source_fields_except_only_derived_matrix_local']={k:v for k,v in R.object_row(o,ng).items()if k!='matrix'}
        if 'actual_final_persistent_RNA_transform_and_basis'in r:current['persistent_RNA_transform_and_basis']=R.static_transform(o)
        if 'actual_final_complete_evaluated_world_row'in r:current['complete_evaluated_world_and_basis_parent_condition']=world[n]
        d={};names=('source_fields_except_only_derived_matrix_local','persistent_RNA_transform_and_basis','complete_evaluated_world_and_basis_parent_condition');finalkeys=('actual_final_source_fields','actual_final_persistent_RNA_transform_and_basis','actual_final_complete_evaluated_world_row')
        for j,(key,k)in enumerate(zip(names,finalkeys)):
            if key not in current:continue
            x=current[key];y=r[k];assert Q.H(Q.js(x))==old[n][j]==r['actual_initial_component_sha256'][j] and Q.H(Q.js(y))==r['actual_restored_component_sha256'][j]
            delta=[];leaves(x,y,[],delta);assert delta
            for t in delta:
                scope=key+' '+r['actual_live_status']+' '+t['kind'];cnt[scope]+=1
                if 'absolute_difference'in t:maxdiff[scope]=max(maxdiff[scope],t['absolute_difference'])
            d[key]=delta
        details[n]=dict(actual_live_status=r['actual_live_status'],actual_axis=r['actual_axis'],actual_previous_dormant_matrix_local_catalog=r['actual_previous_dormant_matrix_local_catalog'],exact_initial_hashes_validated=True,actual_nested_differences=d)
    assert len(details)==f['actual_changed_source_transform_or_world_rows']
    print('E6 exact counterpart actual nested component delta census',dict(cnt),flush=True)
    return dict(scope='Actual fresh initial-to-restored per-component diagnostic; no final source or visual acceptance.',actual_final_diagnostic_sha256=expected,actual_fresh_initial_world_matched_accepted_baseline=True,actual_initial_component_hash_matches_all_accepted_baselines=True,actual_aggregate_equality=f['actual_aggregate_equality'],actual_phase_summary_differences=f['actual_phase_summary_differences'],actual_nested_difference_census=dict(cnt),actual_numeric_absolute_maxima=dict(maxdiff),actual_changed_row_count=len(details),actual_persisted_source_and_evaluated_world_nested_differences=details,actual_native_acceptance=False)
if __name__=='__main__':
    import bpy
    mode,pin,out=sys.argv[sys.argv.index('--')+1:];out=Path(out);assert mode in ('final','initial')and out==ROOT/mode/'proof.json'and not out.exists()
    before,held=accepted();a=Q.inputs(bpy)
    if mode=='final':assert pin==LAST;q=final(bpy,before,a)
    else:q=counterpart(bpy,before,a,ROOT/'final/proof.json',pin)
    assert sha(Q.MASTER)==Q.MASTER_SHA and not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False)
    q.update(mode=mode,native_sha256=Q.MASTER_SHA,source_author_sha256=Q.AUTHOR_SHA,accepted_all_nine_date_receipts=held['actual_passed_date_receipts'],prior_failed_restore_log_sha256=FAIL,diagnostic_complete=True)
    with out.open('x')as f:json.dump(q,f,sort_keys=True,indent=2);f.write('\n')
