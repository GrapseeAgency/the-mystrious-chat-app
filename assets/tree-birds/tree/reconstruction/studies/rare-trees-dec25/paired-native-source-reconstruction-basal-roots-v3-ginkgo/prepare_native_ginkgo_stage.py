#!/usr/bin/env python3
"""Fresh exact native-stage source derivation from published Ginkgo V5.1
author, actual V3 source-gated geometry and prior metric bark source.
No bpy import or native execution."""
import argparse,hashlib,json
from pathlib import Path
from reconstructed_source_cache import STOCK,CANDIDATE_SHA
SELF=Path(__file__).resolve().parent
BARK_PIN={
 "grounded_bark.py":("grounded-cambial-pair-v52-v41-source/grounded_bark.py","3165cb306535a35afc29c6e187a5b6a5f30b97caf7527ca63d391de99efdf3bc"),
 "paired_root_r4_curvilinear_grain.py":("paired-r4-curvilinear-root-source-study/paired_root_r4_curvilinear_grain.py","de4b8c7cfd11d447a7f191e2b49c8fab4eb7e90be580963c23e906e12b2e6191"),
 "r7_native_bark_stratified_atlas_v2.py":("paired-native-r7-living-stratified-bark-source-study/r7_native_bark_stratified_atlas_v2.py","2ba468821ccd4c138297e653c7eb8951b6c7800241ae7b0b44f8cd9f166e5227")}
NAMES=("botanical_geometry.py","botanical_nodes.py","botanical_presets.py","reconstructed_cambial_geometry.py","reconstructed_source_cache.py","reconstructed_bark_assembly.py","grounded_bark.py","paired_root_r4_curvilinear_grain.py","r7_native_bark_stratified_atlas_v2.py","author_rare_tree.py")
def need(x,m):
 if not x:raise RuntimeError(m)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def replace_once(s,a,b):
 need(s.count(a)==1,"exact source derivation anchor "+a[:60]);return s.replace(a,b)
