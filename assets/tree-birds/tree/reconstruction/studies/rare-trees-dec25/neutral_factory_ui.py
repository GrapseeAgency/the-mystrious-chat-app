"""Patch a single confirmed non-art SDNA browser directory, retaining all other native bytes."""
from pathlib import Path
import hashlib,json,math,re,struct,sys
import zstandard as z
PIN={
 'persian-silk-tree':'02d13c95d0f6f813a97c6bd14b6430c9cc721db05db89a67b8e0660fa3688cc3',
 'cerrado-jacaranda-study':'65bf6e72a7890dab77944968bc976cb58a6c4a870f3caa1feebcf24c9f76dc5e'}
PAT=re.compile(rb'(?:/(?:workspace|home|tmp|root|Users|mnt|media|private|var|opt|etc)/|[A-Za-z]:[\\/]Users[\\/])')
def sha(a):return hashlib.sha256(a).hexdigest()
def blocks(x):
 assert x[:12]==b'BLENDER-v403'
 i=12; b=[]
 while i+24<=len(x):
  c,L,addr,d,n=struct.unpack_from('<4siQii',x,i);assert L>=0 and i+24+L<=len(x)
  b.append(dict(code=c,raw_block_offset=i,off=i+24,length=L,addr=addr,index=d,count=n))
  i+=24+L
  if c==b'ENDB':break
 assert i==len(x) and b[-1]['code']==b'ENDB';return b
def dnabytes(x,b):
 t=[v for v in b if v['code']==b'DNA1'];assert len(t)==1
 q=t[0];return bytes(x[q['off']:q['off']+q['length']])
def sdna(d):
 i=4;assert d[:4]==b'SDNA'
 def strings(tag):
  nonlocal i
  assert d[i:i+4]==tag;i+=4;n=struct.unpack_from('<I',d,i)[0];i+=4;v=[]
  for k in range(n):
   q=d.index(0,i);v.append(d[i:q].decode('ascii'));i=q+1
  i=(i+3)&~3;return v
 names=strings(b'NAME');types=strings(b'TYPE')
 assert d[i:i+4]==b'TLEN';i+=4;lens=struct.unpack_from('<'+'H'*len(types),d,i);i=(i+2*len(types)+3)&~3
 assert d[i:i+4]==b'STRC';i+=4;n=struct.unpack_from('<I',d,i)[0];i+=4;out=[]
 for k in range(n):
  t,f=struct.unpack_from('<HH',d,i);i+=4;fields={}; off=0
  for q in range(f):
   a,b=struct.unpack_from('<HH',d,i);i+=4
   name=names[b];size=(8 if '*' in name else lens[a])*math.prod(int(v)for v in re.findall(r'\[(\d+)\]',name))
   fields[name]=dict(offset=off,bytes=size,ctype=types[a]);off+=size
  out.append(dict(type=types[t],sdna_size=lens[t],sum=off,fields=fields,index=k))
 return out
def seek_unpack(data):
 n,desc,magic=struct.unpack('<IBI',data[-9:])
 assert desc==0 and magic==0x8f92eab1
 pos=len(data)-(n*8+17); m,t=struct.unpack_from('<II',data,pos)
 assert m==0x184d2a5e and t==n*8+9
 entries=[struct.unpack_from('<II',data,pos+8+i*8)for i in range(n)]
 assert sum(k[0]for k in entries)==pos
 raw=bytearray(); chunks=[]; off=0; dec=z.ZstdDecompressor()
 for cs,rs in entries:
  enc=data[off:off+cs];row=dec.decompress(enc,max_output_size=rs);assert len(row)==rs
  chunks.append((enc,len(raw),rs));raw+=row;off+=cs
 return raw,chunks
def textpath(x,at):
 end=at
 while end<len(x) and end-at<300 and 32<=x[end]<127:end+=1
 return bytes(x[at:end]).decode('ascii')
def audit_paths(x,b,types):
 from bisect import bisect_right
 offs=[v['off']for v in b]; result=[]
 for m in PAT.finditer(x):
  at=m.start();w=b[bisect_right(offs,at)-1]
  assert w['off']<=at<w['off']+w['length']
  result.append(dict(path=textpath(x,at),type=types[w['index']]['type'],block_relative=at-w['off']))
 return result
