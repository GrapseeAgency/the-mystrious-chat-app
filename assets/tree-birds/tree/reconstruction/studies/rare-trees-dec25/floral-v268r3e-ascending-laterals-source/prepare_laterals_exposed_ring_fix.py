"""Adjust new, never-authored ascending lateral first leaf beyond the actual
welded collar start. Preserve prior failed source candidate and every old ID."""
import argparse,ast,json,hashlib,shutil
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--previous',type=Path,required=True);p.add_argument('--previous-manifest',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--manifest',type=Path,required=True);a=p.parse_args()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
m=json.loads(a.previous_manifest.read_text());assert all(sha(a.previous/n)==h for n,h in m['prepared_source_sha256'].items())
a.output.mkdir(exist_ok=False)
for n in m['prepared_source_sha256']:shutil.copyfile(a.previous/n,a.output/n)
f=a.output/'plant_graph.py';s=f.read_text();assert s.count('enumerate((.25,.43,.63,.82,.985))')==1
s=s.replace('enumerate((.25,.43,.63,.82,.985))','enumerate((.37,.49,.65,.82,.985))')
ast.parse(s);f.write_text(s)
f=a.output/'author.py';s=f.read_text().replace('V268R3e ascending','V268R3e1 exposed-ring ascending').replace('Young-V268R3e.blend','Young-V268R3e1.blend');ast.parse(s);f.write_text(s)
a.manifest.write_text(json.dumps(dict(previous_manifest_sha256=sha(a.previous_manifest),previous_source_sha256=m['prepared_source_sha256'],prepared_source_sha256={n:sha(a.output/n)for n in m['prepared_source_sha256']},scope='First new lateral leaf beyond measured first exposed cambial ring. No native proof.'),indent=2,sort_keys=True)+'\n')
