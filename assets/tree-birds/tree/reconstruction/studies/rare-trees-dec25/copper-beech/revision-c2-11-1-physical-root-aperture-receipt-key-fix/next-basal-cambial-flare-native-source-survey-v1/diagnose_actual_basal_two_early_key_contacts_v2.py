#!/usr/bin/env python3
"""Read exact held source f169/f254 contact owners. Test only existing cambial body family; no tree/native save."""
from pathlib import Path
import numpy as np
import json
Q=Path(__file__).resolve().parent
src=Q/'prove_actual_basal_host_transport_age_keys_v1.py'
ns={'__file__':str(src),'__name__':'exact_actual_basal_key_contact_correction'}
s=src.read_text().split('new={};proof=[]')[0]
s=s.replace('amount0=None):','amount0=None,radial_peak=.025,transport_first=.5,transport_second=.15):').replace('radial=.025*rad/matureRad*amount','radial=radial_peak*rad/matureRad*amount').replace('+.5*delta','+transport_first*delta').replace('+.15*delta','+transport_second*delta')
s=s.replace('return len(a),int(a.sum()),int(b.sum()),int((b&~a).sum())','return len(a),int(a.sum()),int(b.sum()),int((b&~a).sum()),p[np.flatnonzero(b&~a)].tolist()')
exec(compile(s,str(src),'exec'),ns)
H,F,J=ns['H'],ns['F'],ns['J'];base,route,controls,deformed,apply,compare,T,G,L=map(ns.get,('base','route','controls','deformed','apply','compare','T','G','L'))
assert J(Q/'ACTUAL-COPPER-BASAL-HOST-TRANSPORT-ALL-AGE-KEYS-V1.json')['actualKeyGeometryHoldFrames']==[169,254]
owner={};ring={}
for k in ns['a']:
 b,n,t=L[k]
 for i in range(len(t)):
  for j in range(n):owner[b+i*n+j]=k;ring[b+i*n+j]=i
for k,g in G.roster.items():
 for group in ('first','second'):
  for i in g[group]:owner[int(i)]=k+' '+group;ring[int(i)]=-1
def detail(p):
 return [[{'triangle':int(i),'vertexIDs':T[int(i)].tolist(),'sourceRows':[(owner.get(int(v),'unknown'),ring.get(int(v),-2)) for v in T[int(i)]]} for i in pair] for pair in p]
tests=[(.025,.5,.15),(.012,.5,.15),(.025,.8,.4),(.012,.8,.4),(.025,.65,.25)]
rows=[]
for f in (169,254):
 x=base[f];w=deformed(x,route,controls[f],f)
 for r,a,b in tests:
  y,info=apply(x,f,radial_peak=r,transport_first=a,transport_second=b)
  if y is None:rows.append({'frame':f,'candidate':[r,a,b],'actualHeld':info});continue
  rr=compare(x,y,f);ww=compare(w,deformed(y,route,controls[f],f),f)
  z={'frame':f,'actualSameBodySourceCandidateParameters':[r,a,b],'actualRestPairCountOldNewNewUnintended':rr[:4],'actualWindPairCountOldNewNewUnintended':ww[:4],'actualNewUnintendedRestPairOwners':detail(rr[-1]),'actualNewUnintendedWindPairOwners':detail(ww[-1]),'actualCandidateWholeWoodSHA256':F(y)};rows.append(z);print(f,r,a,b,rr[1:4],ww[1:4],flush=True)
  if rr[3]==ww[3]==0 and (r,a,b)==(.012,.5,.15):break
p=Q/'ACTUAL-BASAL-TWO-EARLY-KEY-EXACT-CONTACT-OWNERS-V2.json'
with p.open('x') as h:json.dump({'kind':'Exact source pair owner and existing physically plausible family correction on two failed original age keys only; not whole lifecycle acceptance','actualHeldOriginalAllAgeProofSHA256':H(Q/'ACTUAL-COPPER-BASAL-HOST-TRANSPORT-ALL-AGE-KEYS-V1.json'),'actualSourceKeyWitnesses':rows,'nativeStarted':False},h,indent=2,sort_keys=True);h.write('\n')
print('OUTPUT',H(p),flush=True)
