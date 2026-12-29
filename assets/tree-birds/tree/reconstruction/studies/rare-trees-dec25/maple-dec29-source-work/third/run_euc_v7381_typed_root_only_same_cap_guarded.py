#!/usr/bin/python3
"""Root-owned one-shot exact V738 author, independent reopen, matched close.
No automatic retry or larger caps. Reuse verified V706 offline child and
shared native lane, preserve actual parent master/stock. Do not run outside root.
"""
from pathlib import Path
import argparse,fcntl,hashlib,json,os,re,shutil,struct,subprocess,sys,time
HERE=Path(__file__).resolve().parent;NEXT=HERE.parent/'next';ORIG=Path('/workspace/shared/rare-trees-dec25/eucalyptus-github-reconstruction-r1');sys.dont_write_bytecode=True;sys.path.insert(0,str(ORIG))
import run_euc_v706_installed432_f423_specimen_only as prev
old=prev.old;M=prev.M2;A=prev.AUTH;T=prev.STOCK;MH='b0518c7d3d228be82b297a6001de210b63179c93359f362f3852938b82843cda';AH='83a037041be94ebb10782d4e40cadbb66e3a7a47e4b460b7cbde5fdcee89307b';TH='9688bf42c2fa60a34fe0b7e0f72126fbd65b23c5a05194b8cddbadff41a2acb7';LH='e08b3c5bdd771e6b82f6ce1b75c2fade7edd1881c02708823849690c980bd67f';V6H='c7933d0855f277b7781867d006258fda504d64e079b2b67b81fcb2e3592dba22';V6E='98063d426a4554bc88a4828bccbbef57841c2324e383ca54a94ead4bbf1808bd';E=HERE/'native_eucalyptus_v7381_typed_author_reopen_matched_close.py';O=old.W/'euc-dec29-v7381-typed-broad-living-cortex-native-v1';M2=O/'Eucalyptus-V738-Actual-Broad-Living-Cortex-F423.blend';AU=O/'material-author-seal.json';ST=O/'material-reopen-seal.json';AL=O/'material-author.log';SL=O/'material-reopen.log';RL=O/'native-matched-close.log';RO=O/'matched-close';PNG=RO/'actual-v738-f423-matched-close.png';RECEIPT=RO/'actual-v738-f423-matched-close.json';SEAL=O/'matched-close-seal.json'
PERMIT={'author':'ROOT_COORDINATED_EUC_V7381_MATERIAL_AUTHOR_ONCE','reopen':'ROOT_COORDINATED_EUC_V7381_MATERIAL_REOPEN_ONCE','render':'ROOT_COORDINATED_EUC_V7381_MATCHED_CLOSE_ONCE'}
SOURCE={
    NEXT/'eucalyptus_actual_exposure_edge_metric_v7371.py':'74cce842f4076e82ee98909fb83722dfd821fddf7f0e9c6b28a4b5c49f145b68',
    NEXT/'eucalyptus_coherent_living_cortex_cohorts_v738.py':'8e5cd5b3b95d62ccc939785b4312f669e0dc30c09de394e687f3e2e03815415f',
    NEXT/'v738-proof/eucalyptus-coherent-living-cortex-v738-proof.json':'8cade181da3b14707a295b8290f3f9db621e976f6a8105e2237aa3b3f6954737',
    NEXT/'v738-proof/eucalyptus-coherent-living-cortex-v738-primary.raw':'524d38020ba5129f7acb022f3b85c55ec9901a75d88017ed2c9aafd0d81a906c',
    NEXT/'v738-proof/eucalyptus-coherent-living-cortex-v738-neighbor.raw':'8873f2372f92b30d4f652a491ddbb4bcbdaed6537d78d7db007b9b8dc8ff02d7',
    NEXT/'native_eucalyptus_v738_broad_cortex_material_source.py':'4b85091a6055084d35551f4329e1caf911e678051f4d5124bef02562e107dfbc',
    HERE/'native_eucalyptus_v7381_broad_cortex_material_typed.py':'687bbe24b88dd52a03780aab4892ec935f54aef64bd418256884325223ce64b8',
    HERE/'native_eucalyptus_v738_author_reopen_matched_close.py':'ea3974164344c4a196217d9463ff27f2cd04c05e160fee6fb7dd30745b74d76d',
    E:'9a8584ae32ba7c207c0bd8044353d804a651acc22eb41dd072b798061fe6ad6b'}

