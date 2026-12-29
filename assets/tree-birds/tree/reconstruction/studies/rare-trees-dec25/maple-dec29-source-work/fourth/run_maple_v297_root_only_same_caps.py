#!/usr/bin/python3
"""Root-only fresh mature source native author/independent stock/one whole draft.
Uses original Maple 300/180/150 second limits and existing offline native lane.
No retry, no slicing, no change to prior maple masters, no GitHub/PC/Library.
"""
from pathlib import Path
import argparse,fcntl,hashlib,json,os,shutil,struct,subprocess,sys,time
HERE=Path(__file__).resolve().parent;THIRD=HERE.parent/'third';W=HERE.parent.parent
import importlib.util
previous=HERE/'run_maple_v240_root_only_same_caps.py';assert hashlib.sha256(previous.read_bytes()).hexdigest()=='dd39bfd6e847ac35c761cc994ef718cb30326e71e1e45742d93a4e5493c21a90';spec=importlib.util.spec_from_file_location('exact_maple_v240_guard',previous);prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
DATA=HERE/'v297-proof';P=DATA/'maple-coherent-mature-payload-v297-proof.json';PH='1dd787726e1cf014824581d082cf84cc2c8abd93f1fca91c8062aa81fa0fdb21'
R=Path('/workspace/shared/rare-trees-dec25');N=R/'eucalyptus-github-reconstruction-r1/installed432_euc_offline_child.py';B=Path('/usr/bin/blender');E=HERE/'native_maple_v297_coherent_woodland_canopy.py'
O=W/'maple-dec29-v297-coherent-woodland-canopy-v1';M=O/'Maple-V297-Coherent-Woodland-Canopy.blend';A=O/'actual-author.json';S=O/'actual-stock.json';AL=O/'actual-author.log';SL=O/'actual-stock.log';RL=O/'whole-draft.log';AS=O/'author-seal.json';SS=O/'stock-seal.json';RS=O/'render-seal.json';RD=O/'whole-draft';RR=RD/'receipt.json';PNG=RD/'actual.png'
PERMIT={m:'ROOT_COORDINATED_MAPLE_V297_'+m.upper()+'_ONCE' for m in ('author','stock','render')};CAP={'author':300,'stock':180,'render':150}
PINS={HERE/'native_maple_v297_coherent_woodland_canopy.py':'24b1d4d29041ac8cedd3836bb2d561ba9b42c20d8e2b9d3f56570bb7cb050c50',HERE/'maple_actual_integrated_asymmetric_crown_payload_v295.py':'490c4fee799383a2a64e270a7e9e4d75a35225717943abbe5b3ba35e69c58476',HERE/'v295-proof/maple-coherent-mature-payload-v295-proof.json':'f66278b70b990482f51a8af8d36b5372a1cfb709c0b5a157816f1120f86e64dc',HERE/'maple_actual_fine_crown_exposure_v296.py':'932bc02dc85659e53f5ca21e9ee4a3fcac2f153c2f45b4cd097ee21c52f8c68f',HERE/'v296-proof/maple-actual-deeper-crown-exposure-v296-proof.json':'c89ee8b330b0621db04ffbff8c2e395568516d626b1db12770a02348bdadf229',HERE/'maple_actual_fine_crown_material_payload_v297.py':'ae307f9eb36563e0e6d2618c241e383d820429cac84572455f1d052a2b5b9100',HERE/'v297-proof/maple-coherent-mature-payload-v297-proof.json':'1dd787726e1cf014824581d082cf84cc2c8abd93f1fca91c8062aa81fa0fdb21',HERE/'maple_actual_v296_compact_ray_source_v298.py':'e9b73bde78678abd698f4ff71b48df1c18c3667932e0087e410debd88533ca43',HERE/'maple-v298-actual-ray-compact-source.json':'65d490f3bf35d396334ad53bd0cf55441ea09939f855d24f8161f0cb8f2dae6d',HERE/'maple-v298-independent-reconstruction-proof.json':'462da5a0f05b1c25c9229f00129a1130b904c0681330bbee413807abbbc6e2c4',HERE/'maple_actual_v296_calendar_reconstruct_v299.py':'74823f72648e5d188f87001789965696e1d7f0b42a773cc3d8d6ceb1ece1d436',HERE/'maple-v299-calendar-exact-reconstruction-proof.json':'fef632d145f9dc067bd05a04e49907454d97d2f899350eaa750f65128c9178eb',HERE/'maple-v2441-actual-camera-grade-ray-proof.json':'5f7d8434196543a99c6e15f2b609ece4ec3ed320d7676e3f2022902d5738cbe8'}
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
    oldc=prior.check();old_master=prior.M;old_stock=prior.SS;exact(old_master,'82af92feaa988cc4a8be9b899ccb704a048e59a0bf804c7734bc67ba6b91840d');exact(old_stock,'102f68692e5f8396652ec153db738ed91f158fd3cec1ea67d222240ab1b7f5b8')
    root=W/'maple-dec29-v2441-camera-ray-origin-v1';r=root/'render-seal.json';exact(r,'c8caf41e35abfbb54ecb0259739218a42799138821ac3003f274ba2f2f6ad166');q=json.loads(r.read_bytes());need(q['actual_native_whole_draft_pass'] and q['prior_exact_master_sha256']==H(old_master) and q['prior_independent_stock_sha256']==H(old_stock) and not q['art_accepted'],'actual V2441 corrected fixed projection');exact(root/'render/actual.png',q['actual_png_sha256']);exact(root/'render/receipt.json',q['actual_render_receipt_sha256']);exact(root/'render.log',q['actual_render_log_sha256'])
    
    # Same frozen V260 native master and same matched whole camera reference. No prior overwrite.
    old260=W/'maple-dec29-v260-coherent-woodland-canopy-v1';exact(old260/'Maple-V260-Coherent-Woodland-Canopy.blend','8cc20335a5ec3ea80c2f58b20823e3b6385fec5fd61f8ab39958d2b1aa8d6ad5');exact(old260/'stock-seal.json','980ba62499b0635cd67b35a80b7dbf52ed9b8d4321beb69cd2a4ed9110edfb83');exact(old260/'render-seal.json','59706cbab626a801eacbf1a789d54675f946e27305dc2447945bc1aa29df5962');q0=json.loads((old260/'render-seal.json').read_bytes());need(q0['actual_native_whole_draft_pass'] and not q0['art_accepted'],'prior actual source still not artist accepted');exact(old260/'whole-draft/actual.png',q0['draft_png_sha256']);
    for p,h in PINS.items():exact(p,h)
    q=json.loads(P.read_bytes());need(q['prior_V189_full_crown_hold_unchanged'] and q['actual_total_leaves']==4800 and q['actual_total_fine_branchlet_count']==459 and q['actual_collar_changed_vertices']==168 and q['actual_grass_blades']==2112 and q['actual_edaphic_count']==277092 and q['actual_source_full_crown_exposure_actor_count']==4800 and not q['actual_current_source_full_crown_exposure_pending'] and q['actual_old_V254_leaf_geometry_exact'] and q['actual_old_V254_habitat_exact'] and q['actual_original_V260_leaf_geometry_exact'] and q['actual_original_V260_wood_positions_exact'] and q['actual_original_V260_habitat_exact'] and q['actual_new_V281_source_actors']==234 and q['actual_new_V2911_source_actors']==120,'exact actual coherent current source')
    for k,v in q['source_files'].items():exact(DATA/k,v['sha256'],v['bytes'])
    return dict(proof_sha256=PH,actual_prior_source_closure=oldc,actual_prior_corrected_ray_seal_sha256=H(r),source_pins={p.name:h for p,h in PINS.items()},actual_payload_files=q['source_files'],historical_native_recovered=False,full_crown_contact_qualified=False)

