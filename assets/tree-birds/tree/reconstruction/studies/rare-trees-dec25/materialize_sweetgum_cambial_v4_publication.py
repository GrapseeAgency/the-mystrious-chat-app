#!/usr/bin/env python3
"""Materialize one exact Sweetgum Cambial Crown V4 portable publication bundle.

No native Blender, no network or Git, no original/clean source changes. All inputs
must be the independently verified actual master/receipt bytes. Only six raw
parts plus safe receipts and the exact manifest are written into a fresh folder.
"""
import argparse,hashlib,json,stat
from pathlib import Path
MANIFEST=(3313,"e624b14db6ef71189d76f19f3896477862a3f0490de39b88a9070b1503756bc8")
ROOT=Path("/workspace/shared/rare-trees-dec25")
NAME="American-Sweetgum-Cambial-Crown-v4.blend"
SOURCE_DIR=ROOT/"american-sweetgum-v4-cambial-clean"
ORIGINAL_DIR=ROOT/"american-sweetgum-v4-native-author-20261225-cambial"
AUTHOR_STATE=ROOT/"american-sweetgum-v4-native-state-20261225-cambial"
REOPEN_OUT=ROOT/"american-sweetgum-v4-native-reopen-20261225-cambial"
REOPEN_STATE=ROOT/"american-sweetgum-v4-native-reopen-state-20261225-cambial"
SOURCE_MANIFEST=ROOT/"american-sweetgum-v4-cambial-crown/source-manifest.json"
SOURCE_MANIFEST_SHA="c0b080f1e27f3cd13c918ee83d364c0c0ef6d1ff0257d2155270210d615f3555"
RAW=(34353271,"734d8b43a5375919cd1ecb705d56e6cf2bfa16e450b057e964e16495e7635f04")
CLEAN=(34353187,"ee4547f1bf104ca9c6613f79e2ad62ade1256e322875e9013457152b1835481b")
RECEIPTS={
 "Rare-Cambial-V4-Portable-Metadata-Receipt.json":SOURCE_DIR/"Rare-Cambial-V4-Portable-Metadata-Receipt.json",
 "Original-Author.json":ORIGINAL_DIR/"American-Sweetgum-Cambial-Crown-v4.author.json",
 "Original-Guard-Author.json":AUTHOR_STATE/"Rare-Tree-Guard-Receipt.json",
 "Original-Native-Lifecycle-Readback.json":REOPEN_OUT/"Native-Lifecycle-Readback.json",
 "Original-Guard-Reopen.json":REOPEN_STATE/"Rare-Tree-Guard-Receipt.json"}
PART_BYTES=6291456
def need(x,m):
 if not x:raise RuntimeError(m)
def dig(b):return hashlib.sha256(b).hexdigest()
def rec(b):return {"bytes":len(b),"sha256":dig(b)}
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+bytes([0])+b).hexdigest()
def exact(p,sz,h):
 need(p.is_file() and not p.is_symlink() and stat.S_ISREG(p.stat().st_mode) and p.stat().st_size==sz,"exact real file and byte count: "+p.name)
 b=p.read_bytes();need(dig(b)==h,"exact input SHA: "+p.name);return b
def write(p,b):
 with p.open("xb") as f:f.write(b)
 p.chmod(0o600);need(p.read_bytes()==b,"actual new file readback: "+p.name)
def public_receipt(b):
 need(all(x not in b for x in (b"/workspace/",b"/home/",b"/tmp/",b"/root/",b"/mnt/",b"/Users/",b"file://",b"\\\\Users\\\\",b"\\\\home\\\\")),"host path in JSON receipt; stop")
 return json.loads(b)
