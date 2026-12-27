"""Source cache runtime exact: standalone bundled Python3.11.9 reproduces
observed native graph canonical arithmetic; prior ordinary Python3.12
cache retained as held. Native actor/geometry scope and caps unchanged."""
import argparse,hashlib,json,pathlib,shutil,re
p=argparse.ArgumentParser()
for k in ('previous','previous-manifest','output','manifest'):p.add_argument('--'+k,type=pathlib.Path,required=True)
p.add_argument('--revision',required=True);a=p.parse_args()
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
m=json.loads(a.previous_manifest.read_text());assert all(sha(a.previous/n)==h for n,h in m['prepared_source_sha256'].items());a.output.mkdir(exist_ok=False)
for n in m['prepared_source_sha256']:shutil.copyfile(a.previous/n,a.output/n)
f=a.output/'native_metric_source_cache.py';s=f.read_text()
old="assert sys.byteorder=='little';ref=json.loads(manifest.read_text())['prepared_source_sha256']"
new="assert sys.byteorder=='little' and tuple(sys.version_info[:3])==(3,11,9);ref=json.loads(manifest.read_text())['prepared_source_sha256']";assert s.count(old)==1;s=s.replace(old,new)
old="receipt=dict(species=slug,source_manifest_sha256=sha(manifest),source_sha256=ref"
new="receipt=dict(species=slug,producer_python_version=list(sys.version_info[:3]),producer_python_sha256=sha(Path(sys.executable)),source_manifest_sha256=sha(manifest),source_sha256=ref";assert s.count(old)==1;s=s.replace(old,new)
old="assert d['species']==slug and d['source_frames']==shape_frames()"
new="assert d['species']==slug and d['source_frames']==shape_frames() and d['producer_python_version']==list(sys.version_info[:3])==[3,11,9]";assert s.count(old)==1;s=s.replace(old,new);f.write_text(s)
f=a.output/'author.py';s=f.read_text().replace('scene["revision"]="Fresh ','scene["revision"]="Fresh '+a.revision+' exact bundled native Python metric cache arithmetic, continued from ',1);s=re.sub(r'Young-V268R3[a-zA-Z0-9]+\.blend','Young-'+a.revision+'.blend',s);f.write_text(s)
for f in a.output.glob('*.py'):compile(f.read_text(),str(f),'exec')
a.manifest.write_text(json.dumps(dict(previous_manifest_sha256=sha(a.previous_manifest),previous_source_sha256=m['prepared_source_sha256'],prepared_source_sha256={n:sha(a.output/n)for n in m['prepared_source_sha256']},scope='Same metric/native editable source, exact bundled Python arithmetic cache runtime guard. Ordinary Python3.12 cache deliberately not accepted.'),indent=2,sort_keys=True)+'\n')
