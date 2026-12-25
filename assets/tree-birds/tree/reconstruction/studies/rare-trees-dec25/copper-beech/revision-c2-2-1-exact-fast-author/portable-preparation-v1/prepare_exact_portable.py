#!/usr/bin/env python3
"""One source-only portable derivative, exact future actual author receipt bound.
Never launches Blender, never publishes, never overwrites a prior file.
"""
import argparse,fcntl,hashlib,json,math,os,re,shutil,struct,sys
from pathlib import Path
import zstandard as z
ROOT=Path(__file__).resolve().parents[1]
SPECS={'revision-c2-2-1-exact-fast-author': {'slug': 'copper-beech', 'stem': 'Copper-Beech-Cambial-Rootplate-C2-2-1-Exact-Fast-Author', 'sourceName': 'SOURCE-CHECKPOINT-C2-2-1.json', 'sourceSHA256': '3c20d340fc9a62b29328328fdc7a1df3def5b2b184d285a7e188902d4c529a6d', 'guardSHA256': '39a37ee50c4e6315633fac0ee2e50404f945efc9120099dca685d78938034ec0', 'closureSHA256': 'ed778fec39a80056797820294bd7a8eda37ffea47702d0f6a5887723fed07510', 'taxon': "Fagus sylvatica 'Purpurea' (Purple-leaved Group)", 'counts': (5048, 221272, 205257, 23, 323, 54471, 31, 6, 15)}}
STOCK='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
GIB=1024**3;MIB=1024**2;FILE_LIMIT=128*MIB;RAW_LIMIT=256*MIB;PART=6*MIB
ZMAGIC=b'\x28\xb5\x2f\xfd';SKIP=0x184D2A5E;SEEK=0x8F92EAB1
PATHS=(b'/workspace/',b'/home/',b'/root/',b'/tmp/',b'\\Users\\',b'file:///')
TOKEN='ROOT_GRANTED_EXACT_PORTABLE_SOURCE_ONLY'
def need(b,m):
 if not b:raise RuntimeError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def valid(h):return isinstance(h,str) and re.fullmatch('[0-9a-f]{64}',h) is not None
def read(p,cap=FILE_LIMIT):
 need(p.is_file() and not p.is_symlink() and 0<p.stat().st_size<=cap,'regular exact file, within bounded bytes: '+p.name)
 b=p.read_bytes();need(len(b)==p.stat().st_size,'readback byte length changed');return b
def strict_json(p,cap=MIB):return json.loads(read(p,cap))
def write_new(p,b):
 need(p.parent.is_dir() and not p.parent.is_symlink() and not p.exists() and not p.is_symlink(),'fresh additive output only: '+p.name)
 with p.open('xb') as h:h.write(b)
 need(read(p,max(len(b),MIB))==b,'full output byte readback mismatch')
def blob(j):return (json.dumps(j,sort_keys=True,indent=2)+'\n').encode()
def spec():
 need(ROOT.name in SPECS and ROOT.parent.name==SPECS[ROOT.name]['slug'] and not ROOT.is_symlink() and z.__version__=='0.25.0','exact candidate source path and codec')
 p=SPECS[ROOT.name];b=read(ROOT/p['sourceName'],MIB);need(sha(b)==p['sourceSHA256'],'sealed candidate source manifest changed')
 m=json.loads(b)
 need(m['nativeGuardSHA256']==p['guardSHA256'] and m['executionClosureSHA256']==p['closureSHA256'],'guard/closure source manifest mismatch')
 for n,row in m['files'].items():
  q=ROOT/n;need(q.resolve().is_relative_to(ROOT) and not q.is_symlink(),'source path escaped')
  data=read(q);need(len(data)==row['bytes'] and sha(data)==row['sha256'],'source pin changed '+n)
 need(sha(read(ROOT/'src/bounded_native_entry.py',MIB))==p['guardSHA256'] and sha(read(ROOT/'EXECUTION-PINS.json',MIB))==p['closureSHA256'],'exact execution closure mismatch')
 return p,m
