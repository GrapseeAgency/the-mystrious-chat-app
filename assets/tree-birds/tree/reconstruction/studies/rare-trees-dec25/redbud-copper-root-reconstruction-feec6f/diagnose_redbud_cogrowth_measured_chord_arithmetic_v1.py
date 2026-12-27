#!/usr/bin/env python3
"""Read-only actual source failure diagnostic. Distinguish requested
original piecewise arc-coordinate travel from the discrete candidate
ring-center chord length. No relaxation, no native, no source mutation.
Original two-date candidate failed before child subtree transformation."""
import argparse,hashlib,json,sys,tempfile,time
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
from audit_redbud_new_tip_actual_saved_host_donor_v1 import H,F,J,need
from recompute_reconstructed_redbud_leaf_transfer import unpack
from build_root_clear_near_groundcover_source_v3 import read_keys
from redbud_juvenile_distal_primary_measured_growth_remap_v1 import shortest_rotation,unit,smooth
from redbud_juvenile_primary_co_growth_material_subtree_v1 import growth_beta
def chord_prediction(original,lock,short):
 a=np.asarray(original,dtype='<f4');x=a.astype(float);m=len(x);z=x.mean(1);arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(z,axis=0),axis=1))];free=float(arc[-1]-arc[lock]);u=(arc[lock:]-arc[lock])/free;target=arc[lock:]-short*smooth(u)
 need(np.all(np.diff(target)>0),'actual strictly monotonic original polyline travel')
 tang=np.array([unit(z[min(i+1,m-1)]-z[max(i-1,0)]) for i in range(m)])
 Ctarget=z.copy();pre=x.copy()
 for i in range(lock+1,m):
  at=target[i-lock];j=max(lock,min(m-2,int(np.searchsorted(arc,at,side='right')-1)));w=float(np.clip((at-arc[j])/max(arc[j+1]-arc[j],1e-15),0,1));c=(1-w)*z[j]+w*z[j+1];d=unit((1-w)*tang[j]+w*tang[j+1]);R=shortest_rotation(tang[i],d);Ctarget[i]=c;pre[i]=c+(x[i]-z[i])@R.T
 actual=pre.astype('<f4');ca=actual.astype(float).mean(1);oldlength=float(arc[-1]);expected=float(np.linalg.norm(np.diff(Ctarget,axis=0),axis=1).sum());measured=float(np.linalg.norm(np.diff(ca,axis=0),axis=1).sum());disc=oldlength-measured;target_arc=float(target[-1]);chord_shortcut=target_arc-expected
 # Exact geometry: projected center coordinates are the old polyline arc
 # interpolation positions, whose discrete chords can be shorter than the
 # path travel by skipping original polyline bends. This is not float drift.
 # Actual rounded candidate arc error bounded mathematically by sum of all
 # adjacent observed center rounding errors plus float64 sum machine bound.
 e=np.linalg.norm(ca-Ctarget,axis=1);bound=float(np.sum(e[:-1]+e[1:]))+np.finfo(float).eps*max(1.,oldlength)*len(z)*8
 ulp=np.abs(np.spacing(np.abs(actual))).astype(float)/2;rounding=np.abs(actual.astype(float)-pre);need(np.all(rounding<=ulp+np.finfo(float).tiny),'actual IEEE float32 individual coordinate rounding bound')
 oldrad=np.linalg.norm(x-z[:,None],axis=2);newrad=np.linalg.norm(actual.astype(float)-ca[:,None],axis=2);raderr=float(np.max(np.abs(oldrad-newrad)))
 need(abs(measured-expected)<=bound and chord_shortcut>=-bound,'actual discrete geometric chord/rounding bound')
 return {'actualOriginalArcM':oldlength,'actualRequestedArcCoordinateTravelReductionM':short,'actualMappedTargetEndpointArcCoordinateM':target_arc,'actualExpectedDiscreteMappedChordLengthM':expected,'actualExpectedGeometricChordShortcutM':chord_shortcut,'actualMeasuredRoundedCandidateArcM':measured,'actualMeasuredRoundedCandidateShorteningM':disc,'actualMeasuredMinusRequestedM':disc-short,'actualMeasuredVsExpectedChordLengthResidualM':abs(measured-expected),'actualDerivedFloat32CenterRoundingArcErrorBoundM':bound,'actualOriginalGuardWouldPass':0<disc<=short+2e-4 and disc>=short*.80,'actualOriginalRingRadialErrorM':raderr,'actualOriginalProtectedPrefixExact':np.array_equal(actual[:lock+1],a[:lock+1]),'actualCandidateFloat32RingSHA256':F(actual)}
def main():
 t=time.monotonic();p=argparse.ArgumentParser()
 for n in ('root','master','stock','held','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(np.__version__=='1.24.3' and a.out.is_absolute() and not a.out.exists() and H(a.master)=='d3217ad69e63b518bd982677120245dc3b717d0bae446c86ba2dbc8dab0a79b5' and H(a.stock)=='67727814670c1d0477a54ae18ad6d73fd7905d9f2fefe064eac32417de011fb5' and H(a.held)=='2106bb696b83869e144e6d2b3da01cd2d23daac7556d74e7fa88ecffb0fa0150','actual old independent parent and immutable actual negative source proof')
 st=J(a.stock);old=J(a.held);need(old['held'] and all(x['specificSourceFailure']=='actual measured centerline shortening not reproduced' for x in old['actualHeldSourceSamples']),'actual same failed source arithmetic predicate')
 dates=(82,106)
 with tempfile.TemporaryDirectory(prefix='actual-redbud-chord-',dir=a.out.parent) as tmp:
  raw=Path(tmp)/'old.raw.blend';rh,rs=unpack(a.master,raw);deck=read_keys(raw,{str(f):st['wood']['coordinates'][str(f)] for f in dates},99506)
 src=a.root/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src';sys.path.insert(0,str(src));import cambial_wood as cw
 _,tree=cw.grow_tree('rising-sun-redbud');faces,meta,L=cw.wood_geom(tree);rows=[]
 for f,x in deck.items():
  for k in ('arm/00','arm/01','arm/02','arm/03'):
   if cw.birth_switch(tree[k])>f or cw.reach(tree[k],f)<.001:continue
   b,n,u=L[k];orig=x[b:b+n*len(u)].reshape(len(u),n,3);c=orig.astype(float).mean(1);arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))];beta=growth_beta(f,float(arc[-1]),k,cw.birth_switch(tree[k]));short=beta*float(arc[-1]-arc[2])
   if short<=1e-12:continue
   rows.append({'frame':f,'owner':k,**chord_prediction(orig,2,short)})
 need(rows and all(any(r['frame']==f and not r['actualOriginalGuardWouldPass'] for r in rows) for f in dates),'actual separate failed source condition reproduced at both original ages')
 q={'kind':'Actual negative source chord-travel diagnosis: piecewise path endpoint arc coordinate and discrete candidate ring-center chord length differ geometrically, not a float tolerance issue. Exact original guard negative reproduced. No geometry author or native.','actualOriginalHeldCandidateSHA256':H(a.held),'actualOriginalParentMasterSHA256':H(a.master),'actualOriginalParentStockSHA256':H(a.stock),'actualOriginalSourceRawSHA256':rh,'actualOriginalSourceRingDataRows':rows,'nativeStarted':False,'wallSeconds':round(time.monotonic()-t,3)}
 a.out.write_text(json.dumps(q,sort_keys=True,indent=2)+'\n');print(H(a.out),len(rows),flush=True)
if __name__=='__main__':main()
