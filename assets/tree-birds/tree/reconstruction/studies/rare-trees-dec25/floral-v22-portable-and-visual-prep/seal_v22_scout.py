"""Metadata-only neutralization of one actual sealed native PNG; no Blender or pixel edits."""
import argparse,hashlib,json,struct,zlib,re
from pathlib import Path
SIG=b'\x89PNG\r\n\x1a\n';PIXEL_OR_DISPLAY={b'IHDR',b'PLTE',b'IDAT',b'IEND',b'tRNS',b'gAMA',b'cHRM',b'sRGB',b'sBIT',b'pHYs',b'oFFs'};METADATA={b'tEXt',b'zTXt',b'iTXt',b'eXIf',b'tIME'}
PRIVATE=(b'/workspace/',b'/home/',b'/tmp/',b'/root/',b'/mnt/',b'/var/',b'file://')
def need(v,m):
 if not v:raise RuntimeError(m)
def h(b):return hashlib.sha256(b).hexdigest()
def fh(p):return h(Path(p).read_bytes())
def safe_json(p):
 q=Path(p);need(q.is_file() and not q.is_symlink() and q.stat().st_size<512*1024,'missing or oversized receipt')
 b=q.read_bytes();need(not any(x in b for x in PRIVATE),'private receipt path marker');return json.loads(b),h(b)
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

def main():
 p=argparse.ArgumentParser();p.add_argument('--native-output',type=Path,required=True);p.add_argument('--guard-receipt',type=Path,required=True);p.add_argument('--exact-binding',type=Path,required=True);p.add_argument('--binding-sha',required=True);p.add_argument('--safe-output',type=Path,required=True);a=p.parse_args()
 binding,bh=safe_json(a.exact_binding);need(bh==a.binding_sha,'binding SHA differed');clean=binding['clean_sha'];reopen=binding['reopen_sha'];reopen_guard=binding['reopen_guard_sha'];frame=binding['frame'];shot=binding['shot']
 fr,frh=safe_json(a.native_output/'complete.json');gr,grh=safe_json(a.guard_receipt);proof=gr['guard_proof'];g=proof['guard']
 need(fr['shot']==shot and fr['source_frame']==frame and fr['scene_sha256']==clean and fr['species']==binding['taxon'] and fr['samples']==24 and fr['denoiser']=='OPENIMAGEDENOISE' and fr['original_visibility_unchanged'] and fr['no_scene_save'] and (fr['width'],fr['height'])==(360,640),'wrong exact native frame receipt')
 need(gr['source_sha256']==clean and gr['reopen_receipt_sha256']==reopen and gr['reopen_guard_receipt_sha256']==reopen_guard and gr['frame_receipt_sha256']==frh and gr['mode']=='scout' and gr['shot']==shot and gr['frames']==[frame] and gr['native_binary_sha256']=='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4' and gr['samples']==24,'wrong native guard binding')
 need(proof['rc']==0 and 0<proof['seconds']<420 and proof['peak_rss_kib']<2800*1024 and proof['min_host_kib']>=4608*1024 and len(set(g['cpus']))==2 and g['as_bytes']==6*1024**3 and g['file_bytes']==96*1024**2 and g['blocked_syscalls']==21 and g['socket_eperm_proofs']==3,'native guard out of bounds')
 need(len(fr['outputs'])==1,'not a single frame');row=fr['outputs'][0];need(row['frame']==frame and row['file']=='frame-%04d.png'%frame,'wrong frame row');src=a.native_output/row['file'];raw=src.read_bytes();need(h(raw)==row['sha256'] and len(raw)==row['size_bytes']==gr['bytes'],'raw PNG readback mismatch')
 neutral,info=png_neutralized(raw);need(a.safe_output.parent.is_dir() and not a.safe_output.exists(),'fresh safe output directory required');a.safe_output.mkdir(mode=0o700);dest=a.safe_output/src.name
 with dest.open('xb') as f:f.write(neutral)
 again,info2=png_neutralized(dest.read_bytes());need(again==neutral and all(info[k]==info2[k] for k in ('png_ihdr_sha256','idat_sha256','filtered_pixel_sha256','filtered_pixel_bytes')) and fh(src)==row['sha256'],'exact neutral pixel readback mismatch')
 receipt=dict(source_sha256=clean,shot=shot,source_frame=frame,exact_shot_binding_sha256=bh,actual_native_frame_receipt_sha256=frh,actual_native_guard_receipt_sha256=grh,raw_native_png_sha256=row['sha256'],safe_png_sha256=fh(dest),safe_png_bytes=dest.stat().st_size,pixel_and_display_chunks_preserved=True,original_retained=True,**info,scope='Actual native V2.2 PNG metadata-only derivative; no pixel art modification, no film or artist acceptance claim.')
 (a.safe_output/'safe-png-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
if __name__=='__main__':main()