def check():
    held=old.W/'euc-dec29-v738-broad-living-cortex-native-v1';old.exact(held/'material-author.log','42faa2deadad9de71746d1b4d49b1682c4415da6609b25fee2ea4a2e76451ebc');old.require(not (held/'Eucalyptus-V738-Actual-Broad-Living-Cortex-F423.blend').exists() and not (held/'material-author-seal.json').exists(),'previous V738 pre-mutation Matrix hold preserved');old.exact(ORIG/'run_euc_v706_installed432_f423_specimen_only.py','f5d3fdfd3b9540f4e11ccd7e59e2dca9140f53625f5c296a3a5894f48669fa9c');c=prev.check(V6H,V6E);old.exact(M,MH,38205279);old.exact(A,AH);old.exact(T,TH);old.exact(prev.SLOG,LH)
    for p,h in SOURCE.items():old.exact(p,h)
    old.info();old.require(shutil.disk_usage(old.W).free>4000000000,'original Euc optical disk reserve');a=json.loads(A.read_bytes());t=json.loads(T.read_bytes());old.require(a['actual_specimen_author_pass']and t['actual_independent_specimen_reopen_pass']and a['source_closure']==t['source_closure']==c and a['actual_specimen_sha256']==t['actual_specimen_sha256']==MH and t['author_seal_sha256']==AH and t['reopen_log_sha256']==LH and t['same_date_only'] and not t['art_accepted'],'sealed V706 actual stock');old.exact(prev.ALOG,a['author_log_sha256'])
    p=json.loads((NEXT/'v738-proof/eucalyptus-coherent-living-cortex-v738-proof.json').read_bytes());old.require(p['old_physical_sheet_source_texels_exact']and p['old_weather_field_exact']and p['actual_original_locked_physical_sheet_phase_count']==48,'actual V738 source material proof')
    return {'source_master_sha256':MH,'source_author_sha256':AH,'source_stock_sha256':TH,'prior_source_closure':c,'new_source_pins':{z.name:h for z,h in SOURCE.items()}}

def run(mode,tail,wall,log,closure,scene):
    sub=O/(mode+'-environment');old.fresh(sub,log);sub.mkdir(mode=0o700)
    for n in ('home','tmp','config','cache'):(sub/n).mkdir(mode=0o700)
    env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8','HOME':str(sub/'home'),'TMPDIR':str(sub/'tmp'),'BLENDER_USER_CONFIG':str(sub/'config'),'XDG_CACHE_HOME':str(sub/'cache'),'OMP_NUM_THREADS':'2','OPENBLAS_NUM_THREADS':'1','MKL_NUM_THREADS':'1','SDL_AUDIODRIVER':'dummy'}
    cmd=['/usr/bin/timeout','--kill-after=9s',str(wall)+'s','/usr/bin/nice','-n8','/usr/bin/python3','-I','-B',str(old.N),'--disable-autoexec','--factory-startup','--background',str(scene),'--threads','2','--python-exit-code','17','-P',str(E),'--',*map(str,tail)]
    with log.open('x')as f:
        f.write(json.dumps({'mode':mode,'source_closure':closure,'resources':old.info(),'wall_seconds':wall,'native_caps':{'AS_bytes':7*1024**3,'CPU_soft_hard_s':[280,300],'file_size_bytes':512*1024**2,'nofile':512,'core':0,'threads':2},'scope':'actual V738 alternate mature living material; original V706 same-date stock and source immutable'},sort_keys=True)+'\n');f.flush();t=time.monotonic();rc=subprocess.run(cmd,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,cwd=O,env=env,close_fds=True).returncode;f.write(json.dumps({'exit':rc,'wall_seconds':round(time.monotonic()-t,3)})+'\n')
    old.require(rc==0,'held V738 child exit '+str(rc)+'; no automatic retry');txt=log.read_text(errors='replace');old.require(txt.count('FRESH_INSTALLED432_EUC_OFFLINE_GUARD_OK')==1 and not any(k in txt for k in ('Error in PyDriver','BPY_driver_exec: restricted','Traceback (most recent')),'same offline/driver guard');reports=[]
    for line in txt.splitlines():
        if line.startswith('{'):
            try:reports.append(json.loads(line))
            except json.JSONDecodeError:pass
    return reports