def seek_rows(b,expected=None):
 need(len(b)>=25 and len(b)<=FILE_LIMIT and b.startswith(ZMAGIC),'stock native ZSTD stream required')
 n,flags,magic=struct.unpack_from('<IBI',b,len(b)-9);need(0<n<8192 and flags==0 and magic==SEEK,'stock seek table footer flags')
 i=len(b)-9-8*n-8;need(i>=4,'seek table bounds')
 skip,size=struct.unpack_from('<II',b,i);need(skip==SKIP and size==8*n+9,'stock seek frame')
 rows=[list(struct.unpack_from('<II',b,i+8+8*j)) for j in range(n)];raw_size=sum(d for c,d in rows)
 need(sum(c for c,d in rows)==i and all(c>0 and d>0 for c,d in rows) and 12<raw_size<=RAW_LIMIT,'bounded complete seek table')
 if expected is not None:need(raw_size==expected,'exact decoded size mismatch')
 return rows,i,raw_size
def unpack(b,expected=None):
 rows,end,total=seek_rows(b,expected);out=bytearray(total);p=q=0
 for c,d in rows:
  r=z.ZstdDecompressor().decompress(b[p:p+c],max_output_size=d,allow_extra_data=False);need(len(r)==d,'stock data-frame exact size')
  out[q:q+d]=r;p+=c;q+=d
 need(p==end and q==total and out.startswith(b'BLENDER-v403'),'complete stock Blender 4.3 little-endian 64 bit raw decode')
 return out,rows
def inventory(data):
 pos=12;out=[];wanted=None
 while pos+24<=len(data):
  code,n,old,sd,nr=struct.unpack_from('<4sIQii',data,pos);p=pos+24;end=p+n;need(p<=end<=len(data),'stock Blender block bounds')
  out.append((code,p,end,sd,nr))
  if code==b'DNA1':need(wanted is None,'single SDNA table');wanted=bytes(data[p:end])
  if code==b'ENDB':
   need(n==0 and wanted is not None and end==len(data),'complete raw ENDB, unique SDNA required');return out,wanted
  pos=end
 raise RuntimeError('missing ENDB')
def structures(d):
 o=0
 def tag(t):
  nonlocal o
  need(d[o:o+4]==t,'unexpected stock SDNA tag');o+=4
 def count():
  nonlocal o
  n=struct.unpack_from('<I',d,o)[0];o+=4;need(n<16384,'SDNA cap');return n
 def names(t):
  nonlocal o
  tag(t);n=count();xs=[]
  for _ in range(n):e=d.index(b'\0',o);xs.append(d[o:e]);o=e+1
  o=(o+3)//4*4;return xs
 tag(b'SDNA');f=names(b'NAME');t=names(b'TYPE');tag(b'TLEN');sizes=struct.unpack_from('<'+'H'*len(t),d,o);o=(o+2*len(t)+3)//4*4
 tag(b'STRC');n=count();forms=[]
 for _ in range(n):
  k,num=struct.unpack_from('<HH',d,o);o+=4;need(num<800,'SDNA field count')
  rows=[]
  for _ in range(num):
   ti,fi=struct.unpack_from('<HH',d,o);o+=4;rows.append((t[ti],f[fi]))
  forms.append((t[k],sizes[k],rows))
 return forms
