"""Exact Camellia V1f real native film receipts and non-pixel PNG metadata audit.
No Blender, network, image generation or image edits. IDAT/filter bytes stay exact.
"""
import hashlib,json,struct,zlib,re
from pathlib import Path
SCENE_SHA="cd355595f40f6b191d0d751334ecaaacbcc5da047be235ddf1ca13790e96209b"
REOPEN_SHA="1f73c3796f87a34d8602e13777fa96d18d5002cd9f48cd615779af4e6c29b4a4"
REOPEN_GUARD_SHA="599f39b42eb2ada8d6ee1f1e0c13327cb5b920e9f499b1c0ab57b773ad0d19a8"
SCOUT_SHA="38cce84e7685bddc0d1c4f4e09f1b3e3c6318bd6b5f2f4b9e4744d45d81d82c2"
SCOUT_GUARD_SHA="c9900949f062bff6de4ab892e9a9668311f4f4d3dc382f1a28a02ed8cb510009"
NATIVE_SHA="23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4"
SIG=b'\x89PNG\r\n\x1a\n';PIXEL_OR_DISPLAY={b'IHDR',b'PLTE',b'IDAT',b'IEND',b'tRNS',b'gAMA',b'cHRM',b'sRGB',b'sBIT',b'pHYs',b'oFFs'};METADATA={b'tEXt',b'zTXt',b'iTXt',b'eXIf',b'tIME'}
PRIVATE=(b'/workspace/',b'/home/',b'/tmp/',b'/root/',b'/mnt/',b'/var/',b'file://')

def need(v,m):
 if not v:raise RuntimeError(m)
def h(b):return hashlib.sha256(b).hexdigest()
def fh(p):return h(Path(p).read_bytes())
def safe_json(p):
 q=Path(p);need(q.is_file() and not q.is_symlink() and q.stat().st_size<512*1024,'missing or oversized receipt')
 b=q.read_bytes();need(not any(x in b for x in PRIVATE),'private receipt path marker');return json.loads(b),h(b)
def frames_for(chunk):
 need(type(chunk) is int and 0<=chunk<60,'invalid complete chunk index');return[1+12*chunk+2*i for i in range(6)]
def native_receipts(c,fr_path,gr_path):
 fs=frames_for(c);fr,fs_sha=safe_json(fr_path);g,g_sha=safe_json(gr_path)
 need(fr.get('scene_sha256')==SCENE_SHA and fr.get('species')=='Camellia japonica L.' and fr.get('camera')=='Main fixed root portrait' and fr.get('width')==360 and fr.get('height')==640 and fr.get('samples')==24,'wrong actual native frame source')
 rows=fr.get('outputs');need(isinstance(rows,list) and [v['frame'] for v in rows]==fs and all(v['file']=='frame-%04d.png'%v['frame'] and type(v['size_bytes']) is int and 1000<v['size_bytes']<96*1024**2 and re.fullmatch('[0-9a-f]{64}',v['sha256']) for v in rows),'wrong exact frame rows')
 proof=g.get('guard_proof',{});r=proof.get('guard',{})
 need(g.get('species')=='camellia-japonica' and g.get('mode')=='film' and g.get('source_sha256')==SCENE_SHA and g.get('reopen_receipt_sha256')==REOPEN_SHA and g.get('reopen_guard_receipt_sha256')==REOPEN_GUARD_SHA and g.get('accepted_scout_receipt_sha256')==SCOUT_SHA and g.get('accepted_scout_guard_sha256')==SCOUT_GUARD_SHA and g.get('native_binary_sha256')==NATIVE_SHA and g.get('samples')==24 and g.get('frame_receipt_sha256')==fs_sha and g.get('frames')==fs and g.get('bytes')==sum(v['size_bytes'] for v in rows) and g['bytes']<=120*1024**2,'wrong actual native guard receipt binding')
 need(proof.get('rc')==0 and 0<proof.get('seconds',999)<420 and proof.get('peak_rss_kib',9999999)<2800*1024 and proof.get('min_host_kib',0)>=4608*1024 and len(set(r.get('cpus',[])))==2 and r.get('as_bytes')==6*1024**3 and r.get('file_bytes')==96*1024**2 and r.get('blocked_syscalls')==21 and r.get('socket_eperm_proofs')==3,'native guard out of approved bounds')
 return fr,g,fs_sha,g_sha

def png_neutralized(b):
 need(b[:8]==SIG and 1000<len(b)<96*1024**2,'not native PNG input')
 i=8;chunks=[];safe=[];ids=[];removed=[];end=False;hdr=None
 while i<len(b):
  need(i+12<=len(b),'truncated PNG chunk');n=struct.unpack_from('>I',b,i)[0];k=b[i+4:i+8];j=i+n+12;need(j<=len(b),'PNG chunk bounds');d=b[i+8:i+8+n]
  need((zlib.crc32(k+d)&0xffffffff)==struct.unpack_from('>I',b,i+8+n)[0],'PNG CRC failure')
  need(k in PIXEL_OR_DISPLAY or k in METADATA,'unexpected PNG chunk; stop for review')
  if i==8:need(k==b'IHDR' and n==13,'unexpected PNG header');hdr=d
  if k==b'IDAT':ids.append(d)
  if k in METADATA:removed.append(k.decode('ascii'))
  else:safe.append(b[i:j])
  chunks.append(k);i=j
  if k==b'IEND':need(i==len(b) and n==0,'invalid PNG terminator');end=True;break
 need(hdr is not None and struct.unpack('>2I',hdr[:8])==(360,640) and chunks.count(b'IHDR')==chunks.count(b'IEND')==1 and end and ids,'wrong authored raster')
 idat=b''.join(ids);z=zlib.decompressobj();raw=z.decompress(idat,8*1024**2+1);need(z.eof and not z.unconsumed_tail and not z.unused_data and len(raw)<=8*1024**2,'unexpected filtered PNG pixel payload')
 clean=SIG+b''.join(safe);need(not any(x in clean for x in PRIVATE),'unexpected private marker after metadata removal')
 return clean,dict(png_ihdr_sha256=h(hdr),idat_sha256=h(idat),filtered_pixel_sha256=h(raw),filtered_pixel_bytes=len(raw),removed_metadata_chunk_types=removed)
