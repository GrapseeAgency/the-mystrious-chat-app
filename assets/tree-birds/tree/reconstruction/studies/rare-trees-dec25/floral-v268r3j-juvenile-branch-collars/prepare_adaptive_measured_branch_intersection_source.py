"""Measured actual young child/parent oblique intersection. Restrict
shorter collar correction to real juvenile phase; later source exact J51a.
Both species independent actual raw scout passes bound before authoring."""
import argparse,hashlib,json,pathlib,shutil,subprocess,sys,re
p=argparse.ArgumentParser()
for k in ('previous','previous-manifest','output','manifest','rhodo-proof','cam-proof'):p.add_argument('--'+k,type=pathlib.Path,required=True)
p.add_argument('--revision',required=True);a=p.parse_args()
D=pathlib.Path(__file__).resolve().parent
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
m=json.loads(a.previous_manifest.read_text());assert all(sha(a.previous/n)==h for n,h in m['prepared_source_sha256'].items())
for f in (a.rhodo_proof,a.cam_proof):
 q=json.loads(f.read_text());assert len(q['actual_raw_juvenile_collar_metrics'])==9 and all(not any(sum(z['newly_introduced_strict_cross_pairs'])for z in v['active_recovery_branch_comparison'])for v in q['actual_raw_juvenile_collar_metrics'])
subprocess.run([sys.executable,str(D/'scout_adaptive_juvenile_flare_intersection.py'),'--previous',str(a.previous),'--output',str(a.output),'--progress-factor','.8','--shift-dose','1.0'],check=True)
f=a.output/'author.py';s=f.read_text().replace('scene["revision"]="Fresh ','scene["revision"]="Fresh '+a.revision+' true oblique juvenile branch intersection, continued from ',1);s=re.sub(r'Young-V268R3[a-zA-Z0-9]+\.blend','Young-'+a.revision+'.blend',s);f.write_text(s)
for f in a.output.glob('*.py'):compile(f.read_text(),str(f),'exec')
a.manifest.write_text(json.dumps(dict(previous_manifest_sha256=sha(a.previous_manifest),previous_source_sha256=m['prepared_source_sha256'],prepared_source_sha256={n:sha(a.output/n)for n in m['prepared_source_sha256']},actual_scout_sha256={f.name:sha(f)for f in (a.rhodo_proof,a.cam_proof)},scope='Both species actual measured early collar intersection scout passed; source full raw leaf and continuous collar gates pending; no native/optic.'),indent=2,sort_keys=True)+'\n')
