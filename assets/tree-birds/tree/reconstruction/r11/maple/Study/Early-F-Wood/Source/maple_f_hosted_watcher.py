"""Reviewed use only. One hosted full-original f6/9/11/18 run, serial/cold.
This launcher does not build, download, write Git, or render. It has no fallback."""
import argparse
from hashlib import file_digest
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import time
import uuid

MASTER_SHA="9c0b5d037dc1d7a6a229dc44f33240a4216f2dd2f1afd3ac8c645877a1af68e1"
FILES={"maple_f_witness.py":"537ab5aa7c76a56e36428188e8482c3e0f70b9051ea1f310c9d9f33216cb772a",
       "maple_f_native.py":"875bbaf0eccc18ae346ce3bfa5f364fd0bebef61de44a0e3376855ba5845ebdf"}
BLENDER="0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4"
DATES=(6,9,11,18)
HOST_TOTAL=14*1024**2
HOST_START_AVAILABLE=int(11.5*1024**2)
SHARED_RESERVE=int(1.5*1024**2)
CGROUP_MAX=11*1024**3
PER_POSE_WALL=105
STALL=60
OVERALL_WALL=320
LOG_MAX=2*1024**2
OLD_HOSTED_PEAKS=(7472451584,7385743360)

def need(x,msg):
    if not x: raise RuntimeError(msg)

def digest(p):
    with p.open("rb") as f: return file_digest(f,"sha256").hexdigest()

def meminfo():
    with open("/proc/meminfo",encoding="ascii") as f:
        return {k:int(v.split()[0]) for k,v in (x.split(":",1) for x in f)
                if k in ("MemTotal","MemAvailable")}

