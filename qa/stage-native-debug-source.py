#!/usr/bin/env python3
"""Stage only canonical public native source needed by an offline Android debug job.
The workflow has read-only permission. Never fetch release signing material.
"""
from concurrent.futures import ThreadPoolExecutor
import base64, hashlib, json, os, pathlib, re, threading, time
from urllib.request import Request, urlopen
from urllib.parse import quote
repo=os.environ["GITHUB_REPOSITORY"]
if repo.lower()!="grapseeagency/the-mystrious-chat-app": raise ValueError("unexpected repo")
workflow=os.environ["GITHUB_SHA"]; api="https://api.github.com/repos/"+repo
def read(url,headers=None):
    request=Request(url,headers={"User-Agent":"native-source-evidence","Accept":"application/vnd.github+json",**(headers or {})})
    with urlopen(request,timeout=28) as response: return response.read(32_000_001)
def get(path):
    for attempt in range(3):
        try: return json.loads(read(api+path,{"Authorization":"Bearer "+os.environ["GH_TOKEN"]}))
        except Exception:
            if attempt==2: raise
            time.sleep(1+attempt)
def git_hash(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
platform=os.environ.get("NATIVE_STAGE_PLATFORM","android")
if platform=="android":
    req=get("/contents/qa/android-snapshot-build.json?ref="+workflow)
    doc=base64.b64decode(req["content"]);assert req["size"]==len(doc) and req["sha"]==git_hash(doc)
    record=json.loads(doc);source=record["canonical_source"];expected=record["expected_trees"]
    assert set(expected)=={"apps/android","apps/shared","services/anuxeve/emoji"}
    assert all(re.fullmatch(r"[0-9a-f]{40}",v) for v in expected.values())
elif platform=="ios":
    # Always compile the exact native app in the triggering commit. No cached arm64 app is substituted on the Intel simulator.
    source=workflow;expected={"apps/ios":None,"apps/shared":None,"services/anuxeve/emoji":None}
else: raise ValueError("unknown native platform")
assert re.fullmatch(r"[0-9a-f]{40}",source)
verified_trees={}
root=get("/git/commits/"+source)["tree"]["sha"]; cache={}; plan={}; skipped=[]
def ls(sha):
    if sha not in cache: cache[sha]={r["path"]:r for r in get("/git/trees/"+sha)["tree"]}
    return cache[sha]
for scope,wanted in expected.items():
    node=root
    for part in scope.split("/"):
        entry=ls(node)[part]; assert entry["type"]=="tree"; node=entry["sha"]
    if wanted is not None: assert node==wanted, "native tree no longer matches the requested exact commit"
    verified_trees[scope]=node
    tree=get("/git/trees/"+node+"?recursive=1"); assert not tree["truncated"]
    for r in tree["tree"]:
        if r["type"]=="tree":continue
        path=pathlib.PurePosixPath(scope,r["path"])
        assert r["type"]=="blob" and r["mode"] in ("100644","100755") and path.is_relative_to(scope)
        assert not path.is_absolute() and all(v not in ("..",".","") for v in path.parts)
        if "keystores" in path.parts or path.suffix.lower() in (".keystore",".jks",".p12",".mobileprovision") or path.name.startswith(".env"):
            skipped.append(str(path));continue
        size=r["size"];assert 0<=size<=24_000_000 and re.fullmatch(r"[0-9a-f]{40}",r["sha"])
        plan.setdefault(r["sha"],[]).append((str(path),r["mode"],size))
assert len(plan)<1500 and sum(x[0][2] for x in plan.values())<180_000_000
lock=threading.Lock(); api_fallbacks=0
def stage(item):
    global api_fallbacks
    sha,entries=item;first,mode,size=entries[0]; data=None
    raw="https://raw.githubusercontent.com/"+repo+"/"+source+"/"+quote(first,safe="/")
    for attempt in range(2):
        try:
            value=read(raw,{"Accept":"application/octet-stream"})
            if len(value)==size and git_hash(value)==sha: data=value;break
        except Exception: pass
        time.sleep(.6+attempt)
    if data is None:
        with lock:
            api_fallbacks+=1
            if api_fallbacks>120: raise RuntimeError("raw CDN unavailable; refusing unbounded API retries")
        blob=get("/git/blobs/"+sha);assert blob.get("encoding")=="base64"
        data=base64.b64decode(blob["content"])
        assert len(data)==size and git_hash(data)==sha
    for name,mode,sz in entries:
        assert sz==len(data)
        output=pathlib.Path(name);output.parent.mkdir(parents=True,exist_ok=True)
        output.write_bytes(data);output.chmod(0o755 if mode=="100755" else 0o644)
    return len(entries)
with ThreadPoolExecutor(max_workers=8) as pool: files=sum(pool.map(stage,plan.items()))
proof={"source":source,"platform":platform,"trees":verified_trees,"files":files,"distinctBlobs":len(plan),"verifiedBytes":sum(x[0][2] for x in plan.values()),"releaseSigningMaterialExcluded":len(skipped),"method":"Exact Git tree and individual blob hash; only three required native scopes."}
pathlib.Path(os.environ["RUNNER_TEMP"],"native-source-restore.json").write_text(json.dumps(proof,indent=2)+"\n")
with open(os.environ["GITHUB_ENV"],"a") as f:print("NATIVE_SOURCE_SHA="+source,file=f)
print(json.dumps(proof))
