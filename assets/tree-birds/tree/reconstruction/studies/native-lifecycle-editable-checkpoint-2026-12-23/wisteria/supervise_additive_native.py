"""Future root-approved one-process controller for the NEW additive scene only."""
import argparse,ctypes as C,errno,hashlib,json,os,resource,selectors,signal,subprocess,time
from pathlib import Path

BIN="0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4"
AUTH="0eb01aefc0b888003cd3ad7ebe9e219b8353d04ca3525a9990cc3a79ca274182"
BEAUTY="49ae9aa7a11a5033d4343c390bc5eab532da1a1976989760c7af4d69233b7907"
META="83d448c204ba723f246446219dfd3509533c45afa7e687e60722a78292b0fc30"
GEOM="0c0f9b2e8b47752ccba8940bd1f16cf5ec4b793e442551883e0c0c5998760458"
RSS=2621440;FLOOR=1450000;HEAD=5700000;VA=6*2**30;ALL=180;MAXLOG=96*1024
def need(v,m):
 if not v:raise RuntimeError(m)
def sha(p,maximum):
 need(p.is_file() and not p.is_symlink() and 0<p.stat().st_size<=maximum,"Missing bounded exact input: "+p.name)
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def mem(p,s):
 for i in p.read_text().splitlines():
  if i.startswith(s):return int(i.split()[1])
 return 0
def restrict(maxf):
 resource.setrlimit(resource.RLIMIT_AS,(VA,VA));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
 resource.setrlimit(resource.RLIMIT_FSIZE,(maxf,maxf))
 c=C.CDLL("libseccomp.so.2",use_errno=True)
 c.seccomp_init.restype=C.c_void_p;c.seccomp_init.argtypes=(C.c_uint32,)
 c.seccomp_syscall_resolve_name.argtypes=(C.c_char_p,);c.seccomp_syscall_resolve_name.restype=C.c_int
 c.seccomp_rule_add.argtypes=(C.c_void_p,C.c_uint32,C.c_int,C.c_uint)
 c.seccomp_load.argtypes=(C.c_void_p,);c.seccomp_release.argtypes=(C.c_void_p,)
 ctx=c.seccomp_init(0x7fff0000);need(bool(ctx),"Cannot establish network-off context")
 try:
  for k in ("socket","socketpair","connect","accept","accept4","bind","listen","sendto","sendmsg",
            "sendmmsg","recvfrom","recvmsg","recvmmsg","io_uring_setup"):
   n=c.seccomp_syscall_resolve_name(k.encode())
   need(n>=0 and c.seccomp_rule_add(ctx,0x50000|errno.EPERM,n,0)==0,"Cannot enforce socket denial")
  need(c.seccomp_load(ctx)==0,"Unable to load mandatory network-off filter")
 finally:c.seccomp_release(ctx)
def launch(cmd,run,env,maxfile):
 readfd,errfd=os.pipe2(os.O_CLOEXEC|os.O_NONBLOCK)
 def pre():
  try:restrict(maxfile)
  except BaseException as e:
   try:os.write(errfd,str(e).encode()[:512])
   except OSError:pass
   raise
  finally:os.close(errfd)
 try:
  return subprocess.Popen(cmd,cwd=run,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,
    close_fds=True,pass_fds=(errfd,),start_new_session=True,preexec_fn=pre)
 except subprocess.SubprocessError as e:
  try:why=os.read(readfd,513).decode("utf8","replace")
  except BlockingIOError:why=""
  raise RuntimeError("Pre-exec isolation hold; no Blender started: "+why) from e
 finally:os.close(readfd);os.close(errfd)
