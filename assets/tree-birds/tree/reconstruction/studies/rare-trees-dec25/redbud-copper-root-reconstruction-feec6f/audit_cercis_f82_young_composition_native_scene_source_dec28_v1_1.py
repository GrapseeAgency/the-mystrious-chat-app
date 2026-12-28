#!/usr/bin/env python3
"""Concrete source-only adapter proof on actual f82 source geometry and
actor plan. Minimal recorder tests exact target donor vertices, source
matrices and non-target negative gate; no Blender native object created."""
from pathlib import Path
import argparse,json
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
from cercis_f82_young_composition_native_scene_source_dec28_v1 import plan,wood_payload,make_actor_source
HERE=Path(__file__).resolve().parent
class Key:
 value=0.
class Object(dict):pass
class Soup:
 def __init__(self):self.v=[];self.alt=[];self.colors=[];self.faces=[]
 def pt(self,v,c,alt):
  self.v.append(v);self.alt.append(alt);self.colors.append(c);return len(self.v)-1
 def face(self,f,m):need(m==0,'original material index');self.faces.append(tuple(f))
 def object(self,*a,**k):
  self.obj=Object();self.key=Key();return self.obj,self.key
def main():
 p=argparse.ArgumentParser();p.add_argument('npz',type=Path);p.add_argument('out',type=Path);a=p.parse_args();D=HERE/'CERCIS-F82-TARGET-PETIOLE-COMPOSED-V1-DEC28.json';need(not a.out.exists() and H(D)=='963cff7e25814f6be5df21438330ae0df3e9fa0b335999368af6ffa84f239962','exact composed donor receipt')
 E=HERE/'REDBUD-F82-COMPLETE-ACTIVE-V7-SOURCE-DEC28.json';need(H(E)=='04e328a55e108088bd773c09066a98ed731fb396ae0e9d4a00c3a8a86f487940','exact old source coverage receipt');spec=plan();w,f,ids=wood_payload(a.npz);need(len(spec)==40 and len(f)==json.loads(E.read_text())['actualActiveSourcePolygons'],'actual raw f82 active source coverage')
 old={tuple(r['actor']):r for r in json.loads(D.read_text())['actualSourceRows']};result=[]
 for r in spec:
  M=r['sourceWorldMatrix'];a0=r['actualActor'];sc=a0['actualOriginalSceneScaleF82'];need(np.array_equal(M[:3,3],a0['actualPhysicalHostSeatXYZ']) and abs(np.linalg.det(M[:3,:3])-sc**3)<1e-12,'actual source root/rotation/scale matrix')
  name=r['identity']
  if name not in old and name!=('young heart',12):continue
  rec=Soup();obj=make_actor_source(r,lambda:rec,None,None,lambda x:x,lambda s:tuple(int(s[i:i+2],16)/255 for i in (0,2,4))+(1.,),lambda a,b,t:tuple((1-t)*x+t*y for x,y in zip(a,b)))
  o=F(rec.v,'<f4');c=F(rec.alt,'<f4')
  if name in old:
   need(o==old[name]['actualNewOpenVertexSHA256'] and c==old[name]['actualNewFoldedVertexSHA256'],'actual target composed donor geometry exact')
  else:need(rec.key.value==0 and np.linalg.norm(r['localShift'])==0,'actual held non-target young heart12 old global clock/pose kept')
  need(len(rec.colors)==len(rec.v)==len(rec.alt) and np.array_equal(obj.matrix_world,M),'actual native-shaped source recorder data and matrix')
  result.append({'identity':list(name),'actualVertices':len(rec.v),'actualFaces':len(rec.faces),'actualOriginalColorRows':len(rec.colors),'actualOpenSHA256':o,'actualFoldSHA256':c,'actualSourceKeyValueF82':rec.key.value})
 report={'kind':'Concrete bounded f82 source scene adapter. Actual raw source wood payload, all40 original source actor rest transforms and target composed donor exact vertex hashes. Minimal recorder only, Blender author not executed.','actualRawWoodComputedRows':len(w),'actualRawActivePolygons':len(f),'actualActorCount':len(spec),'actualActorIdentityMatrixSHA256':F(np.asarray([r['sourceWorldMatrix'] for r in spec]),'<f8'),'actualSampledTargetAndHeldNonTargetDonorChecks':result,'actualSourceOnlyNotWholeChronology':True,'actualNativeOrWindNotChecked':True,'nativeStarted':False,'artAccepted':False}
 a.out.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('CERCIS_NATIVE_READY_F82_SOURCE',H(a.out),len(spec),len(f),flush=True)
if __name__=='__main__':main()
