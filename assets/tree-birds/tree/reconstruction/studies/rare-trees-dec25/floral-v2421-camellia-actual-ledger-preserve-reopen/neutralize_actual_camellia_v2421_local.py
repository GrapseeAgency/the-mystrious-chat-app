"""Exact local-only metadata-neutral derivative of actual Cam V2421 prior failed
post-author guard output. Preserves original and complete prior failure. Actual
native authored Text ledger was independently extracted read-only and differs
from prior pure digest only by observed IEEE double machine roundoff; no
guarded author success is fabricated, no author or native reopen launched.
Never transfers, splits or uploads an opaque source master.
"""
import argparse,hashlib,json,re,struct,math,ast
from pathlib import Path
import zstandard as z
p=argparse.ArgumentParser();p.add_argument("--input",required=True);p.add_argument("--sha256",required=True);p.add_argument("--output-dir",required=True)
a=p.parse_args();src=Path(a.input);out=Path(a.output_dir)
NAME={"Camellia-Japonica-Winter-Rose-v2.4.2.1-Apical-Emergence.blend":"camellia-japonica"}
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
BASE=Path(__file__).resolve().parent;R=BASE.parent/'camellia-japonica';G=BASE.parent/'floral-v2421-apical-native-guard-ledger/guard_native_v2421.py';P=BASE.parent/'floral-v2421-camellia-native-ledger-readonly/actual-apical-native-ledger-comparison'
SOURCE='5b86ec4b292e51ab7af7f14e534107f0698183d7e742a1d3a19a514dc5d73359';AUTHOR='3d4f590d7d457f9abf964396e6b2da9fe02e1f040fa98cf0735c91c0764b98c0';NATIVE_LEDGER='1575df2749e958bf2dc84999c90d06befe2e32177224c036b4d8c063f4721644';PURE_LEDGER='2bd4857a528eb30819c54c6033de387b42cb5a2078d6bd1a089dfd4cca6ca978';LEDGER_PROOF='a88447a0125bd8c39c0df6ec189794ff2fa47b0940e83251b76e5b696187f68a';FAILED='b1b56a7a594aa10d50c823f9a154cc04a1bb10bf345dc1b016fb20820408673b';SOURCE_GUARD='aa925be1baa4b37fabf467052133d93131bb498866e80a567ea15905be8ea3e7'
need(src.is_file() and not src.is_symlink() and src.name in NAME and digest(src)==a.sha256==SOURCE and src.stat().st_size==30384557,"actual sealed native source pin differs")
need(src.resolve()==(R/'native-v2421-apical-author'/src.name).resolve() and out.resolve()==(R/'native-v2421-apical-clean').resolve() and src.is_absolute() and out.is_absolute(),'exact original and fresh local neutral paths only')
need(digest(G)==SOURCE_GUARD,'previous exact failed native source guard changed')
g_ast=ast.parse(G.read_text());matches=[ast.literal_eval(x.value) for x in g_ast.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='PINS' for t in x.targets)]
need(len(matches)==1,'exact previous native source pins missing')
for n,h in matches[0].items():
 q=G.parent/n;need(q.is_file() and not q.is_symlink() and digest(q)==h,'original exact source closure changed')
