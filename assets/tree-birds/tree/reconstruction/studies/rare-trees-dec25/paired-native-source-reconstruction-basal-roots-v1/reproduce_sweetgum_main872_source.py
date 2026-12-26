#!/usr/bin/env python3
"""Reproduce complete actual Sweetgum candidate source from immutable main
8721864... ordinary text alone. No .blend, old geometry cache, image cache,
network or Blender. The source-root is a clean checkout/readback of the
listed repository-relative paths. Fresh output only."""
import argparse,hashlib,json,os,sys,time,subprocess
from pathlib import Path
import numpy as np
IMMUTABLE_MAIN="8721864e861a9e173d32070923907d47bc84eecf"
PUBLISHED_RARE_ROOT="assets/tree-birds/tree/reconstruction/studies/rare-trees-dec25"
D="paired-native-source-reconstruction-basal-roots-v1"
STOCK="american-sweetgum-v4-cambial-crown"
INPUTS=[
 {
  "path": "paired-native-source-reconstruction-basal-roots-v1/reconstructed_cambial_geometry.py",
  "git_blob_sha1": "89eda25f5035ec4f0a4b5e94ca72b6013a93bef1",
  "bytes": 22389,
  "sha256": "f1cbf956abc7b5de86c64159af77c5259f5b1e0487bf658109695de205ee4cd8"
 },
 {
  "path": "paired-native-source-reconstruction-basal-roots-v1/reconstructed_source_cache.py",
  "git_blob_sha1": "16512a0529e0edd67d0e5d68c7d218adbf3e4a8b",
  "bytes": 10766,
  "sha256": "0ea00ed0ec3066d2689a3162b82da05c5bf5456df2ba4f25549ed2b73c310ca6"
 },
 {
  "path": "paired-native-source-reconstruction-basal-roots-v1/reconstructed_bark_assembly.py",
  "git_blob_sha1": "7b86b3fde5d91da8fcc9a4a650e62a8378018ac5",
  "bytes": 5894,
  "sha256": "310fec6aabfa97c5f3961ed61ff407bb7d1b40f20ce7a449734347901fadfff2"
 },
 {
  "path": "paired-native-source-reconstruction-basal-roots-v1/prepare_native_sweetgum_stage.py",
  "git_blob_sha1": "78520d25d2e719d286a4864e0936dbbe7d36753f",
  "bytes": 6242,
  "sha256": "4247aeaf379519eac2e86d937024f316fdb6d8c6ddc0a542d8bcee309ea447c6"
 },
 {
  "path": "paired-native-source-reconstruction-basal-roots-v1/sweetgum-reconstructed-basal-roots-v1-source-audit.json",
  "git_blob_sha1": "96e3e6f49a493e8073a29f38f98a007d7faf2030",
  "bytes": 29401,
  "sha256": "04c88419ed25c3d063aa9b8fa1b01dd0deba52bad0af1ad5c97a920a0bfcbeb9"
 },
 {
  "path": "paired-native-source-reconstruction-basal-roots-v1/sweetgum-exact-local-root-lifecycle-v1.json",
  "git_blob_sha1": "1d44fab217d39079bc5a6f0e893cc2a0a9ff1561",
  "bytes": 161211,
  "sha256": "b54e63198f4b21943db837cfee8efa762e951448f68c3281a08d4295f3073d72"
 },
 {
  "path": "american-sweetgum-v4-cambial-crown/botanical_geometry.py",
  "git_blob_sha1": "6d0736fac8f7de9aa35933ab2bd9a51dec9d2264",
  "bytes": 19121,
  "sha256": "f8a2cccd8f3057bb600c48934014ccfccf306254149ea4a5575ce2bb68e58dcf"
 },
 {
  "path": "american-sweetgum-v4-cambial-crown/botanical_nodes.py",
  "git_blob_sha1": "c213edb254713a033769022dd9b15d2e2513c4ff",
  "bytes": 8002,
  "sha256": "c96dc43a3639a5c87a79cb49212adb1eec776b8288ca36c549ee0d2e80e9d937"
 },
 {
  "path": "american-sweetgum-v4-cambial-crown/botanical_presets.py",
  "git_blob_sha1": "78b77538aaa8824af88301e45550cd62a9816a6a",
  "bytes": 5283,
  "sha256": "857d9d0ba8be609e428f0e7b53b145c8c76be55ffea6fd9bd1e078d9d45e2748"
 },
 {
  "path": "american-sweetgum-v4-cambial-crown/cambial_geometry.py",
  "git_blob_sha1": "cfa7f26811f720503c8903db9e045839a2e067be",
  "bytes": 17913,
  "sha256": "c60c94e35358a8b8d5da2cf6ee58672907bb214e302c9bd2efac711069f3ec67"
 },
 {
  "path": "american-sweetgum-v4-cambial-crown/author_rare_tree.py",
  "git_blob_sha1": "1c4b79f8790ca3e7f3edd59ec40b4310bc6c709c",
  "bytes": 27955,
  "sha256": "59ad1e8897685c020f8b39c54d7f86feae2d74509f81fd1c18c6961aa36a25d5"
 },
 {
  "path": "grounded-cambial-pair-v52-v41-source/grounded_bark.py",
  "git_blob_sha1": "ad3d156da689c22c83cb7ae2bbe8c1fe0e2dd003",
  "bytes": 9867,
  "sha256": "3165cb306535a35afc29c6e187a5b6a5f30b97caf7527ca63d391de99efdf3bc"
 },
 {
  "path": "paired-r4-curvilinear-root-source-study/paired_root_r4_curvilinear_grain.py",
  "git_blob_sha1": "9fb0b5442eb64f6f50c5261b7eb905d8887c1e37",
  "bytes": 13291,
  "sha256": "de4b8c7cfd11d447a7f191e2b49c8fab4eb7e90be580963c23e906e12b2e6191"
 },
 {
  "path": "paired-native-r7-living-stratified-bark-source-study/r7_native_bark_stratified_atlas_v2.py",
  "git_blob_sha1": "927c12ec0f42fc7b2450499ea5e05c7ecb849e96",
  "bytes": 14258,
  "sha256": "2ba468821ccd4c138297e653c7eb8951b6c7800241ae7b0b44f8cd9f166e5227"
 },
 {
  "path": "paired-native-source-reconstruction-basal-roots-v1/sweetgum-native-source-stage-manifest.json",
  "git_blob_sha1": "43868e275bc6af463e471a5a545c6577228d6278",
  "bytes": 3128,
  "sha256": "90be7489da8dcb5c5b2dd5763491ea86b28f24059553744da936e503ddde91bb"
 },
 {
  "path": "paired-native-source-reconstruction-basal-roots-v1/sweetgum-Reconstructed-Cambial-Source-Cache-Manifest.json",
  "git_blob_sha1": "35840db75c90297ac8d3ff19a77d90a0971856f7",
  "bytes": 5008,
  "sha256": "6fd14674c54216f47101f4df4838010f16abbfa81db5b733e71275784d241ceb"
 },
 {
  "path": "paired-native-source-reconstruction-basal-roots-v1/sweetgum-Reconstructed-Living-Bark-Source-Manifest.json",
  "git_blob_sha1": "cb6f0aa3ab60d4e45337e6a267793d02b7b298ac",
  "bytes": 16503,
  "sha256": "608278db77b4e19b77473f2577f994232822e31ecf044a4c2229ae3256fa7240"
 }
]
EXPECTED_STAGES={
 "stage/source-stage-manifest.json":("90be7489da8dcb5c5b2dd5763491ea86b28f24059553744da936e503ddde91bb","sweetgum-native-source-stage-manifest.json"),
 "geometry/Reconstructed-Cambial-Source-Cache.json":("6fd14674c54216f47101f4df4838010f16abbfa81db5b733e71275784d241ceb","sweetgum-Reconstructed-Cambial-Source-Cache-Manifest.json"),
 "bark/Reconstructed-Living-Bark-Source.json":("608278db77b4e19b77473f2577f994232822e31ecf044a4c2229ae3256fa7240","sweetgum-Reconstructed-Living-Bark-Source-Manifest.json")}