def run_once(t,ident,image,inp,master,dest,start):
    # Digest-pinned image must already be present. Run without network, SWAP, image pull, output mount or asset write.
    min_avail=meminfo()["MemAvailable"]
    need(min_avail>=HOST_START_AVAILABLE,"runner had insufficient current available memory")
    p=dest/f"f{t:03d}.diagnostic.log"
    script=r"""
set -euo pipefail
test "$(cat /sys/fs/cgroup/memory.max)" = 11811160064
test "$(cat /sys/fs/cgroup/memory.swap.max)" = 0
test "$(dpkg-query -W -f='${Version}' blender)" = '4.3.2+dfsg-2'
printf '%s  %s\n' "$2" /usr/bin/blender | sha256sum --check --strict
test "$(stat -c '%s' /master.blend)" = 104056687
printf '%s  %s\n' "$3" /master.blend | sha256sum --check --strict
trap 'echo F_CGROUP_PEAK_BYTES; cat /sys/fs/cgroup/memory.peak; cat /sys/fs/cgroup/memory.events' EXIT
exec_at=blender  # Do not exec: EXIT trap must retain the cgroup gauges.
timeout --kill-after=8s 95s "$exec_at" --background --factory-startup --disable-autoexec -t 4 \
    /master.blend --python-exit-code 17 --python /watch/maple_f_native.py -- "$1"
"""
    args=["docker","run","--name",ident,"--rm","--pull","never","--network","none","--read-only",
          "--cap-drop","ALL","--security-opt","no-new-privileges","--memory","11g","--memory-swap","11g",
          "--cpus","4","--pids-limit","256","--user",f"{os.getuid()}:{os.getgid()}",
          "--tmpfs","/tmp:rw,size=256m","-e","HOME=/tmp","-e","PYTHONDONTWRITEBYTECODE=1",
          "-e","OPENBLAS_NUM_THREADS=1","-e","OMP_NUM_THREADS=1",
          "--mount",f"type=bind,src={master},dst=/master.blend,readonly",
          "--mount",f"type=bind,src={inp},dst=/watch,readonly",
          image,"bash","-euc",script,"watch",str(t),BLENDER,MASTER_SHA]
    created=time.monotonic()
    last=created
    prev_size=0
    stop=None
    with p.open("xb",buffering=0) as out:
        proc=subprocess.Popen(args,stdout=out,stderr=subprocess.STDOUT)
        try:
            while proc.poll() is None:
                now=time.monotonic()
                avail=meminfo()["MemAvailable"]; min_avail=min(min_avail,avail)
                size=p.stat().st_size
                if size!=prev_size:
                    prev_size=size
                    last=now
                if avail < SHARED_RESERVE: stop="host headroom"
                elif size > LOG_MAX: stop="diagnostic bytes"
                elif now-start >= OVERALL_WALL or now-created >= PER_POSE_WALL: stop="time"
                elif now-last >= STALL: stop="progress stall"
                if stop: break
                time.sleep(.25)
        finally:
            if proc.poll() is None:
                try:
                    subprocess.run(["docker","rm","-f",ident],check=False,capture_output=True,timeout=10)
                except subprocess.TimeoutExpired:
                    stop="native teardown unconfirmed"
                proc.terminate()
                try: proc.wait(timeout=5)
                except subprocess.TimeoutExpired: proc.kill(); proc.wait(timeout=5)
    elapsed=round(time.monotonic()-created,3)
    need(p.stat().st_size<=LOG_MAX,"diagnostic log exceeded hard review limit")
    text=p.read_text(encoding="utf-8",errors="replace")
    removed=subprocess.run(["docker","ps","-a","--format","{{.Names}}"],
                           check=True,capture_output=True,text=True,timeout=10)
    need(ident not in removed.stdout.splitlines(),"temporary container teardown not confirmed")
    m=re.search(r"F_CGROUP_PEAK_BYTES\n([0-9]+)\n((?:[a-z_]+ [0-9]+\n)+)",text)
    tag=f"F{t:03d} rc={proc.returncode} elapsed_s={elapsed} minimum_host_available_kib={min_avail}"
    if m:
        peak=int(m[1]);events={k:int(v) for k,v in (ln.split() for ln in m[2].splitlines())}
        tag+=f" cgroup_peak_B={peak} memory_events={events}"
    print(tag,flush=True)
    need(stop is None and proc.returncode==0 and m,"native held; first failed sample stops the run")
    need(0<peak<CGROUP_MAX and events.get("max")==events.get("oom")==events.get("oom_kill")==0,
         "native memory cap/cgroup-event gate did not close")
    records=[json.loads(x[len("F_NATIVE_PASS_CANDIDATE "):]) for x in text.splitlines()
             if x.startswith("F_NATIVE_PASS_CANDIDATE ")]
    need(len(records)==1 and records[0]["main_frame"]==t,"missing verified native sample")
    rec=records[0]
    need(rec["source_sha256"]==MASTER_SHA and rec["leaf_gate"].startswith("HOLD:"),"wrong witness scope")
    rec["watcher"]={"runtime_s":elapsed,"minimum_host_available_kib":min_avail,"cgroup_peak_B":peak,"memory_events":events}
    return rec

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--review-approved-once",action="store_true")
    p.add_argument("--master",required=True,type=Path)
    p.add_argument("--input",required=True,type=Path)
    p.add_argument("--new-scratch",required=True,type=Path)
    p.add_argument("--image-id",required=True,help="prebuilt pinned signed Debian runtime, full sha256 Docker image ID")
    a=p.parse_args()
    if not a.review_approved_once: p.error("STAGED ONLY: parent review/approval required")
    need(re.fullmatch("sha256:[0-9a-f]{64}",a.image_id),"exact image ID required")
    master,inp,dest=(x.resolve() for x in (a.master,a.input,a.new_scratch))
    need(master.is_file() and master.stat().st_size==104056687 and digest(master)==MASTER_SHA,"wrong original input")
    need(inp.is_dir() and all(digest(inp/name)==d for name,d in FILES.items()),"witness source pins failed")
    need(set(x.name for x in inp.iterdir())==set(FILES),"mount only the exact two pins; no other files or secrets")
    need(not dest.exists() and dest.parent.is_dir() and master.parent!=dest and inp.parent!=dest,
         "independent new scratch directory required")
    need(all("," not in str(x) for x in (master,inp,dest)), "mount path contains comma")
    mem=meminfo()
    print("WATCHER_PREFLIGHT_HOST_KIB "+json.dumps(mem,sort_keys=True),flush=True)
    need(mem["MemTotal"]>=HOST_TOTAL and mem["MemAvailable"]>=HOST_START_AVAILABLE,
         "inadequate hosted physical/available memory; no local fallback")
    image=subprocess.run(["docker","image","inspect","--format","{{.Id}}",a.image_id],
                         check=True,capture_output=True,text=True,timeout=10)
    need(image.stdout.strip()==a.image_id,"pinned image not already available")
    dest.mkdir(mode=0o700)
    id0=uuid.uuid4().hex[:12]
    start=time.monotonic()
    try:
        result=[run_once(t,f"maple-original-{id0}-{t}",a.image_id,inp,master,dest,start) for t in DATES]
    finally:
        need(digest(master)==MASTER_SHA and all(digest(inp/name)==d for name,d in FILES.items()),
             "authoritative source pins failed after evaluation")
    mm=[r["wood_length_mm"] for r in result]
    need(0<mm[0]<mm[1]<mm[2]<mm[3],"actual ring-centre growth is not strictly monotonic")
    with (dest/"maple-original-early-F-wood.receipt.json").open("x",encoding="utf-8") as fh:
        json.dump({"source_scope":"four original authored isolated frame samples; no render, cut or app proof",
                   "earlier_hosted_peaks_B_different_adult_poses":OLD_HOSTED_PEAKS,
                   "leaf_scope":"HOLD; no original slot to native instance proof or petiole geometry",
                   "source_witness_pins":FILES,"mount_runtime_image_id":a.image_id,
                   "source_unchanged":True,"poses":result},fh,indent=2,sort_keys=True,allow_nan=False)
        fh.write("\n")

if __name__=="__main__": main()