def main():
    old.require(sys.flags.isolated and not sys.flags.optimize,'use python3 -I -B');p=argparse.ArgumentParser();p.add_argument('mode',choices=PERMIT);p.add_argument('--permit',required=True);a=p.parse_args();old.require(a.permit==PERMIT[a.mode],'distinct exact root permit');os.umask(0o077);check()
    with open('/tmp/anuxeve-native.lock','a+')as lane:
        try:fcntl.flock(lane,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:raise SystemExit('HELD: shared native lane busy')
        c=check()
        if a.mode=='author':
            old.fresh(O);O.mkdir(mode=0o700);old.fresh(M2,AU,AL);r=run('author',['author',M2,'ROOT_COORDINATED_EUC_V7381_SOURCE_MATERIAL_AUTHOR_ONLY'],240,AL,c,M);old.require(M2.is_file()and not M2.is_symlink()and 0<M2.stat().st_size<=512*1024**2,'fresh V738 material master required');h=old.H(M2)
            q=[x for x in r if x.get('actual_material_author_pass')and x.get('actual_material_master_sha256')==h and x.get('actual_material_master_bytes')==M2.stat().st_size and x.get('source_master_sha256')==MH and x.get('original_source_stock_sha256')==TH and x.get('actual_snapshot',{}).get('geometry_sha256')==x.get('unchanged_raw_geometry_and_clocks')and len(x.get('changed_material_slots',[]))>0 and x.get('art_accepted')is False];old.require(len(q)==1,'V738 actual material and geometry custody report required');check();old.write(AU,{'actual_material_author_pass':True,'actual_material_master_sha256':h,'actual_material_master_bytes':M2.stat().st_size,'source_closure':c,'author_log_sha256':old.H(AL),'actual_author_report':q[0],'independent_reopen_pending':True,'art_accepted':False});print(json.dumps({'actual_material_master_sha256':h,'author_seal_sha256':old.H(AU),'independent_reopen_pending':True},sort_keys=True));return
        old.require(O.is_dir()and not O.is_symlink()and AU.is_file()and not AU.is_symlink(),'actual V738 author needed');q=json.loads(AU.read_bytes());h=q['actual_material_master_sha256'];old.require(q['actual_material_author_pass']and q['source_closure']==c,'exact V738 author source closure');old.exact(M2,h,q['actual_material_master_bytes']);old.exact(AL,q['author_log_sha256'])
        if a.mode=='reopen':
            old.fresh(ST,SL);r=run('reopen',['reopen',M2,h,AU,'ROOT_COORDINATED_EUC_V7381_SOURCE_MATERIAL_REOPEN_ONLY'],120,SL,c,M2);z=[x for x in r if x.get('actual_independent_material_stock_pass')and x.get('actual_material_master_sha256')==h and x.get('actual_snapshot')==q['actual_author_report']['actual_snapshot']and x.get('actual_same_date_only')and x.get('art_accepted')is False and x.get('actual_native_physical_stock',{}).get('actual_native_candidate_ready')];old.require(len(z)==1,'V738 actual material stock absent');old.exact(M2,h,q['actual_material_master_bytes']);check();old.write(ST,{'actual_independent_material_stock_pass':True,'actual_material_master_sha256':h,'source_closure':c,'author_seal_sha256':old.H(AU),'reopen_log_sha256':old.H(SL),'actual_stock_report':z[0],'same_date_only':True,'art_accepted':False});print(json.dumps({'actual_material_master_sha256':h,'stock_seal_sha256':old.H(ST),'actual_same_date_only':True},sort_keys=True));return
        old.require(ST.is_file()and not ST.is_symlink(),'independent stock required for render');s=json.loads(ST.read_bytes());old.require(s['actual_independent_material_stock_pass']and s['source_closure']==c and s['actual_material_master_sha256']==h and s['author_seal_sha256']==old.H(AU),'actual V738 independent stock');old.exact(SL,s['reopen_log_sha256']);old.fresh(RO,RL,SEAL);RO.mkdir(mode=0o700);r=run('render',['render',M2,h,AU,ST,RO,'ROOT_COORDINATED_EUC_V7381_F423_MATCHED_CLOSE_ONLY'],180,RL,c,M2);old.require(PNG.is_file()and RECEIPT.is_file()and not PNG.is_symlink()and not RECEIPT.is_symlink(),'actual matched close image/receipt missing');d=json.loads(RECEIPT.read_bytes());head=PNG.read_bytes()[:33];old.require(head[:8]==b'\x89PNG\r\n\x1a\n'and struct.unpack('>II',head[16:24])==(432,832)and head[24:26]==b'\x08\x02'and d['actual_native_render_completed']and d['actual_material_master_sha256']==h and d['actual_independent_reopen_seal_sha256']==old.H(ST)and d['actual_frame']==423 and d['actual_image_sha256']==old.H(PNG)and d['actual_image_bytes']==PNG.stat().st_size and d['actual_denoising']is False and d['art_accepted']is False,'actual matched current close receipt');old.exact(M2,h,q['actual_material_master_bytes']);check();old.write(SEAL,{'actual_native_matched_detail_draft_pass':True,'actual_material_master_sha256':h,'actual_independent_reopen_seal_sha256':old.H(ST),'actual_draft_receipt_sha256':old.H(RECEIPT),'actual_draft_png_sha256':old.H(PNG),'actual_draft_png_bytes':PNG.stat().st_size,'actual_draft_log_sha256':old.H(RL),'art_accepted':False,'continuous_lifecycle_qualified':False});print(json.dumps({'actual_draft_png_sha256':old.H(PNG),'seal_sha256':old.H(SEAL),'draft_only':True},sort_keys=True))
if __name__=='__main__':main()
