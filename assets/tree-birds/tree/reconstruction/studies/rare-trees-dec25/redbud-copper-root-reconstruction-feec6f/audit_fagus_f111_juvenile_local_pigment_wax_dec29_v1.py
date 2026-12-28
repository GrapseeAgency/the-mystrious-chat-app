#!/usr/bin/env python3
"""Actual selected f111 source roster, local pigment/wax material blend.
No inferred original Blender RGB interpolation: check mathematical weights
and representative source swatch inputs only, exact full-open original
material passthrough. Original source clock/scale/attachment unchanged.
"""
from pathlib import Path
import argparse,hashlib,json
from fagus_juvenile_actor_local_pigment_wax_dec29_v1 import local_weights,pigment_socket_values,lin,LIVE,DRY,EARLY,LATE
from copper_juvenile_actor_local_open_senesce_clock_dec28_v1 import timing
HERE=Path(__file__).resolve().parent
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(c,m):
 if not c:raise RuntimeError(m)
def main():
 p=argparse.ArgumentParser();p.add_argument('out',type=Path);a=p.parse_args()
 prior=HERE/'COPPER-F111-ACTUAL-JUVENILE-LEAF-HOSTS-V1-DEC28.json';old=HERE.parent/'copper-beech/revision-c2-9-persistent-spray-wood-node-leaves/src/species_anatomy.py'
 need(not a.out.exists() and H(prior)=='769bc91eb8981158d4ab68a587bdb4181589b3cea37ca0bc6f075d628bf3ccac','exact actual original actor proof')
 src=old.read_text();need("(1,'a37a62' if bee" in src and "(280,'986e4c')" in src and "'.44 if bee" not in src and '.44 if bee else .50' in src and '.245 if bee else .18' in src,'original nursery pigment and socket source')
 rows=[];sample_rgb=lin('793d48')
 for r in json.loads(prior.read_text())['actualAllActorOriginalRowsAndHostMeasurements']:
  q=r['originalActor'];o=r['actualOriginalOpenSpan'];s=r['actualOriginalExitSpan'];b,m,c,d=timing(q,o,s);need(b<m<=c<d,'actual source local windows')
  e,k=local_weights(q,o,s,111);now=pigment_socket_values(q,o,s,111,sample_rgb)
  need(pigment_socket_values(q,o,s,b,sample_rgb)==(EARLY,LIVE) and pigment_socket_values(q,o,s,m,sample_rgb)==(sample_rgb,LIVE) and pigment_socket_values(q,o,s,c,sample_rgb)==(sample_rgb,LIVE) and pigment_socket_values(q,o,s,d,sample_rgb)==(LATE,DRY),'exact source-local material endpoints')
  dates=sorted(set([b,m,c,d,111]+[b+(d-b)*i/100 for i in range(101)]));weights=[local_weights(q,o,s,f) for f in dates]
  need(all(x>=-1e-12 and y>=-1e-12 and x+y<=1+1e-12 for x,y in weights),'age regions bounded and never overlapping')
  need(all(weights[i+1][0]<=weights[i][0]+1e-12 and weights[i+1][1]>=weights[i][1]-1e-12 for i in range(len(weights)-1)),'monotonic birth and senescence')
  rows.append({'actor':[r['group'],r['originalGroupRowIndex']],'originalBirthOpenCurlDrop':[b,m,c,d],'f111OpeningTintWeight':e,'f111DryTintWeight':k,'f111SurfaceSocketValues':list(now[1]),'originalScaleF111':r['actualOriginalSceneScaleF111'],'actualStationClockGeometryNotChanged':True,'sampleCount':len(dates)})
 report={'kind':'Actual f111 Fagus nursery actor local pigment/wax source study, preserving original color phase between individual opening and drying; no native','actualActorReceiptSHA256':H(prior),'originalMaterialSHA256':H(old),'actualRows':rows,'positiveSourceScaleRows':sum(r['originalScaleF111']>0 for r in rows),'positiveSourceScaleOpeningRows':sum(r['originalScaleF111']>0 and r['f111OpeningTintWeight']>0 for r in rows),'positiveSourceScaleDryingRows':sum(r['originalScaleF111']>0 and r['f111DryTintWeight']>0 for r in rows),'fullOpenExactOldPhasePassThrough':True,'sourceSocketTargetsAreArtistValues':True,'originalNativeEvaluatedPhaseNotResampled':True,'nativeInstanceBridgePending':True}
 a.out.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('FAGUS_ACTOR_LOCAL_PIGMENT',H(a.out),report['positiveSourceScaleOpeningRows'],report['positiveSourceScaleDryingRows'])
if __name__=='__main__':main()
