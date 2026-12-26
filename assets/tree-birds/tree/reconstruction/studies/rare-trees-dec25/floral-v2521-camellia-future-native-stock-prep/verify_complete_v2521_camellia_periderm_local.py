"""Future root-only independent complete native V2521 local readback.
Run exact prior V249 complete geometry/grass/three new physical leaf stock
on distinct new local source (two solely path AST assignments changed).
Every former actual stock proof equals independently accepted V249;
new material exact upstream/native values/age animation/editor readback
then required. Actual guarded author/neutral and prior source custody
bound before root guard; no render, save, remote transfer, art claim.
"""
import json,hashlib,sys,argparse,io,contextlib,runpy,ast
from pathlib import Path
from array import array
D=Path(__file__).resolve().parent;ROOT=D.parent;N=ROOT/'floral-v2521-camellia-future-native-periderm-derivative';M=ROOT/'floral-v2521-bark-exact-prior-editor-source';P=ROOT/'floral-v248-additive-native-derivative-prep'
for d in (N,M,P,D):sys.path.insert(0,str(d))
from v2521_exact_prior_camellia_v249 import SPECIES,V2521_STEM,V2521_NAME,actual_prior,sha,need
from verify_native_species_periderm_v2521 import verify_native_species_periderm
from v248_actual_native_inventory import actual_old_inventory
PREV=ROOT/'floral-v249-camellia-additive-native-source/verify_v249_complete_current_local.py';REPLAY=D/'replay_v249_full_verifier_on_exact_v2521_path.py'
need(sha(PREV)=='19de52c3a543d4d8e5a2ec8f911610e6e2bf1d43239d9542ee1c72a80fd20560'and sha(REPLAY)=='2e8736f5c0cf44dbec44a286580d720d23055dfcb95aa1e060c7cdef22f80709','actual prior full independent physical stock replay source differs')
# Verify no original physical/chronological/geometry assertion in previous
# complete stock was changed. Distinct new path and same original source
# directory resolution are the only two AST differences.
a0=ast.parse(PREV.read_text());a1=ast.parse(REPLAY.read_text());diff=[(ast.unparse(x),ast.unparse(y))for x,y in zip(a0.body,a1.body)if ast.dump(x,include_attributes=False)!=ast.dump(y,include_attributes=False)];need(len(a0.body)==len(a1.body)and diff==[('D = Path(__file__).resolve().parent',"D = Path(__file__).resolve().parent.parent / 'floral-v249-camellia-additive-native-source'"),("expected = ROOT / SPECIES / (NEW_STEM + '-clean') / NEW_NAME","expected = ROOT / SPECIES / 'native-v2521-species-periderm-clean' / 'Camellia-Japonica-Winter-Rose-v2.5.2.1-Gradual-Living-Periderm.blend'")],'actual old physical stock source altered outside exact two path assignments')
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--species',choices=[SPECIES],required=True)
names=('prior-original-sha256','prior-author-sha256','prior-author-guard-sha256','prior-clean-sha256','prior-metadata-sha256','prior-stock-sha256','prior-stock-guard-sha256')
for n in (*names,'input','sha256','author-receipt-sha256'):p.add_argument('--'+n,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);values=tuple(getattr(a,n.replace('-','_'))for n in names);src=Path(a.input).absolute();root=ROOT/SPECIES;need(src==root/(V2521_STEM+'-clean')/V2521_NAME and src.is_file()and not src.is_symlink()and sha(src)==a.sha256,'exact distinct actual V2521 current local neutral native source only')
old,rp,gp,prior,gg=actual_prior(*values,verify_decoded=False);author=root/(V2521_STEM+'-author')/'native-source-receipt.json';orig=author.with_name(V2521_NAME);need(sha(author)==a.author_receipt_sha256,'actual successful new guarded material author receipt missing');r=json.loads(author.read_text())
need(r['species']==SPECIES and r['sha256']==sha(orig)and r['size_bytes']==orig.stat().st_size and r['actual_prior_native_clean_master_sha256']==a.prior_clean_sha256 and r['actual_prior_native_full_stock_sha256']==a.prior_stock_sha256 and r['actual_prior_native_stock_guard_sha256']==a.prior_stock_guard_sha256 and r['actual_native_original_source_bytes_preserved']and r['actual_native_original_whole_scene_inventory_unchanged']and r['actual_native_all_56_old_body_keys_equal_current_accepted_prior'] and r['actual_native_full_body_key_hashes']==prior['v24731_actual_native_independent_body_and_owner_motion']['actual_independent_native_all_body_float32_keys_verified']['actual_native_full_float32_body_key_hashes'],'actual new distinct material author exact old source custody and body proof differ')
prefix='NATIVE_REOPEN_VERIFIED ';saved=list(sys.argv);sys.argv=[str(REPLAY),'--','--species',SPECIES,'--input',str(src),'--sha256',a.sha256,'--author-receipt-sha256',a.prior_author_sha256];out=io.StringIO()
try:
 with contextlib.redirect_stdout(out):ns=runpy.run_path(str(REPLAY),run_name='__main__')
