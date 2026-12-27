#!/usr/bin/env python3
"""Actual source geometry/actor location transfer diagnostic for V12 juvenile aperture.
Rigid moved child subtree donors track measured rings. Stem actors preserve original
world seat when actual new stem surface still supports it, otherwise inset along
same actual original radial ray onto actual new stem triangles. No native/optics.
"""
import argparse,hashlib,json,sys,time,types
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
from copper_fagus_juvenile_aperture_age_source_v12_2 import FagusJuvenileAge
from copper_beech_lower_bole_collar_source_v4_candidate import FagusLowerBoleCollar,owner_ring,interp
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(q):return hashlib.sha256(np.asarray(q,dtype='<f4').tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def need(c,m):
 if not c:raise RuntimeError(m)
def ray_triangle(origin,direction,tri,cap):
 # Moller-Trumbore on actual source triangles, two-sided physical bark.
 e0=tri[:,1]-tri[:,0];e1=tri[:,2]-tri[:,0];p=np.cross(direction[None,:],e1);det=np.sum(e0*p,axis=1);use=abs(det)>1e-14;inv=np.divide(1.,det,out=np.zeros_like(det),where=use);s=origin-tri[:,0];u=np.sum(s*p,axis=1)*inv;z=np.cross(s,e0);v=(z@direction)*inv;t=np.sum(e1*z,axis=1)*inv;valid=use&(u>=-1e-8)&(v>=-1e-8)&(u+v<=1+1e-8)&(t>1e-10)&(t<=cap)
 if not valid.any():return None
 ix=int(np.argmin(np.where(valid,t,np.inf)));return float(t[ix])
def main():
 tick=time.monotonic();p=argparse.ArgumentParser()
 for n in ('root','raw','age-proof','birth-proof','out'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--age-sha',required=True);p.add_argument('--birth-sha',required=True);a=p.parse_args();need(not a.out.exists() and H(a.age_proof)==a.age_sha and H(a.birth_proof)==a.birth_sha,'exact current measured source age candidate')
 failed=HERE/'copper-fagus-juvenile-age-actual-owner-transfer-v12-2.log';need(H(failed)=='6c8f04565c8985f96cdea5ba4a3448d055230fa6c8d740c15244ddb40a33b11e' and 'actual source host ring radial intersection missing' in failed.read_text(),'actual warped planar owner radial source hold retained');
 proof=J(a.age_proof);birth=J(a.birth_proof);need(proof['actualV11BirthSourceSHA256']==a.birth_sha and proof['actualAllOriginalRootAndBasalStemCoordinatesExact'] and not proof['nativeStarted'],'actual source age custody')
 from build_root_clear_near_groundcover_source_v3 import model
 base,faces,terrain,grade,parent,*_=model(types.SimpleNamespace(root=a.root,species='copper-beech',raw=a.raw,wood_csv=None));need(H(parent)=='60f7e62372408daf3de1ebce1cdebecf4c9ce4df60ad5b54aa5041388c1736c2','actual original four-sector source')
 import cambial_wood as cw
 from true_host_seats import TrueHostSeats
 sp,tree=cw.grow_tree('copper-beech');faces,meta,L=cw.wood_geom(tree);org=cw.org('copper-beech',sp,tree)
 sys.path.insert(0,str(a.root/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src'));from root_collar_fairing import RootCollarGeometry
 G=RootCollarGeometry(tree,L,faces);T=G.T;TF=G.TF;p4=HERE/'COPPER-FAGUS-LOWER-BOLE-COLLAR-SOURCE-V4-CANDIDATE.json';need(H(p4)==proof['actualV4ParentSourceSHA256'],'actual exact V4 source');q=J(p4);bad=np.unique(T[np.asarray(q['actualV1V2ConflictTriangleIDs'],int)].ravel());protect=np.unique(T[np.isin(T,bad).any(1)].ravel());v4=FagusLowerBoleCollar(tree,L,org,base,cw,protect)
 old={};exp4={r['frame']:r['new'] for r in q['newShapeKeyHashes']}
 for fr,x in base.items():
  y,_=v4.apply(x,fr);need(F(y)==exp4[fr],'actual V4 original physical source pose');old[fr]=y
 del base
 source=FagusJuvenileAge(L,tree,list(old),birth,J(HERE/'COPPER-FAGUS-JUVENILE-APERTURE-AGE-SOURCE-V12-1.json'));exp={r['frame']:r for r in proof['actualNewAgeSourceKeys']}
 src=a.root/'copper-beech/revision-c2-9-persistent-spray-wood-node-leaves/src';policy=J(src/'DISTAL-HOST-SEAT-POLICY.json');station=J(src/'DISTAL-HOST-STATION-EXPECTATIONS.json');need(policy['sourceProofSHA256']==station['sourceProofSHA256'],'actual original native owner source')
 seats=TrueHostSeats(tree,L,meta);rot=np.repeat(np.eye(3)[None,:,:],len(tree),axis=0);target=set(policy['selectedStrictDetachedAxes']);local=policy['collisionDeflectionPolicy']
 for i,p in enumerate(seats.parents):
  if p<0 or seats.root[i]:continue
  k=seats.keys[i]
  if seats.welded[i] or k not in target:rot[i]=rot[p];continue
  r=np.eye(3)
  if k in local:r=seats.rigid_rotation(local[k][:3],local[k][3])
  rot[i]=rot[p]@r
 seats.rotations=rot
 names,span,early,owner,seat,normal=seats.organ_plan(org)
 e=J(a.root/'copper-beech/revision-c2-8-1-true-host-wind-agefill-lineage-fix/native-true-host-wind-stock-v6-1/EXPECTED-TRUE-HOST-WIND-NATIVE-STOCK.json');need({k:len(v) for k,v in org.items()}==e['expectedOrgansByGroup'],'actual full original native actor roster')
 bs,ns,ts=L['stem'];stemids=np.arange(bs,bs+ns*len(ts));stemtri=np.isin(T,stemids).all(1);flat=[(g,i,r) for g,rr in org.items() for i,r in enumerate(rr)];need(len(flat)==len(owner),'actual same ordered native actor indices')
 allrows=[];held=[];allnew=0;actualHashes=0
 for fr,x in old.items():
  y,r,changed=source.apply(x,fr);need(F(x)==exp[fr]['old'] and F(y)==exp[fr]['new'],'actual exact V12 stored age source shape'); 
  if not changed:continue
  st=cw.roots_at(tree,fr);orig=seats.station_points(x,st,owner,seat,normal).astype('<f4');dest=orig.copy();alive=np.asarray([float(r['birth'])<=fr<=min(float(r['drop']),float(r['end'])) for _,_,r in flat],bool)
  # Original planar ring ray is valid for rigid translated branch owner
  # axes. Deliberately warped/reparameterized stem rings are not planar:
  # use actual stem surface triangles below, never a fictitious owner ring.
  non=np.flatnonzero(owner!=seats.ord['stem'])
  try:dest[non]=seats.station_points(y,st,owner[non],seat[non],normal[non]).astype('<f4')
  except ValueError:
   for o in np.unique(owner[non]):
    ii=np.flatnonzero(owner==o)
    try:dest[ii]=seats.station_points(y,st,owner[ii],seat[ii],normal[ii]).astype('<f4')
    except ValueError as e:held.append({'frame':fr,'owner':seats.keys[int(o)],'actualOwnerRows':ii.tolist(),'reason':str(e)})
  # Identify only changed actual source ring brackets of original stem
  # actor seats; all physically unaffected stems retain exact source bytes.
  stem_affected=[]
  for j in np.flatnonzero(owner==seats.ord['stem']):
   _,_,row=flat[j];ring,bracket=owner_ring(x,tree,L,row,fr,cw);indices=np.arange(bs+bracket*ns,bs+(bracket+2)*ns)
   if np.any(x[indices]!=y[indices]):stem_affected.append(j)
  # True stem triangles active at source date. Only physical stem actors
  # whose measured source seat actually moved need a ray re-seat.
  tri=y[T[stemtri&(G.start[TF]<=fr)&(G.end[TF]>fr)]].astype(float);lo=tri.min(1);hi=tri.max(1);recovered=0;adjusted=0;maxstem=0.
  for j in stem_affected:
   g,i,row=flat[j];ring,_=owner_ring(x,tree,L,row,fr,cw);origin=ring.mean(0);v=orig[j].astype(float)-origin;d=float(np.linalg.norm(v))
   if d<1e-10:continue
   direction=v/d;cap=max(.025,3*d);p1=origin+direction*cap;mn=np.minimum(origin,p1)-1e-7;mx=np.maximum(origin,p1)+1e-7;near=np.flatnonzero(((lo<=mx)&(hi>=mn)).all(1));hit=ray_triangle(origin,direction,tri[near],cap)
   if hit is None:
    if alive[j]:held.append({'frame':fr,'group':g,'row':i,'reason':'actual changed living stem seat has no supporting new stem ray'})
    continue
   # A material reparameterization is not physical tissue displacement.
   # Preserve old actual station when still physically inside new bark.
   if d<hit-1e-6:dest[j]=orig[j];recovered+=1
   else:dest[j]=(origin+direction*(.97*hit)).astype('<f4');adjusted+=1;maxstem=max(maxstem,float(np.linalg.norm(dest[j].astype(float)-orig[j])))
   if alive[j] and np.linalg.norm(dest[j].astype(float)-origin)>=hit-1e-7:held.append({'frame':fr,'group':g,'row':i,'reason':'actual changed stem actor radial seat not strictly inside current stem mesh'})
  group_rows=[]
  for g in names:
   s=span[g];oldh=F(orig[s]);newh=F(dest[s]);w=e['actualExpectedSourceMeasuredStationPoseHashes'].get(g,{}).get(str(fr));actual=(w is not None)
   if actual:
    actualHashes+=1
    if oldh!=w:held.append({'frame':fr,'group':g,'reason':'actual original source pose hash mismatch before transfer','recomputed':oldh,'originalNativeExpected':w})
   ii=np.flatnonzero(np.any(orig[s]!=dest[s],axis=1));allnew+=len(ii);group_rows.append({'group':g,'actualOriginalStoredKeyExists':actual,'actualOriginalSourcePoseSHA256':oldh,'actualNewPhysicalSourcePoseSHA256':newh,'actualChangedRows':len(ii),'actualChangedLiveRows':int(np.count_nonzero(alive[s][ii]))})
  delta=np.linalg.norm(dest.astype(float)-orig,axis=1);allrows.append({'frame':fr,'actualChangedSourceGeometryVertices':len(changed),'actualLivingActorCount':int(alive.sum()),'actualActorChangedRows':int(np.count_nonzero(delta>0)),'actualLivingActorChangedRows':int(np.count_nonzero((delta>0)&alive)),'actualStemOriginalSeatPreservedRows':recovered,'actualStemAdjustedRows':adjusted,'actualMaximumStemPhysicalAdjustmentM':maxstem,'actualMaximumAllActorMovementM':float(delta.max()),'actualGroupPoseRows':group_rows});print('ACTUAL_FAGUS_V12_OWNER_SEAT_SOURCE',fr,len(changed),int(np.count_nonzero((delta>0)&alive)),recovered,adjusted,len(held),flush=True)
 out={'kind':'Actual V12 juvenile source actor physical seat transfer diagnostic: branch material ring seats and stem actual ray support preserved; source original stored actor hashes compared; detached transfer, new key adaptation, full chronology/contact and native still pending','actualV12AgeSourceSHA256':H(a.age_proof),'actualPriorPlanarWarpedHostHoldLogSHA256':H(failed),'actualV11BirthSourceSHA256':H(a.birth_proof),'actualFullOriginalActorRosterCount':len(owner),'actualExpectedOriginalStoredPoseHashesCompared':actualHashes,'actualTotalChangedPoseRows':allnew,'actualDateRows':allrows,'actualHeldIssues':held,'held':bool(held),'nativeStarted':False,'wallSeconds':round(time.monotonic()-tick,3)}
 a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(H(a.out),not held,flush=True)
if __name__=='__main__':main()
