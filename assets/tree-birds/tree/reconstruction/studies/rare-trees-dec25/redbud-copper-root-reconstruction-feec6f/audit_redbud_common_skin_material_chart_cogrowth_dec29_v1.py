#!/usr/bin/env python3
"""Actual two active original raw endpoints and common topology. Distinct
time-varying material chart evaluation on interpolated raw host source,
instead of linearly interpolated already-projected skin points. Check
all292 exact skin triangles at101 fractions against same projected
endpoint-normal orientation; no full actual native or analytic proof."""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
from redbud_f166_f282_common_material_skin_topology_dec29_v1 import stage,build,TOTAL
from redbud_common_skin_material_chart_cogrowth_dec29_v1 import evaluate
HERE=Path(__file__).resolve().parent
def main():
 p=argparse.ArgumentParser();p.add_argument('receipt',type=Path);p.add_argument('young',type=Path);p.add_argument('mature',type=Path);p.add_argument('out',type=Path);a=p.parse_args();prior=HERE/'REDBUD-F166-F282-COMMON-SKIN-LINEAR-COGROWTH-V1-1-DEC29.json';diag=HERE/'REDBUD-F166-F282-COMMON-SKIN-THREE-HOLDS-V1-DEC29.json'
 need(not a.out.exists() and H(a.receipt)=='126a9394866933677345a43f92300a46a3e56d2256e9efb9a1924b4d9de76678' and H(a.young)=='7c23ad3c798d062fdd88354424b89f39d1d88b13ad05bac41fa34763aef517b3' and H(a.mature)=='04604327a81a548d151abcd15f1078dc87d9f24326b8e0d7452fe0e9a82471fb' and H(prior)=='8c8cdfe5770884427b4e543dd7b66e8490058b01edc59f9a206a440329bcbe51' and H(diag)=='eb5ea34cfdf6cfe935f094883fc2fa972163b07f446f09624b86aeaba43fb2e3','exact actual two source endpoints and old held evidence')
 q=json.loads(a.receipt.read_text());records={r['owner']:r for r in q['originalBranchesAndMaterialApertureRows']};st=[]
 for f,path in ((166,a.young),(282,a.mature)):
  with np.load(path,allow_pickle=False) as d:
   if f==166:ids=d['original_row_ids'];raw=d['source_xyz'];off=d['source_polygon_offsets'];flat=d['source_original_polygon_vertices']
   else:ids=d['original_ids'];raw=d['original_raw_xyz'];off=d['original_polygon_offsets'];flat=d['original_polygon_vertices']
  st.append(stage(ids,raw,[tuple(flat[l:r].tolist()) for l,r in zip(off[:-1],off[1:])],records))
 V,skin,bridge,rec=build(st);T=np.asarray(skin,int);pointid,P0=evaluate(st,rec,0.);P1=evaluate(st,rec,1.)[1];I=np.searchsorted(pointid,T);need(np.array_equal(pointid[I],T),'actual common skin station identity')
 # Same endpoint normal-bisector projected area used for prior world
 # shape linear analytic hold. Dynamic material evaluator sampled instead.
 A=P0[I];B=P1[I];n0=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]);n1=np.cross(B[:,1]-B[:,0],B[:,2]-B[:,0]);n0/=np.linalg.norm(n0,axis=1)[:,None];n1/=np.linalg.norm(n1,axis=1)[:,None];N=n0+n1;N/=np.linalg.norm(N,axis=1)[:,None]
 # Exact original endpoint actual material geometry within source float32
 # precision; all new skin/old parent boundary identities preserved.
 err=[]
 for j,P in enumerate((P0,P1)):
  known=pointid>=TOTAL;expected=V[j][pointid[known]-TOTAL].astype(float);err.append(float(np.max(np.linalg.norm(P[known]-expected,axis=1))))
 need(max(err)<2e-7,'exact actual endpoint material map source tolerance')
 held={};minimum=np.inf
 for f in np.linspace(0,1,101):
  P=evaluate(st,rec,float(f))[1][I];n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);area=.5*np.sum(n*N,axis=1);minimum=min(minimum,float(area.min()))
  for i in np.flatnonzero(area<=1e-18):held.setdefault(int(i),[]).append([float(f),float(area[i])])
 report={'kind':'Distinct dynamic material chart local skin path across 101 relative raw-host interpolation samples; original nonlinear actual intermediate source not claimed','oldLinearHeldReceiptSHA256':H(prior),'actualRows':len(T),'actualRelativeSamples':101,'actualEndpointReconstructedErrorM':err,'actualMinimumSampledProjectedAreaM2':minimum,'actualHeldTriangleRows':[{'triangleID':i,'originalSourceIDs':T[i].tolist(),'relativeSamples':v} for i,v in held.items()],'actualOldThreeHeldIDs':[r['triangle'] for r in json.loads(prior.read_text())['heldTriangleRows']],'held':bool(held),'fullAnalyticBetweenSamplesOriginalSourceAndStrictPending':True,'nativeStarted':False,'artAccepted':False}
 a.out.write_text(json.dumps(report,sort_keys=True,separators=(',',':'))+'\n');print('REDBUD_DYNAMIC_CHART_COGROWTH',H(a.out),len(held),minimum,err)
if __name__=='__main__':main()
