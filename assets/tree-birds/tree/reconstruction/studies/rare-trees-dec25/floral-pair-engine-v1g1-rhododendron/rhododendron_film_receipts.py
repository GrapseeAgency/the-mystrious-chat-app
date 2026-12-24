"""Exact Rhododendron V1g1 real native film receipts and non-pixel PNG metadata audit.
No Blender, network, image generation or image edits. IDAT/filter bytes stay exact.
"""
import hashlib,json,struct,zlib,re
from pathlib import Path
SCENE_SHA="3e740cb754e7294efaa39e05876290d996555db73eef5b728b9bcc675407804a"
REOPEN_SHA="b0570d0975249bd20ae065cc868f9b2c1075a1ec44c16f725581d634f8846720"
REOPEN_GUARD_SHA="b0a3a96353ffc7ce1867aa27f3529dd2192803cf455d82b0a8c372c9aba0dc45"
SCOUT_SHA="02b1ddaeb1e2bf5c710bd19bbca4090edd5e28f8b4e156acec34f1cc23b785c3"
SCOUT_GUARD_SHA="aef347ba95becd8c70dfbeacdc534129f0e4a3cfb0497af59220f46a51d9c18f"
SCOUT_FRAME_SHA="d4d4445234c95dad6f593d22d5f37f25503751d755f35db5b1efc654b6a64fb1"
SCOUT_SAFE_SHA="8152d4ffc8c73e18b7479058cb7710384e39c6c712344a87bee18e0407fd5493"
SCOUT_SAFE_RECEIPT_SHA="15abd9e9eee6eda8a5a598615ca2695e8b10404843d198251c83a45be5f2fec3"
FILM_GUARD_SHA="962148bde1c98ffcb034f37c19647ec38cfe1cff73ad2e34d5ea10d77b1b1e27"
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
def newly_rendered_for(chunk):return [f for f in frames_for(chunk) if f!=407]
def native_receipts(c,fr_path,gr_path):
 timeline=frames_for(c);fs=newly_rendered_for(c);reused=407 if 407 in timeline else None
 fr,fs_sha=safe_json(fr_path);g,g_sha=safe_json(gr_path)
 need(fr.get('scene_sha256')==SCENE_SHA and fr.get('species')=='Rhododendron arboreum Sm.' and fr.get('camera')=='Main fixed root portrait' and fr.get('width')==360 and fr.get('height')==640 and fr.get('samples')==24,'wrong actual native frame source')
 rows=fr.get('outputs');need(isinstance(rows,list) and [v['frame'] for v in rows]==fs and all(v['file']=='frame-%04d.png'%v['frame'] and type(v['size_bytes']) is int and 1000<v['size_bytes']<96*1024**2 and re.fullmatch('[0-9a-f]{64}',v['sha256']) for v in rows),'wrong exact newly rendered frame rows')
 proof=g.get('guard_proof',{});r=proof.get('guard',{})
 need(g.get('species')=='rhododendron-arboreum' and g.get('mode')=='film' and g.get('source_sha256')==SCENE_SHA and g.get('reopen_receipt_sha256')==REOPEN_SHA and g.get('reopen_guard_receipt_sha256')==REOPEN_GUARD_SHA and g.get('accepted_scout_receipt_sha256')==SCOUT_SHA and g.get('accepted_scout_guard_sha256')==SCOUT_GUARD_SHA and g.get('accepted_scout_safe_receipt_sha256')==SCOUT_SAFE_RECEIPT_SHA and g.get('native_binary_sha256')==NATIVE_SHA and g.get('samples')==24 and g.get('frame_receipt_sha256')==fs_sha and g.get('frames')==fs and g.get('timeline_frames')==timeline and g.get('reused_native_scout_frame')==reused and g.get('reused_native_scout_sha256')==(SCOUT_FRAME_SHA if reused else None) and g.get('bytes')==sum(v['size_bytes'] for v in rows) and g['bytes']<=120*1024**2,'wrong exact native film/reused peak guard receipt binding')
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


