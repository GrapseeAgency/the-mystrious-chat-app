"""Root-author contract successor only after complete actual old/new Cam
shape, owner, graph proof byte equality and independent ordinary replay."""
import argparse,json,hashlib
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--output',required=True,type=Path);a=p.parse_args()
D=Path(__file__).resolve().parent;R=D.parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert not a.output.exists();old=json.loads((D/'r3j4-camellia-native-contract.json').read_text())
m=D/'prepared-r3j4a-exact-author-acceleration-source-hashes.json';cold=D/'actual-r3j4a-independent-source-replay.json';eq=D/'actual-camellia-r3j4a-exact-author-acceleration-audit.json';q=json.loads(eq.read_text());x,y=q['actual_old'],q['actual_new']
assert sha(m)==sha(cold) and len(x['shape_vertex_sha256'])>=60
assert all(x[k]==y[k]for k in ('metric','topology','shape_vertex_sha256','owner_track_sha256','owner_count'))
spec=old['per_species']['camellia-japonica'];files=[m,cold,eq,D/'r3j4a-exact-author-acceleration-ordinary-source-delta-closure.json']
for f in files:spec['source_audit_sha256'][str(f.relative_to(R))]=sha(f)
old.update(revision='V268R3j4a',source_manifest_relative=str(m.relative_to(R)),source_manifest_sha256=sha(m),scope='Actual Cam J4 geometry/graph/owner exact byte-equivalent accelerated author source, unchanged 61 shape dates and native guard cap. No native/art acceptance.')
a.output.write_text(json.dumps(old,indent=2,sort_keys=True)+'\n')
print('SEALED J4a CAM SOURCE CONTRACT',sha(a.output),flush=True)
