"""Assemble exact ordinary source replay contract from actual source
files and verified current pure generated caches. This is a manifest
builder/audit, not a replay, native author, network or publication."""
import argparse,ast,hashlib,json
from pathlib import Path
def H(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def J(p):return json.loads(p.read_bytes())
def main(root,work,out):
    assert not out.exists();E='eucalyptus-github-reconstruction-r1/';D='fresh-replay-native-root-lane-v1/';F='rainbow-eucalyptus/revision-e5/Source/'
    old=root/(D+'euc_v49_pure_cold_source_contract_draft.json');m=J(old);assert H(old)=='b6e731565040be29cc1bbbe0ff73193b8828c944075b86d3a730073d684e232f'
    inputs={};generated=[]
    def add(n,pin=None):
        p=root/n;assert p.is_file()and not p.is_symlink();r={'path':n,'bytes':p.stat().st_size,'sha256':H(p)}
        if pin:assert r=={k:pin[k]for k in r},(n,r,pin)
        inputs[n]=r
    for r in m['inputs']:add(r['path'],r)
    add(D+'euc_v49_pure_cold_source_contract_draft.json');add(D+'cold_replay_euc_v49_pure_source_draft.py')
    oldscript=ast.parse((root/(D+'cold_replay_euc_v49_pure_source_draft.py')).read_text());steps0=next(ast.literal_eval(n.value)for n in ast.walk(oldscript)if isinstance(n,ast.Assign)and any(isinstance(x,ast.Name)and x.id=='steps'for x in n.targets))
    dirs={'cache':'euc-e5-source-rebuild-r1','chart':'euc-e5-positive-root-chart-r4','late':'euc-e5-late-bole-r2','peel':'euc-e5-physical-roll-r1','combined':'euc-e5-combined-mature-r1','fields':'euc-e5-age-specific-strata-r1','clearance':'euc-e5-close-paper-source-r1','additional-peels':'euc-v43-additive-peels-source','independent-peel-age-layer':'euc-v43-independent-peel-age-layer-source','secondary-flakes':'euc-v44-secondary-flakes-source','secondary-witness':'euc-v44-secondary-flakes-all-witness-source','pale-weather-bounds':'euc-v44-pale-weather-bounds-source','broad-primary':'euc-v45-broad-primary-lamina-source','broad-witness':'euc-v45-broad-primary-lamina-witness-source','root-flank':'euc-v46-root-tube-crest-source-v4','cohort-material':'euc-v48-real-cohort-pigment-source','living-relief':'euc-v49-real-cortex-relief-source-v2','relief-separation':'euc-v49-relief-paper-separation-source'}
    # Actual existing V49 contract exact generated rows; do not silently
    # accept another original stage artifact with similar name.
    for r in m['generated_exact_expected']:
        p=work/dirs[r['stage']]/r['filename'];assert p.is_file()and p.stat().st_size==r['bytes']and H(p)==r['sha256'],p;generated.append({'stage':r['stage'],'filename':r['filename'],'bytes':r['bytes'],'sha256':r['sha256']})
    steps=[{'label':n,'script':E+s,'arguments':['cache:'+x for x in deps]+['cache:'+n],'created_directory':n,'wall_seconds':1200 if n in ('additional-peels','independent-peel-age-layer','secondary-flakes','secondary-witness','broad-primary','broad-witness','living-relief','relief-separation')else 600,'expected_outputs':['cache:'+r['stage']+'/'+r['filename']for r in generated if r['stage']==n]}for n,s,deps in steps0]
    def add_file(stage,filename,actual):
        p=actual;assert p.is_file()and not p.is_symlink();r={'stage':stage,'filename':filename,'bytes':p.stat().st_size,'sha256':H(p)};assert not any((x['stage'],x['filename'])==(stage,filename)for x in generated);generated.append(r);return 'cache:'+stage+'/'+filename
    def stage(label,script,args,folder,names,wall=600):
        add(E+script)
        outputs=[add_file(label,n,work/folder/n)for n in names]
        steps.append({'label':label,'script':E+script,'arguments':args+['cache:'+label],'created_directory':label,'wall_seconds':wall,'expected_outputs':outputs})
    def file_step(label,script,args,stage0,filename,actual,make=None,wall=600):
        add(E+script);output=add_file(stage0,filename,actual);steps.append({'label':label,'script':E+script,'arguments':args+[output],'created_directory':None,'precreate_directory':make,'wall_seconds':wall,'expected_outputs':[output]})
    C=lambda *x:['cache:'+n for n in x]
    stage('cohort-material-v50','audit_v50_real_exposed_cortex_pigment_v2.py',C('cache','fields'),'euc-v50-exposed-cortex-source-material-audit-v2',['source-proof.json'])
    base=C('cache','chart','late','root-flank','living-relief','peel','clearance','independent-peel-age-layer','secondary-witness','broad-witness')
    stage('shell-v61','derive_v61_weather_phase_metric_raised_free_lip_cortex.py',base,'euc-v61-weather-phase-metric-raised-free-lip-cortex-source',['new-host-bound-cortical-shell-source.json','source-proof.json'],1200)
    file_step('shell-v61-swept','verify_v61_actual_swept_host_source_and_visibility.py',base+C('shell-v61'),'shell-v61-swept','source-proof.json',root/(E+'v61-actual-swept-host-source-and-visibility-proof.json'),'shell-v61-swept',1200)
    camera=D+'eucalyptus-v49-actual-f423-optic-receipt.json';add(camera);assert inputs[camera]['sha256']=='b31d78f4daa1c551806b4408754cdb4c23995427cf6c39103e08e77ccb24da6f'
    projection=C('cache','root-flank','living-relief','peel','clearance','independent-peel-age-layer','secondary-witness','broad-witness','shell-v61')
    stage('shell-v61-projection','forecast_v61_actual_host_shell_source_projection.py',projection+['source:'+camera],'euc-v61-host-bound-cortex-projection-source',['source-proof.json'])
    stage('root-v62','derive_v62_young_true_root_foot_source.py',C('cache','chart'),'euc-v62-young-root-foot-source',['young-root-foot-target.f32','source-proof.json'])
    file_step('root-v62-independent','audit_v62_young_root_foot_3d_source.py',C('cache','chart','root-v62'),'root-v62','independent-3d-proof.json',work/'euc-v62-young-root-foot-source/independent-3d-proof.json')
    stage('shell-v63','derive_v63_real_inset_torn_cortex_margin_source.py',C('shell-v61'),'euc-v63-real-inset-torn-cortex-source',['actual-refined-real-shell-source.json','source-proof.json'])
    add(E+'derive_v631_exact_boundary_convex_support.py')
    expected=[add_file('shell-v631',n,work/'euc-v631-exact-boundary-convex-source'/n)for n in ('actual-refined-real-shell-source.json','source-proof.json')]
    held=add_file('shell-v63','held-exact-positive-support-proof.json',work/'euc-v63-real-inset-torn-cortex-source/held-exact-positive-support-proof.json')
    steps.append({'label':'shell-v631','script':E+'derive_v631_exact_boundary_convex_support.py','arguments':C('shell-v61','shell-v63','shell-v631')+[held],'created_directory':'shell-v631','wall_seconds':600,'expected_outputs':expected+[held]})
    stage('fibres-v64','derive_v64_actual_cortex_fibre_chart_source.py',C('shell-v61','shell-v63'),'euc-v64-actual-cortex-fibre-chart-source',['actual-original-metric-fibre-fields.json','actual-refined-metric-fibre-fields.json','source-proof.json'])
    stage('fibres-v641','derive_v64_actual_cortex_fibre_chart_source.py',C('shell-v61','shell-v631'),'euc-v641-exact-cortex-fibre-chart-source',['actual-original-metric-fibre-fields.json','actual-refined-metric-fibre-fields.json','source-proof.json'])
    file_step('shell-v631-swept','audit_v631_v64_exact_inherited_swept_envelopes.py',C('shell-v61','shell-v631','fibres-v641','shell-v61-swept/source-proof.json'),'shell-v631','independent-exact-inherited-sweep-proof.json',work/'euc-v631-exact-boundary-convex-source/independent-exact-inherited-sweep-proof.json')
    stage('shell-v631-projection','forecast_v631_actual_torn_shell_retained_projection.py',projection+C('shell-v631')+['source:'+camera],'euc-v631-actual-torn-shell-retained-projection-source',['source-proof.json'])
    stage('mineral-v66','derive_v66_actual_living_cortex_mineral_grain_source.py',C('cache','fields'),'euc-v66-actual-living-cortex-mineral-grain-source',['actual-metric-living-cortex-mineral-grain.raw','source-proof.json'])
    stage('leaf-v67','derive_v67_actual_juvenile_ovate_leaf_source.py',['source:'+F+'build_tree.py'],'euc-v67-actual-juvenile-ovate-leaf-source',['actual-closed-juvenile-ovate-leaf-source.json','source-proof.json'])
    file_step('leaf-v67-owner-scope','audit_v67_actual_early_leaf_owner_scope.py',['source:'+F+'build_tree.py']+C('leaf-v67'),'leaf-v67','actual-early-owner-scope-proof.json',work/'euc-v67-actual-juvenile-ovate-leaf-source/actual-early-owner-scope-proof.json')
    # Actual ordinary native/source companion files for V65 source author
    # and future V66/V67 independent patch helpers, plus exact source
    # receipts. Pure replay never imports/launches Blender or these guards.
    manifests=['v49-integrated-bark-root-source-checkpoint-manifest.json','v61-physical-raised-cortex-metric-source-native-checkpoint-manifest.json','v611-distinct-static-scope-source-checkpoint-manifest.json','v62-young-real-root-foot-source-checkpoint-manifest.json','v63-v64-real-torn-shell-and-metric-fibres-source-checkpoint-manifest.json','v631-v641-exact-physical-torn-margin-fibre-source-checkpoint-manifest.json','v65-actual-young-root-and-older-torn-shell-native-source-checkpoint-manifest.json','v66-actual-living-cortex-mineral-grain-source-checkpoint-manifest.json','v67-actual-early-physical-ovate-leaf-source-checkpoint-manifest.json']
    companion=set()
    for n in manifests:
        add(E+n);m0=J(root/(E+n));rows=m0.get('paths',m0.get('files',m0.get('ordinary_files',[])))
        for x in rows:
            if isinstance(x,dict)and 'path'in x:
                n0=x['path'];n0=n0 if '/'in n0 else E+n0
                # Some older manifest includes held obsolete paths. All
                # exact ordinary files are preserved and included.
                add(n0,x);companion.add(n0)
    for n in ('eucalyptus-v611-actual-composed-static-stock.json','eucalyptus-v611-actual-lineage-static-stock.json','eucalyptus-v611-actual-physical-shell-static-stock.json','eucalyptus-v611-actual-material-clock-static-stock.json','eucalyptus-v611-actual-date423-stock.json','eucalyptus-v611-actual-f423-composed-optic-receipt.json','eucalyptus-v611-actual-independent-static-composition-readback.json','eucalyptus-v611-actual-date423-optic-readback.json'):
        add(D+n);companion.add(D+n)
    # Resolve every syntactic local import recursively from the ordinary
    # source directories. Dynamic factory/load boundaries are already
    # listed by the inherited exact source closure.
    todo=[n for n in inputs if n.endswith('.py')];seen=set()
    while todo:
        n=todo.pop()
        if n in seen:continue
        seen.add(n);tree=ast.parse((root/n).read_text())
        names=set()
        for x in ast.walk(tree):
            if isinstance(x,ast.Import):names.update(y.name.partition('.')[0]for y in x.names)
            if isinstance(x,ast.ImportFrom)and x.module:names.add(x.module.partition('.')[0])
        for mod in names:
            for prefix in (E,F,D):
                candidate=prefix+mod+'.py'
                if (root/candidate).is_file():
                    if candidate not in inputs:add(candidate)
                    if candidate not in seen:todo.append(candidate)
                    break
    fact={'scope':'Exact ordinary source replay contract V65/V66/V67; pure source only, no native execution/network/publish. All generated bytes pinned from actual current source runs. Prior V42 source cold replay independently passed; entire extended cold replay not run here. Native companion sources preserved but current direct author hard-pins existing actual prior master, so cannot be invoked against a new cold native binary without distinct source-bound native proof.','required_python':m['required_python'],'required_numpy':m['required_numpy'],'required_scipy':m['required_scipy'],'actual_inherited_v49_contract_sha256':H(old),'actual_original_base_stage_count':len(steps0),'inputs':sorted(inputs.values(),key=lambda r:r['path']),'generated_exact_expected':sorted(generated,key=lambda r:(r['stage'],r['filename'])),'steps':steps,'actual_native_companion_ordinary_paths':sorted(companion)}
    out.write_text(json.dumps(fact,sort_keys=True,indent=2)+'\n');print(H(out),len(inputs),len(generated),len(steps),sum(x['bytes']for x in generated),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();[a.add_argument(k,type=Path)for k in ('root','work','out')];q=a.parse_args();main(q.root.resolve(),q.work.resolve(),q.out)
