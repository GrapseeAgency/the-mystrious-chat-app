"""Actual local mature leaf chronology from original actor identities.
Copper original cohort masks analytically converted to individual blade
release events; Redbud original drop/flight retained. No arbitrary
re-timing or leaf disappearance: explicit attached-to-detached ownership
transfer callback copies actual last attached world mesh and material.
Physical flight, grade and native pose still held pending actual release
source; no static f506 pose reused as a later real world state."""
import argparse,ast,json,math
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
D=Path(__file__).resolve().parent;P={'copper-beech':('3224d32795d06ef82a45500621425238fc723fa496f5bf01d09ff23fcfef22c4','57916d18954742ea70b69aa8d5548fb41b2f517026c8cd19476521ac53d152a0'),'rising-sun-redbud':('cba7e210e58b5d741b5afcda0840ed8ecf9ba1849c63716b3a8abd8bb0b8275a','366579fc7a68e696cb00f922cbd799e5c1e74008bdf5ec586d53f8c547dd38ef')}
def ease(x):
 u=float(np.clip(x,0,1));return u*u*(3.-2.*u)
def inverse_smoothstep(y):
 # monotone [0,1]; endpoints and the exact original smoothstep predicate
 # bracket to double rather than change the source timing.
 lo=0.;hi=1.
 for _ in range(64):
  m=(lo+hi)*.5
  if ease(m)<y:lo=m
  else:hi=m
 return (lo+hi)*.5
def source_blade_release_times(row,span,alive,thresholds):
 e=float(row['end']);when={}
 for i,th in enumerate(thresholds[:-1]):
  t=e-span*inverse_smoothstep(math.sqrt(th))
  for j in set(alive[i])-set(alive[i+1]):when[j]=t
 for j in alive[-1]:when[j]=e
 need(set(when)==set(range(10)),'every actual original blade gets one release event')
 return when
def attached_transfer(actual_world_xyz_at_release,actual_world_material_at_release,actual_actor_id,actual_frame,actual_source_local_mesh_sha):
 """The executor must supply the true original current posed world mesh
 at the event, including actual leaf fold, host, wind and scale. Exact
 ownership handoff, not a fabricated flight. Initial detached mesh is a
 literal copy of the same geometry and material; subsequent path must
 independently qualify true grade/peer/host constraints."""
 xyz=np.asarray(actual_world_xyz_at_release);mat=np.asarray(actual_world_material_at_release)
 need(xyz.ndim==2 and xyz.shape[1]==3 and len(xyz)==len(mat) and np.isfinite(xyz).all() and np.isfinite(mat).all(),'actual finite release payload')
 return {'actor':actual_actor_id,'releaseFrame':actual_frame,'sourceLocalGeometrySHA256':actual_source_local_mesh_sha,'initialWorldXYZ':xyz.copy(),'initialWorldMaterial':mat.copy(),'initialWorldXYZSHA256':F(xyz,xyz.dtype.str),'initialWorldMaterialSHA256':F(mat,mat.dtype.str),'releasedFlightPending':True}
