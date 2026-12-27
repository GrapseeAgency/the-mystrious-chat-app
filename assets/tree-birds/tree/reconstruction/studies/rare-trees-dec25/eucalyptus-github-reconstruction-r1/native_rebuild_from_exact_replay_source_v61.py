"""Root-coordinated fresh E5 source reconstruction + positive root chart,
late finite adult bole taper and physical paper-roll source targets.
This never reuses or purports to restore historical E9/E10 native bytes.
Historical exact stock/gates stay unchanged. Author only, no render.
Every cache regenerated locally by independently pinned readable sources.
"""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;sys.dont_write_bytecode=True;sys.path.insert(0,str(HERE));BASE=HERE.parent;E5=BASE/'rainbow-eucalyptus/revision-e5';SRC=E5/'Source'
def H(b):return hashlib.sha256(b).hexdigest()
def sha(p):return H(Path(p).read_bytes())
def saved(a):return np.asarray(a,dtype='<f4').tobytes()
def points(key):
    a=np.empty(len(key.data)*3,dtype='<f4');key.data.foreach_get('co',a);return a.tobytes()
def clock_smooth(x):return f'({x}*{x}*(3-2*{x}))'
def load(cache,chart,late,peel):
    rp=json.loads((cache/'replay-proof.json').read_bytes());assert rp['historical_source_comparison']and all(rp['historical_source_comparison'][x]for x in ('geometry_digest_equal','primary_atlas_digest_equal','neighbor_atlas_digest_equal'))
    source=E5/'checks/source-checkpoint.json';m=json.loads(source.read_bytes());actual={}
    for r in m['paths']:
        if r['path'].startswith('Source/'):
            p=E5/r['path'];assert p.is_file()and not p.is_symlink()and p.stat().st_size==r['bytes']and sha(p)==r['sha256'];actual[p.name]=r['sha256']
    assert actual==rp['actual_source_pins'] and len(actual)==12
    raw=(cache/'source-expectations.json').read_bytes();assert H(raw)==rp['actual_cache_sha256'];q=json.loads(raw);assert q['source_pins']==actual
    B=q['blueprint'];assert len(B['full'])==22913 and len(B['ribbons'])==48 and len(q['branches'])==122
    for name,slot,h in [('phase-primary.raw','tex',rp['primary_atlas_sha256']),('phase-neighbor.raw','tex2',rp['neighbor_atlas_sha256'])]:
        data=(cache/name).read_bytes();assert H(data)==h and len(data)==3072*768*4;B['bark_field'][slot]=np.frombuffer(data,'u1').reshape(3072,768,4)
    q['source_ledger_sha256']=H(json.dumps(q['source_ledger'],sort_keys=True,separators=(',',':')).encode())
    rc=json.loads((chart/'source-proof.json').read_bytes());lc=json.loads((late/'source-proof.json').read_bytes());pc=json.loads((peel/'source-proof.json').read_bytes());assert rc['actual_candidate_ready']and lc['actual_candidate_ready']and rc['source_cache_sha256']==rp['actual_cache_sha256']and lc['actual_source_cache_sha256']==rp['actual_cache_sha256']and lc['source_root_chart_sha256']==sha(chart/'source-proof.json')and pc['source_cache_sha256']==rp['actual_cache_sha256']and pc['source_actual_selected_count']==48
    a=(chart/'new-root-full.f32').read_bytes();b=(late/'new-adult-bole-root-target.f32').read_bytes();c=(peel/'new-curl-pose.f32').read_bytes();assert H(a)==rc['actual_new_root_pose_sha256']and H(b)==lc['actual_new_taper_sha256']and H(c)==pc['actual_new_pose_sha256'];assert len(a)==len(b)==22913*12 and len(c)==48*902*12
    return q,(a,b,c),dict(source_replay_sha256=sha(cache/'replay-proof.json'),root_chart_sha256=sha(chart/'source-proof.json'),adult_bole_sha256=sha(late/'source-proof.json'),paper_roll_sha256=sha(peel/'source-proof.json'))
