#!/usr/bin/python3
"""V7382 distinct exact custody implementation, root verification-only.
Same actual V7381 author master, same full pre/post raw geometry predicate,
same independent actual V706 physical stock, same cap. Prior V7381 timeout
immutable. No duplicate author, slicing, independent launch or auto-retry.
"""
from pathlib import Path
import argparse,fcntl,json,os,struct,subprocess,sys,time
HERE=Path(__file__).resolve().parent;sys.dont_write_bytecode=True;sys.path.insert(0,str(HERE));import run_euc_v7381_typed_root_only_same_cap_guarded as previous
old=previous.old;M=previous.M2;AU=previous.AU;AL=previous.AL;HELD=previous.SL;MH='7a848fcc5cca0398b6653d9e8dd1968d22993fd909f13401bd47f926e07b88df';AH='efebfdc574080307adfd0b786e78df141f9d7e7ce554d0580ca63adb07b7c2ff';LH='8e124fff62fe89fc6cd701e2af6414a8d1155bff6f62cdad6c1cf68198303c12';E=HERE/'native_eucalyptus_v7382_efficient_reopen_matched_close.py';O=old.W/'euc-dec29-v7382-efficient-exact-stock-v1';ST=O/'material-reopen-seal.json';SL=O/'material-reopen.log';RL=O/'native-matched-close.log';RO=O/'matched-close';PNG=RO/'actual-v738-f423-matched-close.png';REC=RO/'actual-v738-f423-matched-close.json';SEAL=O/'matched-close-seal.json'
PERMIT={'reopen':'ROOT_COORDINATED_EUC_V7382_EFFICIENT_EXACT_REOPEN_ONCE','render':'ROOT_COORDINATED_EUC_V7382_MATCHED_CLOSE_ONCE'}
PINS={HERE/'run_euc_v7381_typed_root_only_same_cap_guarded.py':'fc8b7e2731239a9bb8cdf97667adc13ee334fdf09abe8f66d07d78cf1d25d284',HERE/'native_eucalyptus_v7382_exact_efficient_custody.py':'83ee423286b2504d409df0995524c83681f8a3a91182806f32cf5f56f81d74ef',HERE/'eucalyptus-v7382-exact-custody-numeric-equivalence.json':'6e2d861bc1e1e87730a2f08dc86e7dc6ccb50663bcd138ef3a2e626e5576787b',E:'af699679a2bea00c754798c9f496b01252e8e4b737724a0c254bdbe837847f40'}
def check():
    c=previous.check();old.exact(M,MH,42703671);old.exact(AU,AH);old.exact(HELD,LH);old.require(not previous.ST.exists()and not previous.SEAL.exists()and not previous.PNG.exists(),'prior V7381 stock timeout and absence of render preserved');q=json.loads(AU.read_bytes());old.require(q['actual_material_author_pass']and q['actual_material_master_sha256']==MH and q['source_closure']==c and q['actual_author_report']['actual_snapshot']['geometry_sha256']=='9bbdf0350c8c93198fdbf93e7964ba274aa0f82ceb4027f374fd6b1dd86ea11e' and not q['art_accepted'],'actual V7381 author geometry custody required');old.exact(AL,q['author_log_sha256']);
    for p,h in PINS.items():old.exact(p,h)
    return {'prior_actual_material_master_sha256':MH,'prior_author_seal_sha256':AH,'prior_stock_timeout_log_sha256':LH,'prior_source_closure':c,'new_efficient_same_predicate_source_pins':{p.name:h for p,h in PINS.items()}}

def run(mode,tail,wall,log,closure):
    sub=O/(mode+'-environment');old.fresh(sub,log);sub.mkdir(mode=0o700)
    for n in ('home','tmp','config','cache'):(sub/n).mkdir(mode=0o700)
    env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8','HOME':str(sub/'home'),'TMPDIR':str(sub/'tmp'),'BLENDER_USER_CONFIG':str(sub/'config'),'XDG_CACHE_HOME':str(sub/'cache'),'OMP_NUM_THREADS':'2','OPENBLAS_NUM_THREADS':'1','MKL_NUM_THREADS':'1','SDL_AUDIODRIVER':'dummy'}
    cmd=['/usr/bin/timeout','--kill-after=9s',str(wall)+'s','/usr/bin/nice','-n8','/usr/bin/python3','-I','-B',str(old.N),'--disable-autoexec','--factory-startup','--background',str(M),'--threads','2','--python-exit-code','17','-P',str(E),'--',*map(str,tail)]
    with log.open('x')as f:
        f.write(json.dumps({'mode':mode,'source_closure':closure,'resources':old.info(),'wall_seconds':wall,'native_caps':{'AS_bytes':7*1024**3,'CPU_soft_hard_s':[280,300],'file_size_bytes':512*1024**2,'nofile':512,'core':0,'threads':2},'scope':'V7382 efficient exact pre/post geometry custody; preserved V7381 actual author master and timeout, no predicate relaxation'},sort_keys=True)+'\n');f.flush();t=time.monotonic();rc=subprocess.run(cmd,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,cwd=O,env=env,close_fds=True).returncode;f.write(json.dumps({'exit':rc,'wall_seconds':round(time.monotonic()-t,3)})+'\n')
    old.require(rc==0,'held V7382 child exit '+str(rc)+'; preserve source/master/log, no auto retry');txt=log.read_text(errors='replace');old.require(txt.count('FRESH_INSTALLED432_EUC_OFFLINE_GUARD_OK')==1 and not any(k in txt for k in ('Error in PyDriver','BPY_driver_exec: restricted','Traceback (most recent')),'same offline/driver guard');r=[]
    for line in txt.splitlines():
        if line.startswith('{'):
            try:r.append(json.loads(line))
            except json.JSONDecodeError:pass
    return r

