"""Root local-only exact new V248 source UI-neutralization, if needed.
Accept only actual exact prior full source and newly guarded author. Clear
one known factory UI FileSelectParams.dir value ONLY, or preserve genuinely
already-neutral file byte-for-byte. No other path or source data edits.
No native process, upload, splitting or remote storage.
"""
import argparse,hashlib,json,re,struct,math,shutil
from pathlib import Path
import zstandard as z
from v248_actual_local_custody import ROOT,NEW,NEW_NAME,PATHLIKE,MAX_RAW,AUTHOR_GUARD_SHA,need,sha,actual_author,actual_neutral,independent_stream_compare,factory_value
def raw(p):
 with p.open('rb')as h,z.ZstdDecompressor().stream_reader(h)as f:
  buf=[];n=0
  while True:
   b=f.read(1024*1024)
   if not b:break
   n+=len(b);need(n<=MAX_RAW,'actual raw cap crossed');buf.append(b)
 return b''.join(buf)
def digest(b):return hashlib.sha256(b).hexdigest()
def locate(data,expected):
 # Exact original reviewed BHead/SDNA structure layout; not broad string
 # substitution, only unambiguous source UI metadata field start.
 hit_offset=data.index(expected);pos=12;hit=None;dna=None;end_ok=False
 while pos+24<=len(data):
  code,ln,old,s,n=struct.unpack_from('<4siQii',data,pos);x=pos+24;y=x+ln
  need(ln>=0 and y<=len(data),'invalid BHead size')
  if x<=hit_offset<y:hit=(code,ln,s,n,x,hit_offset-x)
  if code==b'DNA1':need(dna is None,'duplicate SDNA');dna=data[x:y]
  if code==b'ENDB':end_ok=(y==len(data));break
  pos=y
 need(hit and dna and end_ok,'missing BHead or SDNA')
 def align4(n):return (n+3)&~3
 def strings(ptr,tag):
  need(dna[ptr:ptr+4]==tag,'invalid SDNA tag');k=struct.unpack_from('<i',dna,ptr+4)[0];ptr+=8;v=[]
  for _ in range(k):
   end=dna.index(b'\0',ptr);v.append(dna[ptr:end].decode('ascii','strict'));ptr=end+1
  return v,align4(ptr)
 need(dna[:4]==b'SDNA','bad SDNA header');names,ptr=strings(4,b'NAME');types,ptr=strings(ptr,b'TYPE')
 need(dna[ptr:ptr+4]==b'TLEN','bad TLEN');ptr+=4;lens=struct.unpack_from('<'+'H'*len(types),dna,ptr);ptr=align4(ptr+2*len(types))
 need(dna[ptr:ptr+4]==b'STRC','bad STRC');tot=struct.unpack_from('<i',dna,ptr+4)[0];ptr+=8;defs=[]
 for _ in range(tot):
  typ,nf=struct.unpack_from('<HH',dna,ptr);ptr+=4;fields=[]
  for __ in range(nf):
   ti,ni=struct.unpack_from('<HH',dna,ptr);ptr+=4;fields.append((ti,ni))
  defs.append((typ,fields))
 code,ln,k,n,start,rel=hit;typ,fields=defs[k];need(code==b'DATA'and n==1 and ln==lens[typ]and types[typ]=='FileSelectParams','actual path not exact FileSelectParams metadata')
 current=0;field=None
 for ti,ni in fields:
  name=names[ni];count=math.prod(int(x)for x in re.findall(r'\[(\d+)\]',name));size=(8 if '*'in name else lens[ti])*count
  if current<=rel<current+size:field=(types[ti],name,current,size)
  current+=size
 need(current==lens[typ]and field==('char','dir[1090]',96,1090)and rel==96,'actual path not exactly known UI field start')
 val=data[hit_offset:hit_offset+1090];need(val[:len(expected)]==expected and not any(val[len(expected):]),'factory UI field has additional unexpected data')
 return hit_offset
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--species',choices=sorted(NEW_NAME),required=True)
for v in ('input','sha256','author-receipt-sha256','author-guard-sha256','prior-master-sha256','prior-stock-sha256','prior-guard-sha256','output-dir'):p.add_argument('--'+v,required=True)
a=p.parse_args();slug=a.species;src=Path(a.input).absolute();out=Path(a.output_dir).absolute()
original,r,g=actual_author(slug,a.sha256,a.author_receipt_sha256,a.author_guard_sha256,a.prior_master_sha256,a.prior_stock_sha256,a.prior_guard_sha256)
need(src==original and out==ROOT/slug/(NEW+'-clean')and not out.exists()and out.parent.is_dir(),'exact distinct source/local fresh metadata output required')
before=raw(src);need(before[:12]==b'BLENDER-v403','actual Blender raw source format')
expected=factory_value(slug)
if not any(x in before for x in PATHLIKE):
 kind='Already neutral actual source, exact byte-identical local derivative';after=before;off=None;n=0
