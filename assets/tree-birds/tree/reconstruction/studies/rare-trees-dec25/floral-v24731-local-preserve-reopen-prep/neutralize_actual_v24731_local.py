"""Future root LOCAL ONLY exact V24731 actual guarded native source neutralization.
Requires future observed native original/author receipt/guard receipt SHA.
No native Blender process, original edits, splitting, upload or remote claim.
Only the single verified factory UI FileSelectParams.dir string cleared.
"""
import argparse,hashlib,json,re,struct,math
from pathlib import Path
import zstandard as z
from v24731_actual_custody import ROOT,NAMES,MODEL,AUTHOR_GUARD_SHA,need,sha as digest,actual_author,known_factory_value,actual_neutral,independent_stream_compare
def sha_bytes(b):return hashlib.sha256(b).hexdigest()
def raw(p):
 with p.open('rb') as f:
  with z.ZstdDecompressor().stream_reader(f) as r:
   chunks=[];total=0
   while True:
    b=r.read(1024*1024)
    if not b:break
    total+=len(b);need(total<=256*1024**2,"unexpected large decompressed Blender file");chunks.append(b)
 return b''.join(chunks)

p=argparse.ArgumentParser()
p.add_argument('--species',choices=sorted(NAMES),required=True)
for v in ('input','sha256','author-receipt-sha256','author-guard-receipt-sha256','output-dir'):p.add_argument('--'+v,required=True)
a=p.parse_args();src=Path(a.input);out=Path(a.output_dir)
original,r,g=actual_author(a.species,a.sha256,a.author_receipt_sha256,a.author_guard_receipt_sha256)
need(src.is_absolute()and not src.is_symlink()and src.resolve(strict=True)==original.resolve(strict=True)and src.name==NAMES[a.species],'exact actual author input mismatch')
need(out.is_absolute()and not out.is_symlink()and out.resolve()==(ROOT/a.species/'native-v24731-living-cambium-owner-clean').resolve()and out.parent.is_dir()and not out.exists(),'fresh exact local neutral output directory')
before=raw(src);need(before[:12]==b'BLENDER-v403',"unsupported Blender header/layout")
expected=known_factory_value(a.species)
need(before.count(b'/workspace/')==1 and before.count(expected)==1,"expected exactly one known private factory browsing directory")
need(not any(x in before for x in (b'/home/',b'/tmp/',b'/root/',b'/mnt/',b'/var/',b'file://')),"unexpected second path-like value")
hit_offset=before.index(expected)
# Strict parse Blender 64-bit little-endian BHeads and its own SDNA.
pos=12;hit=None;dna=None;end_ok=False
while pos+24<=len(before):
 code,ln,old,s,n=struct.unpack_from('<4siQii',before,pos);x=pos+24;y=x+ln
 need(ln>=0 and y<=len(before),"invalid BHead size")
 if x<=hit_offset<y:hit=(code,ln,s,n,x,hit_offset-x)
 if code==b'DNA1':need(dna is None,"duplicate SDNA");dna=before[x:y]
 if code==b'ENDB':end_ok=(y==len(before));break
 pos=y
need(hit and dna and end_ok,"missing Blender BHead or SDNA")
def align4(n):return (n+3)&~3
def strings(ptr,tag):
 need(dna[ptr:ptr+4]==tag,"invalid SDNA "+repr(tag));k=struct.unpack_from('<i',dna,ptr+4)[0];ptr+=8;v=[]
 for _ in range(k):
  end=dna.index(b'\0',ptr);v.append(dna[ptr:end].decode('ascii','strict'));ptr=end+1
 return v,align4(ptr)
need(dna[:4]==b'SDNA',"bad SDNA header")
names,ptr=strings(4,b'NAME');types,ptr=strings(ptr,b'TYPE')
need(dna[ptr:ptr+4]==b'TLEN',"bad TLEN");ptr+=4;lens=struct.unpack_from('<'+'H'*len(types),dna,ptr);ptr=align4(ptr+2*len(types))
need(dna[ptr:ptr+4]==b'STRC',"bad STRC");tot=struct.unpack_from('<i',dna,ptr+4)[0];ptr+=8;defs=[]
for _ in range(tot):
 typ,nf=struct.unpack_from('<HH',dna,ptr);ptr+=4;fields=[]
 for __ in range(nf):
  ti,ni=struct.unpack_from('<HH',dna,ptr);ptr+=4;fields.append((ti,ni))
 defs.append((typ,fields))
code,ln,k,n,start,rel=hit;typ,fields=defs[k];need(code==b'DATA' and n==1 and ln==lens[typ] and types[typ]=='FileSelectParams',"path not in exact FileSelectParams metadata")
current=0;field=None
for ti,ni in fields:
 name=names[ni];count=math.prod(int(x) for x in re.findall(r'\[(\d+)\]',name));size=(8 if '*' in name else lens[ti])*count
 if current<=rel<current+size:field=(types[ti],name,current,size)
 current+=size
