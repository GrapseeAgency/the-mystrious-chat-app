"""Fixed native-film clock and privacy-safe PNG receipt verification, no bpy dependency."""
import hashlib,json,struct,zlib
from pathlib import Path
N=336;FPS=16;W=360;H=640
PNG_CAP=1024**2
STEM='Rising-Sun-Redbud-Crown-Continuity-B2'
COMPACT='5e9427f31676ac796670911e879bd733b7edb346e38193d005ec377da19fc708'
CLEAN='ffcaf1b3c751abfad11319846a88fdf06665dad305ce97777debe9b890f15ac3'
PARTS='a079e8864d321fe68a9014227774d10d5fe8fc21fa7f3334c4886635cca02da0'
SOURCE='7132dabc0f5e40b236cb499560645da1344c6cc54b4aef3d21c3283613faf855'
SPRING_PNG='7e6b75f33dbb1fedc5737a691df40599d1216ac8335c4ae087bc163261be315c'
SPRING_RECEIPT='0c4fc01e796973062544ab8b6993339f8f6fa5b0fbb8aea6beec7c0dc4e8c946'
EVIDENCE_INDEX=234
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
    and row['decodedCleanSHA256']==CLEAN and row['springAcceptedScoutSHA256']==SPRING_PNG
    and row['resolution']==[W,H] and row['samples']==16 and row['renderer']=='Cycles CPU OIDN'
    and row['actualNativeRender'] is True,'wrong native B2 frame identity')
 require(img.is_file() and not img.is_symlink(),'missing regular sanitized frame')
 raw=img.read_bytes();clean,idat,raster=png_clean(raw)
 require(clean==raw and row['sanitizedPNG_SHA256']==sha(raw) and row['exactIDAT_SHA256']==idat and row['filteredRasterSHA256']==raster,
    'sanitized image/IDAT/raster receipt mismatch')
 return len(raw),sha(raw)
def check_inputs(root):
 require(root.name=='revision-b2' and root.parent.name=='rising-sun-redbud','exact Redbud B2 only')
 scene=root/'compressed-portable-v1'/(STEM+'.portable.blend')
 parts=root/'compressed-portable-v1'/(STEM+'.parts-receipt.json')
 m=root/'SOURCE-CHECKPOINT-B2.json'
 require(hash_file(scene)==COMPACT and scene.stat().st_size==9916324 and hash_file(parts)==PARTS and hash_file(m)==SOURCE,'exact published B2 source/manifest mismatch')
 p=json.loads(parts.read_text());require(p['compressedSHA256']==COMPACT and p['cleanRawSHA256']==CLEAN and p['everythingOutsideFileBrowserPathFieldByteIdentical'] is True and p['completePartReassemblyAndDecodedBytesExact'] is True,'bad portable equivalence')
 for n,rec in json.loads(m.read_text())['files'].items():
  q=root/n;require(q.resolve().is_relative_to(root) and q.stat().st_size==rec['bytes'] and hash_file(q)==rec['sha256'],'source member changed: '+n)
 spring=root/'scout-b2'/(STEM+'.portable.f0347.whole.png');receipt=spring.with_suffix('.json')
 require(hash_file(spring)==SPRING_PNG and hash_file(receipt)==SPRING_RECEIPT,'accepted native spring scout changed')
 raw=spring.read_bytes();clean,idat,raster=png_clean(raw);sr=json.loads(receipt.read_text())
 require(clean==raw and sr['sourceSHA256']==COMPACT and sr['decodedCleanSHA256']==CLEAN and sr['renderedFrame']==347
    and sr['pngSHA256']==SPRING_PNG and sr['exactIDAT_SHA256']==idat and sr['kind']=='beauty' and sr['shot']=='whole','actual spring evidence mismatch')
 return scene
def check_evidence(root):
 d=root/'film-21s-b2'/'frames';p=d/f'native-{EVIDENCE_INDEX:04}.png';r=p.with_suffix('.json')
 require(r.is_file() and not r.is_symlink(),'f470 native film evidence not yet completed')
 row=json.loads(r.read_text());verify_native_receipt(row,EVIDENCE_INDEX,p)
 require(row['sourceFrame']==470 and row['role']=='foliage-evidence-first','exact actual f470 evidence needed')
 return row,hash_file(r)
def check_acceptance(root,pin):
 f=root/'film-21s-b2'/'ART-ACCEPTANCE.json'
 require(hash_file(f)==pin,'explicit actual adult-color acceptance required')
 rec=json.loads(f.read_text());row,receipt=check_evidence(root)
 expected={'species':'rising-sun-redbud','sourceSHA256':COMPACT,'decodedCleanSHA256':CLEAN,'sourceManifestSHA256':SOURCE,
  'approvedSpringScoutPNG_SHA256':SPRING_PNG,'approvedSpringScoutReceiptSHA256':SPRING_RECEIPT,
  'approvedFoliageFrame':470,'approvedFoliageIndex':EVIDENCE_INDEX,'approvedFoliageNativePNG_SHA256':row['sanitizedPNG_SHA256'],
  'approvedFoliageReceiptSHA256':receipt,'approvedForFilm':True,'nativeFPS':24,'firstFrame':1,'lastFrame':672,'filmFPS':FPS,'filmSampleCount':N,'filmSeconds':21}
 require(rec==expected,'acceptance not bound to exact actual two reviewed images')
 return rec
