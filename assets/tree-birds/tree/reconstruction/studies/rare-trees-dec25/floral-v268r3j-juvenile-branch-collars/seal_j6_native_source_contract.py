"""Source gate for actual measured J6 oblique juvenile branch correction,
every tested direct and native source linear interpolation hold zero."""
import argparse,json,hashlib
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--species',required=True,choices=['rhododendron-arboreum','camellia-japonica']);p.add_argument('--output',required=True,type=Path);a=p.parse_args()
D=Path(__file__).resolve().parent;R=D.parent
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
assert not a.output.exists();pre=a.species.split('-')[0];old=json.loads((D/f'r3j51a-{pre}-native-contract.json').read_text());spec=old['per_species'][a.species]
m=D/'prepared-r3j6-measured-intersection-source-hashes.json';cold=D/'actual-r3j6-independent-source-replay.json';assert sha(m)==sha(cold)
raw=D/f'{pre}-r3j6-raw-petiole-audit.json';inter=D/f'{pre}-r3j6-interpolated-raw-petiole-audit.json'
assert all(not json.loads(f.read_text())['raw_triangle_holds']for f in (raw,inter))
q=[D/f'{pre}-scout-adaptive-intersection-08-10.json',D/f'{pre}-r3j6-remaining-collar-audit.json',D/f'{pre}-r3j6-interpolated-collar-audit.json']
for f in q:
 d=json.loads(f.read_text());assert d['topology_exact'] and all(v['actual_root_and_parent_root_face_max_coordinate_change_m']==0 and not any(sum(x['newly_introduced_strict_cross_pairs'])for x in v['active_recovery_branch_comparison'])for v in d['actual_raw_juvenile_collar_metrics'])
spec['raw_triangle_audit_relative']=str(raw.relative_to(R))
for f in (m,cold,raw,inter,*q,D/'r3j6-measured-intersection-ordinary-source-delta-closure.json'):spec['source_audit_sha256'][str(f.relative_to(R))]=sha(f)
old.update(revision='V268R3j6',source_manifest_relative=str(m.relative_to(R)),source_manifest_sha256=sha(m),scope='Exact source J6 measured oblique young collar, actual direct and native linear interpolation raw petiole/wood gates zero, original root/adult geometry intact. Native/art pending.')
a.output.write_text(json.dumps(old,indent=2,sort_keys=True)+'\n');print('SEALED J6 SOURCE CONTRACT',sha(a.output),a.species,flush=True)
