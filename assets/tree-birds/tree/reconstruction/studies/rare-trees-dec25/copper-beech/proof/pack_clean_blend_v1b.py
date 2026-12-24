#!/usr/bin/env python3
"""Stock Blender seekable Zstandard representation of an exact cleaned raw BLEND.
No scene edit, no bpy, no native launch. One standard ZSTD frame + native seek table.
"""
import argparse,hashlib,json,struct,sys
from pathlib import Path
import zstandard as z
S={
'rising-sun-redbud':('Rising-Sun-Redbud-Living-Tree-v1','8213be219914728bbac9749debe988affaf5d87d104aec16c103a7fe0b5fb657',
 'abe78ee5e3f1f5f98d3ea796870fc1d2432b53da09ba0e44dc63834b9a102112',25397508,'0ffb0876216ff1fd057acb4d9de6f5ad12236f43d4748b02f29c4af9ed100e85'),
'copper-beech':('Copper-Beech-Living-Tree-v1','d06949f6eb8e1d6af15746613f49655b6a05f865eb2f693de824ceefc6395341',
 '28acab06e1ef3eed8d6f514253b6ceb9e04453fcceb1d168f41c999a3e20192d',32508947,'80fe4fbdd0993e013d9a988746ed9c2bbdcf59abb3040f9b1214a081ecdf1308')}
ZMAGIC=b'\x28\xb5\x2f\xfd'
SKIP=0x184D2A5E
SEEK=0x8F92EAB1
FILM_PIN='7f57f9c5dcce8a45618ec68748b737f8d3f0d3d8790179bfa5eede6a8f83744a'
FILM_WRAPPER_PIN='fcd2d1d015e9bde46efa1f5af416d85ac33d0eb762e6bc251fba05bdae95784f'
def need(b,msg):
 if not b:raise RuntimeError(msg)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path):
 need(path.is_file() and not path.is_symlink(),'expected exact non-symlink file')
 return path.read_bytes()
def seek_rows(whole):
 need(whole.startswith(ZMAGIC) and len(whole)>=25,'missing ZSTD frame')
 c,flags,magic=struct.unpack_from('<IBI',whole,len(whole)-9)
 need(0<c<8192 and flags==0 and magic==SEEK,'expected native seek table descriptor zero')
 index=len(whole)-9-8*c-8
 sk,n=struct.unpack_from('<II',whole,index)
 need(sk==SKIP and n==8*c+9,'bad native seek table size')
 rr=[struct.unpack_from('<II',whole,index+8+8*i) for i in range(c)]
 need(sum(q[0] for q in rr)==index and all(a>0 and b>0 for a,b in rr),'invalid encoded seek span')
 return rr,index
def unpack(whole,expected_bytes):
 rr,index=seek_rows(whole)
 need(sum(x[1] for x in rr)==expected_bytes,'bad decoded seek span')
 chunks=[];offset=0
 for c,d in rr:
  frame=whole[offset:offset+c];offset+=c
  need(frame.startswith(ZMAGIC),'seek entry starts at non-ZSTD frame')
  val=z.ZstdDecompressor().decompress(frame,max_output_size=d,allow_extra_data=False)
  need(len(val)==d,'seek entry decompressed byte mismatch')
  chunks.append(val)
 need(offset==index,'partial compressed readback')
 return b''.join(chunks),rr
def main():
 p=argparse.ArgumentParser()
 p.add_argument('operation',choices=('pack','verify'))
 p.add_argument('--species',required=True,choices=tuple(S))
 a=p.parse_args();need(z.__version__=='0.25.0','exact Python zstandard package required')
 root=Path(__file__).resolve().parents[1];need(root.name==a.species,'isolated species directory required')
 stem,orig_sha,raw_sha,n,meta_sha=S[a.species]
 orig=root/'deliver'/(stem+'.blend');portable=root/'sanitized-v1'/(stem+'.portable.blend')
 meta=root/'sanitized-v1'/(stem+'.metadata-only.json')
 raw=read(portable);old=read(orig)
 need(len(raw)==n and sha(raw)==raw_sha and sha(old)==orig_sha and sha(read(meta))==meta_sha,'private original, clean scene or metadata receipt mismatch')
 need(raw.startswith(b'BLENDER-v403') and not any(needle in raw for needle in (b'/workspace/',b'/home/',b'/root/',b'/tmp/',b'\\Users\\')),'unexpected native header or machine-local path')
 orig_rows,_=seek_rows(old)
 need(sum(x[1] for x in orig_rows)==n,'original stock index decoded size mismatch')
 film=root/'film-source-v1'
 manifest=read(film/'FILM-PINS.json')
 need(sha(manifest)==FILM_PIN and sha(read(film/'run_native_film.py'))==FILM_WRAPPER_PIN,'existing film source closure changed')
 for name,h in json.loads(manifest).items():need(sha(read(film/name))==h,'existing pinned film source modified')
 out=root/'compressed-portable-v1'
 need(out.is_dir() and not out.is_symlink(),'new additive compression directory required')
 new=out/(stem+'.portable.blend');receipt=out/(stem+'.zstd-receipt.json')
 if a.operation=='pack':
  need(not any(p.exists() or p.is_symlink() for p in (new,receipt)),'new output required; never overwrite')
  c=z.ZstdCompressor(level=12,threads=0,write_checksum=True,write_content_size=True).compress(raw)
  # Standard Zstandard skippable seek table, exactly the descriptor/magic
  # found in the input produced by stock Blender. One entry, 25-byte trailer.
  blob=c+struct.pack('<IIIIIBI',SKIP,17,len(c),n,1,0,SEEK)
  check,rr=unpack(blob,n)
  need(check==raw and sha(check)==raw_sha,'complete decoded byte identity failed')
  need(len(blob)<len(raw),'compression must reduce file length')
  with new.open('xb') as f:f.write(blob)
 else:
  need(receipt.is_file() and not receipt.is_symlink(),'existing receipt required')
  blob=read(new);check,rr=unpack(blob,n)
  need(check==raw and sha(check)==raw_sha,'complete decoded byte identity failed')
 # Genuine second readback of the saved compressed Blender file, no native process.
 on_disk=read(new);decoded,rr=unpack(on_disk,n)
 need(decoded==raw and len(rr)==1 and sha(read(orig))==orig_sha and sha(read(portable))==raw_sha and sha(read(meta))==meta_sha,'independent readback/original identity failure')
 report={'species':a.species,'publicFilename':new.name,'format':'Blender raw 4.3.2 LE64 inside standard ZSTD v1 seekable container; one standard frame and 25-byte seek table',
   'encoder':'Python zstandard 0.25.0','zstdLevel':12,'zstdWorkerThreads':0,'zstdFrameChecksum':True,'zstdContentSize':True,
   'seekTableDescriptor':0,'seekEntries':[list(row) for row in rr],'originalNativeAuthorSHA256':orig_sha,'rawSanitizedSHA256':raw_sha,'metadataOnlyReceiptSHA256':meta_sha,
   'compressedBytes':len(on_disk),'compressedSHA256':sha(on_disk),'decodedBytes':len(decoded),'decodedSHA256':sha(decoded),
   'completeDecodedBytesEqualSanitizedOriginal':True,'privateNativeAndRawSanitizedPreserved':True,'filmSourceManifestSHA256':FILM_PIN,
   'nativeReopenPerformed':False,'sceneGeometryOrAnimationEdited':False}
 if a.operation=='pack':
  with receipt.open('x') as h:json.dump(report,h,sort_keys=True,indent=2);h.write('\n')
 else:need(json.loads(read(receipt))==report,'compression receipt mismatch')
 print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