def run(mode,receipt,log,context):
    sub=O/(mode+'-environment');fresh(sub,receipt,log);sub.mkdir(mode=0o700)
    for n in ('home','tmp','config','cache'):(sub/n).mkdir(mode=0o700)
    env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8','HOME':str(sub/'home'),'TMPDIR':str(sub/'tmp'),'BLENDER_USER_CONFIG':str(sub/'config'),'XDG_CACHE_HOME':str(sub/'cache'),'OMP_NUM_THREADS':'2','OPENBLAS_NUM_THREADS':'1','MKL_NUM_THREADS':'1','SDL_AUDIODRIVER':'dummy'}
    cmd=['/usr/bin/timeout','--kill-after=9s',str(CAP[mode])+'s','/usr/bin/nice','-n8','/usr/bin/python3','-I','-B',str(N),'--disable-autoexec','--factory-startup','--background','--threads','2','--python-exit-code','17','-P',str(E),'--',mode,str(DATA),PH,str(M),str(receipt),'--permit','ROOT_MAPLE_V297_'+mode.upper()+'_CHILD_ONLY']
    if mode=='render':cmd+=['--author',str(A),'--stock',str(S),'--render-dir',str(RD)]
    with log.open('x')as f:
        f.write(json.dumps(dict(scope='fresh mature source, not historical lifecycle',mode=mode,source_closure=context,resources=reserve(),wall_seconds=CAP[mode],native_caps=dict(AS_bytes=7*1024**3,CPU_soft_hard_s=[280,300],file_size_bytes=512*1024**2,nofile=512,core=0,threads=2)),sort_keys=True)+'\n');f.flush();t=time.monotonic();rc=subprocess.run(cmd,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,cwd=O,env=env,close_fds=True).returncode;f.write(json.dumps(dict(exit=rc,wall_seconds=round(time.monotonic()-t,3)))+'\n')
    need(rc==0,'native child exit '+str(rc)+'; preserve partial output and log; no retry');txt=log.read_text(errors='replace');need(txt.count('FRESH_INSTALLED432_EUC_OFFLINE_GUARD_OK')==1 and not any(s in txt for s in ('Error in PyDriver','BPY_driver_exec: restricted','Traceback (most recent')),'offline and driver guard')
    need(receipt.is_file()and not receipt.is_symlink(),'actual receipt required');q=json.loads(receipt.read_bytes());need(q['mode']==mode and q['source_payload_proof_sha256']==PH and q['actual_source_leaf_count']==4800 and q['master_sha256']==H(M),'actual exact stage and master receipt');return q