def strip(raw,slug,edition):
 blocks,dna=inventory(raw);forms=structures(dna)
 expected=re.compile(rb'^/workspace/shared/rare-trees-dec25/'+re.escape(slug.encode())+rb'/'+re.escape(edition.encode())+rb'/deliver/\.slot-[a-zA-Z0-9._-]{6,22}/home/?$')
 clean=bytearray(raw);updates=[]
 for code,p,end,sd,nr in blocks:
  if code!=b'DATA':continue
  need(0<=sd<len(forms),'unknown SDNA block')
  name,size,fields=forms[sd]
  if name!=b'FileSelectParams':continue
  need((size,nr,end-p)==(2088,1,2088) and fields[:2]==[(b'char',b'title[96]'),(b'char',b'dir[1090]')],'stock FileSelectParams structure changed')
  i=p+96;j=i+1090;current=raw[i:j]
  if not current.startswith(b'/'):continue
  head,sep,tail=current.partition(b'\0')
  need(sep and expected.fullmatch(head) and not any(tail),'unexpected absolute factory FileSelectParams field; held without exposing path')
  clean[i:j]=bytes(1090)
  updates.append({'block':'FileSelectParams','field':'dir[1090]','offset':i,'beforeLength':len(head),'afterLength':0,'replacement':'empty full field, no replacement path'})
 need(len(updates)==1,'require exactly one provenance-matched transient browser field')
 i=updates[0]['offset'];j=i+1090
 need(memoryview(clean)[:i]==memoryview(raw)[:i] and memoryview(clean)[j:]==memoryview(raw)[j:] and clean[i:j]==bytes(1090),'all outside-field bytes exact')
 need(inventory(clean)==(blocks,dna),'stock block layout/DNA changed')
 need(all(k not in clean for k in PATHS),'unexpected known local path needle outside neutral field')
 changed=sum(a!=b for a,b in zip(raw[i:j],clean[i:j]));need(0<changed==updates[0]['beforeLength'],'precise metadata change count')
 return clean,updates,changed
def pack(clean):
 c=z.ZstdCompressor(level=12,threads=0,write_checksum=True,write_content_size=True).compress(clean)
 b=c+struct.pack('<IIIIIBI',SKIP,17,len(c),len(clean),1,0,SEEK)
 need(len(b)<=FILE_LIMIT,'compact stock file beyond bounded format size; held')
 actual,rows=unpack(b,len(clean));need(actual==clean and len(rows)==1,'stock single-frame byte-identical decode required')
 return b,rows
