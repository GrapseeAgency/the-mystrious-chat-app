"""Use a coprime member permutation for Rhodo 19 and Cam 6/7 petals.
Actual seven-petal Cam source with multiplier7 otherwise loses all at once.
Preserve first actual donor member release (j0), geometry and all dates."""
import argparse,ast,hashlib,json,shutil
from pathlib import Path
p=argparse.ArgumentParser()
for n in 'previous','previous-manifest','output','manifest':p.add_argument('--'+n,type=Path,required=True)
a=p.parse_args()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
m=json.loads(a.previous_manifest.read_text());assert all(sha(a.previous/n)==h for n,h in m['prepared_source_sha256'].items());a.output.mkdir(exist_ok=False)
for n in m['prepared_source_sha256']:shutil.copyfile(a.previous/n,a.output/n)
f=a.output/'organs.py';s=f.read_text();old='(.64+.33*((j*7)%len(members))/max(1,len(members)-1))';new='(.64+.33*((j*5)%len(members))/max(1,len(members)-1))';assert s.count(old)==1;s=s.replace(old,new,1);ast.parse(s);f.write_text(s)
f=a.output/'author.py';s=f.read_text().replace('V268R3i2 actual native source member release','V268R3i3 unique actual corolla member abscission, native source member release').replace('Young-V268R3i2.blend','Young-V268R3i3.blend');ast.parse(s);f.write_text(s)
a.manifest.write_text(json.dumps(dict(previous_manifest_sha256=sha(a.previous_manifest),previous_source_sha256=m['prepared_source_sha256'],prepared_source_sha256={n:sha(a.output/n)for n in m['prepared_source_sha256']},scope='Source-only actual independent corolla threshold permutation, first member release retained, all original geometry and other tissue clocks intact.'),indent=2,sort_keys=True)+'\n')
