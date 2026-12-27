"""Actual measured raw face parameter scout selected physically clear
juvenile branch ring spacing; retain smooth juvenile shorter collar without
new strict noncoplanar source crossings. No root/adult/graph changes."""
import argparse,ast,hashlib,json,shutil,re
from pathlib import Path
p=argparse.ArgumentParser()
for n in 'previous','previous-manifest','scout-proof','output','manifest':p.add_argument('--'+n,type=Path,required=True)
p.add_argument('--revision',required=True);a=p.parse_args()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
m=json.loads(a.previous_manifest.read_text());assert all(sha(a.previous/n)==h for n,h in m['prepared_source_sha256'].items())
q=json.loads(a.scout_proof.read_text());assert q['species']=='rhododendron-arboreum'
assert all(not any(sum(x['candidate_strict_cross_pairs']) for x in r['active_recovery_branch_comparison'])for r in q['actual_raw_juvenile_collar_metrics'])
a.output.mkdir(exist_ok=False)
for n in m['prepared_source_sha256']:shutil.copyfile(a.previous/n,a.output/n)
f=a.output/'vascular_skin_final.py';s=f.read_text()
s=s.replace('live=max(.10,min(1.,.78*dp+.22*dc))','live=max(.10,min(1.,2.3*(.78*dp+.22*dc)))',1).replace('factor=max(.24,branch_collar_factor(child)*1.40)','factor=max(.68,branch_collar_factor(child)*1.40)',1)
ast.parse(s);f.write_text(s)
f=a.output/'author.py';s=f.read_text().replace('Fresh V268R3j1 age-sized','Fresh '+a.revision+' clear living branch collars, age-sized');s=re.sub(r'Young-V268R3[a-zA-Z0-9]+\.blend','Young-'+a.revision+'.blend',s);ast.parse(s);f.write_text(s)
a.manifest.write_text(json.dumps(dict(previous_manifest_sha256=sha(a.previous_manifest),actual_raw_collar_parameter_scout_sha256=sha(a.scout_proof),previous_source_sha256=m['prepared_source_sha256'],prepared_source_sha256={n:sha(a.output/n)for n in m['prepared_source_sha256']},scope='Actual source raw scout selected spacing2.3 / parent opening0.68, zero raw strict crossings on Rhodo f100/115/140/180. Full both species source validation and native optics pending.'),indent=2,sort_keys=True)+'\n')
