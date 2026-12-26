#!/usr/bin/env python3
"""Independent exact source author parity, official stock's bundled Python
(not Blender process). Actual preserved C3.9 native source shape keys and
actual original prior C3.10 source. Coordinates may change only on root03.
"""
from pathlib import Path
import hashlib,struct,json,mmap,sys
import numpy as np
Q=Path(__file__).resolve().parent;D=Q.parent;R=D.parent/'revision-c3-9-true-root-collar-continuity';P=D.parent/'revision-c3-10-actual-leaf-flight-and-soil';sys.path.insert(0,str(D/'src'))
import cambial_wood as C
from root_crest_author import RootCrestAuthor
from leaf_mass_contact import exact_terrain_grid,ActualPolarGround,h32
from bark_axis_texture import bark_axis_coordinates
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
assert H(P/'SOURCE-CHECKPOINT-C3-10.json')=='25b5305db58ac9d8b8e48a49557f371432589354512c43a0f58c96dc09577512'
E=R/'native-true-root-stock-v6/EXPECTED-TRUE-ROOT-NATIVE-STOCK.json';assert H(E)=='aaa3a02150fe6b404da1862f86c5458c4fd6dbecc6abcdc16242a08ee7618e48';e=J(E);n=e['expectedWoodVertices'];dates=e['expectedWoodDates'];want={v:int(k) for k,v in e['oldAndNewSourceWoodPoseHashes']['new'].items()}
raw=R/'sanitized-v1'/(e['nativeFileStem']+'.portable.blend');assert H(raw)=='4e6c928fae3ebedbfd0aca5444241862cd1de6ddb3037966ad0611a649ee7e73'
proof=Q/'ACTUAL-ROOT03-EXPOSED-CREST-GATED-ALL-LIFE-SOURCE-V2.json';assert H(proof)=='9fb230f6ec8bb163cbeeed11f343ddc2ecf57c7c8f9930177c283b6de426b939';o=J(proof);assert o['allActualNewHalfFrameContacts']==0 and len(o['allExactSourceKeyWitnesses'])==35
old={}
with raw.open('rb') as h,mmap.mmap(h.fileno(),0,access=mmap.ACCESS_READ) as m:
 pos=12
 while pos+24<=len(m):
  c,z,p,s,nr=struct.unpack_from('<4sIQii',m,pos);i=pos+24;j=i+z
  if c==b'DATA' and z==n*12:
   f=want.get(hashlib.sha256(m[i:j]).hexdigest())
   if f is not None:old[f]=np.frombuffer(m[i:j],dtype='<f4').reshape(n,3).copy()
  if c==b'ENDB':assert j==len(m);break
  pos=j
assert set(old)==set(dates)
v,fa,rad=exact_terrain_grid();expect=J(D/'src/ACTUAL-REDBUD-LEAF-FLIGHT-CONTACT-EXPECTATIONS.json')['actualOriginalTrueNativeTerrainSource'];assert h32(v)==expect['actualOriginalNativeSoilPositionsSHA256'];g=ActualPolarGround(v,fa,rad)
sp,a=C.grow_tree('rising-sun-redbud');poly,meta,L=C.wood_geom(a);R0=RootCrestAuthor(a,L,poly,old[282],g,o['actualRootCrestPolicy']);ids=R0.ids
# All actual authored foliage, buds, petals, fruits etc own aerial axes,
# proved from the same C3.10 source graph, not assumed from names.
org=C.org('rising-sun-redbud',sp,a);owners=sorted({q['owner'] for rows in org.values() for q in rows});assert not any(a[k]['root'] for k in owners) and all(meta[v0][0]=='root/03' for v0 in ids)
new={};manifest={}
for f,base in old.items():
 y,w,_=R0.apply(base,f);p0=next(q for q in o['allExactSourceKeyWitnesses'] if q['frame']==f);assert h32(base)==p0['actualOriginalWoodSHA256'] and h32(y)==p0['actualNewWoodSHA256'] and abs(w-p0['actualSmoothGrowthWeight'])<1e-12;new[f]=y;manifest[str(f)]=h32(y)
