#!/usr/bin/env python3
"""Cold GitHub checkout -> fresh native physical roots, leaves, cambial
branch/buttress, species bark and independent stock. No workflow deployment.
All native operations use original root-coordinated bounded offline guards.
Default is source preflight/plan only. A fresh *source-only* checkout or
staged copy is required: no existing old native deliver directories used.
"""
import argparse,hashlib,json,os,subprocess,sys,time,shutil
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
BINARY='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
BUNDLED_PY='8cdd0a850fb71c7d83e8c8748651f7175ab9af85167ca5c08d0f0acac1ca7d85'
TOKEN='ROOT_COORDINATED_COLD_GITHUB_SOURCE_RECONSTRUCTION_RECIPE_ONLY'
SPEC={'rising-sun-redbud':('revision-c3-9-true-root-collar-continuity','Rising-Sun-Redbud-Cambial-Rootplate-C3-9-True-Root-Collar-Continuity'),
      'copper-beech':('revision-c2-9-persistent-spray-wood-node-leaves','Copper-Beech-Cambial-Rootplate-C2-9-Persistent-Spray-Wood-Node-Leaves')}
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
def need(c,m):
 if not c:raise RuntimeError(m)
def exact(p,h):need(p.is_file() and not p.is_symlink() and H(p)==h,'exact source pin '+str(p))
def own_dir(p):
 need(not p.exists() and p.resolve().is_relative_to(ROOT),'fresh private recipe output '+str(p));p.mkdir(mode=0o700);return p
