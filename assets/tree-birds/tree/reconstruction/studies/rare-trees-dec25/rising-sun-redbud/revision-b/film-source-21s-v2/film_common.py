"""Fixed native-film clock and privacy-safe PNG receipt verification, no bpy dependency."""
import hashlib,json,struct,zlib
from pathlib import Path
N=336;FPS=16;W=360;H=640
PNG_CAP=1024**2
SCENES={
 'rising-sun-redbud':{'stem':'Rising-Sun-Redbud-Crown-Continuity-B','sourceManifestSHA256':'ef24d49f61090aff0a6c65ca54c695664e90944f219f38d61da0de04dde43323','primary':347,
                      'complementary':(3,132,470,651)},
 'copper-beech':{'stem':'Copper-Beech-Crown-Continuity-B','sourceManifestSHA256':'1baf202f74ff1ccc1ee02d3def9ce4318e01f9bcea1716482b30c53ac401032a','primary':470,
                 'complementary':(3,132,365,651)}}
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
def verify_native_receipt(row,context,i,img):
 require(row['index']==i and row['sourceFrame']==frame(i) and row['sourceSHA256']==context['sceneSHA256']
    and row['resolution']==[W,H] and row['samples']==16 and row['renderer']=='Cycles CPU OIDN'
    and row['actualNativeRender'] is True,'wrong native frame identity')
 require(img.is_file() and not img.is_symlink(),'missing regular sanitized frame')
 raw=img.read_bytes();clean,idat,raster=png_clean(raw)
 require(clean==raw and row['sanitizedPNG_SHA256']==sha(raw) and row['exactIDAT_SHA256']==idat and row['filteredRasterSHA256']==raster,
    'sanitized image/IDAT/raster receipt mismatch')
 return len(raw),sha(raw)

def checked_source(root):
 slug=root.parent.name
 require(root.name=='revision-b' and slug in SCENES,'exact Crown Continuity B source required')
 spec=SCENES[slug];m=root/'SOURCE-CHECKPOINT-B.json'
 require(hash_file(m)==spec['sourceManifestSHA256'],'exact authored source manifest mismatch')
 pins=json.loads(m.read_text())
 require(pins['sourceOnly'] is True,'unexpected V2 source baseline')
 for n,entry in pins['files'].items():
  q=root/n
  require(q.resolve().is_relative_to(root) and hash_file(q)==entry['sha256'] and q.stat().st_size==entry['bytes'],'altered V2 source: '+n)
 p=root/'deliver'/(spec['stem']+'.author.json');author=json.loads(p.read_text())
 scene=root/'deliver'/(spec['stem']+'.blend')
 require(hash_file(scene)==author['nativeSceneSHA256'] and scene.stat().st_size==author['nativeSceneBytes'] and author['species']==slug
         and author['framesAuthored']==672 and author['authoredClockFPS']==24 and author['blenderVersion']=='4.3.2','native author receipt/source mismatch')
 return spec,scene,p,author
def checked_scouts(root,frames,scene_sha):
 slug=root.parent.name;spec=SCENES[slug]
 require(sorted(set(frames))==sorted(frames) and 2<=len(frames)<=5 and spec['primary'] in frames,'review primary and at least one distinct complementary native scout')
 require(all(f==spec['primary'] or f in spec['complementary'] for f in frames),'unexpected scout date')
 rows=[]
 for f in sorted(frames):
  stem=spec['stem']+f'.f{f:04}.whole'
  p=root/'deliver'/(stem+'.png');r=root/'deliver'/(stem+'.json')
  rec=json.loads(r.read_text());raw=p.read_bytes();clean,idat,raster=png_clean(raw)
  require(not p.is_symlink() and not r.is_symlink() and raw==clean and rec['pngSHA256']==sha(raw) and rec['exactIDAT_SHA256']==idat
    and rec['kind']=='beauty' and rec['shot']=='whole' and rec['renderedFrame']==f and rec['sourceSHA256']==scene_sha
    and rec['resolution']==[W,H] and rec['samples']==16 and rec['renderEngine']=='Cycles CPU OIDN','actual matched private scout not verified')
  rows.append({'sourceFrame':f,'actualSanitizedPNG_SHA256':sha(raw),'nativeReceiptSHA256':hash_file(r),'exactIDAT_SHA256':idat,'rasterSHA256':raster})
 return rows
def checked_acceptance(root,pin):
 spec,scene,author_receipt,author=checked_source(root)
 p=root/'film-21s-v2'/'ART-ACCEPTANCE.json'
 require(hash_file(p)==pin,'sealed explicit art-acceptance receipt required')
 rec=json.loads(p.read_text())
 require(rec['approvedForNativeFilm'] is True and rec['species']==root.parent.name
      and rec['sourceManifestSHA256']==spec['sourceManifestSHA256'] and rec['sceneSHA256']==author['nativeSceneSHA256']
      and rec['sceneBytes']==author['nativeSceneBytes'] and rec['nativeAuthorReceiptSHA256']==hash_file(author_receipt)
      and rec['clock']=={'nativeFPS':24,'firstFrame':1,'lastFrame':672,'filmFPS':FPS,'samples':N,'seconds':21},
        'art acceptance does not correspond to this exact native scene and clock')
 require(checked_scouts(root,rec['reviewedFrames'],rec['sceneSHA256'])==rec['scouts'],'actual accepted optical evidence changed')
 return rec,scene