def make(stock,root,out):
 need(not out.exists() and out.parent.is_dir(),"fresh disjoint reconstructed source stage")
 for n,h in STOCK["ginkgo"].items():need(sha(stock/n)==h,"exact immutable G V5.1 "+n)
 need(sha(SELF/"reconstructed_cambial_geometry.py")==CANDIDATE_SHA,"exact G adult/life-tested V3 source")
 need(sha(SELF/"ginkgo-reconstructed-basal-roots-v3-source-audit.json")=="856e2edfc74fcde780650de17bcbbe2f2ffb9724a73d0465fa2450dd5ba5e443","actual adult V3 source gate")
 need(sha(SELF/"ginkgo-exact-local-root-lifecycle-v3.json")=="e5b16c7e8995ecba83bd2da6f15a284a2e74a819e3f40e5e082384e8079f2009","actual 39-date V3 source lifecycle gate")
 out.mkdir(mode=0o700);src={}
 def emit(n,s):
  compile(s,n,"exec");p=out/n
  with p.open("x") as f:f.write(s)
  src[n]={"bytes":p.stat().st_size,"sha256":sha(p)}
 for n in ("botanical_geometry.py","botanical_nodes.py","botanical_presets.py"):emit(n,(stock/n).read_text())
 for n in ("reconstructed_cambial_geometry.py","reconstructed_source_cache.py","reconstructed_bark_assembly.py"):emit(n,(SELF/n).read_text())
 for n,(rel,h) in BARK_PIN.items():
  p=root/rel;need(sha(p)==h,"exact earlier metric bark source "+n);s=p.read_text()
  if n=="grounded_bark.py":
   s=replace_once(s,'t=(.16,.64)[j] if len(cols)==2 else .5','t=((.30,.71) if a["order"]==-1 else (.16,.64))[j] if len(cols)==2 else .5')
  if n=="paired_root_r4_curvilinear_grain.py":
   s=replace_once(s,'t=(.16,.64)[j] if len(cs)==2 else .5','t=((.30,.71) if order==-1 else (.16,.64))[j] if len(cs)==2 else .5')
  emit(n,s)
 s=(stock/"author_rare_tree.py").read_text()
 s=replace_once(s,'from cambial_v51_cache import CachedCambialPlant as Plant','from reconstructed_source_cache import CachedReconstructedPlant as Plant\nfrom reconstructed_bark_assembly import apply_native')
 s=replace_once(s,'SOURCE_NAMES=("botanical_geometry.py","botanical_presets.py","botanical_nodes.py","cambial_geometry.py","cambial_v51_cache.py","author_rare_tree.py")',"SOURCE_NAMES="+repr(NAMES))
 s=replace_once(s,'def author(k,dest,cache,cache_sha):','def author(k,dest,cache,cache_sha,bark,bark_sha):')
 s=replace_once(s,'c["title"]="Autumn Gold Ginkgo | Cambial Crown V5.1";p=Plant(c,cache,cache_sha);print("CAMBIAL_NATIVE_STAGE exact V5 source cache validated",flush=True);s=setup(c)','c["title"]="Autumn Gold Ginkgo | Rooted Reconstruction V3";p=Plant(c,cache,cache_sha);print("CAMBIAL_NATIVE_STAGE exact reconstructed V3 source cache",flush=True);s=setup(c)')
 s=replace_once(s,'stems=growth(s,p,field);print("CAMBIAL_NATIVE_STAGE same 20 exact wood shape keys assigned",flush=True);woodvs=p.wood(1.);leaves,repro=p.organs()','stems=growth(s,p,field);print("CAMBIAL_NATIVE_STAGE actual new 20 exact wood shape keys assigned",flush=True);woodvs=p.wood(1.);leaves,repro=p.organs()\n bark_proof=apply_native(stems,s,k,cache_sha,bark,bark_sha)')
 s=replace_once(s,'"edition":"native-v5.1",','"edition":"native-source-reconstruction-basal-roots-v3-ginkgo", "exact_new_source_cache_sha256":cache_sha, "actual_rooted_bark_source":bark_proof,')
 start=s.index('    "art_revision":');end=s.index('\n    "v3_preserved_axes"',start)
 s=s[:start]+'''    "art_revision":"New additive seven original low-root source reconstruction with physical root7 lower aperture and juvenile secondary growth corrections from exact earlier readable V5.1, not lost R10C/R11 native recovery. All original leaf, male reproductive donor IDs, source clocks and nonbasal source coordinates remain. Native optical acceptance and independent stock are separate.",'''+s[end:]
 s=replace_once(s,'len(science["source_script_sha256"])==6','len(science["source_script_sha256"])==len(SOURCE_NAMES)')
 s=replace_once(s,'opt.add_argument("--cache-manifest-sha",required=True)','opt.add_argument("--cache-manifest-sha",required=True);opt.add_argument("--bark",type=Path,required=True);opt.add_argument("--bark-manifest-sha",required=True)')
 s=replace_once(s,'Autumn-Gold-Ginkgo-Cambial-Crown-v5.1.blend','Autumn-Gold-Ginkgo-Rooted-Reconstruction-v3.blend')
 s=replace_once(s,'author(a.species,target,a.cache,a.cache_manifest_sha)','author(a.species,target,a.cache,a.cache_manifest_sha,a.bark,a.bark_manifest_sha)')
 s=replace_once(s,'CAMBIAL_NATIVE_STAGE same geometry organ rig and optics complete','CAMBIAL_NATIVE_STAGE reconstructed geometry and original organ rig and optics complete')
 emit("author_rare_tree.py",s)
 need(set(src)==set(NAMES),"complete exact source stage closure")
 m={"schema":"anuxeve.ginkgo.rooted-reconstruction-v3.native-source-stage","stock_source_sha256":STOCK["ginkgo"],"candidate_source_sha256":CANDIDATE_SHA,
 "actual_source_adult_gate_sha256":"856e2edfc74fcde780650de17bcbbe2f2ffb9724a73d0465fa2450dd5ba5e443","actual_source_lifecycle_gate_sha256":"e5b16c7e8995ecba83bd2da6f15a284a2e74a819e3f40e5e082384e8079f2009",
 "previous_metric_bark_sources":BARK_PIN,"files":src,"scope":"Fresh reconstruction native author source only, no native invocation or acceptance."}
 p=out/"source-stage-manifest.json";p.write_text(json.dumps(m,sort_keys=True,indent=2)+"\n");print(sha(p))
def main():
 p=argparse.ArgumentParser();p.add_argument("--stock",type=Path,required=True);p.add_argument("--root",type=Path,required=True);p.add_argument("--out",type=Path,required=True);a=p.parse_args()
 make(a.stock,a.root,a.out)
if __name__=="__main__":main()