def install_derived(bpy,S,D,C,driver,VA,VD,expected,payload,receipts):
    B=expected['blueprint'];trunk=D.objects['Wood continuous bole · shared annual rings'];K=trunk.data.shape_keys.key_blocks
    assert len(K)==3 and points(K[0])==saved(B['thin'])and points(K[1])==saved(B['full'])and points(K[2])==saved(B['root_full'])
    a,b,c,correction=payload;old=K[2];r4=trunk.shape_key_add(name='Replayed source R4 monotic living root chart');r4.relative_key=old;r4.data.foreach_set('co',np.frombuffer(a,'<f4'))
    v='min(1,max(0,a/27.5))';u='min(1,max(0,(a-.8)/3.6))';l='min(1,max(0,(a-1.65)/1.15))';g=f'({v}*(.60+.40*{v}))';expr=f'{g}*{clock_smooth(u)}*{clock_smooth(l)}';assert len(expr)<256;driver(r4,'value',expr,VA)
    adult=trunk.shape_key_add(name='Replayed mature root-supported basal taper');adult.relative_key=r4;adult.data.foreach_set('co',np.frombuffer(b,'<f4'));l2='min(1,max(0,(a-12)/5.5))';expr2=f'{g}*{clock_smooth(l2)}';assert len(expr2)<256;driver(adult,'value',expr2,VA)
    assert points(r4)==a and points(adult)==b and points(old)==saved(B['root_full'])
    actual_roll=[];actual_clear=[];n=902*12;m=451*12
    for i,r in enumerate(B['ribbons']):
        o=D.objects[f'Actual loose bark ribbon E {i:03d}'];ks=o.data.shape_keys.key_blocks;assert len(ks)==3 and points(ks[0])==saved(r['thin'])and points(ks[1])==saved(r['full'])and points(ks[2])==saved(r['curl'])
        prior=ks[2];fc=[x for x in o.data.shape_keys.animation_data.drivers if x.data_path==prior.path_from_id('value')];assert len(fc)==1 and fc[0].driver.is_simple_expression
        new=o.shape_key_add(name='Replayed physical curled free paper margin');new.relative_key=prior;raw=c[i*n:(i+1)*n];new.data.foreach_set('co',np.frombuffer(raw,'<f4'));driver(new,'value',fc[0].driver.expression,VD);assert points(new)==raw and points(prior)==saved(r['curl']);actual_roll.append(H(raw))
        offset=np.frombuffer(correction[i*m:(i+1)*m],'<f4').reshape(451,3)
        offset=np.concatenate((offset,offset),axis=0)
        target=(np.frombuffer(raw,'<f4').reshape(902,3).astype('f8')+offset.astype('f8')).astype('<f4').tobytes()
        clearance=o.shape_key_add(name='Paired local paper skin clearance');clearance.relative_key=new
        clearance.data.foreach_set('co',np.frombuffer(target,'<f4'));driver(clearance,'value',g,VA)
        assert points(clearance)==target and points(new)==raw;actual_clear.append(H(target))
    for o in [trunk]+[D.objects[f'Actual loose bark ribbon E {i:03d}']for i in range(48)]:
        anim=o.data.shape_keys.animation_data;assert anim and all(f.driver.is_simple_expression for f in anim.drivers)
    S.name='Rainbow Eucalyptus | new exact source replay with R4 roots and actual rolled bark';S['source_rebuild_native_candidate_only']=True;S['historical_E9_native_recovered']=False
    fact=dict(scope='Fresh native source candidate author, not old master recovery, no independent or optical acceptance.',source_receipts=receipts,actual_original_source_keys_retained=True,actual_source_root_chart_sha256=H(a),actual_source_late_bole_sha256=H(b),actual_48_physical_sheet_pose_sha256=actual_roll,actual_48_paired_clearance_targets_sha256=actual_clear,actual_original_sheet_phase_and_pose_keys_exact=True,actual_original_camera_and_growth_source_untouched=True)
    D.texts.new('Fresh source replay derived shape key custody').write(json.dumps(fact,sort_keys=True,indent=2));S.frame_set(43)
    return fact