def main():
 p=argparse.ArgumentParser();p.add_argument('--species',choices=tuple(SPEC),required=True);p.add_argument('--blender',type=Path,required=True);p.add_argument('--execute',action='store_true');p.add_argument('--permit',choices=(TOKEN,));a=p.parse_args();sp=a.species;s=ROOT/sp;base,stem=SPEC[sp]
 blender=a.blender.resolve();exact(blender,BINARY);py=blender.parent/'4.3/python/bin/python3.11';exact(py,BUNDLED_PY)
 manifest=HERE/'COLD-SPECIES-RECIPE-SOURCE-ROSTER-V4.json';m=J(manifest)
 for row in m['members']:
  q=ROOT/row['path'];need(q.resolve().is_relative_to(ROOT) and q.is_file() and q.stat().st_size==row['bytes'],'source-only immutable roster '+str(q));exact(q,row['sha256'])
 result=subprocess.run([str(py),'-I','-B','-c','import numpy; print(numpy.__version__)'],check=True,capture_output=True,text=True,timeout=15);need(result.stdout.strip()=='1.24.3','exact official bundled numpy source runtime')
 need(Path('/usr/bin/zstd').is_file() and Path('/usr/bin/python3').is_file(),'required local decompression and bounded guard host runtime')
 steps=['factory fresh author','base independent stock','physical root author','root independent stock','pure zstd raw decode and exact full numeric leaf fields']
 steps+=['exact positive wood/bark/fascicle fixtures (historical 73-relative hold retained)','new 282 adaptive source keys and source contact fields','direct leaf native author','leaf stock','primary adaptive native author','primary stock','four-buttress native author','four-buttress stock'] if sp=='rising-sun-redbud' else ['four-sector native author','four-sector stock','detached leaf native author','detached leaf stock']
 steps+=['geometry-bound species bark native author','full independent material/wood stock']
 if sp=='rising-sun-redbud':steps+=['source-proven actual lower-bole/collar physical bark relief V9 native author','physical bark relief independent stock']
 plan={'species':sp,'source_members_verified':len(m['members']),'source_roster_sha256':H(manifest),'blender_sha256':H(blender),'bundled_python_sha256':H(py),'steps':steps,'plan_only':not a.execute,'native_started':False}
 print(json.dumps(plan,indent=2),flush=True)
 if not a.execute:return
 need(a.permit==TOKEN,'root-coordinated explicit execution permit is mandatory')
 need(not (s/base/'deliver').exists() and not (s/'cold-source-native-recipe-dec27').exists(),'fresh source-only checkout, no old native deliver/output')
 w=own_dir(s/'cold-source-native-recipe-dec27');deliver=own_dir(s/base/'deliver');t=time.monotonic();log=[]
 env=os.environ.copy();env.update(PYTHONDONTWRITEBYTECODE='1',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',PYTHONNOUSERSITE='1',PYTHONOPTIMIZE='0')
 def journal(stage,cmd,cap):
  i=len(log);lf=w/(f'{i:02d}-{stage}.log');start=time.monotonic()
  with lf.open('x') as f:
   try:rc=subprocess.run(cmd,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,env=env,timeout=cap,close_fds=True).returncode
   except subprocess.TimeoutExpired:rc=124;f.write('\nROOT_RECIPE_OUTER_TIMEOUT_HELD\n')
  row={'stage':stage,'exit':rc,'seconds':round(time.monotonic()-start,3),'log_sha256':H(lf)};log.append(row)
  (w/'STAGE-JOURNAL.json').write_text(json.dumps(log,sort_keys=True,indent=2)+'\n')
  need(rc==0,'fresh bounded stage held: '+stage)
 def host(script,args,cap=290):
  journal(script.replace('.py',''),['/usr/bin/python3','-I','-B',str(HERE/script),*map(str,args)],cap)
 def pure(script,args,cap=600):
  journal(script.replace('.py',''),[str(py),'-B',str(HERE/script),*map(str,args)],cap)
 def current(out,stem0):
  master=out/(stem0+'.blend');author=out/(stem0+'.author.json');need(master.is_file() and author.is_file() and J(author)['nativeSceneSHA256']==H(master),'actual fresh native author linkage');return master,author
 def args_pair(M,A,S=None):
  x=['--master',M,'--master-sha',H(M),'--author',A,'--author-sha',H(A)]
  return x+(['--stock',S,'--stock-sha',H(S)] if S is not None else [])
 def stock(stage,M,A,label):
  o=own_dir(w/label);host('run_reconstructed_native_stock_v6_1.py',[sp,*args_pair(M,A),'--stage',stage,'--blender',blender,'--out',o,'--permit','ROOT_GRANTED_RECONSTRUCTED_ACTUAL_NATIVE_STOCK_ONLY'])
  z=o/'actual-native-stock.json';need(J(z)['actualNativeLoaded'] and J(z)['actualSceneSHA256']==H(M) and J(z)['actualNewAuthorSHA256']==H(A),'actual reopened scene custody '+stage);return z
 def author(script,permit,M,A,S,label,outstem,extras=(),species_arg=()):
  o=own_dir(w/label);host(script,[*species_arg,*args_pair(M,A,S),*extras,'--blender',blender,'--out',o,'--permit',permit]);return current(o,outstem)
 journal('factory-author',['/usr/bin/python3','-I','-B',str(s/base/'src/bounded_native_entry.py'),'author','--blender',str(blender),'--permit','ROOT_GRANTED_RARE_TREE_CROWN_B_AUTHOR_OR_ONE_BEAUTY'],285)
 M,A=current(deliver,stem);S=stock('base',M,A,'01-base-stock')
 pref='Rising-Sun-Redbud' if sp=='rising-sun-redbud' else 'Copper-Beech'
 M,A=author('run_reconstructed_native_root_patch.py','ROOT_GRANTED_RECONSTRUCTED_ACTUAL_NATIVE_ROOT_PATCH_ONLY',M,A,S,'02-root-author',pref+'-Fresh-Reconstructed-Physical-Root',species_arg=(sp,))
 S=stock('root-refined',M,A,'03-root-stock');rootM,rootA,rootS=M,A,S
 leafdir=own_dir(w/'04-fresh-raw-leaf-fixtures');raw=leafdir/'private-current-reconstructed-native.raw.blend'
 sys.path.insert(0,str(HERE));from cold_receipt_validation import leaf,adaptive
 if sp=='rising-sun-redbud':
  pure('recompute_reconstructed_redbud_leaf_transfer.py',['--root',ROOT,'--master',M,'--master-sha',H(M),'--stock',S,'--stock-sha',H(S),'--out',leafdir]);receipt=leafdir/'RECONSTRUCTED-REDBUD-LEAF-FIELD-REPLAY.json';leaf('redbud-leaf',receipt,raw,M,S)
  wood=own_dir(w/'05-primary-exact-wood');pure('recompute_reconstructed_redbud_primary_fixtures_cold.py',['--root',ROOT,'--replay',receipt,'--private-raw',raw,'--out',wood])
  exact(wood/'PRIMARY-EXACT-PER-DATE-WOOD-ROWS.csv','7d00b8884a819135b76ef890ded9e2091d1e2be84dde30e2a3e6b13b045ae43b');exact(wood/'PRIMARY-EXACT-LOCAL-BARK-COORDINATES.csv','2f6f20431b78268a847f910d8111c2c8f58db40588aa2b1878f192ba45607cb0');exact(wood/'PRIMARY-SOURCE-RELATIVE-HELD.json','dbb9d89c91669d82972cfc5241bf85a90f09d5e789eecb7d366715520c96f70a')
  ad=own_dir(w/'06-adaptive-fresh-source');pure('reconstruct_new_primary_adaptive_material_cold.py',['--root',ROOT,'--leaf-replay',receipt,'--private-raw',raw,'--wood-csv',wood/'PRIMARY-EXACT-PER-DATE-WOOD-ROWS.csv','--out',ad]);adaptive(ad/'NEW-PRIMARY-ADAPTIVE-MATERIAL-SOURCE.json',receipt)
  # The historical immutable proof remains the author gate. Fresh current
  # receipt is retained separately above, actual numeric tables checked
  # exact against every previous proof value before constructing gate dir.
  gate=own_dir(w/'07-adaptive-canonical-source-gate')
  shutil.copyfile(HERE/'REDBUD-NEW-PRIMARY-ADAPTIVE-MATERIAL-SOURCE.json',gate/'NEW-PRIMARY-ADAPTIVE-MATERIAL-SOURCE.json')
  for n,h in [('NEW-JUVENILE-ADAPTIVE-MATERIAL-KEYS.csv','7965072f5654e82b9e41e0ad1f2a7cde74b98d2baa0012ce9c182a70bbc2b7da'),('NEW-JUVENILE-PRIMARY-DETACHED-FIELDS.csv','5f6a4af2a702e70c8f460f96aa0fa6d5fe82b7f0b22fd4c15f45415250e8030a')]:exact(ad/n,h);shutil.copyfile(ad/n,gate/n);exact(gate/n,h)
  M,A=author('run_reconstructed_redbud_leaf_transfer_cold_v2.py','ROOT_GRANTED_RECONSTRUCTED_ACTUAL_REDBUD_LEAF_TRANSFER_ONLY',M,A,S,'08-leaf-author',pref+'-Fresh-Reconstructed-Root-And-Leaf-Transfer',('--fixture',receipt));S=stock('root-leaf-transfer',M,A,'09-leaf-stock')
  M,A=author('run_reconstructed_redbud_primary_adaptive.py','ROOT_GRANTED_RECONSTRUCTED_ACTUAL_REDBUD_PRIMARY_ADAPTIVE_AUTHOR_ONLY',M,A,S,'10-primary-author',pref+'-Fresh-Primary-Cambial-Adaptive-Material',('--wood-fixture-root',wood,'--adaptive-fixture-root',gate));S=stock('redbud-primary-adaptive',M,A,'11-primary-stock')
  M,A=author('run_reconstructed_redbud_four_buttress.py','ROOT_GRANTED_RECONSTRUCTED_ACTUAL_REDBUD_FOUR_BUTTRESS_AUTHOR_ONLY',M,A,S,'12-buttress-author','Redbud-Fresh-Four-Buttress-Basal-Cambium');S=stock('redbud-four-buttress',M,A,'13-buttress-stock');barkstem='Redbud'
 else:
  pure('recompute_reconstructed_copper_leaf_transfer.py',['--root',ROOT,*args_pair(M,A,S),'--out',leafdir]);receipt=leafdir/'RECONSTRUCTED-COPPER-DETACHED-FIELD-REPLAY.json';leaf('copper-leaf',receipt,raw,M,S,A)
  M,A=author('run_reconstructed_copper_four_sector.py','ROOT_GRANTED_RECONSTRUCTED_ACTUAL_COPPER_FOUR_SECTOR_AUTHOR_ONLY',M,A,S,'05-sector-author',pref+'-Fresh-Four-Sector-Basal-Cambium');S=stock('four-sector',M,A,'06-sector-stock')
  M,A=author('run_reconstructed_copper_leaf_transfer_cold.py','ROOT_GRANTED_RECONSTRUCTED_ACTUAL_COPPER_DETACHED_LEAF_TRANSFER_ONLY',M,A,S,'07-detached-author',pref+'-Fresh-Reconstructed-Root-And-Detached-Transfer',('--fixture',receipt));S=stock('four-sector-detached-transfer',M,A,'08-detached-stock');barkstem=pref
 M,A=author('run_reconstructed_species_bark_finish_v2.py','ROOT_GRANTED_RECONSTRUCTED_ACTUAL_SPECIES_BARK_FINISH_AUTHOR_ONLY',M,A,S,'14-bark-author',barkstem+'-Fresh-Local-Bark-Finish',species_arg=('--species',sp))
 o=own_dir(w/'15-bark-stock');host('run_reconstructed_species_bark_finish_stock_v2.py',['--species',sp,*args_pair(M,A),'--blender',blender,'--out',o,'--permit','ROOT_GRANTED_RECONSTRUCTED_ACTUAL_SPECIES_BARK_FINISH_STOCK_ONLY']);S=o/(barkstem+'-Fresh-Local-Bark-Finish.stock.json');need(J(S)['actualSceneSHA256']==H(M) and J(S)['actualNewAuthorSHA256']==H(A) and J(S)['sourceUnchanged'],'actual independent bark stock custody')
 if sp=='rising-sun-redbud':
  phys=HERE/'REDBUD-PHYSICAL-BARK-RELIEF-SOURCE-V9-LOWER-BOLE.json';axis=HERE/'REDBUD-PHYSICAL-BARK-RELIEF-AXIS-V9-PROOF.json';exact(phys,'84d09bccdf736659338897e1f68def7988a92e2926079e52c9f0fe0b5ea7e73c');exact(axis,'467d96f4148b80e4207d477a639c4d2421a1eda5a6d77e7c51f3c9f660cc2e49')
  M,A=author('run_reconstructed_redbud_physical_bark_relief_v9.py','ROOT_GRANTED_RECONSTRUCTED_ACTUAL_REDBUD_PHYSICAL_BARK_RELIEF_V9_AUTHOR_ONLY',M,A,S,'16-physical-bark-author','Redbud-Fresh-Physical-Bark-Relief',('--proof',phys,'--proof-sha',H(phys),'--axis-proof',axis,'--axis-proof-sha',H(axis)))
  o=own_dir(w/'17-physical-bark-stock');host('run_reconstructed_redbud_physical_bark_relief_stock.py',['--species',sp,*args_pair(M,A),'--blender',blender,'--out',o,'--permit','ROOT_GRANTED_RECONSTRUCTED_ACTUAL_REDBUD_PHYSICAL_BARK_RELIEF_STOCK_ONLY']);S=o/'Redbud-Fresh-Physical-Bark-Relief.stock.json';need(J(S)['actualSceneSHA256']==H(M) and J(S)['actualNewAuthorSHA256']==H(A) and J(S)['sourceUnchanged'],'actual independent final physical bark stock custody')
 final={'kind':'Cold fresh source-only checkout native recipe completed; not recovery of historical binary or visual acceptance','species':sp,'source_roster_sha256':H(manifest),'actualFinalNativeSHA256':H(M),'actualFinalAuthorSHA256':H(A),'actualFinalIndependentStockSHA256':H(S),'actualFreshRootNativeSHA256':H(rootM),'actualFreshRootAuthorSHA256':H(rootA),'actualFreshRootStockSHA256':H(rootS),'actualFreshRawSHA256':H(raw),'actualFreshLeafReceiptSHA256':H(receipt),'stage_journal_sha256':H(w/'STAGE-JOURNAL.json'),'native_optics_pending':True,'wallSeconds':round(time.monotonic()-t,3)}
 (w/'COLD-NATIVE-SOURCE-FINAL-STOCK-RECEIPT.json').write_text(json.dumps(final,sort_keys=True,indent=2)+'\n');print(json.dumps(final,sort_keys=True,indent=2),flush=True)
if __name__=='__main__':main()
