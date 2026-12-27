"""Exact author-only R2 source successor after N21 host floor denial.
Complete native deliverable unchanged, lower-memory source scheduling
verified; actual memory reduction and native visual remain unclaimed."""
import argparse,hashlib,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--species',required=True,choices=['camellia-japonica','rhododendron-arboreum']);p.add_argument('--cache',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
D=Path(__file__).resolve().parent;R=D.parent
def sha(f):
 with f.open('rb')as x:return hashlib.file_digest(x,'sha256').hexdigest()
assert not a.output.exists();pre=a.species.split('-')[0];old=json.loads((D/f'r3n21-{pre}-native-contract.json').read_text());spec=old['per_species'][a.species]
m=D/'prepared-r3r2-low-memory-native-author-source-hashes.json';cold=D/'actual-r3r2-independent-source-replay.json';assert sha(m)==sha(cold)
c=a.cache/'source-cache-manifest.json';d=json.loads(c.read_text());assert d['previous_metric_cache_manifest_sha256']==old['metric_cache_manifest_sha256'] and d['source_manifest_sha256']==sha(m) and d['source_sha256']==json.loads(m.read_text())['prepared_source_sha256']
assert d['exact_cache_rebind_changed_nonmetric_source_files']==['author.py'] and all((a.cache/n).stat().st_size==v['bytes']and sha(a.cache/n)==v['sha256']for n,v in d['files'].items())
q=D/'actual-r3r2-native-python-low-memory-author-source-audit.json';row=next(x for x in json.loads(q.read_text())['species']if x['species']==a.species)
assert row['actual_source_exact_dependency_closure_object_count']==(31 if pre=='rhododendron'else 33) and row['actual_source_full_native_render_actor_count_unchanged']
for f in (m,cold,q,D/'r3r2-low-memory-native-author-ordinary-source-delta-closure.json'):spec['source_audit_sha256'][str(f.relative_to(R))]=sha(f)
old.update(revision='V268R3r2',source_manifest_relative=str(m.relative_to(R)),source_manifest_sha256=sha(m),metric_cache_manifest_sha256=sha(c),scope='N21 complete integrated source author-only exact memory-aware scheduling. Actual all original capture donor dependency closure, exact stored native scalar predicates, full render actors and all timeline shape/geometry preserved. No native or resource success claimed; root original memory floor unchanged.')
a.output.write_text(json.dumps(old,indent=2,sort_keys=True)+'\n');print('SEALED R2 EXACT LOWER-MEMORY SOURCE CONTRACT',a.species,sha(a.output),sha(c),flush=True)
