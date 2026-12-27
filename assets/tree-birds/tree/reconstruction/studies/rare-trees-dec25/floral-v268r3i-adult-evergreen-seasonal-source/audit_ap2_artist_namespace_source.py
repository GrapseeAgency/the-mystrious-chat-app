"""Source-only AP2 namespace lint and exact preserved predicate check.
No native or scene evaluation."""
import ast,hashlib,json,pathlib
A=pathlib.Path(__file__).resolve().parent
p=A/'ap2-rooted-f115-artist-source-audit.json';assert not p.exists()
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
old=A/'ap_rooted_f115_artist_specimen_author.py';new=A/'ap2_rooted_f115_artist_specimen_author.py';s=new.read_text();o=old.read_text()
assert "if args.id not in skin.plans" in o
assert "assert all(evaluated_scalar_rows(branch_rows(axis)[0],FRAME)==0 for axis in axes if axis.id not in skin.plans)" in s
assert "if args.id not in skin.plans" not in s
checks={
'ap2_rooted_f115_artist_specimen_author.py':('args',{'engine','manifest','output','artist_contract','manifest_sha256','artist_contract_sha256','species'}),
'verify_ap2_rooted_f115_artist_specimen.py':('a',{'engine','manifest','input','receipt','artist_contract','manifest_sha256','input_sha256','receipt_sha256','artist_contract_sha256'}),
'render_ap2_rooted_f115_artist_specimen.py':('a',{'input','receipt','output','artist_contract','input_sha256','receipt_sha256','artist_contract_sha256'}),
'guard_ap2_rooted_f115_artist_specimen.py':('a',{'mode','permit','species','engine','manifest','output','state','artist_contract','manifest_sha256','artist_contract_sha256','input','receipt','author_guard','input_sha256','receipt_sha256','author_guard_sha256'})}
rows={}
for n,(ns,allowed)in checks.items():
 q=A/n;t=ast.parse(q.read_text());attrs={x.attr for x in ast.walk(t)if isinstance(x,ast.Attribute)and isinstance(x.value,ast.Name)and x.value.id==ns};assert attrs<=allowed,(n,attrs-allowed)
 # Guard arguments must not be reused as a local loop/comprehension target.
 for x in ast.walk(t):
  if isinstance(x,(ast.For,ast.comprehension)):assert not any(isinstance(z,ast.Name)and z.id==ns for z in ast.walk(x.target)),n
 rows[n]={'actual_namespace_attrs':sorted(attrs),'sha256':h(q)}
engine=A/'ap-integrated-engine-source';manifest=A/'prepared-floral-r3ap-complete-integrated-artist-source-hashes.json'
pins=json.loads(manifest.read_text())['prepared_source_sha256'];assert all(h(engine/n)==v for n,v in pins.items())
# Exact inherited source import/material/floor/light slices compile and
# no executed full-source slice references compact CLI Namespace.
e=(engine/'author.py').read_text()
slices=[e[e.index('from plant_graph import'):e.index('p=argparse.ArgumentParser(')],e[e.index('def color('):e.index('# Fresh scene only')],e[e.index('materials=[];M={}'):e.index('scale_templates={};')],e[e.index('terrain_model=RootTerrain(cfg,axes)'):e.index('# The representative adult old leaves and petals/corollas detach from')],e[e.index('# Daylight, restrained soft shadow.'):e.index('markers=[(1,')]]
for v in slices:
 t=ast.parse(v);assert not [x for x in ast.walk(t)if isinstance(x,ast.Name)and x.id=='args']
log=A/'ap-rooted-f115-camellia-native-author-v1-state'/'native-bounded-private.log';assert "AttributeError: 'Namespace' object has no attribute 'id'"in log.read_text()
r={'source_only':True,'old_native_failure_log_sha256':h(log),'old_author_sha256':h(old),'exact_axis_id_predicate_restored_not_weakened':True,'actual_namespace_checks':rows,'all_33_AP_engine_modules_unchanged':True,'inherited_source_slices_no_namespace_reference':True,'native_or_optical_acceptance':False}
p.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n');print(h(p),p)