def compare(a,b):return all(a[k]==b[k]for k in ('geometry','attributes','leaf_face_material_roles','litter_face_material_roles','scene_custody','master_sha256','source_payload_proof_sha256'))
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
        need(SS.is_file()and not SS.is_symlink(),'independent stock seal needed');st=json.loads(SS.read_bytes());need(st['actual_independent_stock_pass']and st['author_seal_sha256']==H(AS)and st['master_sha256']==H(M)and st['source_closure']==c,'same source independent stock');exact(S,st['stock_receipt_sha256']);exact(SL,st['stock_log_sha256']);fresh(RD,RL,RS);RD.mkdir(mode=0o700);r=run('render',RR,RL,c);need(compare(q,r)and r['actual_native_render_completed']and r['actual_author_receipt_sha256']==H(A)and r['actual_stock_receipt_sha256']==H(S)and r['art_accepted']is False and r['actual_denoising']is False,'actual whole draft source custody');exact(PNG,r['actual_image_sha256'],r['actual_image_bytes']);h=PNG.read_bytes()[:33];need(h[:8]==b'\x89PNG\r\n\x1a\n'and struct.unpack('>II',h[16:24])==(432,832)and h[24:26]==b'\x08\x02','actual PNG format');exact(M,o['master_sha256'],o['master_bytes']);check();write(RS,dict(actual_native_whole_draft_pass=True,master_sha256=H(M),stock_seal_sha256=H(SS),draft_receipt_sha256=H(RR),draft_log_sha256=H(RL),draft_png_sha256=H(PNG),art_accepted=False,continuous_lifecycle_qualified=False));print(json.dumps(dict(actual_native_whole_draft_pass=True,draft_png_sha256=H(PNG),render_seal_sha256=H(RS)),sort_keys=True))
if __name__=='__main__':main()