def source_author(p,a):
 for h in (a.source_sha256,a.author_receipt_sha256,a.author_log_sha256):need(valid(h),'explicit future actual receipt/original/log SHA mandatory')
 n=p['stem'];orig=ROOT/'deliver'/(n+'.blend');receipt=ROOT/'deliver'/(n+'.author.json');log=ROOT/'deliver'/(n+'.author.log')
 b=read(orig);ar=read(receipt,MIB);audit=read(log,8*MIB)
 need(sha(b)==a.source_sha256 and sha(ar)==a.author_receipt_sha256 and sha(audit)==a.author_log_sha256,'future actual author receipt/original/log pins mismatch')
 r=json.loads(ar);first,last=json.loads(audit.splitlines()[0]),json.loads(audit.splitlines()[-1])
 need(r['species']==p['slug'] and r['taxon']==p['taxon'] and r['blenderVersion']=='4.3.2' and r['nativeSceneSHA256']==a.source_sha256 and r['nativeSceneBytes']==len(b) and r['hostIndependentAssetFiles']==0 and r['framesAuthored']==672 and r['authoredClockFPS']==24 and r['executedBeautyFrames']==0,'actual author receipt metadata invalid')
 mm=r['model'];actual=(mm['axisCount'],mm['woodVertices'],mm['woodPolygons'],len(mm['woodKeyFrames']),mm['cambialSharedVertexGraftCount'],mm['organStationCount'],mm['rootAxisCount'],mm['graftedPrimaryRoots'],mm['majorBoughs'])
 need(actual==p['counts'],'actual native receipt topology differs from exact source candidate')
 bark=mm['outerBarkMaturitySource'];need(bark['localAttributeNames']==['Bark maturation starts at','Bark maturation span','Bark root tissue weight'] and bark['pointCount']==221272 and bark['youngToOldClockHeldAt']==282 and bark['sourceStationReachBased'] is True and bark['geometryUnchanged'] is True and bark['notAClaimOfInternalBarkAnatomy'] is True,'actual C2.2.1 juvenile bark author receipt mismatch')
 expected=json.loads(read(ROOT.parent/'revision-c2-2-juvenile-bark'/'proof/LOCAL-BARK-AGE-SOURCE-CHECK.json',MIB));need(bark['startFramesRange']==expected['startRange'] and bark['windowRange']==expected['windowRange'],'actual bark source field bounds mismatch')
 need(first['kind']=='author' and first['pinManifestSHA256']==p['closureSHA256'] and first['binarySHA256']==STOCK and first['asAndProcessRssUpperBoundBytes']==5*GIB//2 and first['fileCapBytes']==FILE_LIMIT and first['wallBudgetSec']==260 and len(set(first['CPUs']))==2 and first['network']=='mandatory child unprivileged seccomp; no fallback' and last['exit']==0 and last['outputExists'] is True and 0<last['wallSeconds']<=265,'actual original guard receipt failure or mismatch')
 need(0<r['processRssPeakKiB']<=5*GIB//2//1024,'invalid actual native RSS')
 need(0<r['runtimeSeconds']<=last['wallSeconds']+1,'authored monotonic receipt inconsistent; hold and disclose guard wall instead of changing')
 need(not any(k in ar for k in PATHS),'author report has local data; do not publish')
 return b,ar,r,{'actualGuardWallSeconds':last['wallSeconds'],'actualAuthorReceiptSeconds':r['runtimeSeconds'],'actualRSSPeakKiB':r['processRssPeakKiB'],'authorLogSHA256PrivateOnly':a.author_log_sha256,'authorReceiptSHA256':a.author_receipt_sha256,'sourceGuardSHA256':p['guardSHA256']}
def resource_guard(writes,raw_size=0):
 avail=next(int(l.split()[1])*1024 for l in Path('/proc/meminfo').read_text().splitlines() if l.startswith('MemAvailable:'))
 need(avail>=5*GIB,'reserve available memory first')
 if writes:need(shutil.disk_usage(ROOT).free>600*MIB+raw_size+2*FILE_LIMIT,'reserve raw + compact + exact parts + 600MiB headroom')
def output_paths(p):
 n=p['stem'];s=ROOT/'sanitized-v1';c=ROOT/'compressed-portable-v1';parts=c/'parts-v1'
 return n,s,c,parts,s/(n+'.portable.blend'),s/(n+'.metadata-only.json'),c/(n+'.portable.blend'),c/(n+'.compression-only.json'),c/(n+'.split-receipt.json')
def preflight(p,m):
 n,s,c,parts,*rest=output_paths(p)
 need(not any(q.exists() or q.is_symlink() for q in (s,c,ROOT/'PORTABLE-SPLIT-PUBLICATION-v1.json')),'existing candidate portable outputs; no overwrite')
 return {'candidate':n,'sourcePinsMatched':True,'sourceManifestSHA256':p['sourceSHA256'],'guardSHA256':p['guardSHA256'],'codec':z.__version__,'nativeAuthorPending':not all((ROOT/'deliver'/(n+x)).is_file() for x in ('.blend','.author.json','.author.log')),'futureActualPinsRequired':['source SHA256','author receipt SHA256','guard private log SHA256'],'nativeStarted':False,'portableOutputProduced':False}
def materialize(p,m,a,write):
 n,s,c,parts,rawpath,metapath,compactpath,packpath,splitpath=output_paths(p)
 preflight(p,m)
 old,ar,author,guard=source_author(p,a);_,_,raw_size=seek_rows(old);resource_guard(write,raw_size)
 raw,rows=unpack(old);clean,changes,count=strip(raw,p['slug'],ROOT.name)
 rawsha=sha(clean);originaldec=sha(raw)
 metaj={'species':p['slug'],'edition':ROOT.name,'sourceManifestSHA256':p['sourceSHA256'],'sealedOriginalSHA256':a.source_sha256,'sealedOriginalBytes':len(old),'originalDecodedSHA256':originaldec,'candidateUncompressedNativeSHA256':rawsha,'candidateBytes':len(clean),'changes':changes,'changedByteCount':count,'bytesOutsideFieldUnchanged':True,'sameStockBLENDERSDNAAndBlockInventory':True,'knownLocalPathNeedlesAbsent':True,'actualAuthorProof':guard,'nativeReopenPerformed':False,'originalCloudSaveUnchanged':True}
 if not write:print(json.dumps(metaj,sort_keys=True));return
 # Strict new isolated output directories. Partial on failure is retained.
 s.mkdir();c.mkdir();parts.mkdir()
 write_new(rawpath,clean);write_new(metapath,blob(metaj))
 b,packrows=pack(clean);write_new(compactpath,b)
 packed=read(compactpath);dec,newrows=unpack(packed,len(clean))
 need(packed==b and dec==clean and newrows==packrows,'full native readback byte equality')
 packj={'format':'one stock Blender-native ZSTD frame + stock seek table, not ZIP','encoder':'zstandard 0.25.0 level12 one thread checksum/content size','sourceManifestSHA256':p['sourceSHA256'],'metadataOnlyReceiptSHA256':sha(read(metapath,MIB)),'authorReceiptSHA256':a.author_receipt_sha256,'originalNativeSHA256':a.source_sha256,'neutralRawSHA256':rawsha,'neutralRawBytes':len(clean),'compressedSHA256':sha(b),'compressedBytes':len(b),'seekRows':packrows,'originalAndNeutralPreserved':True,'fullDecodedBytesEqualNeutralRaw':True,'nativeReopenPerformed':False}
 write_new(packpath,blob(packj));partrows=[]
 for index,k in enumerate(range(0,len(b),PART),1):
  q=parts/(compactpath.name+f'.part{index:02d}');chunk=b[k:k+PART];write_new(q,chunk);partrows.append({'name':q.name,'order':index,'offset':k,'bytes':len(chunk),'sha256':sha(chunk)})
 splitj={'format':'ordered raw byte parts of one stock native .blend; parts are not editable files individually','sourceManifestSHA256':p['sourceSHA256'],'authorReceiptSHA256':a.author_receipt_sha256,'metadataOnlyReceiptSHA256':sha(read(metapath,MIB)),'compressionOnlyReceiptSHA256':sha(read(packpath,MIB)),'originalPrivateNativeSHA256':a.source_sha256,'canonicalCompactSHA256':sha(b),'canonicalCompactBytes':len(b),'neutralDecodedSHA256':rawsha,'neutralDecodedBytes':len(clean),'maximumPartBytes':PART,'parts':partrows,'fullPackedByteReassemblyEqualsExactExistingCompact':True,'fullNativeDecodedByteEqualityToExistingNeutralRaw':True,'nativeReopenAlreadyVerifiedSeparately':False,'noFullBlendPublicationClaim':True}
 joined,redecoded=verify_parts(p,splitj);need(joined==b and redecoded==clean and read(rawpath,RAW_LIMIT)==clean,'full fresh part reconstruction exact packed and decoded byte equality')
 need(sha(read(ROOT/'deliver'/(n+'.blend')))==a.source_sha256 and sha(read(ROOT/'deliver'/(n+'.author.json'),MIB))==a.author_receipt_sha256 and sha(read(ROOT/'deliver'/(n+'.author.log'),8*MIB))==a.author_log_sha256,'original author/output modified')
 write_new(splitpath,blob(splitj))
 paths=[ROOT/'deliver'/(n+'.author.json'),metapath,packpath,splitpath,Path(__file__).resolve(),*[parts/x['name'] for x in partrows]]
 manifest={'publicationBase':m['publicationBase'],'sourceManifestSHA256':p['sourceSHA256'],'privateOriginalSHA256':a.source_sha256,'canonicalCompactSHA256':sha(b),'neutralDecodedSHA256':rawsha,'splitReceiptSHA256':sha(read(splitpath,MIB)),'nativeReopenPending':True,'noDirectFullBlendPublicationClaim':True,'files':{x.relative_to(ROOT).as_posix():{'bytes':x.stat().st_size,'sha256':sha(read(x,FILE_LIMIT))} for x in paths}}
 write_new(ROOT/'PORTABLE-SPLIT-PUBLICATION-v1.json',blob(manifest));print(json.dumps(manifest,sort_keys=True))
def verify_parts(p,receipt):
 n,s,c,parts,rawpath,meta,compact,packreceipt,splitpath=output_paths(p)
 need(parts.is_dir() and not parts.is_symlink() and receipt['sourceManifestSHA256']==p['sourceSHA256'],'expected exact part directory and source')
 need(sha(read(meta,MIB))==receipt['metadataOnlyReceiptSHA256'] and sha(read(packreceipt,MIB))==receipt['compressionOnlyReceiptSHA256'],'split metadata/compression source receipt mismatch')
 mm=strict_json(meta);pp=strict_json(packreceipt)
 need(mm['sealedOriginalSHA256']==receipt['originalPrivateNativeSHA256'] and mm['candidateUncompressedNativeSHA256']==receipt['neutralDecodedSHA256'] and mm['bytesOutsideFieldUnchanged'] is True and mm['sameStockBLENDERSDNAAndBlockInventory'] is True and pp['compressedSHA256']==receipt['canonicalCompactSHA256'] and pp['neutralRawSHA256']==receipt['neutralDecodedSHA256'] and pp['fullDecodedBytesEqualNeutralRaw'] is True,'exact receipt chain mismatch')
 slots=receipt['parts'];need(0<len(slots)<=((FILE_LIMIT+PART-1)//PART) and receipt['maximumPartBytes']==PART,'bounded part roster')
 names=[compact.name+f'.part{i:02d}' for i in range(1,len(slots)+1)]
 need(sorted(q.name for q in parts.iterdir())==names,'exact ordered part roster')
 chunks=[];offset=0
 for i,row in enumerate(slots,1):
  want=min(PART,receipt['canonicalCompactBytes']-offset)
  need(row['name']==names[i-1] and row['order']==i and row['offset']==offset and row['bytes']==want and 0<want<=PART,'ordered offset/size mismatch')
  b=read(parts/row['name'],PART);need(len(b)==want and sha(b)==row['sha256'],'exact part bytes mismatch');chunks.append(b);offset+=want
 joined=b''.join(chunks);need(offset==receipt['canonicalCompactBytes'] and sha(joined)==receipt['canonicalCompactSHA256'],'complete packed byte identity failed')
 raw,rows=unpack(joined,receipt['neutralDecodedBytes']);need(len(rows)==1 and sha(raw)==receipt['neutralDecodedSHA256'],'full decoded neutral hash mismatch')
 need(all(k not in raw for k in PATHS),'unexpected known local path needle after part reassembly')
 inventory(raw)
 return joined,raw
def reference():
 # Independent read-only actual prior C2 exact source comparison. No output.
 d=ROOT.parent.parent/'rising-sun-redbud/revision-c2-rootplate';n='Rising-Sun-Redbud-Cambial-Rootplate-C2'
 old=read(d/'deliver'/(n+'.blend'));need(sha(old)=='79dd64aa6644eff305a08b245cf63ee6da8c473b6ced61319555dcce14ccb914','exact read-only reference source')
 raw,_=unpack(old);clean,changes,count=strip(raw,'rising-sun-redbud','revision-c2-rootplate')
 sealed=read(d/'sanitized-v1'/(n+'.portable.blend'),RAW_LIMIT);need(clean==sealed and sha(clean)=='1635d6f53bfe5959e70c788e096673175401cdc9ba437880874a4ce2127a5f3f' and count==102,'prior exact neutral code replay mismatch')
 packed=read(d/'compressed-portable-v1'/(n+'.portable.blend'));decoded,rows=unpack(packed,len(clean));need(decoded==clean and len(rows)==1 and sha(packed)=='85c5493747c46a8d25e226f472c817892035e353c48eeb784b631b7b39f7ab21','prior stock compact decode mismatch')
 rebuilt,rebuiltrows=pack(clean);need(rebuilt==packed and rebuiltrows==rows,'prior stock encoder exact full-byte replay mismatch')
 print(json.dumps({'reference':'original exact published Redbud C2', 'privateOriginalSHA256':sha(old),'neutralSHA256':sha(clean),'compactSHA256':sha(packed),'metadataBytesChanged':count,'completeNeutralByteReplay':True,'stockSingleFrameFullDecodedEquality':True,'stockEncoderRebuiltExactPackedBytesInMemory':True,'nativeStarted':False,'newCandidatePortableProduced':False},sort_keys=True))
def main():
 q=argparse.ArgumentParser();q.add_argument('operation',choices=('preflight','inspect','materialize','verify','reconstruct','reference'))
 for opt in ('source-sha256','author-receipt-sha256','author-log-sha256','split-receipt-sha256','canonical-sha256','neutral-sha256'):q.add_argument('--'+opt)
 q.add_argument('--permit',choices=[TOKEN]);q.add_argument('--output',type=Path);a=q.parse_args()
 p,m=spec()
 if a.operation in ('preflight','reference'):
  need(all(v is None for k,v in vars(a).items() if k!='operation'),'read-only preparation/reference uses no native author input')
  if a.operation=='preflight':print(json.dumps(preflight(p,m),sort_keys=True))
  else:resource_guard(False);reference()
  return
 need(a.permit==TOKEN,'exact coordinated portable source-only permit; no native execution allowed')
 # This source-only memory-sized operation shares the existing sole lane;
 # fail now rather than compete with another native job. No fallback.
 with open('/tmp/anuxeve-native.lock','a+') as lock:
  try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('HELD: shared author/portable memory lane occupied')
  p,m=spec();resource_guard(False)
  if a.operation in ('inspect','materialize'):
   need(all(v is None for v in (a.split_receipt_sha256,a.canonical_sha256,a.neutral_sha256,a.output)),'exact author binding operation only')
   materialize(p,m,a,a.operation=='materialize');return
  need(all(v is None for v in (a.source_sha256,a.author_receipt_sha256,a.author_log_sha256)) and all(valid(v) for v in (a.split_receipt_sha256,a.canonical_sha256,a.neutral_sha256)),'verify independent exact part digests')
  *_,sp=output_paths(p);br=read(sp,MIB);need(sha(br)==a.split_receipt_sha256,'exact split receipt pin')
  r=json.loads(br);need(r['canonicalCompactSHA256']==a.canonical_sha256 and r['neutralDecodedSHA256']==a.neutral_sha256,'exact reconstructed byte pins')
  b,raw=verify_parts(p,r)
  if a.operation=='reconstruct':
   d=a.output;need(d and d.is_absolute() and d.name==p['stem']+'.portable.blend' and d.parent.is_dir() and not d.parent.is_symlink() and not d.resolve().is_relative_to(ROOT),'fresh independent output outside sealed candidate only')
   need(shutil.disk_usage(d.parent).free>600*MIB+len(b),'disk reserve before reconstruct');write_new(d,b);reopened,_=unpack(read(d),len(raw));need(reopened==raw,'independent reconstructed exact decode')
  else:need(a.output is None,'verify does not write')
  print(json.dumps({'exactPackedSHA256':sha(b),'exactDecodedSHA256':sha(raw),'exactPackedBytes':len(b),'exactDecodedBytes':len(raw),'partCount':len(r['parts']),'fullStockByteReassemblyPassed':True,'actualNativeReopenPerformed':False,'nativeStarted':False},sort_keys=True))
if __name__=='__main__':main()
