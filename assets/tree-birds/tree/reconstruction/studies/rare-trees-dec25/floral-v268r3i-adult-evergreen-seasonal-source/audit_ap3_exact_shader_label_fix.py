"""AP3 exact two missing helper labels, no source math/geometry changes."""
import pathlib,hashlib,json,ast
A=pathlib.Path(__file__).resolve().parent;old=A/'ap-integrated-engine-source';new=A/'ap3-integrated-engine-source'
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
o={p.name:h(p)for p in sorted(old.glob('*.py'))};n={p.name:h(p)for p in sorted(new.glob('*.py'))};assert set(o)==set(n)
assert [k for k in o if o[k]!=n[k]]==['author.py','camellia_wood_surface.py','rhododendron_flower_surface.py']
assert (new/'camellia_wood_surface.py').read_text().replace(",'Actual local and whole-stem maturity'","")== (old/'camellia_wood_surface.py').read_text()
assert (new/'rhododendron_flower_surface.py').read_text().replace(",'Actual inner throat fleck zone'","")== (old/'rhododendron_flower_surface.py').read_text()
assert (new/'author.py').read_text().replace('V268R3ap3','V268R3ap')==(old/'author.py').read_text()
bad=json.loads((A/'ap3-prior-ap-material-helper-arity-diagnostic.json').read_text());ok=json.loads((A/'ap3-fixed-material-helper-arity-audit.json').read_text());assert len(bad['actual_arity_failures'])==2 and not ok['actual_arity_failures'] and ok['source_sha256']==n
assert len(ok['unexpanded_dynamic_star_calls'])==1 and ok['unexpanded_dynamic_star_calls'][0]['call']=='stage'
# Explicit namespace lint for all exact AP3 compact support scripts.
checks={'ap3_rooted_f115_artist_specimen_author.py':('args',{'engine','manifest','output','artist_contract','manifest_sha256','artist_contract_sha256','species'}),'verify_ap3_rooted_f115_artist_specimen.py':('a',{'engine','manifest','input','receipt','artist_contract','manifest_sha256','input_sha256','receipt_sha256','artist_contract_sha256'}),'render_ap3_rooted_f115_artist_specimen.py':('a',{'input','receipt','output','artist_contract','input_sha256','receipt_sha256','artist_contract_sha256'}),'guard_ap3_rooted_f115_artist_specimen.py':('a',{'mode','permit','species','engine','manifest','output','state','artist_contract','manifest_sha256','artist_contract_sha256','input','receipt','author_guard','input_sha256','receipt_sha256','author_guard_sha256'})}
for name,(ns,allowed)in checks.items():
 t=ast.parse((A/name).read_text());attrs={x.attr for x in ast.walk(t)if isinstance(x,ast.Attribute)and isinstance(x.value,ast.Name)and x.value.id==ns};assert attrs<=allowed
 for x in ast.walk(t):
  if isinstance(x,(ast.For,ast.comprehension)):assert not any(isinstance(z,ast.Name)and z.id==ns for z in ast.walk(x.target))
assert 'assert all(evaluated_scalar_rows(branch_rows(axis)[0],FRAME)==0 for axis in axes if axis.id not in skin.plans)'in (A/'ap3_rooted_f115_artist_specimen_author.py').read_text()
log=A/'ap2-rooted-f115-camellia-native-author-v1-state'/'native-bounded-private.log';assert "mul() missing 1 required positional argument: 'label'"in log.read_text()
p=A/'ap3-exact-shader-label-fix-audit.json';assert not p.exists();p.write_text(json.dumps({'source_only':True,'native_material_or_art_acceptance':False,'actual_old_failure_log_sha256':h(log),'actual_missing_labels_fixed':2,'original_source_math_byte_exact_after_two_label_removal':True,'all_geometry_clock_modules_byte_exact':True,'full_AP3_ordinary_modules':len(n),'material_calls_static_resolved':ok['material_related_resolved_calls'],'context_helper_calls_static_resolved':ok['context_helper_calls'],'actual_arity_failure_count':0,'dynamic_stage_logging_call_only':True,'AP2_axis_namespace_fix_preserved':True,'source_sha256':n},indent=2,sort_keys=True)+'\n');print(h(p))
