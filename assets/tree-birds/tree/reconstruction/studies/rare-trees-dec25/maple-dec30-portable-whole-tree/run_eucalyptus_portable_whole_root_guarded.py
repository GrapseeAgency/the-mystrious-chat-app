"""Root-only native author/independent stock under the existing bounded lane.

Source generation is independent and must already have completed. No retries,
alternate providers, networking, render jobs, or historical binary claims.
"""
import argparse, fcntl, hashlib, json, os, resource, shutil, subprocess, sys, time
from pathlib import Path

HERE=Path(__file__).resolve().parent
ENTRY=HERE/'native_eucalyptus_portable_whole_author.py'
CAP={'author':240,'stock':120}
PERMIT={m:'ROOT_COORDINATED_EUC_DEC30_PORTABLE_WHOLE_'+m.upper()+'_ONCE' for m in CAP}
def H(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(x,m):
    if not x:raise SystemExit('HELD: '+m)
def mem():return next(int(x.split()[1]) for x in Path('/proc/meminfo').read_text().splitlines()if x.startswith('MemAvailable:'))
def caps():
    resource.setrlimit(resource.RLIMIT_AS,(7*1024**3,7*1024**3));resource.setrlimit(resource.RLIMIT_CPU,(280,300));resource.setrlimit(resource.RLIMIT_FSIZE,(512*1024**2,512*1024**2));resource.setrlimit(resource.RLIMIT_NOFILE,(512,512));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def check(cache,art):
    a=json.loads((cache/'replay-proof.json').read_bytes());p=json.loads((art/'artfield-proof.json').read_bytes())
    need(a['fresh_material_atlas_only'] and a['actual_historical_geometry_digest_equal'] and not a['actual_old_atlas_regenerated'],'actual separately regenerated original geometry and new atlas source required')
    need(H(cache/'source-expectations.json')==a['actual_cache_sha256'] and a['actual_artfield_proof_sha256']==H(art/'artfield-proof.json'),'source hash')
    need(p['original_replay_cache_sha256']==a['actual_cache_sha256'] and p['original_geometry_sha256']==a['geometry_sha256'],'source linkage')
    for n,k in [('phase-primary.raw','primary_atlas_bytes_sha256'),('phase-neighbor.raw','neighbour_atlas_bytes_sha256')]:need(H(art/n)==p[k],'art field '+n)
    need(a['actual_source_axes']==1336 and a['actual_physical_old_laminae']==48 and a['actual_integrated_supports']==122,'actual native source scope')
    return dict(actual_source_sha256=H(cache/'replay-proof.json'),actual_art_sha256=H(art/'artfield-proof.json'),entry_sha256=H(ENTRY),geometry_sha256=a['geometry_sha256'])
def main():
    p=argparse.ArgumentParser();p.add_argument('mode',choices=CAP);p.add_argument('cache',type=Path);p.add_argument('art',type=Path);p.add_argument('out',type=Path);p.add_argument('--permit',required=True);a=p.parse_args();need(a.permit==PERMIT[a.mode],'root-only operation permit');need(sys.flags.isolated and not sys.flags.optimize,'use python -I -B')
    source=check(a.cache,a.art);blender=Path('/usr/bin/blender');need(blender.is_file() and not blender.is_symlink(),'installed runtime only')
    O=a.out;M=O/'Rainbow-Eucalyptus-Dec30-Portable-Whole.blend';A=O/'author.json';S=O/'stock.json';AS=O/'author-seal.json';SS=O/'stock-seal.json';report=A if a.mode=='author'else S;seal=AS if a.mode=='author'else SS;log=O/(a.mode+'.log')
    with open('/tmp/anuxeve-native.lock','a+')as lane:
        try:fcntl.flock(lane,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:raise SystemExit('HELD: shared native lane occupied')
        need(mem()>=4900000 and shutil.disk_usage(O.parent).free>5_000_000_000,'original host reserve')
        need(source==check(a.cache,a.art),'immutable source at launch')
        if a.mode=='author':need(not O.exists(),'fresh author directory');O.mkdir(mode=0o700)
        else:
            old=json.loads(AS.read_bytes());need(old['actual_native_author_pass'] and old['master_sha256']==H(M) and old['report_sha256']==H(A) and old['source']==source,'exact actual author parent')
        need(not report.exists() and not log.exists() and not seal.exists(),'fresh native operation outputs')
        envdir=O/(a.mode+'-environment');envdir.mkdir(mode=0o700)
        for key in ('home','tmp','config','cache'):(envdir/key).mkdir(mode=0o700)
        env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8','HOME':str(envdir/'home'),'TMPDIR':str(envdir/'tmp'),'BLENDER_USER_CONFIG':str(envdir/'config'),'XDG_CACHE_HOME':str(envdir/'cache'),'OMP_NUM_THREADS':'2','OPENBLAS_NUM_THREADS':'1','MKL_NUM_THREADS':'1','SDL_AUDIODRIVER':'dummy'}
        cmd=[str(blender),'--disable-autoexec','--factory-startup','--background']
        if a.mode=='stock':cmd.append(str(M))
        cmd+=['--threads','2','--python-exit-code','17','-P',str(ENTRY),'--',a.mode,str(M),str(a.cache),str(a.art),str(report),'--permit',PERMIT[a.mode]]
        if a.mode=='stock':cmd+=['--author-receipt',str(A)]
        with log.open('x')as f:
            f.write(json.dumps(dict(mode=a.mode,source=source,root_memory_kib=mem(),original_wall_limit_s=CAP[a.mode],address_space_bytes=7*1024**3,threads=2,installed_runtime_sha256=H(blender)),sort_keys=True)+'\n');f.flush();t=time.monotonic()
            try:rc=subprocess.run(cmd,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,cwd=O,env=env,preexec_fn=caps,timeout=CAP[a.mode]).returncode
            except subprocess.TimeoutExpired:rc=124
            f.write(json.dumps(dict(actual_exit=rc,actual_elapsed_s=round(time.monotonic()-t,3)))+'\n')
        need(rc==0,'actual native '+a.mode+' held '+str(rc)+'; no same-operation retry')
        need(report.is_file() and M.is_file() and 0<M.stat().st_size<=512*1024**2,'actual native output');r=json.loads(report.read_bytes());need(r['native_file_sha256']==H(M) and r['native_file_bytes']==M.stat().st_size and r['actual_editable_whole_candidate'],'actual receipt');need(source==check(a.cache,a.art),'immutable source after operation')
        if a.mode=='stock':need(r['actual_independent_native_reopen'] and H(M)==old['master_sha256'],'actual independent stock')
        fact=dict(actual_native_author_pass=a.mode=='author',actual_independent_stock_pass=a.mode=='stock',master_sha256=H(M),master_bytes=M.stat().st_size,report_sha256=H(report),log_sha256=H(log),source=source,art_accepted=False,historical_native_recovered=False)
        seal.write_text(json.dumps(fact,sort_keys=True,indent=2)+'\n');print(json.dumps(dict(mode=a.mode,master_sha256=H(M),seal_sha256=H(seal)),sort_keys=True))
if __name__=='__main__':main()