def inspect(manifest):
 mbytes=exact(manifest,*MANIFEST);m=json.loads(mbytes)
 need(m["file"]==NAME and m["bytes"]==CLEAN[0] and m["sha256"]==CLEAN[1] and m["published_source_manifest_sha256"]==SOURCE_MANIFEST_SHA,"true exact portable publication manifest")
 need(dig(SOURCE_MANIFEST.read_bytes())==SOURCE_MANIFEST_SHA,"actual prior published source manifest")
 raw=exact(ORIGINAL_DIR/NAME,*RAW);b=exact(SOURCE_DIR/NAME,*CLEAN)
 recfiles={}
 need({q["file"] for q in m["receipts"]}==set(RECEIPTS) and len(m["receipts"])==5,"only five safe actual source/guard/native/metadata receipts")
 for q in m["receipts"]:
  n=q["file"];d=exact(RECEIPTS[n],q["bytes"],q["sha256"]);public_receipt(d);recfiles[n]=d
 a=public_receipt(recfiles["Original-Guard-Author.json"]);r=public_receipt(recfiles["Original-Guard-Reopen.json"])
 rd=public_receipt(recfiles["Original-Native-Lifecycle-Readback.json"]);meta=public_receipt(recfiles["Rare-Cambial-V4-Portable-Metadata-Receipt.json"])
 note=public_receipt(recfiles["Original-Author.json"])
 need(a["schema"]==r["schema"]=="anuxeve.rare-tree-cambial-author-native-slot.sweetgum.v4" and a["mode"]=="author" and r["mode"]=="reopen" and a["result"]==r["result"]=="success" and
  a["outputs"][NAME]==rec(raw) and r["outputs"]["Native-Lifecycle-Readback.json"]==rec(recfiles["Original-Native-Lifecycle-Readback.json"]) and
  rd["master_sha256"]==RAW[1] and note["native_master_sha256"]==RAW[1] and rd["source_unchanged"] is True and rd["anatomy_in_editable"]["native_connected_components"]==1,"actual preserved original author and closed native reopen chain")
 need(meta["schema"]=="anuxeve.rare-trees.cambial.sweetgum.v4.lossless-ui-portability" and meta["original_compressed"]==rec(raw) and
  meta["clean_compressed"]==rec(b) and meta["non_ui_decoded_bytes_equal"] is True and meta["absolute_host_paths_remaining"]==0,"exact metadata-only portable source")
 out={};need(len(m["parts"])==6,"exact six compact source parts")
 for i,q in enumerate(m["parts"]):
  n=NAME+f".part{i+1:02d}";part=b[i*PART_BYTES:(i+1)*PART_BYTES]
  need(q["file"]==n and q["bytes"]==len(part) and q["sha256"]==dig(part) and q["git_blob_sha1"]==git(part),"exact verified raw part inventory")
  out[n]=part
 need(dig(b"".join(out.values()))==CLEAN[1] and sum(map(len,out.values()))==CLEAN[0],"full portable source rejoin")
 out.update(recfiles);out["scene-parts.manifest.json"]=mbytes
 return out
def main():
 p=argparse.ArgumentParser();p.add_argument("--manifest",type=Path,required=True);p.add_argument("--out",type=Path,required=True);p.add_argument("--mode",choices=("write","verify"),required=True)
 a=p.parse_args();parent=a.out.parent;need(parent.is_dir() and not parent.is_symlink() and a.out.name.startswith("publish-sweetgum-v4-cambial"),"fresh dedicated publication directory")
 d=inspect(a.manifest)
 if a.mode=="write":
  need(not a.out.exists() and not a.out.is_symlink(),"never replace publication stage");a.out.mkdir(mode=0o700)
  for n,b in d.items():write(a.out/n,b)
 else:need(a.out.is_dir() and not a.out.is_symlink(),"exact already staged publication directory")
 need({q.name for q in a.out.iterdir()}==set(d),"only exact staged safe members")
 for n,b in d.items():exact(a.out/n,len(b),dig(b))
 joined=hashlib.sha256();size=0
 for i in range(1,7):
  x=(a.out/(NAME+f".part{i:02d}")).read_bytes();joined.update(x);size+=len(x)
 need((size,joined.hexdigest())==CLEAN,"actual staged complete native source rejoin")
 need(dig((SOURCE_DIR/NAME).read_bytes())==CLEAN[1] and dig((ORIGINAL_DIR/NAME).read_bytes())==RAW[1],"both original and clean master unchanged")
 print(json.dumps({"schema":"anuxeve.rare-tree.sweetgum-cambial-v4.portable-publication-materialization","members":{n:{**rec(b),"git_blob_sha1":git(b)} for n,b in d.items()},"rejoined":{"bytes":size,"sha256":joined.hexdigest()},"scope":"Exact six native raw parts, five safe actual receipts, exact manifest. No master overwrite, native launch or Git operation."},sort_keys=True,indent=2))
if __name__=="__main__":main()
