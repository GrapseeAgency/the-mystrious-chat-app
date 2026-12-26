#!/usr/bin/env python3
"""Pure postvalidation of actual local authored Sweetgum master after
embedded CPython wrote incidental __pycache__ and the original guard's
exact-stage roster failed. Preserve original failed wrapper, original
stage including caches, and native outputs. No native Blender rerun."""
import argparse,ast,hashlib,json,struct,subprocess,sys
from pathlib import Path
GUARD="91fe84d58bd52eefd2f5ff593d36ab7ae2807567be5e2e3adc9a8aec1ff0b6e1"
STAGE="90be7489da8dcb5c5b2dd5763491ea86b28f24059553744da936e503ddde91bb"
CACHE="6fd14674c54216f47101f4df4838010f16abbfa81db5b733e71275784d241ceb"
BARK="608278db77b4e19b77473f2577f994232822e31ecf044a4c2229ae3256fa7240"
NATIVE="23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4"
PYTHON="8cdd0a850fb71c7d83e8c8748651f7175ab9af85167ca5c08d0f0acac1ca7d85"
MASTER="d5620b39e9edb18a38e6f8a5e02ae9a69ff00ac8d9a576a139ceff90c89fb7b8"
AUTHOR="5824ebd7a9b159461315838c6d832ed2422782c9577a9d1958a0db13f84bf13f"
LOG="971778aa16f979115500faea70fa62603f3112d9b6fcdf73ac5bf3957fb0e21f"
PYC_NAMES={"botanical_geometry","botanical_nodes","botanical_presets","grounded_bark","paired_root_r4_curvilinear_grain","r7_native_bark_stratified_atlas_v2","reconstructed_bark_assembly","reconstructed_source_cache"}
def need(v,m):
 if not v:raise RuntimeError(m)
def sha(p):
 with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def info(p):return {"bytes":p.stat().st_size,"sha256":sha(p)}
def stage_members(stage,j):
 for n,r in j["files"].items():
  p=stage/n;need(p.is_file() and not p.is_symlink() and info(p)==r,"exact original authored text source "+n)
