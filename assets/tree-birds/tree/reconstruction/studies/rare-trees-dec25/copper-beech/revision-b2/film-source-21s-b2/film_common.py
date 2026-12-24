"""Fixed native-film clock and privacy-safe PNG receipt verification, no bpy dependency."""
import hashlib,json,struct,zlib
from pathlib import Path
N=336;FPS=16;W=360;H=640
PNG_CAP=1024**2
STEM='Copper-Beech-Crown-Continuity-B2'
COMPACT='088c94255c441d4d52ece252ae30002aad4af42e3f09fe3beefe7e365925f893'
CLEAN='d995ba59d9bd5a25776a71100bdf1be6298869d2af927ef127b4c323dbef40fa'
PARTS='c832d661ff46626e0f805593b0ea136ffa46b6dae1f1fef5ba49f67088e042e1'
SOURCE='008f90e2309c410bb08e2a7244faff68a85d8ec71566946f3f42c03246fce734'
SCOUT_PNG='809fa29880fd41a8c396d3146e761eed25cdc866644dfe58883719b60e694d49'
SCOUT_RECEIPT='5a2a89b8d8506ce2f909134c234dc0b2ef5c947e741fe49f0e95b6270f6da340'
SCOUT_PROBE='af3ad72619e1e571709ae0ab3e1b0c7c56fd3c308ce9435b9221f6f82d4519bc'
SCOUT_WRAPPER='ff43102e5e17bd60e869e1d021e8766bb44a764c9cbd5456edcf2264bc0c499f'
STOCK='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
EVIDENCE_INDEX=234
# The exact three native overrides made by the actual f470 scout. Both that
# scout and this movie load identical compact Blender bytes and CPU renderer.
OPTICS_LINES=(
 "s.render.resolution_x=360;s.render.resolution_y=640;s.render.resolution_percentage=100",
 "s.render.use_stamp=False;s.render.threads_mode='FIXED';s.render.threads=2",
 "s.cycles.samples=16;s.cycles.denoising_use_gpu=False;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE'")
def require(b,m):
 if not b:raise RuntimeError(m)
def frame(i):
 require(type(i) is int and 0<=i<N,'native sample out of range')
 return 1+(671*i+167)//335
def sha(data):return hashlib.sha256(data).hexdigest()
def hash_file(p):
 require(p.is_file() and not p.is_symlink(),'regular pinned file expected')
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def json_new(path,data):
 with path.open('x') as f:json.dump(data,f,sort_keys=True,indent=2);f.write('\n')
def png_clean(raw):
 require(len(raw)<=PNG_CAP and raw.startswith(b'\x89PNG\r\n\x1a\n'),'bad PNG signature or bounded size')
 out=bytearray(raw[:8]);pos=8;idat=bytearray();state=0
 while pos<len(raw):
  require(pos+12<=len(raw),'short PNG chunk')
  n=struct.unpack_from('>I',raw,pos)[0];kind=raw[pos+4:pos+8];end=pos+12+n
  require(end<=len(raw) and all((65<=c<=90) or (97<=c<=122) for c in kind),'invalid chunk')
  require(zlib.crc32(raw[pos+4:end-4])==struct.unpack_from('>I',raw,end-4)[0],'PNG CRC mismatch')
  if kind==b'IHDR':
   require(state==0 and pos==8 and n==13 and struct.unpack_from('>IIBBBBB',raw,pos+8)==(W,H,8,2,0,0,0),'exact 360x640 8-bit RGB noninterlaced input required')
   state=1
  elif kind==b'IDAT':
   require(state in (1,2) and n>0,'nonconsecutive native IDAT')
   state=2;idat.extend(raw[pos+8:end-4])
  elif kind==b'IEND':
   require(state in (2,3) and n==0 and end==len(raw),'PNG is incomplete or has trailing data')
   state=4
  else:
   require(state in (1,2,3) and kind[0]&32,'abnormal unknown critical chunk')
   if state==2:state=3
  if kind in (b'IHDR',b'IDAT',b'IEND'):out.extend(raw[pos:end])
  pos=end
  if kind==b'IEND':break
 require(state==4 and len(idat)>0,'missing IHDR/IDAT/IEND')
 de=zlib.decompressobj();raster=de.decompress(idat,H*(1+3*W)+1)
 require(de.eof and not de.unconsumed_tail and not de.unused_data and len(raster)==H*(1+3*W),'invalid bounded exact RGB raster')
 require(all(raster[j*(1+3*W)]<5 for j in range(H)),'invalid native PNG row filter')
 return bytes(out),sha(idat),sha(raster)