for s in sys.argv[1:]:
 assert s in PIN
 root=Path(__file__).resolve().parent/s;src=root/(s+'-native-v1.blend')
 old=src.read_bytes();assert sha(old)==PIN[s]
 oldraw,c0=seek_unpack(old);bs=blocks(oldraw);dna=dnabytes(oldraw,bs);defs=sdna(dna)
 typ=next(t for t in defs if t['type']=='FileSelectParams');assert typ['sdna_size']==typ['sum']==2088
 f=typ['fields']['dir[1090]'];assert f==dict(offset=96,bytes=1090,ctype='char')
 sel=[b for b in bs if b['index']==typ['index']]
 assert len(sel)==1 and sel[0]['count']==1 and sel[0]['length']==2088
 target=sel[0]['off']+f['offset']
 field=bytes(oldraw[target:target+f['bytes']]);assert field.split(bytes(1),1)[0]==b'/home/agent' and sha(field)=='2d1dc02e846e766c501535dfda01be83adbdea6d8e03a42e4e5df5377da744d1'
 scene=next(t for t in defs if t['type']=='Scene');ren=next(t for t in defs if t['type']=='RenderData')
 assert scene['sum']==scene['sdna_size'] and ren['sum']==ren['sdna_size']
 pic_relative=scene['fields']['r']['offset']+ren['fields']['pic[1024]']['offset'];assert pic_relative==1028
 before_paths=audit_paths(oldraw,bs,defs)
 assert sorted((p['path'],p['type'],p['block_relative'])for p in before_paths)==[('/home/agent','FileSelectParams',96),('/tmp/','Scene',1028)]
 newraw=bytearray(oldraw);newraw[target:target+f['bytes']]=b'//'+bytes(f['bytes']-2)
 assert oldraw[:target]==newraw[:target] and oldraw[target+f['bytes']:]==newraw[target+f['bytes']:]
 newbs=blocks(newraw);assert newbs==bs and dnabytes(newraw,newbs)==dna
 after_paths=audit_paths(newraw,newbs,defs);assert after_paths==[dict(path='/tmp/',type='Scene',block_relative=pic_relative)]
 outchunks=[];changed=[]
 for i,(enc,off,rs)in enumerate(c0):
  if target>=off+rs or target+f['bytes']<=off:
   outchunks.append((enc,rs));continue
  row=bytes(newraw[off:off+rs]);orig=oldraw[off:off+rs]
  if row==orig:outchunks.append((enc,rs));continue
  changed.append(i);v=z.ZstdCompressor(level=3).compress(row);outchunks.append((v,rs))
 assert len(changed)==1
 encoded=b''.join(v for v,r in outchunks)+struct.pack('<II',0x184d2a5e,len(outchunks)*8+9)+b''.join(struct.pack('<II',len(v),rs)for v,rs in outchunks)+struct.pack('<IBI',len(outchunks),0,0x8f92eab1)
 reread,c1=seek_unpack(encoded);assert reread==newraw
 assert all(c0[i][0]==c1[i][0] for i in range(len(c0))if i not in changed)
 diff=[j for j in range(f['bytes'])if field[j]!=newraw[target+j]]
 folder=root/'neutral-factory-ui-v1';assert not folder.exists();folder.mkdir(mode=0o700)
 dest=folder/(s+'-native-v1-neutral-ui.blend')
 with dest.open('xb')as q:q.write(encoded)
 assert sha(src.read_bytes())==PIN[s] and sha(dest.read_bytes())==sha(encoded)
 proof=dict(source_native_sha256=PIN[s],source_bytes=len(old),unchanged_original=True,derived_native_sha256=sha(encoded),
  derived_bytes=len(encoded),decoded_original_bytes=len(oldraw),decoded_original_sha256=sha(oldraw),decoded_derived_sha256=sha(newraw),
  identical_BHead_records_and_decoded_extent=True,identical_raw_bytes_outside_the_single_pinned_SDna_field=True,
  exact_SDna_sha256=sha(dna),pinned_SDna_field='FileSelectParams.dir[1090]',target_uncompressed_byte_offset=target,
  field_offsets_actually_changed=diff,original_1090_byte_field_sha256=sha(field),trailing_nonzero_browser_buffer_bytes_cleared=sum(q!=0 for q in field[12:]),field_original_value='factory home browsing location',field_replacement='//',
  shift_in_decoded_file_length=0,original_compression_frame_count=len(c0),only_changed_compression_frame=changed,
  untouched_compressed_frames_byte_exact=len(c0)-len(changed),total_native_blocks=len(bs),neutral_render_output_default_retained='/tmp/',
  identified_path_count_before=len(before_paths),private_browser_path_count_after=0,
  scope='Exact Blender native file-container derivation, not a Blender scene save or reopen. Only the factory browser directory was neutralized; Scene.r.pic remains the generic original temporary output directory. Native scene/art, action data, DNA, topology, timing, pointer records and all other decoded bytes are identical. Historical original stays intact.')
 with (folder/'neutral-factory-ui-proof.json').open('x')as q:q.write(json.dumps(proof,ensure_ascii=False,indent=2)+'\n')
 aa=json.loads(src.with_suffix('.author.json').read_text());assert aa['sha256']==PIN[s]
 aa.update(master=dest.name,sha256=proof['derived_native_sha256'],nbytes=len(encoded),original_author_master_sha256=PIN[s],
           factory_ui_only_derivative_proof_sha256=sha((folder/'neutral-factory-ui-proof.json').read_bytes()))
 with dest.with_suffix('.author.json').open('x')as q:q.write(json.dumps(aa,ensure_ascii=False,indent=2)+'\n')
 print(s,json.dumps(proof,ensure_ascii=False),flush=True)