def main():
    ap=argparse.ArgumentParser();ap.add_argument('out',type=Path);ap.add_argument('cache',type=Path);ap.add_argument('chart',type=Path);ap.add_argument('late',type=Path);ap.add_argument('peel',type=Path);ap.add_argument('combined',type=Path);ap.add_argument('fields',type=Path);ap.add_argument('clearance',type=Path);ap.add_argument('cohorts',type=Path);ap.add_argument('secondary',type=Path);ap.add_argument('broad',type=Path);ap.add_argument('rootflank',type=Path);ap.add_argument('relief',type=Path);ap.add_argument('separation',type=Path);ap.add_argument('shell',type=Path);ap.add_argument('--permit',required=True);u=ap.parse_args(sys.argv[sys.argv.index('--')+1:]);assert u.permit=='ROOT_COORDINATED_FRESH_E5_REPLAY_SOURCE_ONLY_AUTHOR' and not u.out.exists()
    import bpy
    assert not bpy.context.preferences.filepaths.use_scripts_auto_execute
    q,pins,receipts=load(u.cache,u.chart,u.late,u.peel)
    combined=json.loads((u.combined/'source-proof.json').read_bytes());assert combined['actual_candidate_ready']and combined['actual_held_patch_phase_count']==0 and combined['actual_measured_patch_phase_count']==240 and combined['actual_adult_source_receipt']==receipts['adult_bole_sha256'] and combined['actual_roll_source_receipt']==receipts['paper_roll_sha256'] and combined['actual_old_inherited_source_contact_count']==combined['actual_new_source_contact_count'];receipts['combined_mature_source_gate_sha256']=sha(u.combined/'source-proof.json')
    fields=json.loads((u.fields/'source-proof.json').read_bytes());assert fields['actual_phase_and_palette_unchanged']and fields['source_replay_sha256']==receipts['source_replay_sha256'];receipts['age_specific_material_source_sha256']=sha(u.fields/'source-proof.json')
    clear=json.loads((u.clearance/'source-proof.json').read_bytes());cr=(u.clearance/'paired-host-normal-correction.f32').read_bytes()
    assert clear['actual_candidate_ready'] and clear['actual_held_sheet_count']==0 and clear['actual_new_violation_count']==0 and clear['actual_original_violation_count']>0
    assert clear['actual_late_source_receipt_sha256']==receipts['adult_bole_sha256'] and clear['actual_roll_source_receipt_sha256']==receipts['paper_roll_sha256'] and clear['source_cache_sha256']==json.loads((u.cache/'replay-proof.json').read_bytes())['actual_cache_sha256']
    assert len(cr)==48*451*12 and H(cr)==clear['actual_paired_correction_sha256']
    receipts['mature_paired_sheet_clearance_gate_sha256']=sha(u.clearance/'source-proof.json');pins=(*pins,cr)
    from native_age_specific_strata_from_exact_fields_v50 import add_mats
    from native_install_v43_additive_peel_cohorts_v432 import add_mature_sheets
    from native_install_v44_small_torn_flakes import add_secondary_flakes
    from native_install_v45_broad_primary_laminae import add_broad_primary_laminae
    from native_install_v46_actual_root_flank_crest import add_root_flanks
    from native_install_v49_actual_day_cortex_relief import install_relief
    from native_install_v61_temporally_separated_host_bound_cortex import add_shells
    def install_all_derived(*args):
        original=install_derived(*args);bpy0,S,D,C,driver,VA,VD,expected,payload,receipts=args
        new=add_mature_sheets(bpy0,S,D,C,driver,VA,VD,expected,u.cohorts)
        secondary=add_secondary_flakes(bpy0,S,D,C,driver,VA,VD,expected,u.secondary);broad=add_broad_primary_laminae(bpy0,S,D,C,driver,VA,VD,expected,u.broad);root=add_root_flanks(bpy0,S,D,C,driver,VA,u.rootflank);relief=install_relief(bpy0,S,D,C,driver,VA,VD,u.relief,u.separation);shell=add_shells(bpy0,S,D,C,driver,VA,VD,u.shell);S.name='Rainbow Eucalyptus | fresh V61 true host-bound older cortex, physical paper edges, living fissures and roots';S.frame_set(43);bpy0.context.view_layer.update()
        original['actual_additional_mature_source_native_receipt']=new;original['actual_secondary_older_flake_source_native_receipt']=secondary;original['actual_broad_primary_source_native_receipt']=broad;original['actual_root_flank_crest_source_native_receipt']=root;original['actual_living_cortex_geometric_relief_receipt']=relief;original['actual_host_bound_retained_cortex_receipt']=shell
        return original
    def install_material(*args):
        result=add_mats(*args,u.fields,u.cache,q);return result
    src=SRC/'build_tree.py';text=src.read_text();original='from load_e5_cache import load as load_source_cache\nEXPECTED=load_source_cache(ARGS[2],ARGS[3],R)';new='EXPECTED=REPLAY_EXPECTED';assert text.count(original)==1;text=text.replace(original,new)
    anchor='bpy.ops.wm.save_as_mainfile(filepath=str(OUT.resolve()),compress=True,check_existing=False)';assert text.count(anchor)==1;text=text.replace(anchor,'REPLAY_MATERIAL_RECEIPT=INSTALL_NEW_MATERIAL(bpy,material,ramp,driver,VA,VD)\nREPLAY_NATIVE_RECEIPT=INSTALL_REPLAY_DERIVED(bpy,S,D,C,driver,VA,VD,EXPECTED,REPLAY_PAYLOAD,REPLAY_RECEIPTS)\n'+anchor)
    # Distinct fresh author entry with two explicit reviewed source boundary
    # substitutions. Original source file/gates and original native hash not
    # modified or claimed. Before save independently verify literal key data.
    sys.argv=[sys.argv[0],'--','eucalyptus',str(u.out),str(u.cache),q['source_ledger_sha256']];context=dict(__file__=str(src),__name__='__main__',REPLAY_EXPECTED=q,INSTALL_REPLAY_DERIVED=install_all_derived,INSTALL_NEW_MATERIAL=install_material,REPLAY_PAYLOAD=pins,REPLAY_RECEIPTS=receipts);exec(compile(text,str(src),'exec'),context)
    proof=context['REPLAY_NATIVE_RECEIPT'];proof['actual_material_author_receipt']=context['REPLAY_MATERIAL_RECEIPT'];proof.update(actual_native_author_file_sha256=sha(u.out),actual_native_author_bytes=u.out.stat().st_size);print(json.dumps(proof,sort_keys=True),flush=True)
if __name__=='__main__':main()
