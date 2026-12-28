#!/usr/bin/env python3
"""Actual integrated terminal tip and anatomically extended leaf98 donor geometry.
Check finite source wood/leaf and leaf peer contacts over exact candidate
pairs: all existing leaves whose actual AABBs meet modified local wood,
and moved true leaf against all actual wood and actual foliage peers.
Original legitimate petiole host intersection retained separately. No native.
"""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from redbud_f166_terminal_leaf98_host_measured_petiole_dec29_v1 import make
HERE=Path(__file__).resolve().parent

def main():
 p=argparse.ArgumentParser();p.add_argument('old',type=Path);p.add_argument('new',type=Path);p.add_argument('out',type=Path);p.add_argument('raw_receipt',type=Path);a=p.parse_args();receipt=HERE/'REDBUD-F166-ACTUAL-TERMINAL-CAP-MATERIAL-INTEGRATED-V1-DEC29.json';sat=HERE.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';scanpath=HERE/'audit_cercis_calyx_axis_actual_peer_contacts_dec29_v1.py';need(not a.out.exists() and H(a.old)=='e0f0ffce71c96669a085a2f525b7653e190844c5ced34d35c1a0e1b289a5026e' and H(a.new)=='eb559887cf083f82b5b9131b0ef7202791711df398cfc73e6e2138fb5913fe32' and H(receipt)=='a9ae078ec7fd0d31c71f2a0d114b4cf44210ff5335f4c71f3c7f32747c4867a8' and H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4' and H(scanpath)=='910f64594ed21cd1b2a4ad41604075559c2df21fc3266fcb09017673363925c8','exact source actual tip and material proof');prior=HERE/'REDBUD-F166-TERMINAL-CAP-ACTUAL-LEAF-JOINT-CONTACTS-V1-DEC29.json';need(H(prior)=='3e53045fd90eff7c5d64ffdeb827c1d0c5044fa2509600b57bbdf77c5dcbac0e' and H(a.raw_receipt)=='126a9394866933677345a43f92300a46a3e56d2256e9efb9a1924b4d9de76678','exact prior actual held contacts and original actor record')
 exact=onlyfn(sat,'exact_sat');scan=onlyfn(scanpath,'scan');scan.__globals__['need']=need
 with np.load(a.old,allow_pickle=False) as d:O={k:d[k] for k in d.files}
 with np.load(a.new,allow_pickle=False) as d:N={k:d[k] for k in d.files}
 need(np.array_equal(O['actor_group'],N['actor_group']) and np.array_equal(O['actor_original_group_index'],N['actor_original_group_index']) and np.array_equal(O['donor_open'],N['donor_open']) and np.array_equal(O['donor_fold'],N['donor_fold']),'original donor and row identities exact');changed=np.flatnonzero(np.any(O['actor_matrix']!=N['actor_matrix'],axis=(1,2)));need(changed.tolist()==[58],'actual only changed leaf98');q=json.loads(a.raw_receipt.read_text());actor=q['actualAttachedLeafRows'][int(N['actor_receipt_index'][58])]['originalRow'];override,physical=make(N,q,actor,json.loads(prior.read_text()));
 def mesh(data,i):
  w=data['actor_fold'][i];m=data['actor_matrix'][i];Q=override if data is N and i==58 else (1-w)*data['donor_open'].astype(float)+w*data['donor_fold'].astype(float);return Q@m[:3,:3].T+m[:3,3]
 def polys(data,prefix):
  O=data['donor_offsets'] if prefix=='donor' else data['wood_offsets'];f=data['donor_faces'] if prefix=='donor' else data['wood_poly_vertices'];return [tuple(f[l:r].tolist()) for l,r in zip(O[:-1],O[1:])]
 D=polys(O,'donor');wfaces=[polys(O,'wood'),polys(N,'wood')];tip=set(range(28742,28748));oldlocal={j for j,p0 in enumerate(wfaces[0]) if tip.intersection(p0)};newlocal={j for j,p0 in enumerate(wfaces[1]) if tip.intersection(p0) or any(i>=99506 for i in p0)}
 wood=[O,N];X=[(x['wood_xyz'].astype(float),x['wood_original_ids']) for x in wood];P=[x[0][np.searchsorted(x[1],np.unique(np.concatenate([np.asarray(wfaces[k][j]) for j in sorted((oldlocal,newlocal)[k])])))] for k,x in enumerate(X)];lo=np.minimum(P[0].min(0),P[1].min(0));hi=np.maximum(P[0].max(0),P[1].max(0));A=[mesh(O,58),mesh(N,58)];al=np.minimum(A[0].min(0),A[1].min(0));ah=np.maximum(A[0].max(0),A[1].max(0));actors=[];peers=[]
 def overlaps(P,lo,hi):return bool((P.min(0)<=hi+1e-9).all() and (P.max(0)>=lo-1e-9).all())
 for i in range(len(O['actor_matrix'])):
  Q=mesh(O,i);R=mesh(N,i) if i==58 else Q
  if overlaps(Q,lo,hi) or overlaps(R,lo,hi):actors.append(i)
  if i!=58 and (overlaps(Q,al,ah) or overlaps(R,al,ah)):peers.append(i)
 rows=[]
 for fan in (0,1):
  DT=[];DL=[]
  for i,p0 in enumerate(D):
   z=p0 if fan==0 else p0[1:]+p0[:1]
   for j in range(1,len(z)-1):DT.append((z[0],z[j],z[j+1]));DL.append((i,j-1,str(O['donor_material_tissue'][i])))
  DT=np.asarray(DT,int)
  WT=[];WL=[];WLOCAL=[]
  for k,(data,faces) in enumerate(zip(wood,wfaces)):
   T=[];L=[];loc=[]
   for j,p0 in enumerate(faces):
    z=p0 if fan==0 else p0[1:]+p0[:1];fid=int(data['wood_face_ids'][j]);parent=32894 if fid>=93591 else fid
    for i in range(1,len(z)-1):
     if j in (oldlocal,newlocal)[k]:loc.append(len(T))
     T.append((z[0],z[i],z[i+1]));L.append((parent,fid,i-1))
   I=np.searchsorted(data['wood_original_ids'],np.asarray(T,int));need(np.array_equal(data['wood_original_ids'][I],T),'actual source face vertex identities');WT.append(data['wood_xyz'][I].astype(float));WL.append(L);WLOCAL.append(np.asarray(loc,int))
  for i in sorted(set(actors)|{58}):
   K=[mesh(O,i)[DT],mesh(N,i)[DT]];res=[]
   for k in (0,1):
    loc=np.arange(len(WT[k])) if i==58 else WLOCAL[k];hit,b=scan(K[k],WT[k][loc],exact);res.append(({(DL[u],WL[k][loc[v]]) for u,v in hit},b))
   o,n=res;oldparent={(u,v[0]) for u,v in o[0]};newparent={(u,v[0]) for u,v in n[0]};rows.append({'fan':fan,'kind':'leafWood','actorIndex':i,'originalGroup':str(O['actor_group'][i]),'originalGroupIndex':int(O['actor_original_group_index'][i]),'oldPairs':sorted(o[0]),'newPairs':sorted(n[0]),'introducedParentPairs':sorted(newparent-oldparent),'broadphase':[o[1],n[1]]})
  for i in peers:
   K=mesh(O,i)[DT];o,b0=scan(A[0][DT],K,exact);n,b1=scan(A[1][DT],K,exact);rows.append({'fan':fan,'kind':'leafPeer','actorIndex':58,'peerActorIndex':i,'oldPairs':sorted((DL[u],DL[v]) for u,v in o),'newPairs':sorted((DL[u],DL[v]) for u,v in n),'introducedParentPairs':sorted((DL[u],DL[v]) for u,v in n-o),'broadphase':[b0,b1]})
 out={'kind':'Actual Redbud source leaf98 measured petiole extension, exact finite host/peer contacts and prior tip/bridge holds preserved','actualWholeActorCount':len(O['actor_matrix']),'actualMovedActorIndex':58,'actualPhysicalPetioleExtension':physical,'actualUniqueActorOverrideSHA256':F(override,'<f8'),'actualOriginalSharedDonorAndAllOtherActorRecordsExact':True,'actualModifiedWoodPotentialActorIDs':actors,'actualPotentialMovedLeafPeerIDs':peers,'actualRows':rows,'held':any(r['introducedParentPairs'] for r in rows),'nativeStarted':False,'wholeLifeAndOpticsPending':True};a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print('REDBUD_ACTUAL_TERMINAL_LEAF98_PETIOLE',H(a.out),out['held'],actors,peers,flush=True)
if __name__=='__main__':main()