def verify_native_receipt(row,i,img):
 require(row['index']==i and row['sourceFrame']==frame(i) and row['sourceSHA256']==COMPACT
    and row['decodedCleanSHA256']==CLEAN and row['approvedFoliageScoutSHA256']==SCOUT_PNG
    and row['resolution']==[W,H] and row['samples']==16 and row['renderer']=='Cycles CPU OIDN'
    and row['actualNativeRender'] is True,'wrong native Copper B2 film sample identity')
 require(img.is_file() and not img.is_symlink(),'missing regular sanitized frame')
 raw=img.read_bytes();clean,idat,raster=png_clean(raw)
 require(clean==raw and row['sanitizedPNG_SHA256']==sha(raw) and row['exactIDAT_SHA256']==idat and row['filteredRasterSHA256']==raster,
    'sanitized image/IDAT/raster receipt mismatch')
 if i==EVIDENCE_INDEX:
  require(row['role']=='reused-exact-native-f470-scout' and row['nativeSourceScoutReceiptSHA256']==SCOUT_RECEIPT
          and row['sanitizedPNG_SHA256']==SCOUT_PNG and row['renderedInThisStagingOperation'] is False,'wrong reused exact native f470')
 else:require(row['role']=='accepted-film-sample' and row['renderedInThisStagingOperation'] is True,'actual native film render required')
 return len(raw),sha(raw)
def check_inputs(root,film_source):
 require(root.name=='revision-b2' and root.parent.name=='copper-beech','exact Copper B2 only')
 scene=root/'compressed-portable-v1'/(STEM+'.portable.blend')
 parts=root/'compressed-portable-v1'/(STEM+'.parts-receipt.json')
 m=root/'SOURCE-CHECKPOINT-B2.json'
 require(hash_file(scene)==COMPACT and scene.stat().st_size==18057089 and hash_file(parts)==PARTS and hash_file(m)==SOURCE,'exact published B2 source/manifest mismatch')
 p=json.loads(parts.read_text());require(p['compressedSHA256']==COMPACT and p['cleanRawSHA256']==CLEAN and p['everythingOutsideFileBrowserPathFieldByteIdentical'] is True and p['completePartReassemblyAndDecodedBytesExact'] is True,'portable equivalence mismatch')
 for n,rec in json.loads(m.read_text())['files'].items():
  q=root/n;require(q.resolve().is_relative_to(root) and q.stat().st_size==rec['bytes'] and hash_file(q)==rec['sha256'],'source member changed')
 scout=root/'scout-b2'/(STEM+'.portable.f0470.whole.png');receipt=scout.with_suffix('.json')
 probe=root/'proof'/'probe_b2_portable_scout.py';wrapper=root/'proof'/'run_b2_portable_scout.py'
 require(hash_file(scout)==SCOUT_PNG and hash_file(receipt)==SCOUT_RECEIPT and hash_file(probe)==SCOUT_PROBE and hash_file(wrapper)==SCOUT_WRAPPER,'accepted actual scout or native source changed')
 # Directly match all actual scout render-override statements. The movie
 # renderer does not change denoise quality/prefilter, material, optics,
 # background, any other scene property or authored clock.
 ps=probe.read_text();rs=film_source.read_text()
 require(all(line in ps and line in rs for line in OPTICS_LINES) and "s.frame_set(a.frame)" in ps and "s.frame_set(f)" in rs,
         'exact matched native scout override recipe not proven')
 require("s.cycles.denoising_quality=" not in rs and "s.cycles.denoising_prefilter=" not in rs,'do not change scout native denoise defaults')
 raw=scout.read_bytes();clean,idat,raster=png_clean(raw);sr=json.loads(receipt.read_text())
 require(clean==raw and sr['sourceSHA256']==COMPACT and sr['decodedCleanSHA256']==CLEAN and sr['renderedFrame']==470 and frame(EVIDENCE_INDEX)==470
    and sr['renderEngine']=='Cycles CPU OIDN' and sr['samples']==16 and sr['resolution']==[W,H] and sr['blender']=='4.3.2'
    and sr['pngSHA256']==SCOUT_PNG and sr['exactIDAT_SHA256']==idat and sr['kind']=='beauty' and sr['shot']=='whole','actual f470 scout not equivalent to final exact slot')
 return scene,scout,sr,raster
def accepted_document(parent_scout_receipt,film_source_sha):
 return {'species':'copper-beech','sourceSHA256':COMPACT,'decodedCleanSHA256':CLEAN,'sourceManifestSHA256':SOURCE,
  'acceptedNativeScoutPNG_SHA256':SCOUT_PNG,'acceptedNativeScoutReceiptSHA256':SCOUT_RECEIPT,
  'equivalentScoutProbeSHA256':SCOUT_PROBE,'equivalentFilmRenderSourceSHA256':film_source_sha,'stockBinarySHA256':STOCK,
  'acceptedFoliageFrame':470,'acceptedFoliageFilmIndex':EVIDENCE_INDEX,'reusedSampleReceiptSHA256':parent_scout_receipt,
  'approvedForFilm':True,'nativeFPS':24,'firstFrame':1,'lastFrame':672,'filmFPS':FPS,'filmSampleCount':N,'filmSeconds':21}
def check_acceptance(root,pin,film_source_sha):
 f=root/'film-21s-b2'/'ART-ACCEPTANCE.json';require(hash_file(f)==pin,'sealed actual scout acceptance required')
 p=root/'film-21s-b2'/'frames'/f'native-{EVIDENCE_INDEX:04}.png';r=p.with_suffix('.json')
 row=json.loads(r.read_text());verify_native_receipt(row,EVIDENCE_INDEX,p)
 rec=json.loads(f.read_text())
 require(rec==accepted_document(hash_file(r),film_source_sha),'acceptance not bound to exact source/settings and reused f470 slot')
 return rec
