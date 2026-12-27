"""True plate relief grows continuously; collapse hidden before emergence,
but the local free lip clears both surfaces by 15% of its age progression."""
import argparse,hashlib,json,pathlib,shutil,re
p=argparse.ArgumentParser()
for k in ('previous','previous-manifest','output','manifest'):p.add_argument('--'+k,type=pathlib.Path,required=True)
p.add_argument('--revision',required=True);a=p.parse_args()
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
m=json.loads(a.previous_manifest.read_text());assert all(sha(a.previous/n)==h for n,h in m['prepared_source_sha256'].items());a.output.mkdir(exist_ok=False)
for n in m['prepared_source_sha256']:shutil.copyfile(a.previous/n,a.output/n)
f=a.output/'physical_bark_flakes.py';s=f.read_text();old='hi+height*age-burial*(1-age)';new='hi+height*age-burial*(1-smooth(age/.15))';assert s.count(old)==1;s=s.replace(old,new);f.write_text(s)
f=a.output/'author.py';s=f.read_text().replace('scene["revision"]="Fresh ','scene["revision"]="Fresh '+a.revision+' gradual bark lip emergence, continued from ',1);s=re.sub(r'Young-V268R3[a-zA-Z0-9]+\.blend','Young-'+a.revision+'.blend',s);f.write_text(s)
for f in a.output.glob('*.py'):compile(f.read_text(),str(f),'exec')
a.manifest.write_text(json.dumps(dict(previous_manifest_sha256=sha(a.previous_manifest),previous_source_sha256=m['prepared_source_sha256'],prepared_source_sha256={n:sha(a.output/n)for n in m['prepared_source_sha256']},scope='Continuous tiny attached shell emergence, visible local tissue only; actual source two-diagonal physical gate pending.'),indent=2,sort_keys=True)+'\n')
