"""Exact source metric cache rebind after author-only capture/viewport
scheduling changes. All geometry/graph/material/animation modules fixed."""
import argparse,hashlib,json,pathlib,shutil
p=argparse.ArgumentParser()
for k in ('previous-cache','previous-engine','previous-manifest','new-engine','new-manifest','output'):p.add_argument('--'+k,type=pathlib.Path,required=True)
a=p.parse_args()
def sha(f):
 with f.open('rb')as x:return hashlib.file_digest(x,'sha256').hexdigest()
old=json.loads((a.previous_cache/'source-cache-manifest.json').read_text())
pm=json.loads(a.previous_manifest.read_text())['prepared_source_sha256'];nm=json.loads(a.new_manifest.read_text())['prepared_source_sha256']
assert old['source_manifest_sha256']==sha(a.previous_manifest) and old['source_sha256']==pm and set(pm)==set(nm)
assert {k for k in pm if pm[k]!=nm[k]}=={'author.py'}
assert all(sha(a.previous_engine/n)==h for n,h in pm.items()) and all(sha(a.new_engine/n)==h for n,h in nm.items())
a.output.mkdir(exist_ok=False)
for n,v in old['files'].items():
 f=a.previous_cache/n;assert f.stat().st_size==v['bytes']and sha(f)==v['sha256'];shutil.copyfile(f,a.output/n);assert (a.output/n).stat().st_size==v['bytes']and sha(a.output/n)==v['sha256']
old['previous_metric_cache_manifest_sha256']=sha(a.previous_cache/'source-cache-manifest.json');old['source_manifest_sha256']=sha(a.new_manifest);old['source_sha256']=nm
old['exact_cache_rebind_changed_nonmetric_source_files']=['author.py'];old['scope']='Actual original native-Python full metric cache bytes unchanged; only native author capture scheduling and dormant viewport mirroring changed. Full native/stock/art separate.'
p=a.output/'source-cache-manifest.json';p.write_text(json.dumps(old,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n');print('EXACT AUTHOR-ONLY CACHE REBOUND',sha(p),flush=True)
