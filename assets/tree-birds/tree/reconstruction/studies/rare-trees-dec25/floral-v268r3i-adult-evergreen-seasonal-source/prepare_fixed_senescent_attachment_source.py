"""Keep exact basal attachment ring coordinates of every selected
individual old leaf/corolla throughout wilt. Only distal tissue bends
and actual unit later abscises. Ordinary source only."""
import argparse,ast,hashlib,json,shutil
from pathlib import Path
p=argparse.ArgumentParser()
for n in 'previous','previous-manifest','output','manifest':p.add_argument('--'+n,type=Path,required=True)
a=p.parse_args()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
m=json.loads(a.previous_manifest.read_text());assert all(sha(a.previous/n)==h for n,h in m['prepared_source_sha256'].items());a.output.mkdir(exist_ok=False)
for n in m['prepared_source_sha256']:shutil.copyfile(a.previous/n,a.output/n)
f=a.output/'organs.py';s=f.read_text();old="""  for k in inds:
   v=V(g.v[k]);q=v-base;u=min(1.,q.length/radius)"""
new="""  fixed=set(inds[:(100 if rho else 18) if flower else 6])
  for k in inds:
   # The real finite basal ring remains exactly on its original physical
   # support through all wilt states, not merely its average centre.
   if k in fixed:fields[k]=(g.v[k],threshold,1.);continue
   v=V(g.v[k]);q=v-base;u=min(1.,q.length/radius)"""
assert s.count(old)==1;s=s.replace(old,new,1);ast.parse(s);f.write_text(s)
f=a.output/'author.py';s=f.read_text().replace('V268R3i species evergreen','V268R3i1 exact attached basal ring wilt, species evergreen').replace('Young-V268R3i.blend','Young-V268R3i1.blend');ast.parse(s);f.write_text(s)
a.manifest.write_text(json.dumps(dict(previous_manifest_sha256=sha(a.previous_manifest),previous_source_sha256=m['prepared_source_sha256'],prepared_source_sha256={n:sha(a.output/n)for n in m['prepared_source_sha256']},scope='Adult exact original basal ring fixed through local true tissue senescence. No native/optical acceptance.'),indent=2,sort_keys=True)+'\n')
