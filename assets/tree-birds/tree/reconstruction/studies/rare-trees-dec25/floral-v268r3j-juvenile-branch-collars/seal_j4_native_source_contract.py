"""Bind exact source J4 anatomy and retained H3 independent root/owner proofs."""
import argparse,json,hashlib
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--species',required=True,choices=['rhododendron-arboreum','camellia-japonica']);p.add_argument('--output',required=True,type=Path);a=p.parse_args()
D=Path(__file__).resolve().parent;R=D.parent;H=R/'floral-v268r3h-early-branch-canopy'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert not a.output.exists();pre=a.species.split('-')[0]
m=D/'prepared-r3j4-developmental-spacing-source-hashes.json';manifest=json.loads(m.read_text());cold=D/'actual-r3j4-independent-source-replay.json'
assert json.loads(cold.read_text())['final_source_sha256']==manifest['prepared_source_sha256']
old=json.loads((H/f'r3h3-{pre}-native-contract.json').read_text())
spec=old['per_species'][a.species];raw=D/f'{pre}-r3j4-raw-petiole-audit.json';quality=D/f'{pre}-r3j4-collar-quality-audit.json';dense=D/f'{pre}-r3j4-intermediate-collar-audit.json'
assert not json.loads(raw.read_text())['raw_triangle_holds']
def gate(q):
 d=json.loads(q.read_text());assert d['topology_exact'] and all(v['actual_root_and_parent_root_face_max_coordinate_change_m']==0 and not any(sum(x['newly_introduced_strict_cross_pairs'])for x in v['active_recovery_branch_comparison'])for v in d['actual_raw_juvenile_collar_metrics'])
gate(quality);gate(dense)
spec['raw_triangle_audit_relative']=str(raw.relative_to(R))
for f in (raw,quality,dense,cold,D/'actual-r3j3-soft-leaf-posture-audit.json',D/'r3j4-ordinary-source-delta-closure.json'):spec['source_audit_sha256'][str(f.relative_to(R))]=sha(f)
old.update(revision='V268R3j4',source_manifest_relative=str(m.relative_to(R)),source_manifest_sha256=sha(m),scope='Exact J4 ordinary cold source; actual raw leaf rays, direct and intermediate juvenile collar triangle checks, unchanged H3 roots and adult topology; native/art pending.')
a.output.write_text(json.dumps(old,indent=2,sort_keys=True)+'\n');print('SEALED J4 SOURCE CONTRACT',sha(a.output),a.species,flush=True)
