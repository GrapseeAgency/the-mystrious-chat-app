"""Exact Cam actual complete ring minimum .32 for first early lateral.
One new (unaccepted) Cam leaf seat moves .31→.35; Rhodo source unchanged."""
import argparse,hashlib,json,pathlib,shutil
p=argparse.ArgumentParser()
for n in ('previous','previous-manifest','output','manifest'):p.add_argument('--'+n,type=pathlib.Path,required=True)
a=p.parse_args()
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
m=json.loads(a.previous_manifest.read_text());assert all(sha(a.previous/n)==h for n,h in m['prepared_source_sha256'].items());a.output.mkdir(exist_ok=False)
for n in m['prepared_source_sha256']:shutil.copyfile(a.previous/n,a.output/n)
f=a.output/'plant_graph.py';s=f.read_text()
old=""" extra.extend((h,(.32,.57,.965) if rho else (.31,.58,.94))for h in axes[-7:-4])"""
new=""" extra.extend((h,(.32,.57,.965) if rho else ((.35,.58,.94) if j==0 else (.31,.58,.94)))for j,h in enumerate(axes[-7:-4]))"""
assert s.count(old)==1;s=s.replace(old,new);f.write_text(s)
f=a.output/'author.py';s=f.read_text().replace('Fresh V268R3j5 true','Fresh V268R3j51 actual Cam complete-ring seat, true').replace('Young-V268R3j5.blend','Young-V268R3j51.blend');f.write_text(s)
for f in a.output.glob('*.py'):compile(f.read_text(),str(f),'exec')
a.manifest.write_text(json.dumps(dict(previous_manifest_sha256=sha(a.previous_manifest),previous_source_sha256=m['prepared_source_sha256'],prepared_source_sha256={n:sha(a.output/n)for n in m['prepared_source_sha256']},scope='Only one unaccepted Cam true leaf station moved into exact existing physical complete ring bracket; Rhodo unchanged; actual raw source gate pending.'),indent=2,sort_keys=True)+'\n')
