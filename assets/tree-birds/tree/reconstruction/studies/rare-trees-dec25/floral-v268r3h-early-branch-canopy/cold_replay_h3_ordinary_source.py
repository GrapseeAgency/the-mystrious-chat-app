"""Independent source-only H3 replay from immutable V2.3 ordinary files and
all ordinary transform scripts/data; no native Blender/cache input."""
import argparse,ast,hashlib,json,subprocess,sys
from pathlib import Path
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p,h):assert p.is_file() and not p.is_symlink() and sha(p)==h,str(p)
def main():
 p=argparse.ArgumentParser()
 for n in 'rare-root','closure','output','receipt':p.add_argument('--'+n,required=True,type=Path)
 a=p.parse_args();R=a.rare_root.resolve(strict=True);o=a.output.absolute();assert not o.exists() and R not in o.parents and o not in R.parents and not a.receipt.exists()
 closure=json.loads(a.closure.read_text());assert all(sha(R/n)==h for n,h in closure['ordinary_source_sha256'].items())
 o.mkdir(parents=True)
 def run(script,*args):subprocess.run([sys.executable,'-B',str(script),*map(str,args)],check=True,stdout=subprocess.DEVNULL)
 def check(stage,pin_manifest,built):
  pin(stage,sha(pin_manifest));m=json.loads(stage.read_text())
  for n,h in m['prepared_source_sha256'].items():
   p=built/n;pin(p,h);ast.parse(p.read_text(),filename=n)
  return dict(stage_dir=built.name,manifest_sha256=sha(stage),actual_source_sha256=m['prepared_source_sha256'])
 A=R/'floral-v268r3d-native-ready-source';D1=R/'floral-v268r3d1-shade-broad-phase-source';D2=R/'floral-v268r3d2-seasonal-juvenile-source';E=R/'floral-v268r3e-ascending-laterals-source';F=R/'floral-v268r3f-juvenile-branch-bud-merge';G=R/'floral-v268r3g-collar-compaction';H=R/'floral-v268r3h-early-branch-canopy'
 first=o/'initial-cold-r3d';receipt=o/'r3d-initial-replay-receipt.json'
 run(A/'cold_replay_r3d.py','--rare-root',R,'--output',first,'--receipt',receipt,'--closure',A/'r3d-exact-ordinary-closure.json')
 r3d=first/json.loads(receipt.read_text())['final_stage_dir'];rows=[]
 def simple(pack,script,manifest,previous,previous_manifest,stage,*extra):
  dst=o/stage;compiled=o/(stage+'.json');run(pack/script,'--previous',previous,'--previous-manifest',previous_manifest,'--output',dst,'--manifest',compiled,*extra)
  rows.append(check(compiled,pack/manifest,dst));return dst,compiled
 d1,d1m=simple(D1,'prepare_shade_query_optimization.py','prepared-shade-query-hashes.json',r3d,R/'floral-v268r3d-woodland-shade-floor-source/prepared-shade-floor-source-hashes.json','r3d1')
 d2,d2m=simple(D2,'prepare_true_bud_clock_source.py','prepared-bud-clock-source-hashes.json',d1,d1m,'r3d2')
 e,e0m=simple(E,'prepare_laterals_source.py','prepared-laterals-source-hashes.json',r3d,R/'floral-v268r3d-woodland-shade-floor-source/prepared-shade-floor-source-hashes.json','r3e')
 e1,e1m=simple(E,'prepare_laterals_exposed_ring_fix.py','prepared-laterals-exposed-ring-source-hashes.json',e,e0m,'r3e1')
 e2,e2m=simple(E,'prepare_deeper_lateral_petiole_source.py','prepared-deeper-lateral-petiole-hashes.json',e1,e1m,'r3e2','--negative-proof',E/'rhododendron-r3e1-actual-raw-triangle-audit.json')
 f=o/'r3f';fm=o/'r3f.json';run(F/'prepare_merge_branch_bud_source.py','--clock',d2,'--clock-manifest',d2m,'--branch',e2,'--branch-manifest',e2m,'--cam-negative-proof',E/'camellia-r3d-actual-raw-triangle-audit.json','--output',f,'--manifest',fm);rows.append(check(fm,F/'prepared-r3f-merge-source-hashes.json',f))
 g,gm=simple(G,'prepare_juvenile_collar_compaction.py','prepared-root-collar-compaction-hashes.json',f,fm,'r3g')
 g1,g1m=simple(G,'prepare_collar_crest_limit_source.py','prepared-root-collar-crest-hashes.json',g,gm,'r3g1','--negative-root-probe',G/'rhododendron-r3g-root-ring-probe.json')
 h,hm=simple(H,'prepare_early_ramification_source.py','prepared-early-ramification-source-hashes.json',g1,g1m,'r3h')
 h1,h1m=simple(H,'prepare_bounded_juvenile_root_grade_source.py','prepared-r3h1-bounded-root-grade-source-hashes.json',h,hm,'r3h1','--rhodo-table',H/'rhododendron-r3h-bounded-juvenile-root-grade-table.json','--cam-table',H/'camellia-r3h-bounded-juvenile-root-grade-table.json')
 h3,h3m=simple(H,'prepare_targeted_raw_petiole_correction.py','prepared-r3h3-targeted-raw-petiole-source-hashes.json',h1,h1m,'r3h3','--rhodo-raw-depths',H/'rhododendron-r3h1-targeted-raw-petiole-depths.json','--cam-raw-depths',H/'camellia-r3h1-targeted-raw-petiole-depths.json')
 result=dict(scope='Actual independent ordinary source cold replay only, not native and not recovery of historical local binary.',earlier_r3d_cold_receipt_sha256=sha(receipt),actual_fresh_stages=rows,final_source_sha256=rows[-1]['actual_source_sha256'],final_source_directory=h3.name)
 a.receipt.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print('SEALED H3 INDEPENDENT COLD SOURCE',sha(a.receipt),flush=True)
if __name__=='__main__':main()