except BaseException:
 print(out.getvalue(),end='',flush=True);raise
finally:sys.argv=saved
lines=out.getvalue().splitlines();marks=[x[len(prefix):]for x in lines if x.startswith(prefix)];need(len(marks)==1,'actual entire previously accepted unchanged V249 physical source verifier did not finish')
prev=json.loads(marks[0]);skip={'sha256','actual_v249_local_original_vs_neutral_independent_decoded_byte_identity'};u={k:v for k,v in prior.items()if k not in skip};v={k:x for k,x in prev.items()if k not in skip};different=sorted(k for k in set(u)|set(v)if k not in u or k not in v or u[k]!=v[k]);need(not different,('one or more actual old V249 complete whole body/previous rooted grass/three distal leaf physical receipts differ',different))
for line in lines:
 if not line.startswith(prefix):print(line,flush=True)
bpy=ns['bpy'];s=ns['s'];core=s.objects['Connected cambial wood | roots and scaffold'];c=r['actual_new_native_periderm_shader_contract'];need(s['v2521_actual_additive_periderm_source']and s['v2521_prior_native_master_sha256']==a.prior_clean_sha256 and s['v2521_prior_native_stock_sha256']==a.prior_stock_sha256 and s['v2521_prior_native_stock_guard_sha256']==a.prior_stock_guard_sha256 and s['v2521_actual_native_material_source_contract_sha256']==r['actual_new_native_periderm_source_contract_sha256']and s['v2521_actual_original_body_all_56_keys_and_ground_unchanged'],'actual new material source metadata differs');new=verify_native_species_periderm(s,SPECIES,c);need(new['actual_native_species_periderm_source_contract_sha256']==r['actual_new_native_periderm_source_contract_sha256']and new['actual_exact_original_native_material_nodes_defaults_and_nonterminal_links']==r['actual_old_material_native_full_snapshot'] and new['actual_new_native_species_periderm_node_count']==22,'actual new exact independently reopened material source proof differs')
# Original cumulative scene full saved-frame actor/source inventory, real
# ground KeyBlock raw positions independently reopened. No scene edits.
oi=r['actual_native_original_whole_scene_inventory'];s.frame_set(oi['original_frame_current'],subframe=oi['original_frame_subframe']);bpy.context.view_layer.update();need(actual_old_inventory(s)==oi,'actual original cumulative actor/camera/action inventory changed')
gmesh=s.objects['Actual shade-sedge understory | rooted living blades'].data;gkeys={}
for k in gmesh.shape_keys.key_blocks:
 aa=array('f',[0.])*(len(k.data)*3);k.data.foreach_get('co',aa);gkeys[k.name]=hashlib.sha256(aa.tobytes()).hexdigest()
need(gkeys==r['actual_native_original_ground_six_shape_key_hashes']and len(gkeys)==6,'actual old native same exact six physical ground keys differ')
need(sha(src)==a.sha256 and sha(orig)==r['sha256']and sha(author)==a.author_receipt_sha256 and sha(old)==a.prior_clean_sha256 and sha(rp)==a.prior_stock_sha256 and sha(gp)==a.prior_stock_guard_sha256,'old/new local native source custody changed during exact independent stock')
prev['v2521_actual_prior_full_native_V249_stock_witnesses_identical']=True;prev['v2521_actual_prior_entire_native_scene_inventory_identical']=True;prev['v2521_actual_prior_ground_six_shape_keys_identical']=True;prev['v2521_actual_prior_native_source_sha256']=a.prior_clean_sha256;prev['v2521_actual_prior_native_stock_sha256']=a.prior_stock_sha256;prev['v2521_actual_prior_native_stock_guard_sha256']=a.prior_stock_guard_sha256;prev['v2521_actual_new_independent_native_species_periderm_source']=new;prev['v2521_actual_source_scope']='Native full local retained geometry + new material source verification only; actual matched optical quality separate.'
print(prefix+json.dumps(prev,separators=(',',':')),flush=True)
