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
 manifest=HERE/'COLD-SPECIES-RECIPE-SOURCE-ROSTER-V7-6.json';m=J(manifest)
 for row in m['members']:
  q=ROOT/row['path'];need(q.resolve().is_relative_to(ROOT) and q.is_file() and q.stat().st_size==row['bytes'],'source-only immutable roster '+str(q));exact(q,row['sha256'])
 result=subprocess.run([str(py),'-I','-B','-c','import numpy; print(numpy.__version__)'],check=True,capture_output=True,text=True,timeout=15);need(result.stdout.strip()=='1.24.3','exact official bundled numpy source runtime')
 need(Path('/usr/bin/zstd').is_file() and Path('/usr/bin/python3').is_file(),'required local decompression and bounded guard host runtime')
 steps=['factory fresh author','base independent stock','physical root author','root independent stock','pure zstd raw decode and exact full numeric leaf fields']
 steps+=['exact positive wood/bark/fascicle fixtures (historical 73-relative hold retained)','new 282 adaptive source keys and source contact fields','direct leaf native author','leaf stock','actual same-parent subframe insertion/update negative diagnostic; distinct exact no-update diagnostic','primary adaptive exact sorted no-update native author','actual saved native representable source FCurve input diagnosis','primary stock','four-buttress native author','four-buttress stock'] if sp=='rising-sun-redbud' else ['four-sector native author','four-sector stock','detached leaf native author','detached leaf stock']
 steps+=['geometry-bound species bark native author','full independent material/wood stock']
 steps+=['source-proven Redbud V10 measured arm02 shoulder and lower bole physical author','physical geometry and material independent stock'] if sp=='rising-sun-redbud' else ['source-proven Fagus V4 stronger broad physical lower bole and collar author','physical geometry and material independent stock','actual measured V9 two-point aerial collar correction and independent stock']
 if sp=='rising-sun-redbud':steps+=['actual source-proven child-aperture-safe root03 shoulder taper author and independent stock','actual source-proven natural upper crest sinking root03 author and independent stock']
 steps+=['pure fresh root-clear grass numeric regeneration and exact canonical text gate','native root-clear standing grass author and independent stock','pure fresh seasonal standing blade geometry/tint/clock regeneration and exact canonical text gate','native seasonal grass author and independent stock']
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
 def stock(stage,M,A,label,extras=()):
  o=own_dir(w/label);host('run_reconstructed_native_stock_v6_3_float_input_candidate.py',[sp,*args_pair(M,A),'--stage',stage,'--blender',blender,'--out',o,'--permit','ROOT_GRANTED_RECONSTRUCTED_ACTUAL_NATIVE_STOCK_ONLY',*extras])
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
  dd=own_dir(w/'10-primary-subframe-diagnostic')
  host('run_redbud_adaptive_native_key_insertion_diagnostic.py',[*args_pair(M,A,S),'--adaptive',gate,'--blender',blender,'--out',dd,'--permit','ROOT_GRANTED_REDBUD_ACTUAL_ADAPTIVE_KEY_INSERTION_DIAGNOSTIC_ONLY'])
  failed=dd/'actual-key-insertion-diagnostic.json';z=J(failed);need(z['actualParentMasterSHA256']==H(M) and z['actualParentIndependentStockSHA256']==H(S) and len(z['actualOriginalInsertionMismatches'])==3 and len(z['actualDirectExactKeyPointMismatches'])==3 and not z['actualDirectPointAndEvaluationPass'] and not z['nativeSaved'] and z['originalSourceUnchanged'],'actual same-parent observed three close-knot insertion and update failures required, hold otherwise')
  dd2=own_dir(w/'10-primary-no-dedup-diagnostic')
  host('run_redbud_adaptive_native_no_dedup_diagnostic_v2.py',[*args_pair(M,A,S),'--adaptive',gate,'--prior-diagnostic',failed,'--prior-diagnostic-sha',H(failed),'--blender',blender,'--out',dd2,'--permit','ROOT_GRANTED_REDBUD_ACTUAL_ADAPTIVE_NO_DEDUP_DIAGNOSTIC_V2_ONLY'])
  diag=dd2/'actual-no-dedup-diagnostic-v2.json';z=J(diag);need(z['actualParentMasterSHA256']==H(M) and z['actualParentIndependentStockSHA256']==H(S) and z['actualPriorFailedDiagnosticSHA256']==H(failed) and z['actualDirectPointAndEvaluationPass'] and z['actualDirectFCurveEvaluationSamplesPerCurve']==563 and not z['actualDirectExactKeyPointMismatches'] and not z['actualDirectFCurveEvaluationViolations'] and not z['nativeSaved'] and z['originalSourceUnchanged'],'actual same-parent no-update exact source subframe points and evaluations must pass, hold otherwise')
  M,A=author('run_reconstructed_redbud_primary_adaptive_v3_no_dedup_candidate.py','ROOT_GRANTED_RECONSTRUCTED_ACTUAL_REDBUD_PRIMARY_ADAPTIVE_V3_NO_DEDUP_AUTHOR_ONLY',M,A,S,'10-primary-author',pref+'-Fresh-Primary-Cambial-Adaptive-Material',('--wood-fixture-root',wood,'--adaptive-fixture-root',gate,'--diagnostic',diag,'--diagnostic-sha',H(diag)))
  # Actual earlier V6.2 native stock failure log is immutable source
  # evidence. Fresh saved candidate diagnosis observes both real input
  # representations on the newly created current master, no blind retry.
  failed_stock=s/'reconstructed-native-primary-adaptive-v3-stock-v62/actual-native-stock.log';exact(failed_stock,'a0877a558e8b7c2fe13c86e50e46243576a9e52968fa499d8fee3cf27ea812ad')
  dd3=own_dir(w/'10-saved-adaptive-float-input-diagnostic');host('run_redbud_adaptive_saved_float_input_diagnostic_v3.py',[*args_pair(M,A),'--failed-log',failed_stock,'--failed-log-sha',H(failed_stock),'--blender',blender,'--out',dd3,'--permit','ROOT_GRANTED_REDBUD_ACTUAL_SAVED_FLOAT_INPUT_DIAGNOSTIC_V3_ONLY'])
  fd=dd3/'actual-saved-float-input-diagnostic-v3.json';v=J(fd);need(v['actualMasterSHA256']==H(M) and v['actualAuthorSHA256']==H(A) and v['actualNativeRepresentationDiagnosisPass'] and v['actualSavedInventoryMatchesAuthor'],'actual fresh saved native exact representable input diagnostic pass before stock')
  S=stock('redbud-primary-adaptive',M,A,'11-primary-stock',('--float-input-diagnostic',fd,'--float-input-diagnostic-sha',H(fd)))
  M,A=author('run_reconstructed_redbud_four_buttress.py','ROOT_GRANTED_RECONSTRUCTED_ACTUAL_REDBUD_FOUR_BUTTRESS_AUTHOR_ONLY',M,A,S,'12-buttress-author','Redbud-Fresh-Four-Buttress-Basal-Cambium');S=stock('redbud-four-buttress',M,A,'13-buttress-stock');barkstem='Redbud'
 else:
  pure('recompute_reconstructed_copper_leaf_transfer.py',['--root',ROOT,*args_pair(M,A,S),'--out',leafdir]);receipt=leafdir/'RECONSTRUCTED-COPPER-DETACHED-FIELD-REPLAY.json';leaf('copper-leaf',receipt,raw,M,S,A)
  M,A=author('run_reconstructed_copper_four_sector.py','ROOT_GRANTED_RECONSTRUCTED_ACTUAL_COPPER_FOUR_SECTOR_AUTHOR_ONLY',M,A,S,'05-sector-author',pref+'-Fresh-Four-Sector-Basal-Cambium');S=stock('four-sector',M,A,'06-sector-stock')
  M,A=author('run_reconstructed_copper_leaf_transfer_cold.py','ROOT_GRANTED_RECONSTRUCTED_ACTUAL_COPPER_DETACHED_LEAF_TRANSFER_ONLY',M,A,S,'07-detached-author',pref+'-Fresh-Reconstructed-Root-And-Detached-Transfer',('--fixture',receipt));S=stock('four-sector-detached-transfer',M,A,'08-detached-stock');barkstem=pref
 M,A=author('run_reconstructed_species_bark_finish_v2.py','ROOT_GRANTED_RECONSTRUCTED_ACTUAL_SPECIES_BARK_FINISH_AUTHOR_ONLY',M,A,S,'14-bark-author',barkstem+'-Fresh-Local-Bark-Finish',species_arg=('--species',sp))
 o=own_dir(w/'15-bark-stock');host('run_reconstructed_species_bark_finish_stock_v3_saved_label.py',['--species',sp,*args_pair(M,A),'--blender',blender,'--out',o,'--permit','ROOT_GRANTED_RECONSTRUCTED_ACTUAL_SPECIES_BARK_FINISH_STOCK_ONLY']);S=o/(barkstem+'-Fresh-Local-Bark-Finish.stock.json');need(J(S)['actualSceneSHA256']==H(M) and J(S)['actualNewAuthorSHA256']==H(A) and J(S)['sourceUnchanged'],'actual independent bark stock custody')
 if sp=='rising-sun-redbud':
  phys=HERE/'REDBUD-PHYSICAL-BARK-RELIEF-SOURCE-V10-COLLAR-CANDIDATE.json';axis=HERE/'REDBUD-PHYSICAL-BARK-RELIEF-AXIS-V10-PROOF.json';exact(phys,'0dae6a148a2d722a1777c4f27a504d633b550b2886ac1deaac23658be7a784cd');exact(axis,'d32264c9b643e853a9051b2cc985b38b6cec8b6bda5ca849358355093f2627b3')
  M,A=author('run_reconstructed_redbud_physical_bark_relief_v10.py','ROOT_GRANTED_RECONSTRUCTED_ACTUAL_REDBUD_PHYSICAL_BARK_RELIEF_V10_AUTHOR_ONLY',M,A,S,'16-physical-bark-author','Redbud-Fresh-Physical-Bark-Relief',('--proof',phys,'--proof-sha',H(phys),'--axis-proof',axis,'--axis-proof-sha',H(axis)))
  o=own_dir(w/'17-physical-bark-stock');host('run_reconstructed_redbud_physical_bark_relief_v10_stock.py',['--species',sp,*args_pair(M,A),'--blender',blender,'--out',o,'--permit','ROOT_GRANTED_RECONSTRUCTED_ACTUAL_REDBUD_PHYSICAL_BARK_RELIEF_V10_STOCK_ONLY']);S=o/'Redbud-Fresh-Physical-Bark-Relief.stock.json';need(J(S)['actualSceneSHA256']==H(M) and J(S)['actualNewAuthorSHA256']==H(A) and J(S)['sourceUnchanged'],'actual independent final physical bark stock custody')
 else:
  phys=HERE/'COPPER-FAGUS-LOWER-BOLE-COLLAR-SOURCE-V4-CANDIDATE.json';axis=HERE/'COPPER-FAGUS-LOWER-BOLE-COLLAR-AXIS-V4-PROOF.json';exact(phys,'45136eb5b9eaf26983469c263163035e3ff96ee04fa3ace59f923f7195726b56');exact(axis,'f32960c58f706e43258476f6052db0f031eca7a6f594664c6bdcf841ff65cde3')
  M,A=author('run_reconstructed_copper_fagus_lower_bole_collar_v4.py','ROOT_GRANTED_RECONSTRUCTED_ACTUAL_COPPER_FAGUS_BOLE_COLLAR_V4_AUTHOR_ONLY',M,A,S,'16-fagus-physical-bole-collar-author','Copper-Beech-Fresh-Fagus-Lower-Bole-Collar',('--proof',phys,'--proof-sha',H(phys),'--axis-proof',axis,'--axis-proof-sha',H(axis)))
  o=own_dir(w/'17-fagus-physical-bole-collar-stock');host('run_reconstructed_copper_fagus_lower_bole_collar_v4_stock.py',['--species',sp,*args_pair(M,A),'--blender',blender,'--out',o,'--permit','ROOT_GRANTED_RECONSTRUCTED_ACTUAL_COPPER_FAGUS_BOLE_COLLAR_V4_STOCK_ONLY']);S=o/'Copper-Beech-Fresh-Fagus-Lower-Bole-Collar.stock.json';need(J(S)['actualSceneSHA256']==H(M) and J(S)['actualNewAuthorSHA256']==H(A) and J(S)['sourceUnchanged'],'actual independent final stronger Fagus physical bark stock custody')
  v9=HERE/'COPPER-FAGUS-AERIAL-COLLAR-LOCAL-CONTACT-SOURCE-V9-SUBSET-CANDIDATE.json';v9axis=HERE/'COPPER-FAGUS-AERIAL-COLLAR-LOCAL-CONTACT-AXIS-V9-PROOF.json';exact(v9,'bae1ed86f41156385598d77305e879e8d33e495316e29ba218238342a3fbfe88');exact(v9axis,'2b69b6a1ca9d9a3f56266661052ae56e94c9e9d1a874ccd73d4b3fcc5529e0ff')
  M,A=author('run_reconstructed_copper_fagus_aerial_collar_contact_v9.py','ROOT_GRANTED_RECONSTRUCTED_ACTUAL_COPPER_FAGUS_AERIAL_COLLAR_CONTACT_V9_AUTHOR_ONLY',M,A,S,'17-fagus-aerial-collar-contact-v9-author','Copper-Beech-Fresh-Fagus-Aerial-Collar-Contact-V9',('--proof',v9,'--proof-sha',H(v9),'--axis-proof',v9axis,'--axis-proof-sha',H(v9axis)))
  o=own_dir(w/'17-fagus-aerial-collar-contact-v9-stock');host('run_reconstructed_copper_fagus_aerial_collar_contact_v9_stock.py',['--species',sp,*args_pair(M,A),'--blender',blender,'--out',o,'--permit','ROOT_GRANTED_RECONSTRUCTED_ACTUAL_COPPER_FAGUS_AERIAL_COLLAR_CONTACT_V9_STOCK_ONLY']);S=o/'Copper-Beech-Fresh-Fagus-Aerial-Collar-Contact-V9.stock.json';need(J(S)['actualSceneSHA256']==H(M) and J(S)['actualNewAuthorSHA256']==H(A) and J(S)['sourceUnchanged'],'actual independent Fagus V9 physical contact correction custody')


 if sp=='rising-sun-redbud':
  rootproof=HERE/'REDBUD-ROOT03-CREST-TAPER-SOURCE-V3-CANDIDATE.json';rootaxis=HERE/'REDBUD-ROOT03-CREST-TAPER-AXIS-V3-PROOF.json';exact(rootproof,'511f236d6ae15029c461cefa7f41b00c33e4da300cb793e2ec0bacfdf1a7af52');exact(rootaxis,'12ac0483dc51a92c81b87132b34f06db2fb8d582298f4a3893d7fb63bc2f52a8')
  M,A=author('run_reconstructed_redbud_root03_taper_v3.py','ROOT_GRANTED_RECONSTRUCTED_ACTUAL_REDBUD_ROOT03_TAPER_V3_AUTHOR_ONLY',M,A,S,'17-root03-taper-author','Redbud-Fresh-Root03-Crest-Taper',('--proof',rootproof,'--proof-sha',H(rootproof),'--axis-proof',rootaxis,'--axis-proof-sha',H(rootaxis)))
  o=own_dir(w/'17-root03-taper-stock');host('run_reconstructed_redbud_root03_taper_v3_stock.py',['--species',sp,*args_pair(M,A),'--blender',blender,'--out',o,'--permit','ROOT_GRANTED_RECONSTRUCTED_ACTUAL_REDBUD_ROOT03_TAPER_V3_STOCK_ONLY']);S=o/'Redbud-Fresh-Root03-Crest-Taper.stock.json';need(J(S)['actualSceneSHA256']==H(M) and J(S)['actualNewAuthorSHA256']==H(A) and J(S)['sourceUnchanged'],'actual independent child-aperture-safe root03 taper final stock custody')
  bury=HERE/'REDBUD-ROOT03-CAMBIAL-CREST-NATURAL-BURIAL-AGE-SOURCE-V4-3.json';baxis=HERE/'REDBUD-ROOT03-NATURAL-CREST-BURIAL-AXIS-V4-3-PROOF.json';exact(bury,'bcb39501510817320ed05e4063d092c01953396c865a0e9882facff54c73496a');exact(baxis,'cdde81130a4a67c40dbe68761ae27c9e1dbf09a4eb5203b4ea2adb4937abadc5')
  M,A=author('run_reconstructed_redbud_root03_natural_crest_burial_v4_3.py','ROOT_GRANTED_RECONSTRUCTED_ACTUAL_REDBUD_ROOT03_NATURAL_CREST_BURIAL_V4_3_AUTHOR_ONLY',M,A,S,'17-root03-natural-crest-burial-author','Redbud-Fresh-Root03-Natural-Crest-Burial',('--proof',bury,'--proof-sha',H(bury),'--axis-proof',baxis,'--axis-proof-sha',H(baxis)))
  o=own_dir(w/'17-root03-natural-crest-burial-stock');host('run_reconstructed_redbud_root03_natural_crest_burial_v4_3_stock.py',['--species',sp,*args_pair(M,A),'--blender',blender,'--out',o,'--permit','ROOT_GRANTED_RECONSTRUCTED_ACTUAL_REDBUD_ROOT03_NATURAL_CREST_BURIAL_V4_3_STOCK_ONLY']);S=o/'Redbud-Fresh-Root03-Natural-Crest-Burial.stock.json';need(J(S)['actualSceneSHA256']==H(M) and J(S)['actualNewAuthorSHA256']==H(A) and J(S)['sourceUnchanged'],'actual independent natural-root-crest source stock custody')


 physicalM,physicalA,physicalS=M,A,S
 # Rebuild every groundcover numeric field from the freshly decoded
 # independently stocked root-stage native source, never the old cache.
 freshgrass=w/'18-fresh-grass-source';grassgate=w/'19-grass-native-canonical-gate';grassreceipt=w/'19-grass-source-exact-gate.json'
 pure('build_root_clear_near_groundcover_source_cold_v1.py',['--root',ROOT,'--species',sp,'--raw',raw,'--leaf-replay',receipt,'--root-master',rootM,'--root-author',rootA,'--stock',rootS,*(['--wood-csv',wood/'PRIMARY-EXACT-PER-DATE-WOOD-ROWS.csv'] if sp=='rising-sun-redbud' else []),'--out',freshgrass])
 pure('verify_cold_species_groundcover_gate_v1.py',['--kind','grass','--species',sp,'--fresh',freshgrass,'--out',grassgate,'--report',grassreceipt]);need(J(grassreceipt)['actualAllGeneratedSourceTablesByteExact'],'actual freshly generated grass tables exact')
 M,A=author('run_reconstructed_root_clear_groundcover_v7.py','ROOT_GRANTED_RECONSTRUCTED_ACTUAL_ROOT_CLEAR_GROUNDCOVER_AUTHOR_ONLY',M,A,S,'20-grass-author',barkstem+'-Fresh-Root-Clear-Groundcover',('--cache',grassgate),species_arg=('--species',sp))
 o=own_dir(w/'21-grass-stock');host('run_reconstructed_root_clear_groundcover_stock_v7.py',['--species',sp,*args_pair(M,A),'--blender',blender,'--out',o,'--permit','ROOT_GRANTED_RECONSTRUCTED_ACTUAL_ROOT_CLEAR_GROUNDCOVER_STOCK_ONLY']);S=o/(barkstem+'-Fresh-Root-Clear-Groundcover.stock.json');need(J(S)['actualSceneSHA256']==H(M) and J(S)['actualNewAuthorSHA256']==H(A) and J(S)['sourceUnchanged'],'actual independent root-clear grass stage stock custody')
 freshseason=w/'22-fresh-seasonal-grass-source';seasongate=w/'23-seasonal-grass-canonical-gate';seasonreceipt=w/'23-seasonal-grass-exact-gate.json'
 pure('build_species_groundcover_seasonal_source_v1.py',['--root',ROOT,'--species',sp,'--grass-cache',grassgate,'--out',freshseason]);pure('verify_cold_species_groundcover_gate_v1.py',['--kind','seasonal','--species',sp,'--fresh',freshseason,'--out',seasongate,'--report',seasonreceipt]);need(J(seasonreceipt)['actualAllGeneratedSourceTablesByteExact'],'actual freshly generated season groundcover tables exact')
 M,A=author('run_reconstructed_species_groundcover_seasonal_v1.py','ROOT_GRANTED_RECONSTRUCTED_ACTUAL_SPECIES_SEASONAL_GROUNDCOVER_AUTHOR_ONLY',M,A,S,'24-seasonal-grass-author',barkstem+'-Fresh-Seasonal-Near-Field-Groundcover',('--season-cache',seasongate),species_arg=('--species',sp))
 o=own_dir(w/'25-seasonal-grass-stock');host('run_reconstructed_species_groundcover_seasonal_stock_v1.py',['--species',sp,*args_pair(M,A),'--proof',seasongate/'SPECIES-GROUNDCOVER-SEASONAL-SOURCE.json','--blender',blender,'--out',o,'--permit','ROOT_GRANTED_RECONSTRUCTED_ACTUAL_SPECIES_SEASONAL_GROUNDCOVER_STOCK_ONLY']);S=o/(barkstem+'-Fresh-Seasonal-Near-Field-Groundcover.stock.json');need(J(S)['actualSceneSHA256']==H(M) and J(S)['actualNewAuthorSHA256']==H(A) and J(S)['sourceUnchanged'],'actual independent final seasonal grass stage stock custody')

 final={'kind':'Cold fresh source-only checkout native recipe completed; not recovery of historical binary or visual acceptance','species':sp,'source_roster_sha256':H(manifest),'actualPhysicalArtBeforeGrassNativeSHA256':H(physicalM),'actualPhysicalArtBeforeGrassAuthorSHA256':H(physicalA),'actualPhysicalArtBeforeGrassStockSHA256':H(physicalS),'actualFreshGrassExactNumericGateSHA256':H(grassreceipt),'actualFreshSeasonalGrassExactNumericGateSHA256':H(seasonreceipt),'actualFinalNativeSHA256':H(M),'actualFinalAuthorSHA256':H(A),'actualFinalIndependentStockSHA256':H(S),'actualFreshRootNativeSHA256':H(rootM),'actualFreshRootAuthorSHA256':H(rootA),'actualFreshRootStockSHA256':H(rootS),'actualFreshRawSHA256':H(raw),'actualFreshLeafReceiptSHA256':H(receipt),'stage_journal_sha256':H(w/'STAGE-JOURNAL.json'),'native_optics_pending':True,'wallSeconds':round(time.monotonic()-t,3)}
 (w/'COLD-NATIVE-SOURCE-FINAL-STOCK-RECEIPT.json').write_text(json.dumps(final,sort_keys=True,indent=2)+'\n');print(json.dumps(final,sort_keys=True,indent=2),flush=True)
if __name__=='__main__':main()
