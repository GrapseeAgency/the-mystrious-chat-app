#!/usr/bin/env python3
"""Exact saved native source mature wind arithmetic sweep, not native eval."""
from pathlib import Path
import hashlib,json,mmap
import numpy as np
Q=Path(__file__).resolve().parent;D=Q.parent
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def J(p):return json.loads(p.read_text())
def need(c,m):
 if not c:raise AssertionError(m)
def wind(v,f):
 F=np.float32;x,y,z=v.T;sec=F(f/24.);lift=np.power(np.clip(z/F(21.6),F(0),F(1)),F(1.52));sw=np.sin(F(sec*F(1.79))+(x*F(.73)+z*F(-.38)));yy=np.sin(F(sec*F(3.73))+y*F(1.12))
 return (v+np.stack((lift*(sw*F(.157)+yy*F(.047)),lift*(sw*F(.058)+yy*F(.014)),lift*(yy*F(.008))),1)).astype('<f4')
def groups(targets):
 G={}
 for i,q in enumerate(targets):G.setdefault((q['parentSide'],q['childSide']),[]).append(i)
 needed=[];g=[]
 for (np0,nc),idx in G.items():
  q=[targets[i] for i in idx];par=np.array([v['parentBase'] for v in q]);ch=np.array([v['childBase'] for v in q]);pu=np.array([v['parentSectionFraction'] for v in q]);a=par[:,None]+np.arange(np0)[None];b=a+np0;c=ch[:,None]+np.arange(nc)[None];needed.extend(np.r_[a.ravel(),b.ravel(),c.ravel()]);g.append((np.array(idx),a,b,c,pu))
 needed=np.unique(needed);return needed,[(idx,np.searchsorted(needed,a),np.searchsorted(needed,b),np.searchsorted(needed,c),u) for idx,a,b,c,u in g]
