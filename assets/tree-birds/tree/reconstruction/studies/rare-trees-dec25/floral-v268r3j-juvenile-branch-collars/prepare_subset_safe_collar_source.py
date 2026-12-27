"""Source subset evaluators use the exact same depth function on omitted
non-host collar child IDs. No anatomical change to full original J model."""
import argparse,ast,hashlib,json,shutil,re
from pathlib import Path
p=argparse.ArgumentParser()
for n in 'previous','previous-manifest','output','manifest':p.add_argument('--'+n,type=Path,required=True)
p.add_argument('--revision',required=True);a=p.parse_args()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
m=json.loads(a.previous_manifest.read_text());assert all(sha(a.previous/n)==h for n,h in m['prepared_source_sha256'].items());a.output.mkdir(exist_ok=False)
for n in m['prepared_source_sha256']:shutil.copyfile(a.previous/n,a.output/n)
f=a.output/'vascular_skin_final.py';s=f.read_text();old="live=max(.10,min(1.,.78*depth[a.parent]+.22*depth[i]))";new="""dp=depth[a.parent] if a.parent in depth else depth_fraction(self.axes[a.parent],frame)
   dc=depth[i] if i in depth else depth_fraction(self.axes[i],frame)
   live=max(.10,min(1.,.78*dp+.22*dc))""";assert old in s;s=s.replace(old,new,1);ast.parse(s);f.write_text(s)
f=a.output/'author.py';s=f.read_text().replace('Fresh V268R3j age-sized','Fresh '+a.revision+' age-sized');s=re.sub(r'Young-V268R3[a-zA-Z0-9]+\.blend','Young-'+a.revision+'.blend',s);ast.parse(s);f.write_text(s)
a.manifest.write_text(json.dumps(dict(previous_manifest_sha256=sha(a.previous_manifest),previous_source_sha256=m['prepared_source_sha256'],prepared_source_sha256={n:sha(a.output/n)for n in m['prepared_source_sha256']},scope='Exact full source J geometry; subset source sampling uses identical omitted child depth clock. No native/optical claim.'),indent=2,sort_keys=True)+'\n')
