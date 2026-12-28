#!/usr/bin/env python3
"""Actual three corrected g1 target actors source primary rib tube
triangles vs all original raw f82 active wood; old original sparse
rib tubes compared at original shared global open state. No changes
to source body or age, actual strict predicate. Native/wind/peer pending."""
from pathlib import Path
import argparse,json
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,need,onlyfn
from cercis_juvenile_leaf_actor_composed_source_dec28_v1 import compose,tube_faces
from cercis_juvenile_actual_leaf_material_petiole_extension_dec28_v1 import frame,p0,fold_value
from audit_redbud_f82_actual_juvenile_leaf_actor_lamina_contacts_dec28_v1 import oldshape
from audit_fagus_juvenile_lamina_explicit_center_fan_ribs_dec28_v3 import tube
from cercis_fruit_roll_invariant_axial_radial_clearance_dec28_v2 import triangulate
HERE=Path(__file__).resolve().parent
def main():
 p=argparse.ArgumentParser();p.add_argument('npz',type=Path);p.add_argument('out',type=Path);a=p.parse_args();A=HERE/'REDBUD-F82-ACTUAL-JUVENILE-LEAF-HOSTS-V1-DEC28.json';D=HERE/'CERCIS-ACTUAL-F82-TARGET-PETIOLE-EXTENSION-V1-DEC28.json';Q=HERE/'CERCIS-F82-TARGET-PETIOLE-COMPOSED-V1-DEC28.json';SAT=HERE.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py'
 need(not a.out.exists() and H(a.npz)=='abf450e99935c39fd10853e5daf1cf465152721534427125b00915088b205880' and H(A)=='fd2d27d6aca8e5c0d51403771798c68b8deb564fe772c542ef9411a4990c7020' and H(D)=='731ccfc79ed5cc375603fa01c6b077a12eb646bf9285f345f81ff78ce0c040ec' and H(Q)=='963cff7e25814f6be5df21438330ae0df3e9fa0b335999368af6ffa84f239962' and H(SAT)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','exact actual source pins');exact=onlyfn(SAT,'exact_sat')
 with np.load(a.npz,allow_pickle=False) as z:ids=z['original_source_ids'];wood=z['original_raw_xyz'];fids=z['original_active_face_ids'];off=z['original_active_polygon_offsets'];flat=z['original_active_polygon_vertices']
 actor={ (r['group'],r['originalGroupRowIndex']):r for r in json.loads(A.read_text())['actualAllActorOriginalRowsAndHostMeasurements']};p0v=p0();L=p0v['L'];v=p0v['v'];old=oldshape(p0v);routes={'midrib':([(j/8,0.) for j in range(9)],.009)}
 for j in range(3):
  for side in (-1,1):routes[f'palmate-{j+1}-{side}']=([(.003,0.),(.125+.035*j,.14*side),(.27+.086*j,.47*side),(.43+.149*j,.87*side)],.0037)
 OV=[];OF=[];ON=[]
 for n,(uv,r) in routes.items():
  P=np.asarray([old(s,q,1.)+v*.00033 for s,q in uv]);rr=np.asarray([L*r*(1-i/len(uv))+.00007 for i in range(len(uv))]);off0=len(OV);OV.extend(tube(P,rr,3));f=tube_faces(len(P),3);OF.extend(tuple(off0+k for k in x) for x in f);ON.extend([n]*len(f))
 OV=np.asarray(OV,float);geoms={};rows=[]
 for r in json.loads(D.read_text())['actualSourceActorRows']:
  i=tuple(r['actor']);q=actor[i];sc=q['actualOriginalSceneScaleF82'];P=np.asarray(q['actualPhysicalHostSeatXYZ']);R=frame(q);O,C,F,N,_=compose(q,r['actualLocalDonorExtensionXYZ']);u=fold_value(q,82);new=((1-u)*O.astype(float)+u*C.astype(float))*sc@R.T+P;old0=OV*sc@R.T+P
  geoms[i]=(old0,OF,ON,new,[f for f,n in zip(F,N) if n in routes],[n for n in N if n in routes]);rows.append({'actor':list(i),'actualFans':[]})
 for fan in (0,1):
  ts=[];face=[]
  for f,l,h in zip(fids,off[:-1],off[1:]):
   v0=flat[l:h];v0=v0 if fan==0 else np.roll(v0,-1)
   for j in range(1,len(v0)-1):ts.append((v0[0],v0[j],v0[j+1]));face.append(int(f))
  W=wood[np.searchsorted(ids,np.asarray(ts,int))].astype(float);face=np.asarray(face,int);wl=W.min(1);wh=W.max(1)
  for rr in rows:
   g=geoms[tuple(rr['actor'])];sets=[]
   for X,F,N in (g[:3],g[3:]):
    T=[];nm=[]
    for f,n in zip(F,N):
     f=list(f);f=f if fan==0 else f[1:]+f[:1]
     for j in range(1,len(f)-1):T.append((f[0],f[j],f[j+1]));nm.append(n)
    V=X[np.asarray(T,int)];lo=V.min(1);hi=V.max(1);near=np.flatnonzero(((wl<=hi.max(0)+1e-9)&(wh>=lo.min(0)-1e-9)).all(1));cnt=0;hits=set()
    for k in range(0,len(V),24):
     x,y=np.nonzero(((lo[k:k+24,None]<=wh[near][None]+1e-9)&(hi[k:k+24,None]>=wl[near][None]-1e-9)).all(2));x=x+k;y=near[y];cnt+=len(x);need(cnt<4_000_000,'unchanged strict source broadphase cap')
     for l in range(0,len(x),4096):
      a0,b0=x[l:l+4096],y[l:l+4096];ok=exact(V[a0],W[b0]);hits.update((nm[i],int(face[j])) for i,j in zip(a0[ok],b0[ok]))
    sets.append(hits)
   o,n=sets;rr['actualFans'].append({'fan':fan,'actualOriginalRibWoodContactPairs':sorted(o),'actualCandidateRibWoodContactPairs':sorted(n),'actualNewRibWoodContactPairs':sorted(n-o),'actualRemovedRibWoodContactPairs':sorted(o-n)})
   print('CERCIS_TARGET_RIB_CONTACT',fan,rr['actor'],len(o),len(n),len(n-o),flush=True)
 report={'kind':'Actual 3 target source juvenile rib tubes old/new strict original active raw wood contact faces, exact original clock/host preserved. No native, wind or rib-peer claim','actualRows':rows,'actualNoNewRibWoodContacts':all(not f['actualNewRibWoodContactPairs'] for r in rows for f in r['actualFans']),'nativeStarted':False,'artAccepted':False}
 a.out.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('CERCIS_TARGET_RIB_CONTACT_SOURCE',H(a.out),report['actualNoNewRibWoodContacts'],flush=True)
if __name__=='__main__':main()
