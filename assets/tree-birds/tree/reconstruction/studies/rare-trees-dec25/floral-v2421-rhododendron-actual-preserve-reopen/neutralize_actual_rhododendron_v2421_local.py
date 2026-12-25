"""Prepare LOCAL ONLY metadata-neutral copy of the exact Rhododendron V2.4.2.1 authored native source. No wrapping, splitting, uploading, or remote claim.
Never runs Blender or edits the original; only the single verified FileSelectParams.dir
field value (a UI file-browser directory) may be zeroed. No geometry or animation changes.
"""
import argparse,hashlib,json,re,struct,math,ast
from pathlib import Path
import zstandard as z
p=argparse.ArgumentParser();p.add_argument("--input",required=True);p.add_argument("--sha256",required=True);p.add_argument("--output-dir",required=True)
a=p.parse_args();src=Path(a.input);out=Path(a.output_dir)
NAME={"Rhododendron-Arboreum-Crimson-Corymb-v2.4.2.1-Apical-Emergence.blend":"rhododendron-arboreum"}
def need(x,m):
 if not x:raise RuntimeError(m)
def sha_bytes(b):return hashlib.sha256(b).hexdigest()
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def raw(p):
 with p.open('rb') as f:
  with z.ZstdDecompressor().stream_reader(f) as r:
   chunks=[];total=0
   while True:
    b=r.read(1024*1024)
    if not b:break
    total+=len(b);need(total<=256*1024**2,"unexpected large decompressed Blender file");chunks.append(b)
 return b''.join(chunks)
need(src.is_file() and not src.is_symlink() and src.name in NAME and digest(src)==a.sha256,"unexpected pinned native source")
BASE=Path(__file__).resolve().parent;R=BASE.parent/'rhododendron-arboreum';ENGINE=BASE.parent/'floral-v2421-rhododendron-calibrated-author-guard';G=ENGINE/'guard_rhododendron_calibrated_author_only.py'
need(src.resolve()==(R/'native-v2421-apical-author'/src.name).resolve() and out.resolve()==(R/'native-v2421-apical-clean').resolve() and src.is_absolute() and out.is_absolute(),'exact local-only Rhododendron master and fresh local output paths required')
need(a.sha256=='40da7e43706d271e32510cc177fe34fa5824022f676e3bf3f69848bf7d39c18b' and src.stat().st_size==47895362,'actual V2421 author master differs')
need(digest(G)=='53280e263129b379a89d5cfed1466a7a8a525aad515043c015a3da5f12e9d59d','V2421 calibrated native source guard changed')
g_ast=ast.parse(G.read_text());matches=[ast.literal_eval(x.value) for x in g_ast.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='PINS' for t in x.targets)]
need(len(matches)==1,'exact source pin table missing')
for n,h in matches[0].items():
 q=ENGINE/n;need(q.is_file() and not q.is_symlink() and digest(q)==h,'exact original V2421 source pin changed')
rp=src.parent/'native-source-receipt.json';gp=src.parent/'guard-receipt.json'
need(rp.is_file() and gp.is_file() and rp.stat().st_size==6098 and gp.stat().st_size==7457 and digest(rp)=='65f75277d4ca04e990db5b5d003467fb5f2a477e45cd7d69f3bea16a51156118' and digest(gp)=='3859389de97fbd715852279e4acc3c223f15634f8536667f2319e7973d2183de','actual V2421 author/guard receipt changed')
r=json.loads(rp.read_bytes());g=json.loads(gp.read_bytes());pr=g['guard_proof'];w=pr['guard']
need(g['mode']=='author' and g['species']=='rhododendron-arboreum' and g['native_binary_sha256']=='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4' and g['source_pins']==matches[0] and g['output_files'][src.name]=={'bytes':47895362,'sha256':a.sha256} and g['output_files']['native-source-receipt.json']=={'bytes':6098,'sha256':digest(rp)},'actual native author provenance failed')
need(pr['rc']==0 and 0<pr['seconds']<240 and pr['peak_rss_kib']<2800*1024 and pr['min_host_kib']>=4608*1024 and len(w['cpus'])==2 and w['as_bytes']==6*1024**3 and w['file_bytes']==96*1024**2 and w['blocked_syscalls']==21 and w['socket_eperm_proofs']==3,'actual native author guard proof failed')
need(r['file']==src.name and r['size_bytes']==src.stat().st_size and r['sha256']==a.sha256 and r['v241_actual_surface_seat_source'] and r['v241_native_surface_support_count']==6 and r['v24_native_juvenile_wood_count']==6 and r['v24_native_individual_attached_leaf_count']==r['v24_native_individual_fallen_leaf_count']==135 and r['v24_same_adult_crown_and_root_source'] and r['connected_cambial_skin']['connected_components']==1 and r['connected_cambial_skin']['boundary_edges']==0,'actual native V2421 author source receipt failed')

