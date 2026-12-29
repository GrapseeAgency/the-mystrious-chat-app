"""V8 actual Copper per-axis source stage and exact actor/collar lower-distance prefilter. V7 broader actual Copper secondary/primary and three distal woody axes, exact protected existing collar charts. V6 Copper actual representable dyadic source material chart points selected individually, after V4 whole-chart precision hold. V5 actual normal graph, not tangential skin distortion, after original V4 orientation/self holds. V4 actual exact seat-to-material subtriangle distance, conservative numeric guard, one fan per unchanged local deadline. V3 bounded changed-only source contacts and conservative representable-facet selection. V2 exact original facet material subpartition before seat-protected interstitial curvature. Distinct mature distal source candidate after V1 conservative whole-facet no-candidate hold. Preserve all actual
source ring vertices, root aperture and actor seats. Interstitial curved
material facets on source triangle patches explicitly outside each original
actor's conservative local socket neighborhood. Seam-boundary edges exact.
New shared mids use actual circumferential radius and restrained
centerline Hermite curvature through literal original station centers.
Closed patch topology + actual old strict SAT on complete local compound.
Full annual Copper twig, entire actor body and native controls remain held.
"""
import argparse,json
from collections import defaultdict
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from cercis_fagus_actual_bark_physical_section_material_dec29_v1 import PINS
from cercis_fagus_actual_mature_bark_seam_radius_transfer_dec29_v1 import P
from redbud_actual_mature_trunk_compound_strict_spatial_dec29_v2 import sweep
D=Path(__file__).resolve().parent
def edges(T):
 e=defaultdict(list)
 for i,t in enumerate(T):
  for u,v in zip(t,np.roll(t,-1)):e[tuple(sorted((int(u),int(v))))].append((i,int(u),int(v)))
 return e