else:
 need(before.count(b'/workspace/')==1 and before.count(expected)==1 and not any(x in before for x in PATHLIKE[1:]),'actual distinct native source contains unexpected private path, hold without edits or transfer')
 off=locate(before,expected);n=len(expected);after=before[:off]+b'\0'*n+before[off+n:]
 need(len(before)==len(after)and before[:off]==after[:off]and before[off+n:]==after[off+n:]and not any(x in after for x in PATHLIKE),'actual raw source outside exact UI value changed or unexpected private path remains')
 kind='Only exact known factory UI FileSelectParams.dir neutralized'
out.mkdir(mode=0o700);target=out/src.name
if n:
 with target.open('xb')as f:f.write(z.ZstdCompressor(level=5,write_content_size=True,write_checksum=True).compress(after))
else:
 with src.open('rb')as f,target.open('xb')as w:shutil.copyfileobj(f,w,1024*1024)
back=raw(target);need(back==after and sha(src)==a.sha256,'actual local derivative decoded source differs or original changed')
record=dict(species=slug,operation=kind,source_file=src.name,source_bytes=src.stat().st_size,source_sha256=a.sha256,source_raw_bytes=len(before),source_raw_sha256=digest(before),derivative_file=target.name,derivative_bytes=target.stat().st_size,derivative_sha256=sha(target),derivative_raw_bytes=len(back),derivative_raw_sha256=digest(back),sdna_structure='FileSelectParams'if n else None,sdna_field='char dir[1090]'if n else None,field_offset=96 if n else None,field_size=1090 if n else None,absolute_raw_offset=off,cleared_value_bytes=n,raw_equal_outside_exact_value=True,original_retained=True,private_path_scan_clear=True,native_reopen_pending=True,scope='LOCAL ONLY exact decoded native metadata preparation. No geometry edits, save, transfer, remote readback or app claim.',local_only=True,remote_readback_verified=False,original_author_receipt_sha256=a.author_receipt_sha256,original_author_guard_receipt_sha256=a.author_guard_sha256,native_source_guard_sha256=AUTHOR_GUARD_SHA,actual_prior_verified_master_sha256=a.prior_master_sha256,actual_prior_stock_sha256=a.prior_stock_sha256,actual_prior_stock_guard_sha256=a.prior_guard_sha256,actual_new_rooted_grass_shape_key_hashes=r['actual_v248_new_rooted_grass_source']['actual_native_source_shape_float32_byte_hashes'])
rec=out/'metadata-neutralization-receipt.json';rec.write_text(json.dumps(record,indent=2)+'\n')
orig,m=actual_neutral(slug,a.sha256,a.author_receipt_sha256,a.author_guard_sha256,a.prior_master_sha256,a.prior_stock_sha256,a.prior_guard_sha256,target,record['derivative_sha256'],sha(rec));independent=independent_stream_compare(slug,orig,target,m)
print('SEALED_NEUTRAL_METADATA_SOURCE '+json.dumps(record));print('LOCAL_INDEPENDENT_DECODE_EQUALITY '+json.dumps(independent))
