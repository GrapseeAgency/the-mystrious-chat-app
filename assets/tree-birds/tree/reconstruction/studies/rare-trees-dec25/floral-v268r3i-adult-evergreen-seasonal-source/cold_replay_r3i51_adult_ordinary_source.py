"""Fresh source-only H3 whole cold replay then exact independent adult
seasonal source transforms. No native/cache material and no GitHub action."""
import argparse,ast,hashlib,json,subprocess,sys
from pathlib import Path
p=argparse.ArgumentParser()
for n in 'rare-root','closure','output','receipt':p.add_argument('--'+n,required=True,type=Path)
a=p.parse_args();root=a.rare_root.resolve(strict=True);out=a.output.absolute();assert not out.exists() and not a.receipt.exists() and root not in out.parents and out not in root.parents
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
doc=json.loads(a.closure.read_text());assert all((root/n).is_file()and sha(root/n)==h for n,h in doc['ordinary_source_sha256'].items())
def run(*cmd):subprocess.run([sys.executable,'-B',*map(str,cmd)],check=True,stdout=subprocess.DEVNULL)
H=root/'floral-v268r3h-early-branch-canopy';I=root/'floral-v268r3i-adult-evergreen-seasonal-source'
out.mkdir();h=out/'fresh-h3';hr=out/'h3-source-receipt.json'
run(H/'cold_replay_h3_ordinary_source.py','--rare-root',root,'--closure',H/'r3h3-ordinary-source-closure.json','--output',h,'--receipt',hr)
previous=h/json.loads(hr.read_text())['final_source_directory'];manifest=H/'prepared-r3h3-targeted-raw-petiole-source-hashes.json';records=[]
for stage,script,name in (
 ('i','prepare_adult_seasonal_source.py','prepared-r3i-adult-seasonal-source-hashes.json'),
 ('i1','prepare_fixed_senescent_attachment_source.py','prepared-r3i1-fixed-seasonal-attachment-source-hashes.json'),
 ('i2','prepare_actual_member_fall_source.py','prepared-r3i2-actual-member-fall-source-hashes.json'),
 ('i3','prepare_unique_member_abscission_source.py','prepared-r3i3-unique-corolla-release-source-hashes.json'),
 ('i4','prepare_actual_capsule_dehiscence_source.py','prepared-r3i4-capsule-dehiscence-source-hashes.json'),
 ('i5','prepare_representative_release_batch_source.py','prepared-r3i5-natural-release-batch-source-hashes.json'),
 ('i51','prepare_exact_release_query_source.py','prepared-r3i51-exact-release-source-hashes.json')):
 dst=out/stage;mf=out/(stage+'.json')
 run(I/script,'--previous',previous,'--previous-manifest',manifest,'--output',dst,'--manifest',mf)
 expected=I/name;assert sha(mf)==sha(expected);m=json.loads(mf.read_text())
 for n,h in m['prepared_source_sha256'].items():assert sha(dst/n)==h;ast.parse((dst/n).read_text(),filename=n)
 records.append(dict(stage=stage,actual_manifest_sha256=sha(mf),actual_sources=m['prepared_source_sha256']))
 previous=dst;manifest=mf
result=dict(scope='Independent actual ordinary source replay through H3 and all adult source transformations. No native binary, no prior prepared cache, no optical claim.',h3_fresh_cold_receipt_sha256=sha(hr),actual_adult_stages=records,actual_final_source_sha256=records[-1]['actual_sources'],actual_final_source_directory=previous.name)
a.receipt.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print('SEALED ADULT SOURCE REPLAY',sha(a.receipt),flush=True)