def main():
 p=argparse.ArgumentParser();p.add_argument('species',choices=P)
 for n in ('atlas','bundle','young','out'):p.add_argument(n,type=Path)
 p.add_argument('--fan',type=int,choices=(0,1),required=True);p.add_argument('--owner',choices=('arm/00/02','arm/00/02/03'),required=True);a=p.parse_args();sp=a.species;need(not a.out.exists() and tuple(H(x) for x in (a.atlas,a.bundle,a.young))==PINS[sp][:3],'exact original source atlas')
 need(H(D/'CERCIS-FAGUS-ACTUAL-MATURE-DISTAL-ORGANIC-INTERSTITIAL-SKIN-V1-HOLD-DEC29.json')=='fcd1f3ce8ed94544c41065bb5452e2f5b917b02eb060c33a8240b5c9b4c54dc8','prior whole facet scope hold preserved');need(H(D/'CERCIS-FAGUS-ACTUAL-MATURE-DISTAL-ORGANIC-INTERSTITIAL-SKIN-V2-HOLD-DEC29.json')=='ce8d80f76064df9b6eb670ce3b5c3850f7ab742b4c5559940769e685d8884ec8','prior V2 timeout/representability hold preserved');need(H(D/'CERCIS-FAGUS-ACTUAL-MATURE-DISTAL-ORGANIC-INTERSTITIAL-SKIN-V3-HOLD-DEC29.json')=='cd6b061f490cdac9dc3ed76ab4967287f6f8800036820048e461ce60a4c99bec','prior V3 Redbud timeout and tiny Copper pass preserved');need(a.species=='copper-beech' and H(D/'CERCIS-FAGUS-ACTUAL-MATURE-DISTAL-ORGANIC-INTERSTITIAL-SKIN-V4-HOLD-DEC29.json')=='d6b9c01d5cd074e534f7de18f7e425916c276ce2bdd0a18279ead09cc645533a','prior V4 all holds retained');need(H(D/'COPPER-ACTUAL-MATURE-DISTAL-ORGANIC-INTERSTITIAL-SKIN-V6-FAN0-DEC29.json')=='95133b200b70b1a1f81e6a9702c61e002a06f19cb062bc5bb5f9f955d3ca2662' and H(D/'COPPER-ACTUAL-MATURE-DISTAL-ORGANIC-INTERSTITIAL-SKIN-V6-FAN1-DEC29.json')=='7472c9c4acfecd48449b7f3f17757fd1ef7d89e2e2bfd6198b28ab3f32c83562','preserve earlier actual distal full local qualification');need(H(D/'COPPER-ACTUAL-MATURE-ORGANIC-SKIN-FIVE-AXES-V7-HOLD-DEC29.json')=='00bd2abecf3fff350708285ba362fc06bdd2560960b14a103e537d322dfacdec','prior all-fan V7 timeout preserved');q=json.loads(a.atlas.read_text());c=P[sp];need(H(D/c[2])==c[3] and H(D/c[4])==c[5],'actual qualified previous compound topology and strict source');top=json.loads((D/c[2]).read_text());strict=json.loads((D/c[4]).read_text());need(all(not r['held'] for r in strict['actualRows'] if r['frame'] in (282,506)),'all original earlier local strict source rows qualified')
 with np.load(a.bundle,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 need(q['actualArraySHA256']=={k:F(v,v.dtype.str) for k,v in d.items()},'literal source arrays')
 sat=D.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';need(H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','same strict predicate');exact=onlyfn(sat,'exact_sat')
 f=506;ids=d['original_ids'];raw=d[f'raw_{f}'];fi=d[f'face_ids_{f}'];off=d[f'polygon_offsets_{f}'];flat=d[f'polygon_vertices_{f}'];lookup={int(v):i for i,v in enumerate(fi)}
 # f282 and f506 original wood must be literally identical; actual actor
 # records differ by season so protect union of both original age rosters.
 need(np.array_equal(raw,d['raw_282']) and all(np.array_equal(d[f'{k}_282'],d[f'{k}_506']) for k in ('face_ids','polygon_offsets','polygon_vertices')),'actual identical mature original wood')
 owner0=q['target'];roster={};original={}
 y=json.loads(a.young.read_text());recs={r['owner']:r for r in y['originalBranchesAndMaterialApertureRows']}
 for s in q['actualAgeRows']['506']['actualBranchStationGeometry']:
  owner=s['owner']
  if owner!=a.owner:continue
  cap=q['actualOriginalJunctionSchemaByAxis'][owner]['actualOriginalBaseCapFaceID'];m=len(s['actualMaterialStationCenters'])
  if cap is None:base=recs[owner]['originalFirstShaftIDs'][0];n=len(recs[owner]['originalFirstShaftIDs'])
  else:i=lookup[cap];base=min(flat[off[i]:off[i+1]]);n=6
  J=np.arange(base,base+m*n).reshape(m,n);L=np.searchsorted(ids,J);need(np.array_equal(ids[L],J),'actual original living primary/distal rings')
  X=raw[L].astype(float);C=X.mean(1);rho=np.linalg.norm(X-C[:,None],axis=2);r=np.mean(rho,1)
  need(np.max(abs(C-np.asarray(s['actualMaterialStationCenters'])))<1e-9 and np.max(abs(r-np.asarray(s['actualMaterialStationRadii'])))<1e-9,'actual original station centers and radius exact')
  actors=[{'frame':frame,'group':x['group'],'index':x['index'],'actualOriginalSeat':x['physicalSeat'],'actualActorOwner':owner} for frame in (282,506) for x in q['actualAgeRows'][str(frame)]['actualAttachedOriginalActors'] if x['originalRow']['owner']==owner]
  # Conservative local seat radius protects full original attachment face
  # and its immediate material neighborhood; actual donor bodies separate.
  P0=np.asarray([x['actualOriginalSeat'] for x in actors],float).reshape(-1,3)
  roster[owner]={'base':base,'X':X,'C':C,'rho':rho,'r':r,'actors':actors,'P':P0}
  for row,i0 in enumerate(J):
   for col,v in enumerate(i0):original[int(v)]=(owner,row,col)
 result=[]
 for fan in (a.fan,):
  t=next(x for x in top['actualRows'] if x['frame']==506 and x['fan']==fan);b=next(x for x in top['actualRows'] if x['frame']==282 and x['fan']==fan);need(t['actualLocalXYZFloat32SHA256']==b['actualLocalXYZFloat32SHA256'] and t['actualLocalTrianglesSHA256']==b['actualLocalTrianglesSHA256'],'actual mature compound identical across source seasons')
  tok=t['actualSourceVertexTokens' if sp=='rising-sun-redbud' else 'actualLocalVertexTokens'];W=np.asarray(t['actualLocalXYZFloat32'],dtype='<f4');T=np.asarray(t['actualLocalTriangles'],dtype='<i4');need(F(W,'<f4')==t['actualLocalXYZFloat32SHA256'] and F(T,'<i4')==t['actualLocalTrianglesSHA256'],'exact prior local geometry')
  # All previous measured shared collar/aperture seam vertices are
  # conservatively protected on adjacent original living parent skin.
  collar=W[np.asarray([':s:' in x or x.startswith('s:') for x in tok])].astype(float)
  need(len(collar)>0,'actual measured prior collar source points')
  for R in roster.values():R['P']=np.r_[np.asarray([x['actualOriginalSeat'] for x in R['actors']],float).reshape(-1,3),collar]
  vi=np.asarray([int(x[2:]) if x.startswith('v:') and int(x[2:])>=0 else -1 for x in tok]);edges0=edges(T);select={};protected=[];A=W[T].astype(float)
  for i,tr in enumerate(T):
   v=vi[tr];data=[original.get(int(k)) for k in v]
   if any(x is None for x in data) or len({x[0] for x in data})!=1:continue
   owner=data[0][0];R=roster[owner];rows=[x[1] for x in data]
   if min(rows)<1 or max(rows)-min(rows)!=1:continue # actual original proximal root, terminal cap remain exact
   need(np.array_equal(W[tr],raw[np.searchsorted(ids,v)]),'unchanged actual original distal facet')
   # Distance lower bound between exact facet AABB and actual attached
   # original physical seat, protect radius 2*largest local section.
   pts=R['P'];delta=np.maximum(np.maximum(A[i].min(0)-pts,pts-A[i].max(0)),0);dist=float(np.min(np.linalg.norm(delta,axis=1),initial=np.inf));margin=max(.003,float(R['r'][min(rows)])*2)
   select[i]=(owner,data,dist,margin)
  need(select,'actual original free interstitial facets')
  newW=W.astype(float).tolist();newtok=list(tok);meta=[];split={};newtri=[];source_tri=[];dirchecks=[]
  def deform(i,weights,mode):
   owner,data,dist,margin=select[i];R=roster[owner];C=R['C'];w=np.asarray(weights);V=A[i];r0=sum(wj*R['rho'][r,c] for wj,(_,r,c) in zip(w,data))
   u=sum(wj*r for wj,(_,r,c) in zip(w,data));j=min(len(C)-2,int(np.floor(u)));s=u-j
   # Hermite curvature from original local station vector differences.
   # Physical limit ensures small organic bridge curvature, not moving
   # original biological station or extending branch reach.
   x=(1-s)*C[j]+s*C[j+1]
   m0=(C[j+1]-C[max(0,j-1)])*.5;m1=(C[min(len(C)-1,j+2)]-C[j])*.5
   curve=(2*s**3-3*s*s+1)*C[j]+(s**3-2*s*s+s)*m0+(-2*s**3+3*s*s)*C[j+1]+(s**3-s*s)*m1
   move=curve-x;ml=np.linalg.norm(move);move*=min(1.,.15*r0/max(ml,1e-30))
   actual=w@V;rel=actual-x;rad=np.linalg.norm(rel);need(rad>0,'actual nonzero interstitial radial direction');rounding=min(max(0.,r0-rad),.16*r0)*rel/rad
   # Use only half rounding amplitude to retain uneven source crossgrain.
   # Distinct physical source: retain interpolation material plane
   # coordinates. Only actual outward normal component of the desired
   # organic curvature/rounding is authored. Thus the original material
   # triangle remains an orientation-preserving normal graph.
   N=np.cross(V[1]-V[0],V[2]-V[0]);N/=np.linalg.norm(N)
   Z=actual+float((move+rounding*.5)@N)*N
   need(np.linalg.norm(Z-actual)<=.231*r0+1e-12,'bounded physical twig radial/curvature change')
   j0=len(newW);newW.append(Z.tolist());newtok.append(f'organic:{j0-len(W)}')
   meta.append({'actualNewToken':newtok[-1],'actualSourceTriangle':i,'actualOriginalSourceVertexIDs':vi[T[i]].tolist(),'actualSourceMaterialBarycentric':w.tolist(),'actualOriginalPointXYZ':actual.tolist(),'actualNewPointXYZ':np.asarray(Z,dtype='<f4').tolist(),'actualDisplacementM':float(np.linalg.norm(Z-actual)),'actualOwner':owner,'actualOriginalRingStation':u,'actualMeasuredSectionRadiusM':r0,'actualSourceActorProtectionMarginM':margin,'actualActorMaterialLowerDistanceM':dist,'actualMode':mode})
   return j0
  from scipy.spatial import Delaunay
  # Lattice is entirely strictly interior: original facet boundaries and
  # all source edges remain literal, not welded or subdivided. Refine the
  # actual material first, then deform only interior vertices whose whole
  # incident subfacet neighborhood conservatively clears original seats.
  # Dyadic source barycentric grid. Reject only non-representable
  # interior sample positions BEFORE triangulating, not whole original
  # facet. Every retained planar sample meets the SAME 0.2um cap.
  n=8
  candidate_weights=np.asarray([[1.,0.,0.],[0.,1.,0.],[0.,0.,1.]]+[[i/n,j/n,1-(i+j)/n] for i in range(1,n) for j in range(1,n-i)])
  skipped=[]
  for i,tr in enumerate(T):
   if i not in select:newtri.append(tr.tolist());source_tri.append(i);continue
   owner,data,dist,margin=select[i];R=roster[owner];pts=R['P']
   # Lower bound from entire exact original facet AABB safely excludes
   # points farther than the same seat/collar protection radius.
   delta0=np.maximum(np.maximum(A[i].min(0)-pts,pts-A[i].max(0)),0);pts=pts[np.linalg.norm(delta0,axis=1)<=margin+1e-12]
   C0all=candidate_weights@A[i];errall=np.linalg.norm(C0all.astype('<f4').astype(float)-C0all,axis=1);keep=errall<=2e-7
   need(keep[:3].all(),'literal original source triangle vertices exactly representable')
   weights=candidate_weights[keep];B0=C0all[keep]
   if len(weights)==3:
    skipped.append({'actualTriangle':i,'actualOriginalFacetUnchanged':True,'actualAllDyadicInteriorSamplesUnrepresentable':True})
    newtri.append(tr.tolist());source_tri.append(i);continue
   simp=Delaunay(weights[:,1:]).simplices
   need(len(simp)==2*(len(weights)-3)+1,'actual exact selected representable planar facet interior partition')
   sub=B0[simp]
   # Exact finite point-triangle distance on literal planar source
   # subfacets. Evaluate interior projection plus all three closed
   # segment distances; unlike long-facet AABB this doesn't reject
   # physically safe off-axis material. Subtract tiny numerical guard.
   if len(pts):
    A0,B0x,C0=np.moveaxis(sub,1,0);u=B0x-A0;v=C0-A0;w=pts[None]-A0[:,None]
    uu=np.sum(u*u,1);vv=np.sum(v*v,1);uv0=np.sum(u*v,1);wu=np.einsum('ijk,ik->ij',w,u);wv=np.einsum('ijk,ik->ij',w,v);den=uu*vv-uv0*uv0
    need(np.min(den)>0,'literal planar source subfacet nondegenerate')
    l=(vv[:,None]*wu-uv0[:,None]*wv)/den[:,None];m=(uu[:,None]*wv-uv0[:,None]*wu)/den[:,None];inside=(l>=0)&(m>=0)&(l+m<=1)
    D0=np.sum((w-l[:,:,None]*u[:,None]-m[:,:,None]*v[:,None])**2,2);D0=np.where(inside,D0,np.inf)
    for edge in range(3):
     x=sub[:,edge];d0=sub[:,(edge+1)%3]-x;w0=pts[None]-x[:,None];t0=np.clip(np.einsum('ijk,ik->ij',w0,d0)/np.sum(d0*d0,1)[:,None],0,1)
     D0=np.minimum(D0,np.sum((w0-t0[:,:,None]*d0[:,None])**2,2))
    distances=np.maximum(0.,np.sqrt(D0.min(1))-1e-12)
   else:distances=np.full(len(sub),np.inf)
   safe=distances>margin
   # Reject this entire candidate source facet if any needed protected
   # interior planar point cannot retain the exact preexisting residual cap.
   err=np.linalg.norm(B0.astype('<f4').astype(float)-B0,axis=1)
   canmove=[j for j in range(3,len(weights)) if np.all(safe[np.flatnonzero((simp==j).any(1))])]
   if not canmove or any(err[j]>2e-7 for j in range(3,len(weights)) if j not in canmove):
    skipped.append({'actualTriangle':i,'actualOriginalFacetUnchanged':True,'actualRejectedPlanarResidualM':float(np.max(err)),'actualFreeInteriorCount':len(canmove)})
    newtri.append(tr.tolist());source_tri.append(i);continue
   use=list(tr);moved=[]
   # Preserve every source subtriangle in the actual conservative local
   # attachment neighborhood as planar source material. Float32 material
   # storage residual is independently measured at each planar vertex.
   for j,w in enumerate(weights[3:],3):
    ix=np.flatnonzero((simp==j).any(1))
    if np.all(safe[ix]):
     select[i]=(owner,data,float(distances[ix].min()),margin)
     pp=deform(i,w,'actual source interior material, complete incident subfacet actor-seat neighborhood clear');moved.append(j)
    else:
     pp=len(newW);p0=B0[j];newW.append(p0.tolist());newtok.append(f'organic:{pp-len(W)}')
     err=float(np.linalg.norm(np.asarray(p0,dtype='<f4').astype(float)-p0))
     need(err<=2e-7,'unchanged source physical material subpartition float32 residual')
     meta.append({'actualNewToken':newtok[-1],'actualSourceTriangle':i,'actualOriginalSourceVertexIDs':vi[T[i]].tolist(),'actualSourceMaterialBarycentric':w.tolist(),'actualOriginalPointXYZ':p0.tolist(),'actualNewPointXYZ':np.asarray(p0,dtype='<f4').tolist(),'actualDisplacementM':0.,'actualOwner':owner,'actualOriginalRingStation':float(sum(wj*r for wj,(_,r,c) in zip(w,data))),'actualMeasuredSectionRadiusM':float(sum(wj*R['rho'][r,c] for wj,(_,r,c) in zip(w,data))),'actualSourceActorProtectionMarginM':margin,'actualActorMaterialLowerDistanceM':float(distances[ix].min()),'actualPlanarFloat32ResidualM':err,'actualMode':'literal original planar subfacet, actor support protected'})
    use.append(pp)
   for j,tt in enumerate(simp):
    v=[use[k] for k in tt]
    # Delaunay's 2D orientation is not blindly assumed.
    P0=B0[tt]
    if np.dot(np.cross(P0[1]-P0[0],P0[2]-P0[0]),np.cross(A[i,1]-A[i,0],A[i,2]-A[i,0]))<0:v=v[::-1]
    newtri.append(v);source_tri.append(i)
    if not safe[j]:
     need(not set(tt)&set(moved),'actual protected local source subfacet unchanged')
     protected.append({'actualTriangle':i,'actualOwner':owner,'actualOriginalPlanarSubfacetVertexTokens':[newtok[k] for k in v],'actualSeatMaterialLowerDistanceM':float(distances[j]),'actualProtectionRadiusM':margin})
  Z=np.asarray(newW,dtype='<f4');U=np.asarray(newtri,dtype='<i4');need(np.array_equal(Z[:len(W)],W),'every literal source ring and all previous seam geometry preserved')
  N=np.cross(Z[U[:,1]].astype(float)-Z[U[:,0]],Z[U[:,2]].astype(float)-Z[U[:,0]])
  O=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]);ss=np.asarray(source_tri);badnormal=np.flatnonzero(np.einsum('ij,ij->i',N,O[ss])<=0).tolist()
  E=edges(U);badedge=[[e,v] for e,v in E.items() if len(v)>2 or (len(v)==2 and v[0][1:]!=v[1][1:][::-1]) or (len(v)==1 and (e not in edges0 or len(edges0[e])!=1))]
  # No original open boundary topology altered. Every actor-protected
  # facet retained unchanged exact vertex coordinates.
  need(any(x['actualDisplacementM']>0 for x in meta),'actual distinct free interstitial source geometry')
  need(all(x['actualMode']!='literal original planar subfacet, actor support protected' or x['actualDisplacementM']==0 for x in meta),'all protected source subpartition geometry exact before float32 storage')
  oldret=set(t['actualRetiredOriginalLocalFaceIDs' if sp=='rising-sun-redbud' else 'actualRetiredOriginalFaceIDs']);B=[];BI=[];BL=[]
  for i,face in enumerate(fi):
   if int(face) in oldret:continue
   v=flat[off[i]:off[i+1]].tolist();v=v[fan:]+v[:fan]
   for j in range(1,len(v)-1):tt=[v[0],v[j],v[j+1]];B.append(raw[np.searchsorted(ids,tt)]);BI.append(tt);BL.append([int(face),j-1])
  B=np.asarray(B,dtype='<f4');BI=np.asarray(BI,dtype='<i4');need(F(B,'<f4')==t['actualExternalOriginalTrianglesSHA256'] and F(BI,'<i4')==t['actualExternalOriginalSourceVertexIDsSHA256'],'exact original full local external source')
  A2=Z[U].astype(float);changed=np.flatnonzero((U>=len(W)).any(1));i,j,broad=sweep(A2[changed],A2,U[changed],U);i=changed[i];keep=((i<j)|(~np.isin(j,changed)))&(i!=j);i=i[keep];j=j[keep];h=exact(A2[i],A2[j]);self0=[[int(u),int(v),int(ss[u]),int(ss[v])] for u,v in zip(i[h],j[h])]
  VI=np.r_[vi,np.full(len(Z)-len(W),-1,dtype=int)][U];ii,jj,br2=sweep(A2[changed],B.astype(float),VI[changed],BI);ii=changed[ii];hh=exact(A2[ii],B[jj].astype(float));ext=[[int(u),BL[v]] for u,v in zip(ii[hh],jj[hh])]
  r={'fan':fan,'frame':506,'held':bool(badnormal or badedge or self0 or ext),'actualOriginalLocalGeometryAndActorSeatsPreserved':True,'actualPriorWholeFacetV1HoldPreserved':True,'actualPriorV2HoldPreserved':True,'actualPriorV3HoldPreserved':True,'actualPriorV4HoldPreserved':True,'actualIndividualRepresentableDyadicInteriorSelection':True,'actualProtectedPreviousMeasuredCollarPointCount':len(collar),'actualConservativeUnchangedRejectedFacets':skipped,'actualStrictChangedOnlySourceTriangleCount':len(changed),'actualUnchangedPriorStrictPairsRemainPreviouslyQualified':True,'actualOriginalPriorTokenCount':len(W),'actualSelectedSourceTriangles':sorted(select),'actualProtectedOriginalActorSeatTriangles':protected,'actualNewSourceVertexMaterialRows':meta,'actualLocalVertexTokens':newtok,'actualLocalXYZFloat32':Z.tolist(),'actualLocalTriangles':U.tolist(),'actualSourceTriangleIndexByNewTriangle':source_tri,'actualLocalXYZFloat32SHA256':F(Z,'<f4'),'actualLocalTrianglesSHA256':F(U,'<i4'),'actualBadOrientationTriangles':badnormal,'actualBadEdges':badedge,'actualSelfStrictPairs':self0,'actualExternalStrictPairs':ext,'actualLocalSelfStrictCandidateCount':len(i),'actualExternalStrictCandidateCount':len(ii),'actualBranchNewGeometryCounts':{k:sum(r0['actualOwner']==k and r0['actualDisplacementM']>0 for r0 in meta) for k in roster},'actualMaximumNewDisplacementM':max(x['actualDisplacementM'] for x in meta),'actualOriginalAllActorRowsRetained':{k:v['actors'] for k,v in roster.items()}}
  result.append(r)
 out={'kind':'V8 actual mature physical interstitial twig wood material growth candidate after distinct exact material subpartition. Actual original branch rings, roots, local actor seats and protected source triangles preserved; actual f282/f506 original identical wood. Full annual woody supports and full actor body/native contacts remain held.','species':sp,'actualPriorSourcePins':P[sp],'actualOriginalAtlasHashTuple':PINS[sp][:3],'actualRows':result,'nativeStarted':False}
 a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(H(a.out),[(r['fan'],r['held'],len(r['actualSelectedSourceTriangles']),len(r['actualNewSourceVertexMaterialRows']),r['actualBranchNewGeometryCounts'],len(r['actualSelfStrictPairs']),len(r['actualExternalStrictPairs']),len(r['actualBadEdges']),len(r['actualBadOrientationTriangles'])) for r in result])
if __name__=='__main__':main()