def safe_peak_row(scout_path,guard_path,safe_png_path,peak_receipt_path):
 sr,ps=safe_json(scout_path);sg,gs=safe_json(guard_path);pr,prs=safe_json(peak_receipt_path)
 need(ps==SCOUT_SHA and gs==SCOUT_GUARD_SHA and prs==SCOUT_SAFE_RECEIPT_SHA,'exact accepted f407 receipts mismatch')
 need(sr.get('scene_sha256')==SCENE_SHA and sr.get('species')=='Rhododendron arboreum Sm.' and sr.get('samples')==24 and sr.get('width')==360 and sr.get('height')==640 and sr.get('camera')=='Main fixed root portrait' and sr.get('outputs')==[dict(frame=407,file='frame-0407.png',size_bytes=435492,sha256=SCOUT_FRAME_SHA)],'accepted actual f407 source proof mismatch')
 need(sg.get('species')=='rhododendron-arboreum' and sg.get('mode')=='scout' and sg.get('source_sha256')==SCENE_SHA and sg.get('reopen_receipt_sha256')==REOPEN_SHA and sg.get('reopen_guard_receipt_sha256')==REOPEN_GUARD_SHA and sg.get('frame_receipt_sha256')==SCOUT_SHA and sg.get('frames')==[407] and sg.get('native_binary_sha256')==NATIVE_SHA and sg.get('samples')==24 and sg.get('guard_proof',{}).get('rc')==0,'accepted actual native f407 guard mismatch')
 need(pr.get('species')=='rhododendron-arboreum' and pr.get('frame')==407 and pr.get('source_sha256')==SCENE_SHA and pr.get('native_frame_sha256')==SCOUT_FRAME_SHA and pr.get('native_frame_bytes')==435492 and pr.get('native_frame_receipt_sha256')==SCOUT_SHA and pr.get('native_guard_receipt_sha256')==SCOUT_GUARD_SHA and pr.get('safe_png_sha256')==SCOUT_SAFE_SHA and pr.get('safe_png_bytes')==434866 and pr.get('decoded_filtered_pixel_bytes_identical') is True,'accepted f407 exact safe pixel proof mismatch')
 q=Path(safe_png_path);need(q.is_file() and not q.is_symlink() and q.name=='frame-0407.png' and q.stat().st_size==434866,'accepted f407 safe asset missing')
 b=q.read_bytes();need(h(b)==SCOUT_SAFE_SHA,'accepted f407 safe SHA mismatch');back,proof=png_neutralized(b);need(back==b and not proof['removed_metadata_chunk_types'],'accepted f407 still has metadata')
 for t in ('png_ihdr_sha256','idat_sha256','filtered_pixel_sha256','filtered_pixel_bytes'):need(proof[t]==pr[t],'accepted f407 pixel proof mismatch')
 return dict(frame=407,file=q.name,original_native_sha256=SCOUT_FRAME_SHA,original_native_bytes=435492,clean_sha256=SCOUT_SAFE_SHA,clean_bytes=434866,png_ihdr_sha256=pr['png_ihdr_sha256'],idat_sha256=pr['idat_sha256'],filtered_pixel_sha256=pr['filtered_pixel_sha256'],filtered_pixel_bytes=pr['filtered_pixel_bytes'],removed_metadata_chunk_types=pr['removed_metadata_chunk_types'],decoded_filtered_pixel_stream_identical=True,provenance='accepted_exact_native_peak_scout_reused',accepted_scout_receipt_sha256=SCOUT_SHA,accepted_scout_safe_receipt_sha256=SCOUT_SAFE_RECEIPT_SHA)

def safe_files(chunk):
 fs=frames_for(chunk);e={'native-complete.json','render-guard-receipt.json','safe-frame-receipt.json',*{'frame-%04d.png'%f for f in fs}}
 if 407 in fs:e.update({'accepted-scout-complete.json','accepted-scout-guard-receipt.json','accepted-scout-safe-peak-receipt.json'})
 return e

def safe_chunk(chunk,d):
 d=Path(d);timeline=frames_for(chunk);need(d.is_dir() and not d.is_symlink() and {q.name for q in d.iterdir()}==safe_files(chunk),'safe shard inventory mismatch')
 fr,gr,fr_sha,gr_sha=native_receipts(chunk,d/'native-complete.json',d/'render-guard-receipt.json');sr,sr_sha=safe_json(d/'safe-frame-receipt.json');reused=407 if 407 in timeline else None
 need(sr.get('species')=='rhododendron-arboreum' and sr.get('chunk')==chunk and sr.get('scene_sha256')==SCENE_SHA and sr.get('source_reopen_sha256')==REOPEN_SHA and sr.get('accepted_scout_sha256')==SCOUT_SHA and sr.get('accepted_scout_safe_receipt_sha256')==SCOUT_SAFE_RECEIPT_SHA and sr.get('film_guard_source_sha256')==FILM_GUARD_SHA and sr.get('native_frame_receipt_sha256')==fr_sha and sr.get('native_guard_receipt_sha256')==gr_sha and sr.get('newly_rendered_frames')==newly_rendered_for(chunk) and sr.get('reused_native_scout_frame')==reused and [x['frame'] for x in sr.get('frames',[])]==timeline,'saved safe shard provenance mismatch')
 orig={x['frame']:x for x in fr['outputs']};result={}
 for row in sr['frames']:
  f=row['frame'];q=d/row['file'];need(row['file']=='frame-%04d.png'%f and q.is_file() and not q.is_symlink(),'missing exact safe frame')
  if f==407:
   expect=safe_peak_row(d/'accepted-scout-complete.json',d/'accepted-scout-guard-receipt.json',q,d/'accepted-scout-safe-peak-receipt.json');need(row==expect,'f407 wrongly labeled or changed from accepted actual rendered frame')
  else:
   native=orig[f];need(row.get('provenance')=='new_native_film_render' and row['original_native_sha256']==native['sha256'] and row['original_native_bytes']==native['size_bytes'] and row['file']==native['file'] and row.get('decoded_filtered_pixel_stream_identical') is True,'wrong newly-rendered native/safe frame binding')
   b=q.read_bytes();need(len(b)==row['clean_bytes'] and h(b)==row['clean_sha256'],'clean frame bytes mismatch');back,proof=png_neutralized(b);need(back==b and not proof['removed_metadata_chunk_types'],'stored safe frame metadata remains')
   for t in ('png_ihdr_sha256','idat_sha256','filtered_pixel_sha256','filtered_pixel_bytes'):need(proof[t]==row[t],'stored safe frame filtered pixel stream mismatch')
  result[f]=(q,row['original_native_sha256'],row['clean_sha256'],row['filtered_pixel_sha256'],row['provenance'])
 return result,dict(chunk=chunk,native_frame_receipt_sha256=fr_sha,native_guard_receipt_sha256=gr_sha,safe_frame_receipt_sha256=sr_sha)