need(current==lens[typ] and field==('char','dir[1090]',96,1090) and rel==96,"path not at FileSelectParams.dir field start")
field_raw=before[hit_offset:hit_offset+1090]
need(field_raw[:len(expected)]==expected and not any(field_raw[len(expected):]),"factory field has nonzero additional content or noncanonical string")
after=before[:hit_offset]+b'\0'*len(expected)+before[hit_offset+len(expected):]
need(len(after)==len(before) and after[:hit_offset]==before[:hit_offset] and after[hit_offset+len(expected):]==before[hit_offset+len(expected):],"raw data changed outside exact metadata field value")
need(not any(x in after for x in (b'/workspace/',b'/home/',b'/tmp/',b'/root/',b'/mnt/',b'/var/',b'file://')),"private path remains")
out.mkdir(mode=0o700);target=out/src.name
# Stock Blender 4.3.2 accepts Zstandard-compressed .blend streams. Native reopen is a separate step.
c=z.ZstdCompressor(level=5,write_content_size=True,write_checksum=True)
with target.open('xb') as f:f.write(c.compress(after))
back=raw(target);need(back==after,"derivative raw readback mismatch")
need(digest(src)==a.sha256,"original changed")

rec={"species":a.species,"operation":"One verified UI factory-browse FileSelectParams.dir value neutralized, no native model edits","source_file":src.name,
 "source_bytes":src.stat().st_size,"source_sha256":a.sha256,"source_raw_bytes":len(before),"source_raw_sha256":sha_bytes(before),
 "derivative_file":target.name,"derivative_bytes":target.stat().st_size,"derivative_sha256":digest(target),"derivative_raw_bytes":len(back),"derivative_raw_sha256":sha_bytes(back),
 "sdna_structure":"FileSelectParams","sdna_field":"char dir[1090]","field_offset":rel,"field_size":1090,"absolute_raw_offset":hit_offset,"cleared_value_bytes":len(expected),
 "raw_equal_outside_exact_value":True,"original_retained":True,"private_path_scan_clear":True,"native_reopen_pending":True,
 "scope":"Byte-level UI-neutral LOCAL master copy, no native rebuild, render, transfer, remote readback or app integration.","local_only":True,"remote_readback_verified":False,
 "original_author_receipt_sha256":a.author_receipt_sha256,"original_author_guard_receipt_sha256":a.author_guard_receipt_sha256,"native_source_guard_sha256":AUTHOR_GUARD_SHA,
 "accepted_actual_apical_ledger_sha256":r["v242_apical_node_ledger_sha256"],"actual_corrected_source_support_sample_count":r["v244_native_corrected_source_support_samples"],"accepted_actual_v245_branch_ledger_sha256":r["v245_branch_node_ledger_sha256"],"actual_v245_branch_support_sample_count":r["v245_native_branch_support_track_samples"],"actual_v245_native_f180_future_buds":r["v245_f180_visible_future_buds"],"actual_v246_exact_cambial_union_patch_sha256":r["v246_exact_cambial_union_patch_sha256"],"actual_v246_mixed_seam_source_count":r["v246_actual_optimized_mixed_source_seam_count"],"actual_v246_growing_bud_support_actor_count":r["v246_actual_dynamic_bud_support_count"],"actual_v246_early_pose_overlay_count":r["v246_actual_early_pose_overlay_count"],"actual_v24731_body_contract_sha256":r["v24731_actual_full_native_body_float32_proof"]["actual_same_bundled_source_contract_sha256"],"actual_v24731_full_float32_body_key_count":56,"actual_v24731_exact_owner_motion_ledger_sha256":r["v24731_actual_native_original_owner_source_ledger_sha256"],"actual_v24731_native_owner_group_count":r["v24731_actual_native_owner_group_count"],"actual_v24731_extra_pose_count":r["v24731_new_early_pose_overlay_count"],"original_author_guard_passed":True}
recpath=out/'metadata-neutralization-receipt.json'
with recpath.open('x')as f:f.write(json.dumps(rec,indent=2)+'\n')
# Independent decoded equality on the actual local original/neutral files.
# No private UI path or raw native bytes are emitted. Future native reopen
# guard repeats the same exact custody and decoded-byte comparison.
original,m=actual_neutral(a.species,a.sha256,a.author_receipt_sha256,a.author_guard_receipt_sha256,target,rec['derivative_sha256'],digest(recpath))
proof=independent_stream_compare(a.species,original,target,m)
print("SEALED_NEUTRAL_METADATA_SOURCE",json.dumps(rec))
print("LOCAL_INDEPENDENT_DECODE_EQUALITY",json.dumps(proof))
