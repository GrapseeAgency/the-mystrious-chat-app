#!/usr/bin/env python3
"""Seven additive juvenile Cercis leaf candidates on actual independently
reopened saved parent. Read-only raw SDNA, selected age brackets only; no
full shape-date scan and no Blender. Exact existing nursery donor (seed 1,
not the earlier schematic seed 0). Local source host material-ring seating,
petiole direction/skin engagement and local blade triangles sampled at
actual birth, selected target and release. Does NOT prove whole-tree/wind/
flight/other leaf contacts or native authoring. Original parent untouched.
"""
import argparse,hashlib,json,math,sys,tempfile,time
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
from recompute_reconstructed_redbud_leaf_transfer import unpack
from read_reconstructed_redbud_native_leaf_geometry import read_native
from build_root_clear_near_groundcover_source_v3 import read_keys
from study_redbud_juvenile_crown_leaf_roll_v1 import matrix
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
J=lambda p:json.loads(p.read_text())
def need(c,m):
 if not c:raise RuntimeError(m)
def interp(deck,f):
 keys=sorted(deck);i=int(np.searchsorted(keys,f,side='right')-1);i=max(0,min(len(keys)-1,i))
 if f==keys[i] or i==len(keys)-1:return deck[keys[i]]
 q=(f-keys[i])/(keys[i+1]-keys[i])
 return (deck[keys[i]].astype(float)*(1.-q)+deck[keys[i+1]].astype(float)*q).astype('<f4')
def brackets(full,t):
 i=max(0,min(len(full)-1,int(np.searchsorted(full,t,side='right')-1)));return (full[i],) if t==full[i] else (full[i],full[i+1])
def mesh_tri(faces):
 return np.asarray([ (a,b,c) for f in faces for a,b,c in [(f[0],f[j],f[j+1]) for j in range(1,len(f)-1)]],int)