old_bark,ow=bark_axis_coordinates(a,L,old[282]);root0=J(D/'src/ROOT-PLATE-COLLAR-CONTINUITY-POLICY.json');assert h32(old_bark)==root0['exactUpdatedMatureLocalBarkFieldSHA256'];nb,nw=bark_axis_coordinates(a,L,new[282]);assert len(nw)==len(ow)
# Actual original matched f282 camera, unchanged; only current physical
# exposed root vertices need fit. No scene camera redesign or zoom crop.
oldR=D.parent/'revision-c3-9-true-root-collar-continuity';p=next((oldR/'proof-native-matched-root-f282-pair-v2-rgb8-check/after').glob('*.json'));assert H(p)=='029d11d3c89a215e3629f6887419d8a68437fc6d7ebdcd29d8ef053b579b75d2';c=J(p)['actualCameraWitness'];M=np.asarray(c['actualCameraWorldMatrix'],float);q=new[282][ids].astype(float);z=q[:,2]-g(q[:,0],q[:,1]);exposed=q[z>=0];assert len(exposed)>0;local=(exposed-M[:3,3])@M[:3,:3];depth=-local[:,2];assert (depth>0).all();ndc=np.column_stack((.5+local[:,0]/(depth*(24/39)*(360/640)),.5+local[:,1]/(depth*(24/39))));assert (ndc>=0).all() and (ndc<=1).all()
policy={'kind':'Exact source author parity on actual native stored prior mature/age source, official bundled Python, no Blender launch','actualSourceRootCrestProofSHA256':H(proof),'actualC310ImmutableParentSourceSHA256':H(P/'SOURCE-CHECKPOINT-C3-10.json'),'actualPriorNeutralNativeSourceSHA256':H(raw),'actualOriginalSoilPositionSHA256':h32(v),'actualAll35OldSourcePoseSHA256':{str(f):h32(old[f]) for f in dates},'actualAll35NewSourcePoseSHA256':manifest,'actualAllOtherSourceVerticesByteExact':int(R0.outside.sum()),'actualCrestChangedSourceVertexIndices':list(map(int,ids)),'actualRootOnlySourceNoOrganOwnership':True,'actualAllOriginalSourceOrganRowCount':sum(map(len,org.values())),'actualAllOriginalOrganOwnerAxisCount':len(owners),'actualAllOriginalOrganDeckHashesFromC310RemainApplicable':True,'actualAllExactC310LeafContactFixtureManifestSHA256':H(D/'src/VERIFIED-REDBUD-LEAF-CONTACT-PROFILES.json'),'actualPreviousExactNativeRootBarkFieldSHA256':h32(old_bark),'actualNewMatureBarkAxisFieldSHA256':h32(nb),'actualNewMatureBarkAxisFieldPointCount':len(nb),'actualNewMatureSharedGraftWitnessCount':len(nw),'actualOriginalMatchedNativeRootCameraReceiptSHA256':H(p),'actualNewExposedRootProjectionNDCMinMax':[float(ndc[:,0].min()),float(ndc[:,0].max()),float(ndc[:,1].min()),float(ndc[:,1].max())],'actualNewExposedRootWitnessVertices':len(exposed),'actualAffectedSourceInterkeyHalfFrameContactProofSHA256':H(proof),'actualAffectedSourceHalfFrameSampleCount':o['actualHalfFrameAllAffectedSourceSampleCount'],'actualAffectedSourceNewContacts':0,'nativeStarted':False}
out=D/'src/ROOT03-EXPOSED-CREST-POLICY.json'
with out.open('x') as f:json.dump(policy,f,indent=2,sort_keys=True);f.write('\n')
print('OUTPUT',H(out),policy['actualNewMatureBarkAxisFieldSHA256'],policy['actualNewExposedRootProjectionNDCMinMax'],flush=True)
