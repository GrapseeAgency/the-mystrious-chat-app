"""Exact J51a accelerated source and actual J51 raw true leaf seats;
all original H3 anatomy source proofs remain, 12 new sites explicitly bound."""
import argparse,json,hashlib
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--species',required=True,choices=['rhododendron-arboreum','camellia-japonica']);p.add_argument('--output',required=True,type=Path);a=p.parse_args()
D=Path(__file__).resolve().parent;R=D.parent
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
assert not a.output.exists();pre=a.species.split('-')[0]
old=json.loads((D/f'r3j4-{pre}-native-contract.json').read_text());spec=old['per_species'][a.species]
m=D/'prepared-r3j51a-exact-author-acceleration-source-hashes.json';cold=D/'actual-r3j51a-independent-source-replay.json';assert sha(m)==sha(cold)
raw=D/('rhododendron-r3j5-raw-petiole-audit.json' if pre=='rhododendron' else 'camellia-r3j51-raw-petiole-audit.json')
assert not json.loads(raw.read_text())['raw_triangle_holds']
own=D/f'actual-{pre}-r3j51a-owner-source-audit.json';q=json.loads(own.read_text());x,y=q['actual_old'],q['actual_new'];assert x['owner_count']==84 and x['dates']==61 and all(x[k]==y[k]for k in ('metric','topology','actual_owner_sha256','owner_count','dates'))
density=D/'actual-r3j51-terminal-flush-source-audit.json';row=next(x for x in json.loads(density.read_text())['species']if x['species']==a.species)
assert row['existing_axis_and_site_prefix_exact'] and len(row['individual_new_leaves'])==12 and any(z['frame']==115 and z['candidate_visible_true_individual_leaves']==37 for z in row['actual_visible_source_counts'])
spec['raw_triangle_audit_relative']=str(raw.relative_to(R))
for f in (m,cold,raw,own,density,D/'r3j51a-exact-author-ordinary-source-delta-closure.json'):spec['source_audit_sha256'][str(f.relative_to(R))]=sha(f)
old.update(revision='V268R3j51a',source_manifest_relative=str(m.relative_to(R)),source_manifest_sha256=sha(m),scope='Exact ordinary source J51a, actual prior +12 individual physical leaves, raw support gate and exact all61 owner tracks, unchanged root/wood. Native/art pending.')
a.output.write_text(json.dumps(old,indent=2,sort_keys=True)+'\n');print('SEALED J51a SOURCE CONTRACT',sha(a.output),a.species,flush=True)