def main():
 p=argparse.ArgumentParser();p.add_argument('species',choices=P);p.add_argument('atlas',type=Path);p.add_argument('bank',type=Path);p.add_argument('out',type=Path);a=p.parse_args();need(not a.out.exists() and (H(a.atlas),H(a.bank))==P[a.species],'exact original actual local actor atlas and source donor bank')
 q=json.loads(a.atlas.read_text());b=json.loads(a.bank.read_text());d={(x['group'],x['blade']):x for x in b['actualRows']};bee=a.species=='copper-beech'
 if bee:
  src=D.parent/'copper-beech/revision-c2-9-persistent-spray-wood-node-leaves/src/spray_shedding.py'
  # Same exact original source cohort permutation and stage threshold.
  t=ast.parse(src.read_text());ns={};exec(compile(t,str(src),'exec'),ns);low=ns['LOWERS'];live=ns['live_blades'];stage=ns['stage_index']
  sh=H(src)
 else:sh=None
 rows=[];snapshots={str(f):{'attachedLeaves':0,'releasedLeaves':0,'livingWoodSprays':0} for f in (506,540,560,574,583,596,615,626,651,672,697,720,721)}
 for x in q['actualAgeRows']['506']['actualAttachedOriginalActors']:
  name=x['group'];r=x['originalRow'];idx=x['index'];span=x['actualExitSpan']
  if not name.startswith('adult spray ' if bee else 'adult leaf '):continue
  g=int(name[-1]);rows0=[];checks=0;maxerr=0.
  if bee:
   original=live(g);times=source_blade_release_times(r,span,original,low);events=sorted(set(times.values()))
   # Source stage check: all half dates, plus points either side of every
   # exact original threshold. Boundary floating ambiguity is explicit;
   # no historical mask changes or tolerances in stage selection.
   dates=list(np.arange(506,721.01,.5))+[v+w for v in events for w in (-1e-7,1e-7)]
   for f in dates:
    old=set(original[stage(ease((r['end']-f)/span)**2)]) if r['birth']-.01<f<r['end'] else set()
    new={j for j,v in times.items() if r['birth']-.01<f<v}
    need(old==new,'all actual original retention masks exact before/after each derived release event');checks+=1
   for z,when in sorted(times.items()):
    cohort=next((i for i,a0 in enumerate(original) if z not in a0),len(original));donor=d[name,z];ink=ease((float(r['end'])-when)/span)**2
    if cohort<len(original):maxerr=max(maxerr,abs(ink-low[cohort-1]))
    rows0.append({'actualBladeID':z,'actualReleaseFrame':when,'actualSourceLastRetainedMask':list(original[cohort-1]),'actualNextRetainedMask':list(original[cohort]) if cohort<len(original) else [],'sourceLocalGeometrySHA256':donor['openSHA256'],'originalActorClockUnchanged':True,'actualFreezeLastWorldPoseRequired':True,'actualReleasedFlightNotYetQualified':True,'actualRetainedLeafScaleAtRelease':r['scale'],'actualOriginalFoldKeys':donor['originalFoldKeys']})
  else:
   donor=d[name,0];when=float(r['drop']);need(r['birth']<when<=r['end'] and r['fall']>0,'actual original explicit Redbud release and flight clocks');times={0:when}
   rows0=[{'actualBladeID':0,'actualReleaseFrame':when,'actualOriginalFlightFrames':r['fall'],'actualOriginalXYDrift':r['drift'],'actualOriginalRetireFrame':r['end'],'actualOriginalOriginalScale':r['scale'],'sourceLocalGeometrySHA256':donor['openSHA256'],'actualFreezeLastWorldPoseRequired':True,'actualReleasedFlightNotYetQualified':True,'actualOriginalFoldKeys':donor['originalFoldKeys'],'actualNoConcurrentAttachedAndReleasedGeometry':True}]
  for f,a0 in snapshots.items():
   t=float(f);a0['attachedLeaves']+=sum(t<when for when in times.values());a0['releasedLeaves']+=sum(t>=when for when in times.values());a0['livingWoodSprays']+=int(bee)
  rows.append({'group':name,'index':idx,'actualOriginalRow':r,'actualSourceSeatAt506Only':x['physicalSeat'],'originalClockBirthOpeningExit':[r['birth'],x['actualOpeningSpan'],span,r['drop'],r['end']],'actualReleaseEvents':rows0,'actualHalfdateAndSideMaskChecks':checks,'actualThresholdNumericalResidual':maxerr,'actualOriginalPersistentTwigIndependentOfLeafRemoval':bee})
 out={'kind':'Actual mature original seasonal source individual blade release identity and ownership handoff. Original source masks and clocks preserved. Detached flight, actual release world pose, ground contacts, linked canopy and native all held.','species':a.species,'actualOriginalSourceSHA256':H(a.atlas),'actualBankSHA256':H(a.bank),'actualOriginalCohortSourceSHA256':sh,'actualRows':rows,'actualLocalMatureSnapshotCounts':snapshots,'nativeStarted':False,'actualFlightSourceHeld':True,'actualNoVisibilityOrGeometricCompletionClaim':True}
 a.out.write_text(json.dumps(out,sort_keys=True,separators=(',',':'))+'\n');print(H(a.out),len(rows),sum(len(r['actualReleaseEvents']) for r in rows),sum(r['actualHalfdateAndSideMaskChecks'] for r in rows))
if __name__=='__main__':main()
