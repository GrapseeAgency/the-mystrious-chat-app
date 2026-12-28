"""Actual leaf98 only. Long slender Cercis leaf stalk; measured exact
outward parent normal and obstacle projection, not a generic rotation.
Species range source: Missouri Department of Conservation Eastern Redbud
https://mdc.mo.gov/discover-nature/field-guide/eastern-redbud (1.25–5in
leaf stalk; general species, not exact cultivar young-stage claim).
Preserve true embedded petiole root, every blade and vein relative shape,
source opening/fall clock, actor matrix and all unrelated source donors.
"""
import numpy as np
PET=np.arange(662,677).reshape(3,5)
def make(data,rows,original_actor,held):
 i=58;M=data['actor_matrix'][i];f=float(data['actor_fold'][i]);need=np.array_equal(data['actor_group'][i],'age-fill leaf') and data['actor_original_group_index'][i]==98;assert need
 L=(1-f)*data['donor_open'].astype(float)+f*data['donor_fold'].astype(float);P=L@M[:3,:3].T+M[:3,3];ids=data['wood_original_ids'];X=data['wood_xyz'].astype(float);j=np.searchsorted(ids,np.arange(28736,28748));assert np.array_equal(ids[j],np.arange(28736,28748));reach=1.;seat=original_actor['seat'];assert seat==.92;u=(seat-5/6)/(1-5/6);G=(1-u)*X[j[:6]]+u*X[j[6:]];C=G.mean(0);ax=np.cross(G[0]-C,G[1]-C);ax/=np.linalg.norm(ax);N=np.asarray(original_actor['normal'],float);N-=ax*(N@ax);N/=np.linalg.norm(N)
 # Restore the whole original leaf body/veins together on a longer, true
 # stalk rather than moving only the three colliding triangles.
 off=data['donor_offsets'];flat=data['donor_faces'];cat=data['donor_material_tissue'];petids=np.unique(np.concatenate([flat[off[i]:off[i+1]] for i in np.flatnonzero(cat=='petiole')]));assert np.array_equal(petids,PET.ravel());body=np.setdiff1d(np.arange(len(P)),petids);obstacles={z[1][1] for r in held['actualRows'] for z in r['newPairs'] if z[0][2]!='petiole'};assert obstacles=={32889,32890};ff=data['wood_face_ids'];wo=data['wood_offsets'];wf=data['wood_poly_vertices'];W=np.concatenate([X[np.searchsorted(ids,wf[wo[np.searchsorted(ff,k)]:wo[np.searchsorted(ff,k)+1]])] for k in sorted(obstacles)]);lo=float(((P[body]-M[:3,3])@N).min());hi=float(((W-M[:3,3])@N).max());C0=P[PET].mean(1);terminal_radius=float(np.linalg.norm(P[PET[-1]]-C0[-1],axis=1).mean());arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C0,axis=0),axis=1))];beta=arc/arc[-1];extension=max(0.,hi-lo+terminal_radius);world=N*extension;local=np.linalg.solve(M[:3,:3],world);Y=L.copy();Y[body]+=local
 for j,b in enumerate(beta):Y[PET[j]]+=b*local
 Q=Y@M[:3,:3].T+M[:3,3];D=Q[PET].mean(1);length=float(np.linalg.norm(np.diff(D,axis=0),axis=1).sum());assert np.array_equal(Y[PET[0]],L[PET[0]]) and np.allclose(Y[body]-L[body],local,rtol=0,atol=1e-12) and 0.03175<=length<=.127
 return Y,{'actorIndex':i,'actualOriginalDonorBodyVertices':len(body),'actualWoodObstacleFaceIDs':sorted(obstacles),'actualHostOutwardNormal':N.tolist(),'actualOldBladeMinOutwardM':lo,'actualWoodMaxOutwardM':hi,'actualOriginalPetioleTerminalRadiusM':terminal_radius,'actualMeasuredOutwardExtensionM':extension,'actualLocalDonorShift':local.tolist(),'actualOldPetioleArcLengthM':float(arc[-1]),'actualNewPetioleArcLengthM':length,'actualOriginalPetioleRingArcFractions':beta.tolist(),'actualOriginalPetioleRootExact':True,'actualAllBladeVeinRelativeGeometryExact':True,'actualAllOriginalActorOrientationScaleAndClocksExact':True,'actualSpeciesReference':'https://mdc.mo.gov/discover-nature/field-guide/eastern-redbud','speciesReferenceGenericLeafStalkRangeM':[.03175,.127]}
