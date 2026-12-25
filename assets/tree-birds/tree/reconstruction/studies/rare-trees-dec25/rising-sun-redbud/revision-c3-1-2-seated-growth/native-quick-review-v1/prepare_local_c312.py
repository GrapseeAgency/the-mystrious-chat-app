#!/usr/bin/env python3
"""C312 future exact local-only portable binding. No bpy, parts, upload or ref."""
import argparse,hashlib,json,re,shutil,struct,sys
from pathlib import Path
import zstandard as z
ROOT=Path(__file__).resolve().parents[1];Q=Path(__file__).resolve().parent
N='Rising-Sun-Redbud-Cambial-Rootplate-C3-1-2-Seated-Growth'
SOURCE='221027dcecb1b61b9c55dfdb9f4d3aa94764434727017d7df6a525b37c83f20b'
GUARD='047ca5e5e2ee965525f06e64a2f25468e576c16898b1d07013c62ef2a52433bd'
CLOSURE='9827dd55af3b8e6d325def7115e82b7c5964e37cf666dbaa971e4aa746aef6f6'
STOCK='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
PROOF='369a0c946faac16c8ca1d1a6169bcc9d32ea9a8cea9ed4ec9327715edf62ea72'
QUICK='d59e894e4e08cf6ccf6d4a2e9133297b5753d418ab05daad3b78022d066b3e1e'
GIB=1024**3;MIB=1024**2;FILE_LIMIT=128*MIB;RAW_LIMIT=256*MIB
ZMAGIC=b'\x28\xb5\x2f\xfd';SKIP=0x184D2A5E;SEEK=0x8F92EAB1
PATHS=(b'/workspace/',b'/home/',b'/root/',b'/tmp/',b'\\Users\\',b'file:///')
TOKEN='ROOT_GRANTED_C312_EXACT_LOCAL_PORTABLE_ONLY'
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

def h(p,cap=MIB):return sha(read(p,cap))
def pins():
 need(ROOT.name=='revision-c3-1-2-seated-growth' and ROOT.parent.name=='rising-sun-redbud' and z.__version__=='0.25.0','exact candidate and codec')
 m=ROOT/'SOURCE-CHECKPOINT-C3-1-2.json';need(h(m)==SOURCE and h(ROOT/'src/bounded_native_entry.py')==GUARD and h(ROOT/'EXECUTION-PINS.json')==CLOSURE,'sealed source closure mismatch')
 j=strict_json(m);need(all(h(ROOT/n,FILE_LIMIT)==v['sha256'] and (ROOT/n).stat().st_size==v['bytes'] for n,v in j['files'].items()),'exact source file changed')
 need(h(ROOT/'proof/SEATED-GROWTH-SOURCE-CHECK.json')==PROOF and h(Q/'QUICK-GROWTH-OPTICS-AND-PRIOR-ART.json')==QUICK,'exact source geometry/optics proof')
 return j
