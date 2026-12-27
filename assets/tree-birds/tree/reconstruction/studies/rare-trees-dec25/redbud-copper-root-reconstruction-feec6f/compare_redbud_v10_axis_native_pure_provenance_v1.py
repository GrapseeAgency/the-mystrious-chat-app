#!/usr/bin/env python3
"""Independent official NumPy replay on exact actual diagnosed V10 mature
geometry. No native launch, no old geometry scan. Compare native and pure
path/basis/centroid/arc intermediate bytes to locate actual axis discrepancy.
Only emit authoritative source field fixture if original exact pure hash
and shared-socket count match; no tolerance or approximate acceptance.
"""
import argparse,hashlib,json,os,sys,time,collections
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
from redbud_v10_axis_float_provenance import collect
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(x,d='<f4'):return hashlib.sha256(np.asarray(x,dtype=d).tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def need(c,m):
 if not c:raise RuntimeError(m)
def stats(a,b):
 a=np.asarray(a);b=np.asarray(b);need(a.shape==b.shape and a.dtype==b.dtype and np.isfinite(a).all() and np.isfinite(b).all(),'exact comparable finite numeric source arrays')
 d=np.abs(a.astype(float)-b.astype(float));ident=a.view('u'+str(a.dtype.itemsize))==b.view('u'+str(b.dtype.itemsize));numeric=a==b;bad=~ident
 return {'shape':list(a.shape),'dtype':str(a.dtype),'actualNativeBytesSHA256':hashlib.sha256(a.tobytes()).hexdigest(),'actualPureBytesSHA256':hashlib.sha256(b.tobytes()).hexdigest(),'actualDifferentBitComponents':int(bad.sum()),'actualDifferentNumericComponents':int((~numeric).sum()),'actualOnlySignedZeroDifferences':int(np.count_nonzero(bad&numeric)),'actualMaxAbsoluteComponentDifference':float(d.max(initial=0.)),'actualMinimumPositiveDifference':float(d[d>0].min()) if np.any(d>0) else None}
def main():
 t=time.monotonic();p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--diagnostic',type=Path,required=True);p.add_argument('--diagnostic-sha',required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();need(np.__version__=='1.24.3' and H(a.diagnostic)==a.diagnostic_sha and a.out.is_dir() and not any(a.out.iterdir()),'official exact source runtime, actual read-only native diagnostic and fresh private output')
 d=J(a.diagnostic);ap=HERE/'REDBUD-PHYSICAL-BARK-RELIEF-AXIS-V10-PROOF.json';q=J(ap);need(H(ap)==d['actualOfficialAxisProofSHA256']=='d32264c9b643e853a9051b2cc985b38b6cec8b6bda5ca849358355093f2627b3' and d['actualPriorFailureLogSHA256']=='6fd070ddc8a045d104428beac5aa1efd80635b894db83ce3f8d9f5bb31d40677' and d['actualNativeSourceUnchanged'] and d['actualNativeMatureGeometryPredicate'] and not d['nativeRendered'] and not d['nativeAuthorStarted'],'actual exact previous failed parent and mature source diagnostic')
 for name,row in d['actualDiagnosticFixtureFiles'].items():
  f=a.diagnostic.parent/name;need(H(f)==row['sha256'] and f.stat().st_size==row['bytes'],'actual exact native read-only numeric arrays '+name)
 mature=np.load(a.diagnostic.parent/'actual-native-v10-mature.npy',allow_pickle=False);native=np.load(a.diagnostic.parent/'actual-native-v10-axis.npy',allow_pickle=False)
 need(mature.shape==native.shape==(99506,3) and mature.dtype==native.dtype==np.dtype('<f4') and F(mature)==d['actualMatureGeometrySHA256']==q['actualMatureGeometrySHA256'] and F(native)==d['actualNativeAxisFloat32SHA256'],'actual exact native exported mature/axis fields')
 with np.load(a.diagnostic.parent/'actual-native-v10-axis-provenance.npz',allow_pickle=False) as f:npv={k:f[k] for k in f.files}
 src=a.root/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src';need(H(src/'cambial_wood.py')==d['actualSourceModules']['cambial_wood']=='78ee28a7f3f4419933693d9e919f396cf5277a9d5473ec297ee340f162684b38' and H(src/'bark_axis_texture.py')==d['actualSourceModules']['bark_axis_texture']=='d49c0289bcf18cf558f98eb17f4775601f9d47989f2edca3d977f0f4a99414a9','actual exact identical source modules')
 sys.path.insert(0,str(src));import cambial_wood as cw;import bark_axis_texture as bt
 _,tree=cw.grow_tree('rising-sun-redbud');faces,meta,L=cw.wood_geom(tree);need(len(meta)==len(mature),'actual same original geometry roster')
 pure,w=bt.bark_axis_coordinates(tree,L,mature);pv,roster=collect(cw,tree,L,mature);need(roster==d['actualBranchProvenanceRoster'] and set(pv)==set(npv),'actual exact branch owner and intermediate array roster')
 comparison={k:stats(npv[k],pv[k]) for k in sorted(pv)};axis=stats(native,pure);bad=np.any(native.view('<u4')!=pure.view('<u4'),axis=1);owners=collections.Counter(meta[i][0] for i in np.flatnonzero(bad));actual=[]
 for i in np.flatnonzero(bad)[:32]:actual.append({'vertex':int(i),'owner':meta[i][0],'actualNative':native[i].tolist(),'actualPure':pure[i].tolist(),'actualNativeUint32':native[i].view('<u4').tolist(),'actualPureUint32':pure[i].view('<u4').tolist()})
 purepass=F(pure)==q['actualMatureAxialFieldSHA256'] and len(w)==q['actualSharedSocketCoordinateWitnesses'];proof_path=None
 if purepass:
  f=a.out/'actual-official-v10-source-axis.npy';np.save(f,pure,allow_pickle=False);need(F(np.load(f,allow_pickle=False))==q['actualMatureAxialFieldSHA256'],'actual exact original official field fixture roundtrip');proof_path={'name':f.name,'sha256':H(f),'bytes':f.stat().st_size,'actualExactOfficialAxisFloat32SHA256':F(pure)}
 order=('originalBranchPaths','originalReferenceVectors','actualLongitudinalCrosswiseBases','actualGeometryRingCenters','actualGeometryRingCumulativeArcs');first=[k for k in order if comparison[k]['actualDifferentBitComponents']>0]
 out={'kind':'Independent pure official bundled NumPy replay on actual exact native mature V10 geometry; exact native vs pure branch path, frame bases, ring center/arc and final axis byte provenance, no approximation or source mutation','actualNativeDiagnosticSHA256':H(a.diagnostic),'actualV10PhysicalMatureGeometrySHA256':F(mature),'actualOriginalOfficialAxisProofSHA256':H(ap),'actualNativeAxisFloat32SHA256':F(native),'actualPureAxisFloat32SHA256':F(pure),'actualOriginalExpectedOfficialAxisFloat32SHA256':q['actualMatureAxialFieldSHA256'],'actualNativeWitnessCount':d['actualNativeSharedSocketCount'],'actualPureWitnessCount':len(w),'actualOriginalOfficialWitnessCount':q['actualSharedSocketCoordinateWitnesses'],'actualExactPureOfficialFieldRecovered':purepass,'actualPureOfficialFixture':proof_path,'actualIntermediateSourceComparisons':comparison,'actualIntermediateDifferentArraysInSourceOrder':first,'actualNativeVsPureAxisComparison':axis,'actualAxisDifferentVertexRows':int(bad.sum()),'actualAxisMismatchOwnerCounts':dict(sorted(owners.items())),'actualFirst32AxisMismatchWitnesses':actual,'actualNativeNumericRuntime':d['actualNumericRuntime'],'actualPureNumericRuntime':{'numpy':np.__version__,'python':sys.version.split()[0],'OpenBLASThreads':os.environ.get('OPENBLAS_NUM_THREADS'),'OMPThreads':os.environ.get('OMP_NUM_THREADS'),'numpyErrorModes':np.geterr()},'actualExactAuthorRepairEligibility':purepass and (not d['actualNativeAxisHashPredicate'] or not d['actualNativeSharedSocketPredicate']),'nativeStarted':False,'held':not purepass,'wallSeconds':round(time.monotonic()-t,3)}
 p=a.out/'ACTUAL-REDBUD-V10-AXIS-NATIVE-PURE-PROVENANCE-COMPARISON.json';p.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(H(p),purepass,first,axis['actualDifferentBitComponents'],flush=True)
if __name__=='__main__':main()
