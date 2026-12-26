"""Actual future V26412 original299 read-only raw native action delta
against actual previous exact low135 and original1900 semantic roster.
Only other 164 pair scale channels (328 exact named actions) may change.
Local bark must not change source actions. No native/BPY/transfer."""
import argparse,json,sys,hashlib,os,resource
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent;V264=ROOT/'floral-v264-rhodo-composable-young-proportion-source';sys.path.insert(0,str(V264))
from read_actual_native_action_semantics_scoped import action_semantics,need,sha
PY='8cdd0a850fb71c7d83e8c8748651f7175ab9af85167ca5c08d0f0acac1ca7d85';SPEC='rhododendron-arboreum';S=ROOT/SPEC;BASE=V264/'v264-fast-exact-native-action-semantics-proof.json';BASEPIN='c13acb53dd98487947d7581ad8e8534122dc33c26a968e96829f96024ac8c048'
PRE=S/'native-v26411-actual-original-target-action-delta.json';PREPIN='e5e7d0f3ef75be571c05c942a91f35bfeb85dffc73a7fb1afad8d8dd72e90ffc'
OLD='8915716d147a68f3860437f54f823e1d7f5904ecb45470811eb5743293695f4d';PREV_CLEAN='29a2add22d091a4a2d0e907fb93778fdd38c7418b6959def96bd8b15e74cb22a';PRSTOCK='91cc3b53a366d00fc0ea8e7eb8f685a1bb099958198e50e8c0237e760f20a1ca'
def digest(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def main():
 p=argparse.ArgumentParser()
 for k in ('input','sha256','author','author-sha256','output'):p.add_argument('--'+k,required=True)
 a=p.parse_args();m=Path(a.input).absolute();ar=Path(a.author).absolute();out=Path(a.output).absolute();dir=S/'native-v26412-other164-metric-local-bark-author'
 need(sha(Path(sys.executable))==PY and len(os.sched_getaffinity(0))==1 and 'bpy'not in sys.modules and sha(BASE)==BASEPIN and sha(PRE)==PREPIN and m==dir/'Rhododendron-Arboreum-26412-Original299-Metric-Local-Bark.blend'and ar==dir/'native-source-receipt.json'and sha(ar)==a.author_sha256 and out==S/'native-v26412-actual-only-other164-target-action-delta.json'and not out.exists(),'exact actual prior and future observed local native source required')
 resource.setrlimit(resource.RLIMIT_AS,(768*1024**2,768*1024**2));resource.setrlimit(resource.RLIMIT_CPU,(145,145));resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_FSIZE,(16*1024**2,16*1024**2))
 prev=json.loads(PRE.read_text());base=json.loads(BASE.read_text());author=json.loads(ar.read_text())
 need(prev['actual_original_native_source_sha256']==base['actual_original_native_sha256']==OLD and prev['actual_unchanged_source_action_count']==1630 and len(prev['actual_changed_exact_target_actions'])==270 and prev['actual_no_other_source_actions_changed'] and base['actual_original_native_action_count']==1900 and author['sha256']==a.sha256 and author['actual_prior_corrected_old135_clean_master_sha256']==PREV_CLEAN and author['actual_prior_corrected_old135_stock_sha256']==PRSTOCK and author['actual_original_global_clock_unchanged'],'actual prior raw target sequence/author source mismatch')
 old={r['action']:dict(semantic_sha256=r['actual_old_native_source_semantic_sha256'],curves=r['curves'],keys=r['old_keys'])for r in base['actual_native_original_exact_action_semantic_ledger']};low=set()
 for r in prev['actual_changed_exact_target_actions']:
  k=r['action'];need(old[k]['semantic_sha256']==r['prior_sha256'] and old[k]['curves']==r['actual_original_curve_count'] and old[k]['keys']==r['actual_old_key_count'],'actual prior original target action provenance mismatch')
  low.add(k);old[k].update(semantic_sha256=r['actual_new_sha256'],keys=r['actual_new_key_count'])
 h=author['actual_old_other164_metric_and_local_bark_scope']['actual_new_other164_metric_source_scope'];other=set(h['actual_original_native_unique_target_scale_actions']);need(len(other)==328 and not other&low,'actual exact other164 target scope is not disjoint')
 cur,meta=action_semantics(m,a.sha256);need(set(cur)==set(old)and other<=set(cur)and len(cur)==1900,'actual root original scope native action roster changed');unchanged=[];changed=[]
 for k in sorted(old):
  p,q=old[k],cur[k];need(p['curves']==q['curves'],'actual original native FCurve roster count changed '+k)
  if k in other:
   need(p['semantic_sha256']!=q['semantic_sha256'],'actual claimed target source unchanged '+k);changed.append(dict(action=k,actual_prior_sha256=p['semantic_sha256'],actual_new_sha256=q['semantic_sha256'],actual_original_curve_count=p['curves'],actual_prior_key_count=p['keys'],actual_new_key_count=q['keys']))
  else:need(p['semantic_sha256']==q['semantic_sha256']and p['keys']==q['keys'],'actual unrelated or earlier exact low target native action source changed '+k);unchanged.append((k,q['semantic_sha256']))
 need(len(changed)==328 and len(unchanged)==1572 and sha(ar)==a.author_sha256 and sha(PRE)==PREPIN and sha(BASE)==BASEPIN,'actual exact original other target delta incomplete')
 rec=dict(species=SPEC,scope='Actual saved native original299 partial source raw action read only. Exactly328 newly targeted scale actions changed, all1572 other previous native actions incl270 already retained low actions exact. Local bark did not change old animation; later independent native stock/full319/global retime/optics not claimed.',actual_prior_raw_action_proof_sha256=PREPIN,actual_prior_original_action_ledger_sha256=BASEPIN,actual_native_author_receipt_sha256=a.author_sha256,actual_previous_270_lower_pair_actions_remained_exact=True,actual_new_original_other_target_action_count=len(changed),actual_unchanged_prior_action_count=len(unchanged),actual_unchanged_prior_action_ledger_sha256=digest(unchanged),actual_newly_changed_action_receipts=changed,actual_prior_global_clock_and_no_unrelated_action_changes=True,**meta,local_only=True,remote_readback_verified=False)
 out.write_text(json.dumps(rec,indent=2,sort_keys=True)+'\n');print('SEALED_NATIVE_ACTUAL_OTHER164_TARGET_ACTION_PROOF '+sha(out)+' '+str(out.stat().st_size))
if __name__=='__main__':main()