def margin(g,v,total):
 rr=np.empty(total,float)
 for idx,a,b,c,u in g:
  r=v[a]*(1-u[:,None,None])+v[b]*u[:,None,None];C=r.mean(1);w=r-C[:,None,:];N=np.cross(w[:,0],w[:,max(1,w.shape[1]//4)]);N/=np.maximum(np.linalg.norm(N,axis=1)[:,None],1e-20);X=w[:,0]-N*np.sum(w[:,0]*N,axis=1)[:,None];X/=np.maximum(np.linalg.norm(X,axis=1)[:,None],1e-20);Y=np.cross(N,X);p=v[c].mean(1)-C
  t=np.column_stack((np.sum(p*X,1),np.sum(p*Y,1)));poly=np.stack((np.sum(w*X[:,None,:],2),np.sum(w*Y[:,None,:],2)),2);next=np.roll(poly,-1,axis=1);den=next[:,:,1]-poly[:,:,1];dy=t[:,1,None]-poly[:,:,1];ok=(poly[:,:,1]>t[:,1,None])!=(next[:,:,1]>t[:,1,None]);cross=poly[:,:,0]+np.divide(dy*(next[:,:,0]-poly[:,:,0]),den,out=np.zeros_like(den),where=np.abs(den)>1e-20);inside=np.count_nonzero(ok&(t[:,0,None]<cross),axis=1)%2==1
  seg=next-poly;delta=t[:,None,:]-poly;u0=np.clip(np.sum(delta*seg,2)/np.maximum(np.sum(seg*seg,2),1e-30),0,1);distance=np.min(np.linalg.norm(delta-u0[:,:,None]*seg,axis=2),1);rr[idx]=np.where(inside,distance,-distance)
 return rr
def sweep(v0,v1,targets,frames=range(282,673)):
 idx,G=groups(targets);relative=(v0[idx]+(v1[idx]-v0[idx])).astype('<f4');source_margin=margin(G,v1[idx].astype(float),len(targets));A=np.array([margin(G,wind(relative,f).astype(float),len(targets)) for f in frames]);return source_margin,A
def main():
 E=J(D/'native-deformed-host-stock-v5/EXPECTED-DEFORMED-HOST-NATIVE-STOCK.json');B=J(D/'native-deformed-host-stock-v5/NATIVE-DEFORMED-PINS.json');diag=Q/'ACTUAL-C27-FAILED-STOCK-SOURCE-DIAGNOSIS.json';need(H(diag)=='773f0650ca41365e4f7fb0076ba6a3d081b4d9bb9561dff620e469cb5932442e','exact failure source diagnosis')
 source=D/'sanitized-v1'/(E['nativeFileStem']+'.portable.blend');need(H(source)==B['neutralRawSHA256'],'actual stored raw native source')
 d=J(diag);rows=d['allFrameDiagnostics'][-1]['actualExactBinaryStoredSourceNativeBlock'];base=d['actualBasisNativeBlock'];n=E['expectedWoodVertices']
 with source.open('rb') as h:
  with mmap.mmap(h.fileno(),0,access=mmap.ACCESS_READ) as mm:
   def get(x):
    p=x['actualNativeDataBlockOffset'];raw=mm[p:p+x['actualBytes']];need(hashlib.sha256(raw).hexdigest()==x['actualDataSHA256'] and len(raw)==12*n,'exact native wood shape');return np.frombuffer(raw,dtype='<f4').reshape(n,3).copy()
   v0=get(base);v1=get(rows)
 targets=E['actualSelectedTargetNativeSampleWitnesses']['282'];need(len(targets)==490,'all mature source targets')
 S,A=sweep(v0,v1,targets);need(np.min(S)>0.,'stored all cap centres inside');bad=A<-4.e-6;out=[]
 for i in np.flatnonzero(bad.any(0)):
  q=targets[i];f=282+int(np.argmin(A[:,i]));out.append({'axis':q['axis'],'parent':q['parent'],'worstSourceWindEmulationFrame':f,'worstSamePredicateMarginM':float(A[f-282,i]),'actualStoredSourceMarginM':float(S[i]),'allFailIntegerSeasonFrames':list(map(int,282+np.flatnonzero(bad[:,i])))})
 need({targets[i]['axis'] for i in np.flatnonzero(bad[0])}=={v['axis'] for v in d['allFrameDiagnostics'][-1]['possiblyFailedNativeWitnessesEmulationOnly']},'exact prior failure arithmetic reproduced')
 r={'kind':'Exact saved native mature source and unchanged wind arithmetic at every integer seasonal date, not native evaluation','sourceReceiptSHA256':H(diag),'sourceNativeRawSHA256':H(source),'sourceNativeActualShapeSHA256':rows['actualDataSHA256'],'sourceManifestSHA256':E['sourceManifestSHA256'],'actualSourceAllSelectedCapRows':len(targets),'integerSeasonalFrames':[282,672],'allEmulatedSourceFrameAxisPairs':int(A.size),'actualUnchangedPredicateThresholdM':4.e-6,'totalPotentialOutsideFrameAxisPairs':int(np.count_nonzero(bad)),'totalPotentialOutsideAxisCount':len(out),'allPotentialOutsideAxes':out,'worstAllFrameMarginM':float(A.min()),'noNativeRelaunch':True,'limitations':'Deterministic source arithmetic on exact saved native float32 raw coordinates. No actual evaluated native result beyond existing failed log. No threshold adjustment.'}
 p=Q/'ACTUAL-C27-MATURE-WIND-SOURCE-SWEEP.json'
 with p.open('x') as h:json.dump(r,h,indent=2,sort_keys=True);h.write(chr(10))
 print('RESULT',len(out),r['totalPotentialOutsideFrameAxisPairs'],A.min(),H(p),flush=True)
 for x in out:print(x['axis'],x['worstSourceWindEmulationFrame'],x['worstSamePredicateMarginM'],len(x['allFailIntegerSeasonFrames']),flush=True)
if __name__=='__main__':main()
