"""Future pure read-only actual V2641 ORIGINAL author master delta
verification. No auto-run, binary transfer or root source modification.
The exact actual author SHA/receipt is supplied after successful root
native job. Compare every unrelated original action semantic digest
against existing raw native source, not only object counts."""
import argparse,json,sys,hashlib
from pathlib import Path
from read_actual_native_action_semantics_scoped import action_semantics,need,sha
D=Path(__file__).resolve().parent;ROOT=D.parent;SPEC='rhododendron-arboreum';OLD='8915716d147a68f3860437f54f823e1d7f5904ecb45470811eb5743293695f4d';BASE=D/'v264-fast-exact-native-action-semantics-proof.json';BASEPIN='c13acb53dd98487947d7581ad8e8534122dc33c26a968e96829f96024ac8c048';PY='8cdd0a850fb71c7d83e8c8748651f7175ab9af85167ca5c08d0f0acac1ca7d85'
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def main():
 a=argparse.ArgumentParser()
 for n in ('input','sha256','author','author-sha256','output'):a.add_argument('--'+n,required=True)
 a=a.parse_args();p=Path(a.input).absolute();author=Path(a.author).absolute();out=Path(a.output).absolute();expected=ROOT/SPEC/'native-v2641-actual-lower-evergreen-pairs-author';need(sha(Path(sys.executable))==PY and p==expected/'Rhododendron-Arboreum-2641-Actual-Lower-Evergreen-Pairs.blend' and author==expected/'native-source-receipt.json' and out==expected.parent/'native-v2641-actual-original-target-action-delta.json'and not out.exists()and not out.is_symlink()and author.is_file()and sha(author)==a.author_sha256 and sha(BASE)==BASEPIN,'exact actual V2641 local original author/receipt/fresh pure output required')
 ar=json.loads(author.read_text());h=ar['actual_partial_metric_handoff'];need(ar['actual_prior_native_master_sha256']==OLD and ar['sha256']==a.sha256 and h['actual_native_genuine_same_metric_pair_count']==135 and h['actual_native_scope_only_not_full319']is True,'actual partial V2641 guarded old source and true135 target action scope differs');target=set(h['actual_original_native_unique_target_scale_actions']);need(len(target)==270,'actual exact native original 135 true pair unique source actions absent')
 doc=json.loads(BASE.read_text());need(doc['actual_original_native_sha256']==OLD and doc['actual_original_native_action_count']==1900,'exact original native source semantic baseline differs');prior={r['action']:r for r in doc['actual_native_original_exact_action_semantic_ledger']}
 cur,meta=action_semantics(p,a.sha256);need(set(cur)==set(prior)and len(cur)==1900 and target<=set(cur),'actual original native source action IDs changed')
 unchanged=[];changed=[]
 for k in sorted(prior):
  prev=prior[k];new=cur[k];need(prev['curves']==new['curves'],'actual original native FCurve roster count changed '+k)
  same=prev['actual_old_native_source_semantic_sha256']==new['semantic_sha256']
  if k in target:need(not same,'actual original targeted lower leaf source unchanged');changed.append(dict(action=k,prior_sha256=prev['actual_old_native_source_semantic_sha256'],actual_new_sha256=new['semantic_sha256'],actual_original_curve_count=new['curves'],actual_old_key_count=prev['old_keys'],actual_new_key_count=new['keys']))
  else:need(same and prev['old_keys']==new['keys'],'actual unrelated original native action source changed '+k);unchanged.append((k,new['semantic_sha256']))
 need(len(changed)==270 and len(unchanged)==1630 and sha(author)==a.author_sha256 and sha(BASE)==BASEPIN,'actual exact original unrelated action source delta incomplete')
 rec=dict(scope='Actual native original V2641 authored partial read-only action semantic delta. All1630 unrelated original native actions byte-coordinate/path/interpolation exact; only actual270 target paired source actions changed. Native clean independent stock/optical still separately required.',species=SPEC,actual_original_native_source_sha256=OLD,actual_relative_author_receipt_sha256=a.author_sha256,actual_native_original_semantic_baseline_sha256=BASEPIN,actual_unchanged_source_action_count=len(unchanged),actual_unchanged_source_action_ledger_sha256=digest(unchanged),actual_changed_exact_target_actions=changed,actual_no_other_source_actions_changed=True,**meta,local_only=True,remote_readback_verified=False)
 out.write_text(json.dumps(rec,indent=2,sort_keys=True)+'\n');print('SEALED_ACTUAL_PARTIAL_ORIGINAL_ACTION_DELTA '+json.dumps(dict(sha256=sha(out),bytes=out.stat().st_size,unchanged=len(unchanged),changed=len(changed)),separators=(',',':')))
if __name__=='__main__':main()
