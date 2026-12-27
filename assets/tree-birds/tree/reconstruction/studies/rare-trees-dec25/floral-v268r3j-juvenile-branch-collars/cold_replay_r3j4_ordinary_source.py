import argparse,hashlib,json,subprocess,sys
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--h3-engine',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
D=Path(__file__).resolve().parent;H=D.parent/'floral-v268r3h-early-branch-canopy';a.output.mkdir(exist_ok=False)
def sha(x):return hashlib.sha256(x.read_bytes()).hexdigest()
h3=H/'prepared-r3h3-targeted-raw-petiole-source-hashes.json';prev=a.h3_engine;pm=h3
steps=[('j','prepare_age_sized_branch_collar_source.py','prepared-r3j-juvenile-collar-source-hashes.json',[]),('j1','prepare_subset_safe_collar_source.py','prepared-r3j1-subset-collar-source-hashes.json',[]),('j2','prepare_collar_clearance_solution_source.py','prepared-r3j2-clear-collar-source-hashes.json',['--scout-proof',str(D/'rhododendron-r3j-scout-clear-23-068.json')]),('j3','prepare_young_leaf_posture_source.py','prepared-r3j3-soft-leaf-posture-source-hashes.json',[]),('j4','prepare_developmental_collar_spacing_source.py','prepared-r3j4-developmental-spacing-source-hashes.json',[])]
rows=[]
for rev,script,m,extra in steps:
 out=a.output/rev;manifest=a.output/(rev+'.json')
 subprocess.run([sys.executable,str(D/script),'--previous',str(prev),'--previous-manifest',str(pm),'--output',str(out),'--manifest',str(manifest),'--revision','V268R3'+rev,*extra],check=True)
 expected=json.loads((D/m).read_text());actual=json.loads(manifest.read_text());assert actual['prepared_source_sha256']==expected['prepared_source_sha256']
 rows.append(dict(stage=rev,actual_manifest_sha256=sha(manifest),expected_manifest_sha256=sha(D/m),module_hashes=actual['prepared_source_sha256']))
 prev=out;pm=manifest
print(json.dumps(dict(scope='Independent ordinary source successor from exact cold reconstructed H3; no native/optic',stages=rows,final_source_sha256=rows[-1]['module_hashes']),indent=2,sort_keys=True))