def main():
    old.require(sys.flags.isolated and not sys.flags.optimize,'use python3 -I -B');p=argparse.ArgumentParser();p.add_argument('mode',choices=PERMIT);p.add_argument('--permit',required=True);a=p.parse_args();old.require(a.permit==PERMIT[a.mode],'distinct exact root permit');os.umask(0o077);check()
    with open('/tmp/anuxeve-native.lock','a+')as lane:
        try:fcntl.flock(lane,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:raise SystemExit('HELD: shared native lane busy')
        c=check();q=json.loads(AU.read_bytes())
        if a.mode=='reopen':
            old.fresh(O);O.mkdir(mode=0o700);old.fresh(ST,SL);r=run('reopen',['reopen',M,MH,AU,'ROOT_COORDINATED_EUC_V7382_EFFICIENT_EXACT_REOPEN_ONLY'],120,SL,c);z=[x for x in r if x.get('actual_independent_material_stock_pass')and x.get('actual_material_master_sha256')==MH and x.get('actual_efficient_exact_custody_hash_same_as_author')and x.get('actual_snapshot')==q['actual_author_report']['actual_snapshot']and x.get('actual_same_date_only')and x.get('art_accepted')is False and x.get('actual_native_physical_stock',{}).get('actual_native_candidate_ready')];old.require(len(z)==1,'exact full stock not passed; no render');check();old.write(ST,{'actual_independent_material_stock_pass':True,'actual_material_master_sha256':MH,'source_closure':c,'author_seal_sha256':AH,'reopen_log_sha256':old.H(SL),'actual_stock_report':z[0],'same_date_only':True,'art_accepted':False});print(json.dumps({'actual_material_master_sha256':MH,'stock_seal_sha256':old.H(ST),'actual_same_date_only':True},sort_keys=True));return
        old.require(O.is_dir()and ST.is_file()and not ST.is_symlink(),'independent full exact stock required');s=json.loads(ST.read_bytes());old.require(s['actual_independent_material_stock_pass']and s['source_closure']==c and s['actual_material_master_sha256']==MH and s['author_seal_sha256']==AH,'same author and optimized exact stock');old.exact(SL,s['reopen_log_sha256']);old.fresh(RO,RL,SEAL);RO.mkdir(mode=0o700);r=run('render',['render',M,MH,AU,ST,RO,'ROOT_COORDINATED_EUC_V7382_F423_MATCHED_CLOSE_ONLY'],180,RL,c);old.require(PNG.is_file()and REC.is_file()and not PNG.is_symlink()and not REC.is_symlink(),'actual matched close image/receipt missing');d=json.loads(REC.read_bytes());head=PNG.read_bytes()[:33];old.require(head[:8]==b'\x89PNG\r\n\x1a\n'and struct.unpack('>II',head[16:24])==(432,832)and head[24:26]==b'\x08\x02'and d['actual_native_render_completed']and d['actual_material_master_sha256']==MH and d['actual_independent_reopen_seal_sha256']==old.H(ST)and d['actual_frame']==423 and d['actual_image_sha256']==old.H(PNG)and d['actual_image_bytes']==PNG.stat().st_size and d['actual_denoising']is False and d['art_accepted']is False,'actual matched close receipt');check();old.write(SEAL,{'actual_native_matched_detail_draft_pass':True,'actual_material_master_sha256':MH,'actual_independent_reopen_seal_sha256':old.H(ST),'actual_draft_receipt_sha256':old.H(REC),'actual_draft_png_sha256':old.H(PNG),'actual_draft_png_bytes':PNG.stat().st_size,'actual_draft_log_sha256':old.H(RL),'art_accepted':False,'continuous_lifecycle_qualified':False});print(json.dumps({'actual_draft_png_sha256':old.H(PNG),'seal_sha256':old.H(SEAL),'draft_only':True},sort_keys=True))
if __name__=='__main__':main()
