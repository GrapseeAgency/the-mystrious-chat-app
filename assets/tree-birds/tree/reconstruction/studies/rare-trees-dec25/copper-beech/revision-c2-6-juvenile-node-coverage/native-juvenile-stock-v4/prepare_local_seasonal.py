#!/usr/bin/env python3
"""Future local-only stock-format portable binding, never native or transfer."""
import argparse,hashlib,json,re,shutil,struct,sys
from pathlib import Path
import zstandard as z
ROOT=Path(__file__).resolve().parents[1];Q=Path(__file__).resolve().parent
STOCK='23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4'
EXPECTED={'revision-c2-6-juvenile-node-coverage': '09946f3cac5da84a960c95a156aadee4c2a2a9429fa9ff00bcc23fdcdd26181c'}
GIB=1024**3;MIB=1024**2;FILE_LIMIT=128*MIB;RAW_LIMIT=256*MIB
ZMAGIC=b'\x28\xb5\x2f\xfd';SKIP=0x184D2A5E;SEEK=0x8F92EAB1
PATHS=(b'/workspace/',b'/home/',b'/root/',b'/tmp/',b'\\Users\\',b'file:///')
TOKEN='ROOT_GRANTED_SEASONAL_EXACT_LOCAL_PORTABLE_ONLY'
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
 need(ROOT.name in EXPECTED and z.__version__=='0.25.0','exact pinned candidate & stock codec')
 e=Q/'EXPECTED-STOCK-SEASONAL-READBACK.json';need(h(e)==EXPECTED[ROOT.name],'exact expected readback')
 x=strict_json(e);need(h(Q/'JUVENILE-CAMBIUM-SUPPLEMENT.json')==x['juvenileCambiumSupplementSHA256'] and h(Q/'juvenile_native_checks.py')==x['juvenileNativeChecksSHA256'],'exact new native local proof source');m=ROOT/x['sourceManifestName'];need(x['edition']==ROOT.name and x['species']==ROOT.parent.name and h(m)==x['sourceManifestSHA256'] and h(ROOT/'src/bounded_native_entry.py')==x['guardSHA256'] and h(ROOT/'EXECUTION-PINS.json')==x['executionClosureSHA256'] and x['stockBlenderSHA256']==STOCK,'exact source closure')
 j=strict_json(m);need(all(h(ROOT/n,FILE_LIMIT)==v['sha256'] and (ROOT/n).stat().st_size==v['bytes'] for n,v in j['files'].items()),'any exact author source member altered')
 return x,j
