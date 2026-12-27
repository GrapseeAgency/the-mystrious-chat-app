"""Bind exact native bundled Python source cache. Prior ordinary Python3.12
cache is held on canonical graph differences; physical equivalence measured,
native runtime exact graph digest independently reproduced."""
import argparse,hashlib,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--species',required=True,choices=['camellia-japonica']);p.add_argument('--cache',required=True,type=Path);p.add_argument('--output',required=True,type=Path);a=p.parse_args()
D=Path(__file__).resolve().parent;R=D.parent
def sha(f):
 with f.open('rb')as x:return hashlib.file_digest(x,'sha256').hexdigest()
assert not a.output.exists();old=json.loads((D/'r3j51a-camellia-native-contract.json').read_text());spec=old['per_species'][a.species]
m=D/'prepared-r3j51c-native-python-cache-source-hashes.json';cold=D/'actual-r3j51c-independent-ordinary-source-replay.json';assert sha(m)==sha(cold)
c=a.cache/'source-cache-manifest.json';d=json.loads(c.read_text())
assert d['species']==a.species and d['source_manifest_sha256']==sha(m) and d['source_sha256']==json.loads(m.read_text())['prepared_source_sha256']
assert d['producer_python_version']==[3,11,9] and d['producer_python_sha256']=='8cdd0a850fb71c7d83e8c8748651f7175ab9af85167ca5c08d0f0acac1ca7d85'
assert len(d['source_frames'])==61 and len(d['frame_f32_sha256'])==61 and d['files']['wood-shape-f32le.bin']['bytes']==61*d['vertex_count']*12
assert all((a.cache/n).stat().st_size==v['bytes'] and sha(a.cache/n)==v['sha256'] for n,v in d['files'].items())
owners=json.loads((a.cache/'owner-tracks.json').read_text());assert len(owners)==84 and all(len(v)==61 for v in owners.values())
identity=D/'actual-bundled-native-python-graph-identity-audit.json';ic=json.loads(identity.read_text());assert ic['actual_h3_native_graph_sha256']==ic['bundled']['graph_sha256'] and ic['ordinary']['graph_sha256']!=ic['bundled']['graph_sha256'] and ic['bundled']['python_executable_sha256']==d['producer_python_sha256']
eq=D/'actual-camellia-r3j51c-cross-runtime-cache-audit.json';q=json.loads(eq.read_text());assert q['exact_native_python_cache_manifest_sha256']==sha(c) and q['actual_shape_float32_components']==61*d['vertex_count']*3 and q['actual_owner_track_samples']==84*61 and q['actual_max_physical_shape_difference_m']<2e-6 and q['actual_max_owner_coordinate_difference_m']<1e-10
for f in (m,cold,identity,eq,D/'r3j51c-native-python-cache-ordinary-source-delta-closure.json'):spec['source_audit_sha256'][str(f.relative_to(R))]=sha(f)
old.update(revision='V268R3j51c',source_manifest_relative=str(m.relative_to(R)),source_manifest_sha256=sha(m),metric_cache_manifest_sha256=sha(c),scope='Exact standalone bundled native Python3.11.9 source, observed same native H3 canonical graph arithmetic, full61 shape source and84×61 owner paths precached; no native/art acceptance yet. Prior ordinary 3.12 cache not accepted.')
a.output.write_text(json.dumps(old,indent=2,sort_keys=True)+'\n');print('SEALED J51c EXACT NATIVE-PYTHON SOURCE CONTRACT',sha(a.output),sha(c),flush=True)