rp=src.parent/'native-source-receipt.json';failed=BASE/'failed-author-postcondition-actual-local-evidence.json';proof=P/'actual-native-apical-ledger-comparison.json';ledger=P/'actual-native-apical-ledger-canonical.json'
need(rp.is_file() and rp.stat().st_size==6058 and digest(rp)==AUTHOR and failed.stat().st_size==2034 and digest(failed)==FAILED and proof.stat().st_size==3665 and digest(proof)==LEDGER_PROOF and ledger.stat().st_size==55295 and digest(ledger)==NATIVE_LEDGER,'actual local author/failure/native Text ledger data identity mismatch')
r=json.loads(rp.read_bytes());f=json.loads(failed.read_bytes());v=json.loads(proof.read_bytes());e=v['discrete_and_numeric_values']
need(f['reported_original_supervisor_exit_code']==1 and not f['original_author_guard_success_receipt_exists'] and f['no_retry'] and f['source_master_sha256']==SOURCE and f['source_author_receipt_sha256']==AUTHOR and f['original_author_guard_sha256']==SOURCE_GUARD and f['read_only_ledger_comparison_sha256']==LEDGER_PROOF and not f['remote_readback_verified'],'prior actual refused postcondition must remain recorded')
need(v['source_master_sha256']==SOURCE and v['source_author_receipt_sha256']==AUTHOR and v['actual_native_ledger_canonical_sha256']==NATIVE_LEDGER and v['pure_exact_previous_native_ledger_expected_sha256']==PURE_LEDGER and v['actual_source_node_count']==44 and v['actual_omitted_nodes']==3 and v['actual_legacy_site_count']==18 and e==dict(float_count=1650,float_values_with_nonzero_difference=43,maximum_absolute_float_difference=2.220446049250313e-16,exact_discrete_scalar_count=1599,changed_discrete_values=0) and v['original_untouched'] and not v['native_launch'],'actual complete semantic source and tiny float drift proof mismatch')
need(r['file']==src.name and r['size_bytes']==src.stat().st_size and r['sha256']==SOURCE and r['v242_apical_node_ledger_sha256']==NATIVE_LEDGER and r['v242_legacy_main_leader_display_count']==18 and r['v242_apical_plan_count']==47 and r['v242_source_actual_control_face_plan_count']==44 and r['v242_omitted_collar_plan_count']==3 and r['v242_native_support_object_count']==r['v242_native_attached_leaf_object_count']==r['v242_native_fallen_leaf_object_count']==44 and r['v241_actual_surface_seat_source'] and r['v241_native_surface_support_count']==6 and r['v24_native_juvenile_wood_count']==6 and r['v24_native_individual_attached_leaf_count']==r['v24_native_individual_fallen_leaf_count']==56 and r['v24_same_adult_crown_and_root_source'] and r['connected_cambial_skin']['connected_components']==1 and r['connected_cambial_skin']['boundary_edges']==0 and r['nonroot_axes_site_and_clock_exact'],'actual native authored source receipt/geometry counts differ')
log=R/'native-v2421-apical-author-state/native-bounded-private.log'
need(log.is_file() and log.stat().st_size==f['private_bounded_log_bytes'] and digest(log)==f['private_bounded_log_sha256'] and not (src.parent/'guard-receipt.json').exists(),'previous failed post-author local evidence changed')
need(out.parent.is_dir() and not out.exists(),"fresh derivative directory required")
before=raw(src);need(len(before)==118866573 and before[:12]==b'BLENDER-v403',"unsupported Blender header/layout")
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
rec={"species":NAME[src.name],"operation":"Strict one known UI FileSelectParams.dir value neutralized on exact local existing author output. No native geometry edits or prior guard acceptance.","source_file":src.name,
 "source_bytes":src.stat().st_size,"source_sha256":a.sha256,"source_raw_bytes":len(before),"source_raw_sha256":sha_bytes(before),
 "derivative_file":target.name,"derivative_bytes":target.stat().st_size,"derivative_sha256":digest(target),"derivative_raw_bytes":len(back),"derivative_raw_sha256":sha_bytes(back),
 "sdna_structure":"FileSelectParams","sdna_field":"char dir[1090]","field_offset":rel,"field_size":1090,"absolute_raw_offset":hit_offset,"cleared_value_bytes":len(expected),
 "raw_equal_outside_exact_value":True,"original_retained":True,"private_path_scan_clear":True,"native_reopen_pending":True,"scope":"LOCAL ONLY native authored bytes, previous author postcondition failed (supervisor exit1) and remains recorded. No native rebuild, stock reopen, remote readback, upload or guarded author success.","local_only":True,"remote_readback_verified":False,"original_author_receipt_sha256":digest(rp),"prior_failed_author_evidence_sha256":digest(failed),"actual_native_ledger_canonical_sha256":NATIVE_LEDGER,"prior_pure_exact_ledger_sha256":PURE_LEDGER,"actual_native_ledger_comparison_sha256":digest(proof),"native_source_guard_sha256":digest(G),"prior_author_guard_success":False}
(out/'metadata-neutralization-receipt.json').write_text(json.dumps(rec,indent=2)+'\n')
print("SEALED_NEUTRAL_METADATA_SOURCE",json.dumps(rec))
