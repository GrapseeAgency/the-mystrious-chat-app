#!/usr/bin/python3
"""Root-only fresh mature source native author/independent stock/one whole draft.
Uses original Maple 300/180/150 second limits and existing offline native lane.
No retry, no slicing, no change to prior maple masters, no GitHub/PC/Library.
"""
from pathlib import Path
import argparse,fcntl,hashlib,json,os,shutil,struct,subprocess,sys,time
HERE=Path(__file__).resolve().parent;THIRD=HERE.parent/'third';W=HERE.parent.parent
DATA=THIRD/'v198-proof';P=DATA/'maple-coherent-mature-payload-v198-proof.json';PH='5fd592830222583df43263d84879ea3b04eb76142dbcc93f9d6330c6057b24f4'
R=Path('/workspace/shared/rare-trees-dec25');N=R/'eucalyptus-github-reconstruction-r1/installed432_euc_offline_child.py';B=Path('/usr/bin/blender');E=HERE/'native_maple_v1981_mature_scene_custody.py'
O=W/'maple-dec29-v1981-fresh-mature-diagnostic-v1';M=O/'Maple-V1981-Distinct-Mature-Diagnostic.blend';A=O/'actual-author.json';S=O/'actual-stock.json';AL=O/'actual-author.log';SL=O/'actual-stock.log';RL=O/'whole-draft.log';AS=O/'author-seal.json';SS=O/'stock-seal.json';RS=O/'render-seal.json';RD=O/'whole-draft';RR=RD/'receipt.json';PNG=RD/'actual.png'
PERMIT={m:'ROOT_COORDINATED_MAPLE_V1981_'+m.upper()+'_ONCE' for m in ('author','stock','render')};CAP={'author':300,'stock':180,'render':150}
PINS={E:'f9b33cc9e2efff342831f968d351dd2513b69e44cd2c8a5fe3698812d07e4e79',P:PH,THIRD/'maple_actual_coherent_mature_payload_v198.py':'40d79b129f7e07f76c848b8bc11eb8f5d8827ba354885487ecec0f20bf59e643',THIRD/'v1961-proof/maple-actual-decussate-nodes-v1961-proof.json':'0b0123b14d3f89455c8a3efc8196115634746c0ad9d188639d755b0b2d6f44ea',THIRD/'native_maple_v198_mature_diagnostic.py':'17356a3fdecaf8093756ddf5d488f23490a5c24edbe0f8baad6794d83efb4c11',N:'1dc9f76d83020d46b53b7786f9aa0376b8361a6f5d59387a73bceb3a85a3b02b',B:'0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4'}
def need(v,msg):
    if not v:raise SystemExit('HELD: '+msg)