def main():
 need(sys.flags.isolated and not sys.flags.optimize,'invoke python -I -B')
 p=argparse.ArgumentParser();p.add_argument('operation',choices=('preflight','materialize'))
 p.add_argument('--permit',choices=(TOKEN,));p.add_argument('--source-sha256');p.add_argument('--author-sha256');p.add_argument('--private-guard-sha256');a=p.parse_args()
 source=pins()
 if a.operation=='preflight':
  need(all(v is None for k,v in vars(a).items() if k!='operation'),'source-only no future pin required')
  print(json.dumps({'sourcePinsMatched':True,'nativeStarted':False,'localOnly':True,'candidate':N,'codec':z.__version__},sort_keys=True));return
 need(a.permit==TOKEN and all(valid(x) for x in (a.source_sha256,a.author_sha256,a.private_guard_sha256)),'explicit root local-only materialization permit and actual source/receipt/log SHA')
 orig=ROOT/'deliver'/(N+'.blend');author=orig.with_name(N+'.author.json');log=orig.with_name(N+'.author.log')
 old,ar,audit=read(orig),read(author,MIB),read(log,8*MIB)
 need(sha(old)==a.source_sha256 and sha(ar)==a.author_sha256 and sha(audit)==a.private_guard_sha256,'actual sealed native source/author/private guard mismatch')
 j=json.loads(ar);first,last=json.loads(audit.splitlines()[0]),json.loads(audit.splitlines()[-1]);model=j['model']
 need(j['species']=='rising-sun-redbud' and j['taxon']=="Cercis canadensis 'JN2'" and j['blenderVersion']=='4.3.2' and j['nativeSceneSHA256']==sha(old) and j['nativeSceneBytes']==len(old) and j['hostIndependentAssetFiles']==0 and j['framesAuthored']==672 and j['authoredClockFPS']==24 and j['executedBeautyFrames']==0,'actual author receipt not exact')
 need(tuple(model[k] for k in ('axisCount','woodVertices','woodPolygons','cambialSharedVertexGraftCount','organStationCount','rootAxisCount','graftedPrimaryRoots','majorBoughs'))==(2112,99506,93591,191,23266,17,4,10),'actual source geometry receipt differs')
 growth=strict_json(ROOT/'proof/SEATED-GROWTH-SOURCE-CHECK.json');quick=strict_json(Q/'QUICK-GROWTH-OPTICS-AND-PRIOR-ART.json')
 dates=[x['frame'] for x in growth['newSyncPointDeckHashes'][0]['nativeFloat32PointPoseHashes']]
 need(len(dates)==35 and model['woodKeyFrames']==dates and model['syncedWoodAndOrganPoseDates']==dates and model['originalConservativeCameraBirthWitnessCount']==108,'actual seated growth source dates')
 bark=model['outerBarkMaturitySource'];need(bark['pointCount']==99506 and bark['localAttributeNames']==list(('Bark maturation starts at','Bark maturation span','Bark root tissue weight')) and bark['startFramesRange']==[29.,310.] and bark['windowRange']==[94.,158.] and bark['youngToOldClockHeldAt']==282,'actual native exterior bark source')
 need(first['kind']=='author' and first['pinManifestSHA256']==CLOSURE and first['binarySHA256']==STOCK and first['asAndProcessRssUpperBoundBytes']==5*GIB//2 and first['fileCapBytes']==FILE_LIMIT and first['wallBudgetSec']==260 and len(set(first['CPUs']))==2 and first['network']=='mandatory child unprivileged seccomp; no fallback' and last['exit']==0 and last['outputExists'] is True and 0<last['wallSeconds']<=265,'actual existing guard limits/source mismatch')
 need(0<j['runtimeSeconds']<=last['wallSeconds']+1 and 0<j['processRssPeakKiB']<=5*GIB//2//1024 and not any(x in ar for x in PATHS),'actual native report safe and consistent')
 rawdir=ROOT/'sanitized-v1';compdir=ROOT/'compressed-portable-v1';out=ROOT/'proof-native-c312';bind=Q/'NATIVE-REOPEN-PINS.json'
 need(all(not q.exists() and not q.is_symlink() for q in (rawdir,compdir,out,bind)),'fresh local-only exact outputs; no replacement/retry')
 _,_,rawsize=seek_rows(old)
 av=next(int(x.split()[1])*1024 for x in Path('/proc/meminfo').read_text().splitlines() if x.startswith('MemAvailable:'))
 need(av>=5*GIB and shutil.disk_usage(ROOT).free>600*MIB+rawsize+FILE_LIMIT,'require actual free host and disk, no new split copies')
 raw,rows=unpack(old);clean,changes,count=strip(raw,'rising-sun-redbud',ROOT.name)
 compact,seek=pack(clean)
 rawdir.mkdir();compdir.mkdir();out.mkdir()
 rawfile=rawdir/(N+'.portable.blend');compactfile=compdir/(N+'.portable.blend');meta=rawdir/(N+'.metadata-only.json');packreceipt=compdir/(N+'.compression-only.json')
 write_new(rawfile,clean);write_new(compactfile,compact)
 again=read(compactfile);dec,rs=unpack(again,len(clean));need(again==compact and dec==clean and rs==seek and read(rawfile,RAW_LIMIT)==clean,'complete exact local packed and decoded byte readback')
 mm={'sourceManifestSHA256':SOURCE,'sealedOriginalSHA256':sha(old),'unsafeOriginalDecodedSHA256':sha(raw),'candidateUncompressedNativeSHA256':sha(clean),'candidateBytes':len(clean),'changes':changes,'changedByteCount':count,'bytesOutsideFieldUnchanged':True,'sameStockBLENDERSDNAAndBlockInventory':True,'knownLocalPathNeedlesAbsent':True,'actualAuthorReceiptSHA256':sha(ar),'originalPreserved':True,'nativeReopenPerformed':False}
 write_new(meta,blob(mm));pp={'format':'stock Blender one ZSTD frame + stock seek table','codec':'zstandard 0.25.0 level12 one thread checksum/content size','sourceManifestSHA256':SOURCE,'metadataOnlyReceiptSHA256':h(meta),'originalNativeSHA256':sha(old),'neutralRawSHA256':sha(clean),'neutralRawBytes':len(clean),'compressedSHA256':sha(compact),'compressedBytes':len(compact),'fullDecodedBytesEqualNeutralRaw':True,'seekRows':seek,'nativeReopenPerformed':False,'localOnlyNoPartsOrUpload':True}
 write_new(packreceipt,blob(pp));rp=model['rootPlateCameraSourceWitness'];prev=ROOT.parent/'revision-c3-grounded-litter/portable-preparation-v1/JUVENILE-ROOT-SOURCE-OPTICS.json'
 need(h(prev)=='7ab6fbf9d34029141a2840a5dab6d02f72cdcb33825a9e6ff1703904563b0213','earlier root optics pin')
 oldcam=strict_json(prev)['existingMatureCamera']
 need(rp['eye']==oldcam['eye'] and rp['aim']==oldcam['aim'] and rp['lensMM']==oldcam['lensMM'] and rp['cameraDistanceM']==oldcam['distanceM'],'actual original mature root camera retained')
 b={'sourceManifestSHA256':SOURCE,'sourceGuardSHA256':GUARD,'executionClosureSHA256':CLOSURE,'stockBlenderSHA256':STOCK,'originalNativeSHA256':sha(old),'originalNativeBytes':len(old),'actualAuthorReceiptSHA256':sha(ar),'actualPrivateGuardLogSHA256':sha(audit),'guardWallSeconds':last['wallSeconds'],'authorWallSeconds':j['runtimeSeconds'],'actualAuthorRSSPeakKiB':j['processRssPeakKiB'],'metadataOnlyReceiptSHA256':h(meta),'compressionOnlyReceiptSHA256':h(packreceipt),'neutralRawSHA256':sha(clean),'neutralRawBytes':len(clean),'compactSHA256':sha(compact),'compactBytes':len(compact),'sourceGrowthProofSHA256':PROOF,'quickSourceOpticsSHA256':QUICK,'matureRootSourceOptics':{k:rp[k] for k in ('eye','aim','lensMM','cameraDistanceM','rootPlateVisibleNDC')},'sourceBarkFieldHashes':growth['barkFieldHashesExact'],'actualNativeReopenPerformed':False,'actualOpticalProofPerformed':False,'localOnlyNoOpaqueTransfer':True,'helperSHA256':h(Path(__file__).resolve()),'probeSHA256':h(Q/'probe_c312_stock.py'),'wrapperSHA256':h(Q/'run_c312_stock.py')}
 need(h(orig,FILE_LIMIT)==a.source_sha256 and h(author)==a.author_sha256 and h(log,8*MIB)==a.private_guard_sha256,'original preserved')
 write_new(bind,blob(b))
 manifest={'publicationBase':source['publicationBase'],'sourceManifestSHA256':SOURCE,'actualPrivateOriginalNativeSHA256':a.source_sha256,'localCompactSHA256':sha(compact),'exactActualLocalPortableProofOnly':True,'binaryAndPrivateLogExcluded':True,'files':{p.relative_to(ROOT).as_posix():{'bytes':p.stat().st_size,'sha256':h(p)} for p in (author,meta,packreceipt,bind)}}
 write_new(Q/'C312-LOCAL-READABLE-PUBLICATION.json',blob(manifest))
 print(json.dumps({'bindingSHA256':h(bind),'compactSHA256':sha(compact),'compactBytes':len(compact),'neutralRawSHA256':sha(clean),'neutralRawBytes':len(clean),'localReadableManifestSHA256':h(Q/'C312-LOCAL-READABLE-PUBLICATION.json'),'noNativeLaunchOrUpload':True},sort_keys=True))
if __name__=='__main__':main()