def need(x,m):
 if not x:raise RuntimeError(m)
def sha_data(b):return hashlib.sha256(b).hexdigest()
def sha_file(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def git_blob(b):return hashlib.sha1(("blob %d\0"%len(b)).encode()+b).hexdigest()
def verify_sources(root):
 for x in INPUTS:
  p=root/x["path"];need(p.is_file() and not p.is_symlink(),"first missing immutable source: "+x["path"])
  b=p.read_bytes();need(len(b)==x["bytes"] and sha_data(b)==x["sha256"] and git_blob(b)==x["git_blob_sha1"],"first changed immutable source: "+x["path"])
  b.decode("utf-8")
def verify_manifest(out,source,rel):
 h,expected_name=EXPECTED_STAGES[rel];p=out/rel;expected=source/D/expected_name
 need(p.is_file() and sha_file(p)==h and p.read_bytes()==expected.read_bytes(),"first independent regenerated manifest mismatch: "+rel)
 j=json.loads(p.read_bytes());members=j.get("members",j.get("files"))
 need(members is not None and set(x.name for x in p.parent.iterdir())==set(members)|{p.name},"complete reproduced directory payload: "+rel)
 for name,rec in members.items():
  dst=p.parent/name;need(dst.is_file() and not dst.is_symlink() and dst.stat().st_size==rec["bytes"] and sha_file(dst)==rec["sha256"],"first independently regenerated payload mismatch: "+rel+"/"+name)
 return {"relative_manifest":rel,"sha256":h,"members":len(members),"member_bytes":sum(q["bytes"] for q in members.values()),"byte_exact_published_manifest":True,"all_payload_members_exact":True}
def main():
 p=argparse.ArgumentParser();p.add_argument("--source-root",type=Path,required=True);p.add_argument("--out",type=Path,required=True);a=p.parse_args()
 root=a.source_root.resolve(strict=True);out=a.out.resolve()
 need(root.is_dir() and not a.source_root.is_symlink() and not out.exists() and out.parent.is_dir() and root not in out.parents and out not in root.parents,"fresh disjoint output and real original text source")
 verify_sources(root);out.mkdir(mode=0o700)
 env=dict(os.environ,PYTHONDONTWRITEBYTECODE="1",OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1")
 def run(script,args):
  t=time.monotonic();subprocess.run([sys.executable,"-B",str(script),*map(str,args)],env=env,check=True);return round(time.monotonic()-t,3)
 timings={}
 timings["source_stage_s"]=run(root/D/"prepare_native_sweetgum_stage.py",["--stock",root/STOCK,"--root",root,"--out",out/"stage"])
 proof=[verify_manifest(out,root,"stage/source-stage-manifest.json")]
 timings["source_geometry_s"]=run(root/D/"reconstructed_source_cache.py",["--species","sweetgum","--stock",root/STOCK,"--cache",out/"geometry","--mode","write"])
 proof.append(verify_manifest(out,root,"geometry/Reconstructed-Cambial-Source-Cache.json"))
 timings["source_bark_s"]=run(out/"stage"/"reconstructed_bark_assembly.py",["--species","sweetgum","--cache",out/"geometry","--cache-manifest-sha",EXPECTED_STAGES["geometry/Reconstructed-Cambial-Source-Cache.json"][0],"--out",out/"bark"])
 proof.append(verify_manifest(out,root,"bark/Reconstructed-Living-Bark-Source.json"));verify_sources(root)
 j={"immutable_github_main":IMMUTABLE_MAIN,"repository_rare_root":PUBLISHED_RARE_ROOT,"source_input_count":len(INPUTS),"source_input_total_bytes":sum(q["bytes"] for q in INPUTS),
    "manifest_and_payload_readbacks":proof,"regeneration_wall_times":timings,"python_version":sys.version.split()[0],"numpy_version":np.__version__,
    "fresh_output":True,"preexisting_geometry_cache_used":False,"preexisting_bark_cache_used":False,"native_blender_launched":False,
    "scope":"Source-only independent full regeneration from exact 17 ordinary UTF-8 GitHub files. Native/optical acceptance and historical R10C/R11 binary restoration are not proved."}
 dest=out/"reproduction-receipt.json";dest.write_text(json.dumps(j,sort_keys=True,indent=2)+"\n")
 print(json.dumps({"actual_reproduction_receipt_sha256":sha_file(dest),"all_three_manifests_equal":True,"all_payloads_equal":True},sort_keys=True),flush=True)
if __name__=="__main__":main()