def H(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def exact(p,h,size=None):
    need(p.is_file()and not p.is_symlink()and (size is None or p.stat().st_size==size)and H(p)==h,'exact source changed '+str(p))
def fresh(*p):need(all(not a.exists()and not a.is_symlink() for a in p),'output already exists; no automatic retry')
def write(p,v):
    with p.open('x')as f:json.dump(v,f,sort_keys=True,indent=2);f.write('\n')
def reserve():
    av=next(int(x.split()[1])for x in Path('/proc/meminfo').read_text().splitlines()if x.startswith('MemAvailable:'));disk=shutil.disk_usage(W).free
    need(av>=5500000 and disk>4000000000,'original Maple host reserve');return dict(mem_available_kib=av,disk_available_bytes=disk)
def check():
    for p,h in PINS.items():exact(p,h,94967000 if p==B else None)
    q=json.loads(P.read_bytes());need(q['prior_V189_full_crown_hold_unchanged'] and q['actual_total_leaves']==2926 and q['actual_old_adult_count']==1920 and q['actual_new_leaf_count']==1006 and q['actual_accepted_new_pair_count']==503,'exact qualified V198 payload')
    for k,v in q['source_files'].items():exact(DATA/k,v['sha256'],v['bytes'])
    return dict(proof_sha256=PH,source_pins={p.name:h for p,h in PINS.items()},actual_payload_files=q['source_files'],historical_native_recovered=False,full_crown_contact_qualified=False)
def run(mode,receipt,log,context):
    sub=O/(mode+'-environment');fresh(sub,receipt,log);sub.mkdir(mode=0o700)
    for n in ('home','tmp','config','cache'):(sub/n).mkdir(mode=0o700)
    env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8','HOME':str(sub/'home'),'TMPDIR':str(sub/'tmp'),'BLENDER_USER_CONFIG':str(sub/'config'),'XDG_CACHE_HOME':str(sub/'cache'),'OMP_NUM_THREADS':'2','OPENBLAS_NUM_THREADS':'1','MKL_NUM_THREADS':'1','SDL_AUDIODRIVER':'dummy'}
    cmd=['/usr/bin/timeout','--kill-after=9s',str(CAP[mode])+'s','/usr/bin/nice','-n8','/usr/bin/python3','-I','-B',str(N),'--disable-autoexec','--factory-startup','--background','--threads','2','--python-exit-code','17','-P',str(E),'--',mode,str(DATA),PH,str(M),str(receipt),'--permit','ROOT_MAPLE_V1981_'+mode.upper()+'_CHILD_ONLY']
    if mode=='render':cmd+=['--author',str(A),'--stock',str(S),'--render-dir',str(RD)]
    with log.open('x')as f:
        f.write(json.dumps(dict(scope='fresh mature source, not historical lifecycle',mode=mode,source_closure=context,resources=reserve(),wall_seconds=CAP[mode],native_caps=dict(AS_bytes=7*1024**3,CPU_soft_hard_s=[280,300],file_size_bytes=512*1024**2,nofile=512,core=0,threads=2)),sort_keys=True)+'\n');f.flush();t=time.monotonic();rc=subprocess.run(cmd,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,cwd=O,env=env,close_fds=True).returncode;f.write(json.dumps(dict(exit=rc,wall_seconds=round(time.monotonic()-t,3)))+'\n')
    need(rc==0,'native child exit '+str(rc)+'; preserve partial output and log; no retry');txt=log.read_text(errors='replace');need(txt.count('FRESH_INSTALLED432_EUC_OFFLINE_GUARD_OK')==1 and not any(s in txt for s in ('Error in PyDriver','BPY_driver_exec: restricted','Traceback (most recent')),'offline and driver guard')
    need(receipt.is_file()and not receipt.is_symlink(),'actual receipt required');q=json.loads(receipt.read_bytes());need(q['mode']==mode and q['source_payload_proof_sha256']==PH and q['actual_source_leaf_count']==2926 and q['master_sha256']==H(M),'actual exact stage and master receipt');return q
def compare(a,b):return all(a[k]==b[k]for k in ('geometry','attributes','leaf_face_material_roles','scene_custody','master_sha256','source_payload_proof_sha256'))
def main():
    need(sys.flags.isolated and not sys.flags.optimize,'use python3 -I -B');p=argparse.ArgumentParser();p.add_argument('mode',choices=PERMIT);p.add_argument('--permit',required=True);a=p.parse_args();need(a.permit==PERMIT[a.mode],'distinct root permit');os.umask(0o077);reserve();check()
    with open('/tmp/anuxeve-native.lock','a+')as lane:
        try:fcntl.flock(lane,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:raise SystemExit('HELD: shared native lane busy')
        c=check();reserve()
        if a.mode=='author':
            fresh(O);O.mkdir(mode=0o700);fresh(M,A,AL,AS);q=run('author',A,AL,c);need(0<M.stat().st_size<=512*1024**2,'actual master size bound');check()
            write(AS,dict(actual_native_author_pass=True,master_sha256=H(M),master_bytes=M.stat().st_size,author_receipt_sha256=H(A),author_log_sha256=H(AL),source_closure=c,independent_stock_pending=True,art_accepted=False));print(json.dumps(dict(actual_native_author_pass=True,master_sha256=H(M),author_seal_sha256=H(AS)),sort_keys=True));return
        need(AS.is_file()and not AS.is_symlink(),'author seal needed');o=json.loads(AS.read_bytes());need(o['actual_native_author_pass']and o['source_closure']==c,'same exact source closure');exact(M,o['master_sha256'],o['master_bytes']);exact(A,o['author_receipt_sha256']);exact(AL,o['author_log_sha256']);q=json.loads(A.read_bytes())
        if a.mode=='stock':
            fresh(S,SL,SS);z=run('stock',S,SL,c);need(compare(q,z),'independent scene/geometry/field/material hashes differ');exact(M,o['master_sha256'],o['master_bytes']);check();write(SS,dict(actual_independent_stock_pass=True,master_sha256=H(M),author_seal_sha256=H(AS),stock_receipt_sha256=H(S),stock_log_sha256=H(SL),source_closure=c,art_accepted=False,continuous_lifecycle_qualified=False));print(json.dumps(dict(actual_independent_stock_pass=True,master_sha256=H(M),stock_seal_sha256=H(SS)),sort_keys=True));return
        need(SS.is_file()and not SS.is_symlink(),'independent stock seal needed');st=json.loads(SS.read_bytes());need(st['actual_independent_stock_pass']and st['author_seal_sha256']==H(AS)and st['master_sha256']==H(M)and st['source_closure']==c,'same source independent stock');exact(S,st['stock_receipt_sha256']);exact(SL,st['stock_log_sha256']);fresh(RD,RL,RS);RD.mkdir(mode=0o700);r=run('render',RR,RL,c);need(compare(q,r)and r['actual_native_render_completed']and r['actual_author_receipt_sha256']==H(A)and r['actual_stock_receipt_sha256']==H(S)and r['art_accepted']is False,'actual whole draft source custody');exact(PNG,r['actual_image_sha256'],r['actual_image_bytes']);h=PNG.read_bytes()[:33];need(h[:8]==b'\x89PNG\r\n\x1a\n'and struct.unpack('>II',h[16:24])==(432,832)and h[24:26]==b'\x08\x02','actual PNG format');exact(M,o['master_sha256'],o['master_bytes']);check();write(RS,dict(actual_native_whole_draft_pass=True,master_sha256=H(M),stock_seal_sha256=H(SS),draft_receipt_sha256=H(RR),draft_log_sha256=H(RL),draft_png_sha256=H(PNG),art_accepted=False,continuous_lifecycle_qualified=False));print(json.dumps(dict(actual_native_whole_draft_pass=True,draft_png_sha256=H(PNG),render_seal_sha256=H(RS)),sort_keys=True))
if __name__=='__main__':main()
