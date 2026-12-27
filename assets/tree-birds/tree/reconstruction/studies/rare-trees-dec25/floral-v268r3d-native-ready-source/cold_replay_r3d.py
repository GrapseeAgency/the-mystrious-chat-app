"""Four original stage cold replay -> R3a -> R3b -> R3c -> R3d.
Only ordinary source, no existing stage/native material, no native launch."""
import argparse,ast,hashlib,json,subprocess,sys
from pathlib import Path
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p,h):assert p.is_file() and not p.is_symlink() and sha(p)==h,str(p)
def exact_engine(p,manifest):
 m=json.loads(manifest.read_text())['prepared_source_sha256']
 for n,h in m.items():pin(p/n,h);ast.parse((p/n).read_text())
 return m
def main():
 p=argparse.ArgumentParser();p.add_argument('--rare-root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--receipt',type=Path,required=True);p.add_argument('--closure',type=Path,required=True);a=p.parse_args()
 R=a.rare_root.resolve(strict=True);o=a.output.absolute();assert not o.exists() and not a.receipt.exists() and R not in o.parents and o not in R.parents
 closure=json.loads(a.closure.read_text())
 for n,h in closure['ordinary_source_sha256'].items():pin(R/n,h)
 o.mkdir(parents=True)
 r=R/'floral-v268r3-native-optical-cold-source';first=o/'first-four-fresh-stages'
 subprocess.run([sys.executable,'-B',str(r/'cold_rebuild_exact_source.py'),'--rare-root',str(R),'--output',str(first),'--receipt',str(o/'r3-reconstruction.json')],check=True)
 previous=first/'engine-stage-3';records=[]
 for pack,script,name in [
 ('floral-v268r3a-exact-bark-owner-fix-source','prepare_bark_owner_repair.py','V268R3a-source-stage.json'),
 ('floral-v268r3b-live-upper-leaf-fixed-renewal-anthesis-source','prepare_botanical_source.py','V268R3b-source-stage.json')]:
  base=R/pack;target=o/name.split('-')[0];subprocess.run([sys.executable,'-B',str(base/script),'--previous-engine',str(previous),'--output',str(target)],check=True)
  m=base/'prepared-source-hashes.json';pin(target/name,sha(m));records.append(dict(stage=name,source_manifest_sha256=sha(m),actual_source_sha256=exact_engine(target,m)));previous=target
 for pack,script,name,extraflag in [
 ('floral-v268r3c-root-contact-and-shade-source','prepare_root_contact_source.py','prepared-root-contact-source-hashes.json',None),
 ('floral-v268r3d-woodland-shade-floor-source','prepare_shade_floor_source.py','prepared-shade-floor-source-hashes.json','floral-v268r3c-root-contact-and-shade-source/prepared-root-contact-source-hashes.json')]:
  base=R/pack;target=o/pack.split('-')[1];manifest=o/(name+'.json');cmd=[sys.executable,'-B',str(base/script),'--previous',str(previous),'--output',str(target),'--manifest',str(manifest)]
  if extraflag:cmd+=['--previous-manifest',str(R/extraflag)]
  subprocess.run(cmd,check=True);m=base/name;pin(manifest,sha(m));records.append(dict(stage=name,source_manifest_sha256=sha(m),actual_source_sha256=exact_engine(target,m)));previous=target
 report=dict(scope='All eight exact ordinary source stages reproduced independently from pinned V2.3 ordinary modules; no existing candidate/cache/native object input or Blender launch.',baseline_github_commit=closure['baseline_github_commit'],earlier_cold_receipt_sha256=sha(o/'r3-reconstruction.json'),new_actual_stages=records,final_stage_dir=previous.name,actual_final_source_sha256=records[-1]['actual_source_sha256'])
 a.receipt.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
 print('SEALED EXACT R3D COLD SOURCE',sha(a.receipt),flush=True)
if __name__=='__main__':main()