# Exact actual native author accepted its separately calibrated source ledger.
need(r['v242_apical_node_ledger_sha256']=='c720abcfb011ac25169bcfa422b9ebbc33a29e6a1c8db27724ed6a1c7766abda' and g['model_expected_same_bundled_interpreter_ledger_sha256']==r['v242_apical_node_ledger_sha256'] and g['same_runtime_cam_calibrated_rhododendron_proof_sha256']=='2c5135501d433117abb5bae517d415283b8e89ba3cafe238b24332d7197bbb1c' and g['local_only'] and not g['remote_readback_verified'] and r['v242_legacy_main_leader_display_count']==18 and r['v242_apical_plan_count']==112 and r['v242_source_actual_control_face_plan_count']==100 and r['v242_omitted_collar_plan_count']==12 and r['v242_native_support_object_count']==r['v242_native_attached_leaf_object_count']==r['v242_native_fallen_leaf_object_count']==100 and r['nonroot_axes_site_and_clock_exact'],'accepted exact Rhododendron native new real leaf source ledger mismatch')
need(out.parent.is_dir() and not out.exists(),"fresh derivative directory required")
before=raw(src);need(before[:12]==b'BLENDER-v403',"unsupported Blender header/layout")
expected=(str(src.parent.parent/"native-v2421-apical-author-state"/"home")).encode()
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
rec={"species":NAME[src.name],"operation":"One verified UI factory-browse FileSelectParams.dir value neutralized, no native model edits","source_file":src.name,
 "source_bytes":src.stat().st_size,"source_sha256":a.sha256,"source_raw_bytes":len(before),"source_raw_sha256":sha_bytes(before),
 "derivative_file":target.name,"derivative_bytes":target.stat().st_size,"derivative_sha256":digest(target),"derivative_raw_bytes":len(back),"derivative_raw_sha256":sha_bytes(back),
 "sdna_structure":"FileSelectParams","sdna_field":"char dir[1090]","field_offset":rel,"field_size":1090,"absolute_raw_offset":hit_offset,"cleared_value_bytes":len(expected),
 "raw_equal_outside_exact_value":True,"original_retained":True,"private_path_scan_clear":True,"native_reopen_pending":True,"scope":"Byte-level neutral LOCAL master copy, no native rebuild, render, transfer, remote readback or app integration.","local_only":True,"remote_readback_verified":False,"original_author_receipt_sha256":digest(rp),"original_author_guard_receipt_sha256":digest(gp),"native_source_guard_sha256":digest(G),"accepted_actual_apical_ledger_sha256":r["v242_apical_node_ledger_sha256"],"calibrated_same_runtime_source_proof_sha256":g["same_runtime_cam_calibrated_rhododendron_proof_sha256"],"original_author_guard_passed":True}
(out/'metadata-neutralization-receipt.json').write_text(json.dumps(rec,indent=2)+'\n')
print("SEALED_NEUTRAL_METADATA_SOURCE",json.dumps(rec))