def pycache_proof(stage,py):
 z=stage/"__pycache__";need(z.is_dir() and not z.is_symlink(),"only known incidental CPython bytecode directory")
 names={q.name for q in z.iterdir()}
 need(names=={n+".cpython-311.pyc" for n in PYC_NAMES},"only expected eight exact imported source caches")
 need(all(q.is_file() and not q.is_symlink() for q in z.iterdir()),"all incidental native files regular")
 # Compile Python source to code objects and marshal expected cache bytes
 # with the exact bundled interpreter, without importing/executing any
 # source, without writing anything, and without launching Blender.
 code=r"""
import pathlib,hashlib,importlib._bootstrap_external as be,marshal,json,sys
b=pathlib.Path(sys.argv[1]);rows=[]
for p in sorted((b/'__pycache__').iterdir()):
 q=b/(p.name.split('.cpython')[0]+'.py');old=p.read_bytes()
 c=compile(q.read_bytes(),str(q),'exec',dont_inherit=True,optimize=0)
 actual=bytes(be._code_to_timestamp_pyc(c,int(q.stat().st_mtime),q.stat().st_size))
 assert actual==old and marshal.loads(old[16:])==c
 rows.append({'name':p.name,'bytes':len(old),'sha256':hashlib.sha256(old).hexdigest(),'exact_recompiled_bytecode_bytes':True,'code_objects_equal':True})
print(json.dumps(rows,sort_keys=True))
"""
 need(sha(py)==PYTHON,"exact recovered bundled source compiler executable")
 proc=subprocess.run([str(py),"-I","-B","-c",code,str(stage)],check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 rows=json.loads(proc.stdout);need(len(rows)==8 and all(q["exact_recompiled_bytecode_bytes"] and q["code_objects_equal"] for q in rows),"all incidental caches exactly independently recompiled")
 for q in rows:need(info(z/q["name"])=={"bytes":q["bytes"],"sha256":q["sha256"]},"exact incidental cache unchanged")
 return rows
def extract_output_predicates(source):
 # Replay the exact original host statements after native execution,
 # from x=out/NAME through the final native declaration/geometry/bark
 # need(), stopping before original guard receipt creation. No render or
 # subprocess can be called by this reviewed exact AST span.
 t=ast.parse(source);m=next(n for n in t.body if isinstance(n,ast.FunctionDef) and n.name=="main")
 start=next(i for i,n in enumerate(m.body) if isinstance(n,ast.Assign) and any(isinstance(q,ast.Name) and q.id=="x" for q in n.targets))
 stop=next(i for i,n in enumerate(m.body) if i>start and isinstance(n,ast.Assign) and any(isinstance(q,ast.Name) and q.id=="receipt" for q in n.targets))
 span=m.body[start:stop]
 permitted={"x","att","h","ar","bp"}
 need(all(isinstance(n,(ast.Assign,ast.Expr)) for n in span),"exact bounded old output predicate span")
 need(all(any(isinstance(q,ast.Name) and q.id in permitted for q in n.targets) for n in span if isinstance(n,ast.Assign)),"no external native execution in replay")
 need(all(isinstance(n.value,ast.Call) and isinstance(n.value.func,ast.Name) and n.value.func.id=="need" for n in span if isinstance(n,ast.Expr)),"original exact need-only output predicates")
 return ast.Module(body=span,type_ignores=[]),{"first_line":span[0].lineno,"last_line":span[-1].end_lineno,"statements":len(span)}
def main():
 p=argparse.ArgumentParser();p.add_argument("--failed-stage",type=Path,required=True);p.add_argument("--clean-equivalent-stage",type=Path,required=True)
 for n in ("cache","bark","native-out","native-state","result"):p.add_argument("--"+n,type=Path,required=True)
 a=p.parse_args();D=Path(__file__).resolve().parent;gsrc=D/"guard_reconstructed_sweetgum_author_local.py"
 need(sha(gsrc)==GUARD and not a.result.exists(),"exact failed wrapper source and new distinct receipt")
 text=gsrc.read_text();ns={"__name__":"pure_author_postvalidation","__file__":str(gsrc)}
 exec(compile(text,str(gsrc),"exec"),ns)
 stage=a.failed_stage.resolve(strict=True);clean=a.clean_equivalent_stage.resolve(strict=True);out=a.native_out.resolve(strict=True);state=a.native_state.resolve(strict=True)
 need(stage!=clean and all(x.is_dir() and not x.is_symlink() for x in (stage,clean,out,state)),"distinct immutable original and clean source locations")
 j=json.loads((stage/"source-stage-manifest.json").read_bytes());need(sha(stage/"source-stage-manifest.json")==STAGE and sha(clean/"source-stage-manifest.json")==STAGE,"exact original source manifest unchanged")
 stage_members(stage,j);stage_members(clean,j)
 need(set(q.name for q in stage.iterdir())==set(j["files"])|{"source-stage-manifest.json","__pycache__"},"only recognized incidental source directory")
 need(set(q.name for q in clean.iterdir())==set(j["files"])|{"source-stage-manifest.json"},"exact source stage predicate preserved on clean identical source")
 py=ns["S"].parent/"4.3/python/bin/python3.11";pyc=pycache_proof(stage,py)
 # The unchanged original verify_input function now has an independently
 # byte-identical CLEAN stage, exact original cache and exact original bark.
 j2=ns["verify_input"](clean,a.cache,a.bark);need(j2==j and sha(ns["S"])==NATIVE,"original source predicate on exact cold-equivalent source")
 # Preserve actual bounded native log, complete positive author declaration,
 # and exact original effective guard predicate. Original host wrapper
 # return status is a known failure; live sampled RSS/wall/result code not
 # persisted in a completed original receipt, so never invent them.
 lp=state/"native-bounded-private.log";need(sha(lp)==LOG,"actual unchanged complete bounded native log")
 blob=lp.read_bytes();header,raw=blob.split(b"\n",1)
 need(header==b"Raw bytes observed: 634; first/last slices bounded independently." and len(raw)==634 and b"[bounded middle omitted]" not in raw and raw.rstrip().endswith(b"Blender quit"),"complete actual native log and normal native quit")
 lg=ns["NativeLog"]();lg.feed(raw)
 gd=lg.guard;need(gd=={"cpus":[0,1],"mode":"author","address_space_bytes":5368709120,"per_file_bytes":80000000,"network_seccomp_deny_rules":21,"socket_eperm_proofs":3,"no_new_privileges":True},"replay original actual native effective guard")
 ns.update({"out":out,"lg":lg,"j":j2})
 block,span=extract_output_predicates(text);exec(compile(block,str(gsrc),"exec"),ns)
 x=ns["x"];ar=ns["att"]
 need(info(x)=={"bytes":38852020,"sha256":MASTER} and sha(ar)==AUTHOR,"actual native output/author exact identity")
 # Original failed stage and source inputs remain unchanged.
 stage_members(stage,j);stage_members(clean,j);need(sha(lp)==LOG and sha(gsrc)==GUARD and sha(ns["S"])==NATIVE,"original actual failed-wrapper source/log/runtime immutable")
 receipt={"schema":"anuxeve.sweetgum.reconstructed-basal-roots-v1.native-author-pure-postvalidation","mode":"pure-postvalidation","result":"success",
 "scope":"Actual native output and exact original source/author predicates replayed; original host wrapper failed strict stage roster due only to exact native CPython sidecars. Native source was not rerun, and original runtime numeric wall/RSS/return-code were not independently persisted. Independent native stock and optics still required.",
 "species":"sweetgum","source_stage_sha256":STAGE,"source_cache_sha256":CACHE,"source_bark_cache_sha256":BARK,"blender_sha256":NATIVE,
 "failed_original_wrapper_source_sha256":GUARD,"original_wrapper_stage_roster_passed":False,"exact_clean_equivalent_source_roster_passed":True,
 "original_expected_source_members_unchanged":True,"incidental_source_cache_proof":pyc,"pure_source_compiler_sha256":PYTHON,"original_bounded_native_log_sha256":LOG,
 "actual_native_normal_quit_logged":True,"actual_native_author_declaration_replayed":True,"exact_old_output_predicates_replayed":span,
 "effective_guard":gd,"native_process_return_code":None,"wall_s":None,"sampled_peak_rss_kib":None,
 "outputs":{q.name:info(q)for q in (x,ar)},"no_native_rerun":True}
 with a.result.open("x") as f:json.dump(receipt,f,sort_keys=True,indent=2);f.write("\n")
 print(sha(a.result))
if __name__=="__main__":main()
