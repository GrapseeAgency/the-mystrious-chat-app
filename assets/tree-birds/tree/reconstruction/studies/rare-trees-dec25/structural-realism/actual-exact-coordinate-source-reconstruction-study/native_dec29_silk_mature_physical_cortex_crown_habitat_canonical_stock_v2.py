"""Distinct independent read-only stock of exact prior authored combined
master. V1 whole geometry verification completed then outer proof equality
failed due Python tuples becoming lists in persisted JSON. Preserve held
V1 trace, normalize only named tuple-list projection; every actual native
geometry/material/field predicate remains identical; no save or render."""
from pathlib import Path
import sys,json,hashlib,importlib.util
import bpy
D=Path(__file__).resolve().parent;O=D/'dec29-silk-mature-physical-cortex-crown-habitat-native-v1';MASTER=O/'Persian-Silk-Mature-Physical-Cortex-Crown-Habitat-v1.blend';AUTHOR=O/'fresh-native-author-receipt.json';MS='f6ecb5250c099293b02fe33b088a887e4f9a3bffc99af36fd3844bee4ffa7552';AS='6dc928a7a27bfa8de148959a37f147bfda35731ecd96562e2d7859df1dbfea9b';HP=D/(O.name+'-stock-state')/'native.log';HS='0aadcf77784a7723ba903e7e57559d6993b621f4bfaf1d657fe55215e3637824';P=D/'native_dec29_silk_mature_physical_cortex_crown_habitat_author_stock_v1.py';PS='24b2e528498ef8cf54d521c39673e58c73cbfe526b83770eb857e970b43c4dd5';OUT=D/'dec29-silk-mature-physical-cortex-crown-habitat-canonical-stock-v2'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def check():
 for p,h in((MASTER,MS),(AUTHOR,AS),(HP,HS),(P,PS)):assert p.is_file()and not p.is_symlink()and sha(p)==h,(p,h)
 assert (HP.parent/'exit-code.txt').read_text().strip()=='17' and not (O/'fresh-native-stock-receipt.json').exists()
def main(mode,out,ms,ars,permit):
 assert mode=='stock' and out==OUT and ms==MS and ars==AS and permit=='ROOT_COORDINATED_DEC29_SILK_MATURE_PHYSICAL_CORTEX_CROWN_HABITAT_V1_CANONICAL_STOCK_ONLY'and bpy.app.version[:3]==(4,3,2)and Path(bpy.data.filepath).resolve()==MASTER and out.is_dir()and not any(out.iterdir());check();s=importlib.util.spec_from_file_location('unchanged_actual_combined_author_stock_geometry',P);N=importlib.util.module_from_spec(s);s.loader.exec_module(N);A=json.loads(AUTHOR.read_bytes());assert A['actual_fresh_native_author_pass']and A['actual_master_sha256']==MS;proof=N.verify(*N.inputs());assert proof!=A['actual_stock_observations'];rows=proof['actual_crown_new_source']['actual_new_compound_final_shape_hashes'];assert len(rows)==16 and all(type(r) is tuple and len(r)==2 for r in rows);proof['actual_crown_new_source']['actual_new_compound_final_shape_hashes']=[list(r)for r in rows];assert proof==A['actual_stock_observations'],'remaining exact geometry/stock proof differs beyond known JSON tuple/list type projection';check();r=out/'fresh-native-stock-receipt.json';r.write_text(json.dumps(dict(scope='Independent exact V1 combined source stock readback via one named canonical JSON tuple/list projection. All original native V1 exact geometry, material and old-stock predicates rerun unchanged. Original V1 held receipt/log preserved; no save, render or art acceptance.',actual_fresh_native_stock_pass=True,actual_master_sha256=MS,actual_author_receipt_sha256=AS,actual_original_held_stock_log_sha256=HS,actual_original_stock_proof_tuple_projection_count=len(rows),actual_source_new_crown_sha256=N.H.PINS['silk'][3],actual_source_new_grass_sha256=N.H.G[3],actual_prior_stocked_physical_cortex_sha256=N.BMS,actual_stock_observations=proof),indent=2)+'\n');print(sha(r),flush=True)
if __name__=='__main__':
 mode,out,ms,ars,permit=sys.argv[sys.argv.index('--')+1:];main(mode,Path(out).resolve(),ms,ars,permit)
