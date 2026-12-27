"""Seal only a species whose actual final H3 raw-face ray, exact source
branch, bounded established juvenile grade and cold source gates passed."""
import argparse,json,hashlib
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--species',required=True,choices=['rhododendron-arboreum','camellia-japonica']);p.add_argument('--output',required=True,type=Path);a=p.parse_args()
D=Path(__file__).resolve().parent;R=D.parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert not a.output.exists();pre=a.species.split('-')[0]
m=D/'prepared-r3h3-targeted-raw-petiole-source-hashes.json';manifest=json.loads(m.read_text());cold=D/'actual-h3-independent-source-replay.json'
assert json.loads(cold.read_text())['final_source_sha256']==manifest['prepared_source_sha256']
raw=D/f'{pre}-r3h3-raw-triangle-audit.json';branch=D/f'{pre}-r3h3-early-source-audit.json';root=D/f'{pre}-r3h1-interpolated-root-grade-audit.json';table=D/f'{pre}-r3h-bounded-juvenile-root-grade-table.json';shade=R/'floral-v268r3d-woodland-shade-floor-source'/f'{pre}-shade-source-audit.json'
ra,br,ro,ta,sh=[json.loads(x.read_text())for x in (raw,branch,root,table,shade)]
assert all(x['species']==a.species for x in (ra,br,ro,ta,sh)) and not ra['raw_triangle_holds'] and ro['actual_strict_hold_count']==0 and br['old_axes_and_sites_exact'] and br['topology']['fallback_overlapping_collars']==0
assert all(x['actual_unresolved_parent_only_samples']==0 and x['after_outside_grade_max_m']<=1e-8 and x['max_extra_ring_burial_m']<=.020 for x in ta['root_face_constraint_receipts'])
bud=R/'floral-v268r3d2-seasonal-juvenile-source'/'actual-bud-clock-source-audit.json';buddoc=next(x for x in json.loads(bud.read_text())if x['species']==a.species);assert all(x['new_visible_reproductive_bud_actors']==0 for x in buddoc['source_actor_counts']if x['frame']<=263)
files=[raw,branch,root,table,shade,cold,bud,D/'r3h3-ordinary-source-closure.json']
doc=dict(revision='V268R3h3',source_manifest_relative=str(m.relative_to(R)),source_manifest_sha256=sha(m),scope='Actual source species gate only: independent cold exact ordinary, final raw triangle leaf support, established juvenile root grade, actual new branch anatomical source. Native/art pending.',per_species={a.species:dict(raw_triangle_audit_relative=str(raw.relative_to(R)),branch_audit_relative=str(branch.relative_to(R)),interpolated_root_audit_relative=str(root.relative_to(R)),root_table_relative=str(table.relative_to(R)),shade_blade_count=sh['actual_new_blades'],source_audit_sha256={str(x.relative_to(R)):sha(x)for x in files})})
a.output.write_text(json.dumps(doc,indent=2,sort_keys=True)+'\n');print('SEALED H3 SOURCE CONTRACT',sha(a.output),a.species,flush=True)
