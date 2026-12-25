#!/usr/bin/env python3
"""Pure readable source expectation for exact corrected native stock readback."""
from pathlib import Path
import json,hashlib,sys,ast
import numpy as np
Q=Path(__file__).resolve().parent;D=Q.parent;slug=D.parent.name;bee=slug=='copper-beech'
P=D.parent/('revision-c2-6-juvenile-node-coverage' if bee else 'revision-c3-7-cultivar-lamina-pigment')
sys.path.insert(0,str(D/'src'));import cambial_wood as C
from true_host_seats import TrueHostSeats
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def F(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def need(c,m):
 if not c:raise AssertionError(m)
m=D/('SOURCE-CHECKPOINT-C2-7.json' if bee else 'SOURCE-CHECKPOINT-C3-8.json');source=J(m)
need(all(H(D/n)==v['sha256'] and (D/n).stat().st_size==v['bytes'] for n,v in source['files'].items()),'exact sealed source')
p=D/'src/DISTAL-HOST-SEAT-POLICY.json';pol=J(p);proof=D/'proof/FINAL-DEFORMED-HOST-SOURCE-CONTINUITY-CHECK.json';z=J(proof);need(H(proof)==pol['sourceProofSHA256'] and pol['allRigorousTargetsKept'] and pol['allSourceDatesCollisionFree'],'exact final physical source proof')
oldS=P/'native-juvenile-stock-v4/JUVENILE-CAMBIUM-SUPPLEMENT.json';oldE=P/'native-juvenile-stock-v4/EXPECTED-STOCK-SEASONAL-READBACK.json';s0=J(oldS);e0=J(oldE)
sp,a=C.grow_tree(slug);faces,meta,L=C.wood_geom(a);M=TrueHostSeats(a,L,meta);dates=C.wood_frames(a);rows=C.org(slug,sp,a)
states={f:C.roots_at(a,f) for f in dates}
if not bee:
 from fast_exact_author import prepare_point_decks
 from late_leaf_fall import apply_height_aware_fall
 old_decks=prepare_point_decks(a,rows,dates,states);notes=apply_height_aware_fall(slug,rows,old_decks,dates);need(len(notes)==e0['expectedLateFlightRowsChanged'],'exact old preserved late release scalar fields');del old_decks
# All fixed owner rotations derived purely from the exact selected source
# policy, with no native geometry recomputation needed by the stock probe.
policy=pol['collisionDeflectionPolicy'];target=set(pol['selectedStrictDetachedAxes']);rotation=np.repeat(np.eye(3)[None,:,:],len(a),axis=0)
for i,k in enumerate(M.keys):
 par=M.parents[i]
 if par<0 or M.root[i]:continue
 loc=np.eye(3)
 if k in target and k in policy:loc=M.rigid_rotation(policy[k][:3],policy[k][3])
 rotation[i]=rotation[par]@loc
fields={};axisHashes={}
for g,rr in rows.items():
 v={'Start frame':[q['birth'] for q in rr],'Exit frame':[q['end'] for q in rr],'Release frame':[q['drop'] for q in rr],'Flight length':[q['fall'] for q in rr],'Specimen scale':[q['scale'] for q in rr],'Wind and phyllotaxis phase':[q['flutter'] for q in rr],'Support axis ordinal':[M.ord[q['owner']] for q in rr]};span=[C.phenology_spans(g,q) for q in rr];v['Open span']=[x[0] for x in span];v['Senescence span']=[x[1] for x in span];fields[g]={k:F(x) for k,x in v.items()};axisHashes[g]=F(np.asarray([rotation[M.ord[q['owner']]]@np.asarray(q['axis'],float) for q in rr]))
# Exact selected new actual native cap geometry witnessed at original
# source dates, all parent ring pairs use actual native vertex roster.
sample=[132,161,193,282];w={}
for f in sample:
 st=states[f];q=[]
 for k in sorted(target):
  if C.birth_switch(a[k])>f:continue
  i=M.ord[k];h=M.parents[i];u=min(M.seat[i],st.reach[M.keys[h]]);t=C.mapped(M.params[h],st.reach[M.keys[h]]);j=int(np.clip(np.searchsorted(t,u,side='right')-1,0,len(t)-2));frac=float(np.clip((u-t[j])/max(t[j+1]-t[j],1e-15),0,1))
  q.append({'axis':k,'parent':M.keys[h],'childBase':int(M.base[i]),'childSide':int(M.side[i]),'parentBase':int(M.base[h]+j*M.side[h]),'parentSide':int(M.side[h]),'parentSectionFraction':frac})
 w[str(f)]=q
# Small supplement for current new juvenile actual stored point and
# evaluated frozen attachment proof, reuse previous proven math routines.
g='juvenile node leaf';s0['newJuvenileGroup']['pointDeckSHA256']=z['actualPhysicalOrganPoseDeckHashes'][g]
s0['newJuvenileGroup']['frozenReleaseAnchorSHA256']=z['actualCorrectedDetachedSourceReleaseGroups'][g]['correctedFrozenSourceAnchorFloat32SHA256']
s0['newJuvenileGroup']['sourceOrientationAxes']=[list(rotation[M.ord[q['owner']]]@np.asarray(q['axis'],float)) for q in rows[g]]
s0['newJuvenileGroup']['exactScalarSHA256']=fields[g]
s0['newJuvenileGroup']['sourceDrift']=[q['drift'] for q in rows[g]]
# Redbud old axial bark coordinate field depends on actual corrected
# distal vertices; compute it on the exact new mature source geometry.
bark=None
if not bee:
 from bark_axis_texture import bark_axis_coordinates,ATTR
 old=C.wood_at(a,L,282,states[282]);new,_=M.wood_pose(old,states[282],pol['measuredSeatPolicy'],target,pol['collisionDeflectionPolicy'])
 need(F(new)==pol['exactCorrectedWoodPoseHashes']['282'],'exact physical mature source')
 fld,ww=bark_axis_coordinates(a,L,new);bark={'attribute':ATTR,'sha256':F(fld),'count':len(fld),'sharedGraftWitnesses':len(ww)}
stem='Copper-Beech-Cambial-Rootplate-C2-7-Deformed-Host-Continuity' if bee else 'Rising-Sun-Redbud-Cambial-Rootplate-C3-8-Deformed-Host-Continuity'
result={'kind':'Source exact deformed-host native stock verification expectation; no actual current native yet','sourceManifestSHA256':H(m),'sourceManifestName':m.name,'nativeFileStem':stem,'species':slug,'policySHA256':H(p),'sourceProofSHA256':H(proof),'expectedWoodDates':list(dates),'oldAndNewSourceWoodPoseHashes':{'old':pol['exactPriorWoodPoseHashes'],'new':pol['exactCorrectedWoodPoseHashes']},'expectedWoodVertices':len(meta),'expectedWoodPolygons':len(faces),'expectedRootScaffoldVertexCount':int(M.protected.sum()),'expectedAxisCount':len(a),'expectedOriginalSharedGrafts':len(L.sockets),'expectedOrgansByGroup':{g:len(v) for g,v in rows.items()},'actualExpectedSourceMeasuredStationPoseHashes':z['actualPhysicalOrganPoseDeckHashes'],'sourceScalarAttributeHashes':fields,'sourceRotatedAxisFloat32Hashes':axisHashes,'sourceAllDetachedGroupReleaseAndGradeHashes':z['actualCorrectedDetachedSourceReleaseGroups'],'actualSelectedTargetNativeSampleWitnesses':w,'actualExistingRootAndFineGraftSourceWitnesses':s0['actualCambialContactSourceWitnesses'],'previousActualMatureCopperOpticalHold':bee,'oldExpectedBarkFieldHashes':e0['expectedNativeBarkFieldsSHA256'],'newActualBarkAxisField':bark,'previousExactRootCameraWitness':e0['expectedEarlierActualMatureRootOptics'],'previousExactCameraWitness':e0['expectedEarlierActualCameraWitness'],'juvenileNativeSupplement':s0,'nativeStarted':False,'note':'Exact source physical cap, organ station and release hashes already proved with source fan-triangle collision proof at every key and bundled pure parity; current actual stock must still read every hash, source owner/rotation and selected evaluated wood and organ contact. Native tessellation and all rendered pixels remain separate.'}
out=Q/'EXPECTED-DEFORMED-HOST-NATIVE-STOCK.json'
with out.open('x') as h:json.dump(result,h,indent=2,sort_keys=True);h.write('\n')
print(slug,'expectation',H(out),out.stat().st_size)