def main():
 a=argparse.ArgumentParser(description=__doc__);a.add_argument("mode",choices=["author","beauty"])
 a.add_argument("--scope",required=True);a.add_argument("--output-dir",type=Path,required=True)
 a.add_argument("--scene",type=Path);a.add_argument("--scene-sha");args=a.parse_args()
 need(args.scope==("reviewed-wisteria-additive-"+args.mode+"-one-attempt"),"Independent root approval for this exact phase required")
 here=Path(__file__).resolve().parent;rt=Path("/usr/bin/blender")
 need(rt.stat().st_size==94967000 and sha(rt,94967000)==BIN,"Wrong signed Blender binary")
 run=args.output_dir.absolute()
 need(not run.exists() and not run.is_symlink() and run.parent==here and not run.parent.is_symlink(),"Fresh isolated output directory required")
 maximum=128*2**20 if args.mode=="author" else 16*2**20
 if args.mode=="author":
  script=here/"author_native_lifecycle.py";st=here/"exact-stage"
  need(sha(script,64*1024)==AUTH and sha(st/"stage.json",1*2**20)==META and sha(st/"geometry.bin",7253188)==GEOM,
       "Original author-script or input digest changed")
  out=run/"Wisteria-Additive-Native-Lifecycle.blend";work=[str(st),str(out)]
 else:
  script=here/"render_one_additive_beauty.py"
  need(sha(script,32*1024)==BEAUTY and args.scene and args.scene_sha,"No exact approved authored scene")
  f=args.scene.absolute()
  need(f.is_relative_to(here) and f.name=="Wisteria-Additive-Native-Lifecycle.blend"
       and sha(f,128*2**20)==args.scene_sha,"Not the audited additive .blend")
  out=run/"Wisteria-Additive-Spring-Beauty.png";work=[str(f),args.scene_sha,str(out)]
 h=mem(Path("/proc/meminfo"),"MemAvailable:")
 need(h>=HEAD,"Insufficient fresh host memory")
 run.mkdir(mode=0o700);tmp=run/"tmp";tmp.mkdir(mode=0o700)
 env={"PATH":"/usr/bin:/bin","LANG":"C.UTF-8","HOME":str(run),"TMPDIR":str(tmp),
      "XDG_CONFIG_HOME":str(run),"XDG_CACHE_HOME":str(run),"BLENDER_USER_CONFIG":str(run)}
 p=None;start=time.monotonic();peak=0;minimum=h;total=0;deadline=start+ALL;success=False
 try:
  p=launch([str(rt),"--background","--factory-startup","--disable-autoexec","--threads","2",
            "--python-exit-code","17","--python",str(script),"--",*work],run,env,maximum)
  with selectors.DefaultSelector() as sel:
   sel.register(p.stdout,selectors.EVENT_READ)
   while sel.get_map():
    need(time.monotonic()<deadline,"Phase time cap")
    r=Path(f"/proc/{p.pid}/status")
    try:peak=max(peak,mem(r,"VmRSS:"))
    except FileNotFoundError:pass
    minimum=min(minimum,mem(Path("/proc/meminfo"),"MemAvailable:"))
    need(peak<=RSS and minimum>=FLOOR,"Phase memory cap")
    for key,_ in sel.select(.12):
     d=os.read(key.fd,8192)
     if not d:sel.unregister(key.fileobj);continue
     total+=len(d);need(total<=MAXLOG,"Native output log cap")
     print(d.decode("utf8","replace"),end="",flush=True)
  need(p.wait(timeout=max(.05,deadline-time.monotonic()))==0 and time.monotonic()<deadline,"Native phase held")
  digest=sha(out,maximum)
  if args.mode=="beauty":need(sha(f,128*2**20)==args.scene_sha,"Authored source changed during render")
  if args.mode=="author":need(sha(st/"stage.json",1*2**20)==META and sha(st/"geometry.bin",7253188)==GEOM,"Input changed during authoring")
  print(json.dumps(dict(phase=args.mode,seconds=round(time.monotonic()-start,3),sha256=digest,
      bytes=out.stat().st_size,peak_rss_kib=peak,minimum_host_kib=minimum),sort_keys=True),flush=True)
  success=True
 finally:
  if p is not None and p.poll() is None:
   try:os.killpg(p.pid,signal.SIGKILL)
   except ProcessLookupError:pass
   try:p.wait(timeout=4)
   except subprocess.TimeoutExpired:pass
  if not success and out.is_file() and not out.is_symlink():out.unlink()
if __name__=="__main__":main()