def main():
 t=time.monotonic();p=argparse.ArgumentParser()
 for n in ('root','master','stock','candidate','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(np.__version__=='1.24.3' and not a.out.exists() and H(a.master)=='d3217ad69e63b518bd982677120245dc3b717d0bae446c86ba2dbc8dab0a79b5' and H(a.stock)=='67727814670c1d0477a54ae18ad6d73fd7905d9f2fefe064eac32417de011fb5' and H(a.candidate)=='b67086221e7046829c5622d991bf6f5244103d673ad4666c2a366de4342f6335','exact actual current independently reopened master, candidate and fresh source proof')
 st=J(a.stock);q=J(a.candidate);need(st['actualNativeLoaded'] and st['sourceUnchanged'] and st['actualSceneSHA256']==H(a.master) and st['stage']=='species-bark-finish' and q['actualOriginalAllOrganFieldsExact'] and q['actualNewCandidateCount']==7,'actual original parent and seven additive source rows')
 rows=q['actualCandidateSourceRows'];full=st['wood']['dates'];needed=sorted(set(k for r in rows for t0 in (r['birth'],r['sourceActualTargetFrame'],r['drop']) for k in brackets(full,t0)))
 with tempfile.TemporaryDirectory(prefix='actual-redbud-tip-source-',dir=a.out.parent) as folder:
  raw=Path(folder)/'actual-source.raw.blend';rawsha,rawsize=unpack(a.master,raw);need(rawsha=='0eadb7f5bf2ea730129180346178e433df356bad7f54b9ef69995ab96be6ae75','actual previously independently decoded native raw exact')
  deck=read_keys(raw,{str(f):st['wood']['coordinates'][str(f)] for f in needed},99506)
  _,c,_,donors=read_native({}, {}, {},raw,rawsha)
 need(all(F(deck[f])==st['wood']['coordinates'][str(f)] for f in needed),'actual only selected original saved wood brackets exact')
 donor='Nursery true leaf | anatomical veins and real petiole';base,fold=donors[donor];need(base.shape==fold.shape==(290,3) and F(base)=='ee486ec884fa8ac4897c4cdb91540240d53cae944af0ed629b7b613196d1d263' and F(fold)=='e6956485fe883a93bc6f34f505532afab1a9c058a1ee3d2a0acf60e9b6e661c1','actual genuine existing original nursery donor seed1 exact; not schematic donor seed0')
 S=a.root/'rising-sun-redbud';src=S/'revision-c3-9-true-root-collar-continuity/src';mats=S/'revision-c3-9-true-root-collar-continuity/actual-f282-native-primary-junction-audit-v1'
 need(H(src/'cambial_wood.py')=='78ee28a7f3f4419933693d9e919f396cf5277a9d5473ec297ee340f162684b38' and H(mats/'primary_attachment_material.py')=='76c5756a0b4044f911028dcd75f93301277064398dc94f9f4960c78e400d28e6','actual exact source geometry and material seating')
 sys.path.insert(0,str(src));sys.path.insert(0,str(mats));import cambial_wood as cw;from primary_attachment_material import material_seat;from root_collar_fairing import exact_sat,unit
 from leaf_fold_clock import leaf_fold_keys
 _,tree=cw.grow_tree('rising-sun-redbud');faces,meta,L=cw.wood_geom(tree);need(len(meta)==99506,'actual source indexed original wood topology')
 # Existing exact lamina grid from original source blade_into; no vein or
 # petiole collision clearance claim. Candidate support root purposely in bark.
 lamtri=mesh_tri([tuple((i*11+j,i*11+j+1,(i+1)*11+j+1,(i+1)*11+j)) for i in range(15) for j in range(10)])
 # Only actual host indexed strips ± two source rings, no all-tree/date scan.
 # Include any active original face touching the selected ring roster.
 hostfaces={k:[] for k in {r['owner'] for r in rows}}
 for i,face in enumerate(faces):
  own={meta[v][0] for v in face[:-1]}
  for k in own.intersection(hostfaces):hostfaces[k].append(i)
 starts=np.asarray(L.face_start);ends=np.asarray(L.face_end);records=[];bad=[]
 for i,r in enumerate(rows):
  for f in sorted(set((r['birth'],r['sourceActualTargetFrame'],r['drop']))):
   x=interp(deck,f);need(cw.reach(tree[r['owner']],f)+1e-12>=r['seat'],'actual proposed station physically emerged at sample')
   seat,_,_,info=material_seat(x,x,tree,L,r,f);rad=unit(np.asarray(info['actualOldRadialDirection']));M=matrix(r['axis'],0.);localdir=unit(base[181:186].astype(float).mean(0)-base[176:181].astype(float).mean(0))@M
   dot=float(localdir@rad);margin=info['actualPhysicalNewRingInsideRadialMarginM']
   b,n,t0=L[r['owner']];j=info['actualSourceRingIndex'];vid=set(range(b+n*max(0,j-2),b+n*min(len(t0),j+4)))
   local=[z for z in hostfaces[r['owner']] if starts[z]<=f<ends[z] and any(v in vid for v in faces[z][:-1])]
   T=mesh_tri([faces[z][:-1] for z in local]);wood=x[T].astype(float);checks=[]
   for label,don in (('existing_basis',base),('existing_folded',fold)):
    xyz=seat+float(r['scale'])*(don.astype(float)@M);leaf=xyz[lamtri];lb=leaf.min(1);ub=leaf.max(1);wl=wood.min(1);wu=wood.max(1)
    aa,bb=np.nonzero(np.all((ub[:,None]>=wl[None]-1e-9)&(lb[:,None]<=wu[None]+1e-9),axis=2));hits=int(exact_sat(leaf[aa],wood[bb]).sum()) if len(aa) else 0
    checks.append({'donor':label,'actualLocalBroadPairCount':len(aa),'actualLocalLaminaHostTriContacts':hits})
   ok=margin>1e-6 and dot>.55 and all(z['actualLocalLaminaHostTriContacts']==0 for z in checks)
   rec={'row':i,'owner':r['owner'],'frame':f,'actualCandidateSourceSeatM':seat.tolist(),'actualSourceHostRingIndex':j,'actualMaterialEdge':info['actualOldSourceMaterialEdge'],'actualRadialInsetMarginM':margin,'actualNativeExistingDonorPetioleOutwardDot':dot,'actualLocalHostTriangles':len(T),'actualTwoDonorShapeEndpointLaminaChecks':checks,'passed':ok}
   records.append(rec)
   if not ok:bad.append(rec)
 need(H(a.master)==st['actualSceneSHA256'] and H(a.candidate)=='b67086221e7046829c5622d991bf6f5244103d673ad4666c2a366de4342f6335','actual immutable parent and candidate source')
 rec={'kind':'Actual independently saved original Redbud host material seat and exact genuine original nursery leaf basis/fold, seven new-source candidates, local endpoint sampled source constraints only; no full chronology or complete host/neighbor/flight/contact/optical acceptance','actualParentMasterSHA256':H(a.master),'actualParentStockSHA256':H(a.stock),'actualCandidateSourceSHA256':H(a.candidate),'actualReadOnlyDecodedRawSHA256':rawsha,'actualGenuineNurseryDonorName':donor,'actualGenuineNurseryDonorSeed':1,'actualPriorSourceStudySeed0WasSchematicOnly':True,'actualGenuineDonorBasisSHA256':F(base),'actualGenuineDonorFoldSHA256':F(fold),'actualSelectedNativeSourceBracketHashes':{str(f):F(deck[f]) for f in needed},'actualSampleRows':records,'actualSourceLocalHostEndpointGatesPassed':not bad,'actualHeldSampleRows':bad,'actualFullActorAndWindAndFlightContactsPending':True,'nativeStarted':False,'artAccepted':False,'wallSeconds':round(time.monotonic()-t,3)}
 a.out.write_text(json.dumps(rec,sort_keys=True,indent=2)+'\n');print(H(a.out),len(records),len(bad),flush=True)
if __name__=='__main__':main()