def main():
 need(sys.flags.isolated and not sys.flags.optimize,'invoke python -I -B')
 p=argparse.ArgumentParser();p.add_argument('operation',choices=('preflight','materialize'))
 p.add_argument('--permit',choices=(TOKEN,));p.add_argument('--source-sha256');p.add_argument('--author-sha256');p.add_argument('--private-guard-sha256');a=p.parse_args()
 e,source=pins();N=e['nativeFileStem']
 if a.operation=='preflight':
  need(all(v is None for k,v in vars(a).items() if k!='operation'),'preflight is only read-only source check')
  print(json.dumps({'sourcePinsMatched':True,'candidate':N,'expectedStockProofSHA256':EXPECTED[ROOT.name],'nativeStarted':False,'localOnly':True,'codec':z.__version__},sort_keys=True));return
 need(a.permit==TOKEN and all(valid(x) for x in (a.source_sha256,a.author_sha256,a.private_guard_sha256)),'explicit separate parent local-only materialization permit, actual author SHA')
 orig=ROOT/'deliver'/(N+'.blend');author=orig.with_name(N+'.author.json');log=orig.with_name(N+'.author.log')
 old,ar,audit=read(orig),read(author,MIB),read(log,8*MIB);need(sha(old)==a.source_sha256 and sha(ar)==a.author_sha256 and sha(audit)==a.private_guard_sha256,'actual new local native source pins')
 j=json.loads(ar);first,last=json.loads(audit.splitlines()[0]),json.loads(audit.splitlines()[-1]);model=j['model'];expected=e['actualExpectedModelCounts'];date=e['actualExpectedWoodDates'];bee=e['species']=='copper-beech'
 need(j['species']==e['species'] and j['taxon']==("Fagus sylvatica 'Purpurea' (Purple-leaved Group)" if bee else "Cercis canadensis 'JN2'") and j['blenderVersion']=='4.3.2' and j['nativeSceneSHA256']==sha(old) and j['nativeSceneBytes']==len(old) and j['hostIndependentAssetFiles']==0 and j['framesAuthored']==672 and j['authoredClockFPS']==24 and j['executedBeautyFrames']==0,'actual new author metadata')
 keys={'axisCount':'axes','woodVertices':'woodVertices','woodPolygons':'woodPolygons','cambialSharedVertexGraftCount':'sharedGrafts','organStationCount':'totalStations','rootAxisCount':'rootAxisCount','graftedPrimaryRoots':'graftedPrimaryRoots','majorBoughs':'majorBoughs'}
 need(all(model[x]==expected[y] for x,y in keys.items()) and model['woodKeyFrames']==date,'exact native topology counts/key clock')
 groups={**{n:x['points'] for n,x in e['expectedSavedOlderOrganDecks'].items()},**{n:x['points'] for n,x in e['expectedSavedNewLeaderDecks'].items()}}
 need(model['groups']==groups,'exact old+new leader and direct juvenile station groups')
 sq=strict_json(Q/'JUVENILE-CAMBIUM-SUPPLEMENT.json');q=sq['newJuvenileGroup'];u=model['newJuvenileFixedNodeLeaves'];need(u['count']==q['pointCount'] and u['sameOldWoodAndMatureTissue'] and u['actualFreshPhysicalSourceNodes'] and u['lastExit']<248.,'actual new author exact physical juvenile source roster')
 if bee:need(model['newJuvenileFrozenReleaseRows']==q['pointCount'],'actual every new direct juvenile release frozen')
 if bee:
  need(model['newLeaderSynchronizedPoseDates']==date and model['oldOrganPoseDatesRetained']==sorted(map(int,next(iter(e['expectedSavedOlderOrganDecks'].values()))['keys'])) and model['newLeaderReleaseFrozenRows']==31,'actual new synchronized 23 dates and original 16 old dates')
 else:need(model['syncedWoodAndOrganPoseDates']==date and model['originalConservativeCameraBirthWitnessCount']==108,'actual previous 35 synced dates and old camera guide retained')
 need(j['cameraWitness']==e['expectedEarlierActualCameraWitness'] and model['rootPlateCameraSourceWitness']==e['expectedEarlierActualMatureRootOptics'],'actual unchanged old saved camera witness')
 need('seasonalHandoffScope' in model,'actual saved new seasonal source scope')
 if bee:
  a0=model['selectiveAutumnSprayVariants'];need(set(a0)=={'adult spray '+str(x['cohort']) for x in e['expectedActualRetainedSprayDonors']}|{'young spray'},'actual exact four adult plus existing juvenile selective native donor groups');need([(z['count'],z['faces']) for z in a0['young spray']]==[(z['retainedBlades'],z['sourceFaces']) for z in sq['actualYoungSpraySubsets']['variants']],'actual six new retained juvenile original donor source variants')
  for x in e['expectedActualRetainedSprayDonors']:
   t=a0['adult spray '+str(x['cohort'])];need([(z['count'],z['faces']) for z in t]==[(z['count'],z['faces']) for z in x['subsets']],'actual native author expected twelve-to-full selected donor face counts')
 if not bee:
  v=model['newLocalBarkAxisField'];q=e['expectedLocalOldBarkPointField']
  need(v['attribute']==q['attribute'] and v['nativeFloat32SHA256']==q['sha256'] and v['vertexCount']==q['nativePointCount'] and v['sharedGraftWitnesses']==q['sharedGraftWitnesses'] and v['matureMeshUnchanged'] and model['newHeightAwareLateLeafFall']['changedRows']==e['expectedLateFlightRowsChanged'],'actual C34 author exact newer root bark/flight attributes')

 bark=model['outerBarkMaturitySource'];need(bark['pointCount']==expected['woodVertices'] and bark['localAttributeNames']==['Bark maturation starts at','Bark maturation span','Bark root tissue weight'] and bark['youngToOldClockHeldAt']==282,'actual native source bark field metadata')
 need(first['kind']=='author' and first['pinManifestSHA256']==e['executionClosureSHA256'] and first['binarySHA256']==STOCK and first['asAndProcessRssUpperBoundBytes']==5*GIB//2 and first['fileCapBytes']==FILE_LIMIT and first['wallBudgetSec']==260 and len(set(first['CPUs']))==2 and first['network']=='mandatory child unprivileged seccomp; no fallback' and last['exit']==0 and last['outputExists'] is True and 0<last['wallSeconds']<=265,'actual original guard receipt mismatch')
 need(0<j['runtimeSeconds']<=last['wallSeconds']+1 and 0<j['processRssPeakKiB']<=5*GIB//2//1024 and not any(k in ar for k in PATHS),'actual source report safety/runtime')
 rawdir=ROOT/'sanitized-v1';compdir=ROOT/'compressed-portable-v1';out=ROOT/'proof-native-seasonal';bind=Q/'NATIVE-REOPEN-PINS.json'
 need(all(not q.exists() and not q.is_symlink() for q in (rawdir,compdir,out,bind)),'fresh local-only paths; no retry or overwrite')
 _,_,rawsize=seek_rows(old);av=next(int(x.split()[1])*1024 for x in Path('/proc/meminfo').read_text().splitlines() if x.startswith('MemAvailable:'))
 need(av>=5*GIB and shutil.disk_usage(ROOT).free>600*MIB+rawsize+FILE_LIMIT,'actual host reserve before source-only materialization')
 raw,rows=unpack(old);clean,changes,count=strip(raw,e['species'],ROOT.name);compact,seek=pack(clean)
 rawdir.mkdir();compdir.mkdir();out.mkdir()
 rawfile=rawdir/(N+'.portable.blend');comp=compdir/(N+'.portable.blend');meta=rawdir/(N+'.metadata-only.json');packreceipt=compdir/(N+'.compression-only.json')
 write_new(rawfile,clean);write_new(comp,compact);again=read(comp);dec,rs=unpack(again,len(clean));need(again==compact and dec==clean and rs==seek and read(rawfile,RAW_LIMIT)==clean,'complete compact and decoded local equality')
 mm={'sourceManifestSHA256':e['sourceManifestSHA256'],'sealedOriginalSHA256':sha(old),'originalDecodedSHA256':sha(raw),'candidateUncompressedNativeSHA256':sha(clean),'candidateBytes':len(clean),'changes':changes,'changedByteCount':count,'bytesOutsideFieldUnchanged':True,'sameStockBLENDERSDNAAndBlockInventory':True,'knownLocalPathNeedlesAbsent':True,'actualAuthorReceiptSHA256':sha(ar),'originalPreserved':True,'nativeReopenPerformed':False}
 write_new(meta,blob(mm));pp={'format':'stock Blender-native one ZSTD frame + stock seek table','codec':'zstandard 0.25.0 level12 checksum/content size','sourceManifestSHA256':e['sourceManifestSHA256'],'metadataOnlyReceiptSHA256':h(meta),'originalNativeSHA256':sha(old),'neutralRawSHA256':sha(clean),'neutralRawBytes':len(clean),'compressedSHA256':sha(compact),'compressedBytes':len(compact),'fullDecodedBytesEqualNeutralRaw':True,'seekRows':seek,'nativeReopenPerformed':False,'localOnlyNoPartsOrUpload':True};write_new(packreceipt,blob(pp))
 b={'edition':ROOT.name,'sourceManifestSHA256':e['sourceManifestSHA256'],'sourceGuardSHA256':e['guardSHA256'],'executionClosureSHA256':e['executionClosureSHA256'],'expectedStockProofSHA256':EXPECTED[ROOT.name],'stockBlenderSHA256':STOCK,'originalNativeSHA256':sha(old),'originalNativeBytes':len(old),'actualAuthorReceiptSHA256':sha(ar),'actualPrivateGuardLogSHA256':sha(audit),'guardWallSeconds':last['wallSeconds'],'authorWallSeconds':j['runtimeSeconds'],'actualAuthorRSSPeakKiB':j['processRssPeakKiB'],'metadataOnlyReceiptSHA256':h(meta),'compressionOnlyReceiptSHA256':h(packreceipt),'neutralRawSHA256':sha(clean),'neutralRawBytes':len(clean),'compactSHA256':sha(compact),'compactBytes':len(compact),'actualNativeReopenPerformed':False,'actualOpticalProofPerformed':False,'localOnlyNoOpaqueTransfer':True,'helperSHA256':h(Path(__file__).resolve()),'probeSHA256':h(Q/'probe_seasonal_stock.py'),'wrapperSHA256':h(Q/'run_seasonal_stock.py')}
 need(h(orig,FILE_LIMIT)==a.source_sha256 and h(author)==a.author_sha256 and h(log,8*MIB)==a.private_guard_sha256,'original authored bytes intact')
 write_new(bind,blob(b));m={'publicationBase':source['publicationBase'],'sourceManifestSHA256':e['sourceManifestSHA256'],'actualPrivateOriginalNativeSHA256':a.source_sha256,'localCompactSHA256':sha(compact),'binaryAndPrivateLogExcluded':True,'files':{p.relative_to(ROOT).as_posix():{'bytes':p.stat().st_size,'sha256':h(p)} for p in (author,meta,packreceipt,bind)}};write_new(Q/'SEASONAL-LOCAL-READABLE-PUBLICATION.json',blob(m))
 print(json.dumps({'bindingSHA256':h(bind),'compactSHA256':sha(compact),'compactBytes':len(compact),'neutralRawSHA256':sha(clean),'neutralRawBytes':len(clean),'localReadableManifestSHA256':h(Q/'SEASONAL-LOCAL-READABLE-PUBLICATION.json'),'noNativeLaunchOrUpload':True},sort_keys=True))
if __name__=='__main__':main()
