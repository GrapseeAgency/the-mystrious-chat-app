#!/usr/bin/env python3
"""Pure read-only correction for the exact V10 proof's shadowed witness count.
Original receipt and native negative remain immutable. Requires actual native
diagnostic to demonstrate only this bookkeeping predicate failed. Recompute
original official field bit-exact, require actual native and pure topology
socket count AND roster identity. No tolerance or field replacement.
"""
import argparse,ast,hashlib,json,sys,time
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def F(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
J=lambda p:json.loads(p.read_text())
def need(c,m):
 if not c:raise RuntimeError(m)
def main():
 t=time.monotonic();p=argparse.ArgumentParser()
 for n in ('root','diagnostic','prior-context','out'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--diagnostic-sha',required=True);p.add_argument('--prior-context-sha',required=True);a=p.parse_args()
 need(np.__version__=='1.24.3' and H(a.diagnostic)==a.diagnostic_sha and H(a.prior_context)==a.prior_context_sha=='b327fb1bb236e4e09ef77e71bd89e9688487a0dbe14e82587a74860596e73073' and not a.out.exists(),'exact actual native diagnosis, earlier exact independent count context, fresh output')
 qpath=HERE/'REDBUD-PHYSICAL-BARK-RELIEF-AXIS-V10-PROOF.json';audit=HERE/'audit_redbud_physical_bark_axis_and_grass_v10.py'
 q=J(qpath);d=J(a.diagnostic);prior=J(a.prior_context)
 need(H(qpath)==d['actualOfficialAxisProofSHA256']=='d32264c9b643e853a9051b2cc985b38b6cec8b6bda5ca849358355093f2627b3' and H(audit)=='ac4e7f597c5a48d958268f94e5b97961edb03bb0ed6efc92ccffcfecaa5b49ea','original immutable official proof and exact generating source')
 text=audit.read_text();ast.parse(text);lines=text.splitlines()
 need('attr,w=bark_axis_coordinates(tree,L,mature)' in lines[34] and 'len(w)==len(L.sockets)' in lines[34] and 'w=(u-ii)[:,None]' in lines[56] and "'actualSharedSocketCoordinateWitnesses':len(w)" in lines[62],'actual precisely shadowed source binding after strict original validation')
 need(d['actualPriorFailureLogSHA256']=='6fd070ddc8a045d104428beac5aa1efd80635b894db83ce3f8d9f5bb31d40677' and d['actualNativeSourceUnchanged'] and d['actualNativeMatureGeometryPredicate'] and d['actualNativeAxisHashPredicate'] and not d['actualNativeSharedSocketPredicate'] and not d['nativeRendered'] and not d['nativeAuthorStarted'],'actual diagnosis isolates only erroneous count label; no geometry or axis mismatch')
 need(prior['actualNativeAndPureAxisExact'] and prior['actualPureSocketWitnessCount']==191 and prior['actualOriginalParentMasterSHA256']=='d3217ad69e63b518bd982677120245dc3b717d0bae446c86ba2dbc8dab0a79b5','actual prior independent unchanged topology count context')
 for name,row in d['actualDiagnosticFixtureFiles'].items():
  f=a.diagnostic.parent/name;need(H(f)==row['sha256'] and f.stat().st_size==row['bytes'],'actual immutable numeric native diagnostic '+name)
 mature=np.load(a.diagnostic.parent/'actual-native-v10-mature.npy',allow_pickle=False);native=np.load(a.diagnostic.parent/'actual-native-v10-axis.npy',allow_pickle=False)
 need(mature.shape==native.shape==(99506,3) and mature.dtype==native.dtype==np.dtype('<f4') and F(mature)==d['actualMatureGeometrySHA256']==q['actualMatureGeometrySHA256'] and F(native)==d['actualNativeAxisFloat32SHA256']==q['actualMatureAxialFieldSHA256'],'original exact geometry and axis bytes')
 src=a.root/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src';need(H(src/'cambial_wood.py')=='78ee28a7f3f4419933693d9e919f396cf5277a9d5473ec297ee340f162684b38' and H(src/'bark_axis_texture.py')=='d49c0289bcf18cf558f98eb17f4775601f9d47989f2edca3d977f0f4a99414a9','exact original source axis and tree')
 sys.path.insert(0,str(src));import cambial_wood as cw;import bark_axis_texture as bt
 _,tree=cw.grow_tree('rising-sun-redbud');faces,meta,L=cw.wood_geom(tree);pure,witness=bt.bark_axis_coordinates(tree,L,mature);count=len(witness)
 names=[r[0] for r in witness]
 need(len(meta)==len(mature) and count==len(L.sockets)==len(set(names))==191==d['actualNativeSharedSocketCount'] and set(names)==set(L.sockets),'actual exact complete original indexed socket roster and native count')
 need(F(pure)==F(native)==q['actualMatureAxialFieldSHA256'] and np.array_equal(pure.view('<u4'),native.view('<u4')),'actual independent pure official field remains bit-exact to actual native source and original proof')
 # All primary transition arrays are 2 rings, final processed owner's actual
 # aperture circumference determines the accidentally serialized weight length.
 old_count=q['actualSharedSocketCoordinateWitnesses'];changed=q['actualCollarMeasuredOutwardShoulderCorrection'];last_owner=next(reversed(changed)).split("'")[1]
 need(len(L.sockets[last_owner]['boundary'])==old_count==22 and d['expectedOfficialSharedSocketCount']==old_count,'actual original erroneous count equals last collar interpolation weight row count')
 rec={'kind':'Independent actual V10 witness receipt correction; original official source audit verified all sockets before Python variable shadowing; original field/geometry/contact/actor predicates preserved, actual diagnostic isolates count label only','actualOriginalProofSHA256':H(qpath),'actualOriginalAuditSourceSHA256':H(audit),'actualPriorNativeFailureLogSHA256':d['actualPriorFailureLogSHA256'],'actualNativeDiagnosticSHA256':H(a.diagnostic),'actualPriorSavedNativePureContextSHA256':H(a.prior_context),'actualOriginalMisreportedCount':old_count,'actualShadowedWeightLastOwner':last_owner,'actualShadowedWeightArrayRows':len(L.sockets[last_owner]['boundary']),'actualCorrectedExactOriginalSocketCount':count,'actualCompleteSocketNames':names,'actualNativeSocketCount':d['actualNativeSharedSocketCount'],'actualPureOriginalGeometrySHA256':F(mature),'actualPureOriginalAxisFloat32SHA256':F(pure),'actualNativeOriginalAxisFloat32SHA256':F(native),'actualAllOriginalPredicatesRetained':True,'actualOnlyReceiptCountBindingCorrected':True,'nativeStarted':False,'nativeAuthorEligibility':True,'held':False,'wallSeconds':round(time.monotonic()-t,3)}
 a.out.write_text(json.dumps(rec,sort_keys=True,indent=2)+'\n');print(H(a.out),count,F(pure),flush=True)
if __name__=='__main__':main()
