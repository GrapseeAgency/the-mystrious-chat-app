"""Coherent compact source-only crown addition on actual existing f166
physical root/soil/source. Add only both-fan full-body cap-repair actors.
Retain original 711, previous five actual additions, exact original
node/body/clock; per-instance editable donor first-five-cap coordinate
override at both original fold keys, exact source local physical world
readback. Individual original age material schedule, no arbitrary green.
No native or later continuous pose claim."""
import argparse,json
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
from cercis_fagus_actual_new_leaf_local_pigment_lifecycle_dec29_v1 import local,timing,CONTROL
D=Path(__file__).resolve().parent
P=('eb559887cf083f82b5b9131b0ef7202791711df398cfc73e6e2138fb5913fe32','3f50c6b504086bb90ba89a5d5cd032e121dc250c589834af9a37a028fcd5c1a2','b3dc045f88a8b13e018ddfa2d7a9e6fb44f546726b700569d89777c8db97ccb8','259d3aabf272efe36ef15faa1c399257f07cbc8953d26694e3b0f6d7ecaec655','632d90e8ad0c72afe4531247740f960f396a72601ce7a078185d24649a58ea32')
BODY={0:('a7bef04d44e1b6e8ff16b040cf1fa93e5d0fa953532567300e667eef081bd202','51c40d487dbf36f27e0e971f355d9c88f49ae75c3b7b83a22ba54a89ddbfcc15','b0d2b3a4cbaeb025ea9ca8eac1805eaa4df45b5fd1d0f7e6ad6a2920a3c17893','5045f105b595302b5213949f8be772c2379e7160120ad9178c61c3bd8eba60ea'),1:('b4442c16728852d9582887257684987b99d8b88c458eeae0f8ccfdf18a5d5a65','48cf8d2b1e9bacaa73d139993fa3d1dff921ec3660e61fc9e73153edb6d68bae','9029cfd4ec0e29956197f659adfd6c9558b58c22cefb516d4e2268a1143c66c0','5321397dda707a56abec4b8ed48f73d8066d7897d23d3f9a949d9fdd7cb8c667')}
def main():
 p=argparse.ArgumentParser()
 for k in ('source','roster','world','candidate','prior','out'):p.add_argument(k,type=Path)
 a=p.parse_args();need(not a.out.exists() and tuple(H(getattr(a,k)) for k in ('source','roster','world','candidate','prior'))==P,'literal exact prior source and candidate scope')
 q=json.loads(a.candidate.read_text());R={x['actualSourceRow']['newAppendGroupIndex']:x for x in json.loads(a.roster.read_text())['actualAppendCandidates']};lookup={i:j for j,i in enumerate(R)};old=json.loads(a.prior.read_text());need(old['actualProposedActorCount']==716 and len(old['actualAppendRows'])==5,'actual previous 711 + five unchanged')
 proof=[]
 for f in (0,1):
  rows={}
  for j,(b,e) in enumerate(((0,8),(8,16),(16,24),(24,30))):
   src=D/f'REDBUD-F166-ACTUAL-NEW-LEAF-CAP-EXTENSION-COMPLETE-BODY-V{2 if j==0 else 3}-FAN{f}-BATCH{b}-{e}-DEC29.json';need(H(src)==BODY[f][j],'literal complete full changed source proof');
   p0=json.loads(src.read_text());need(p0['fan']==f and p0['actualBatch']==[b,e] and len(p0['actualRows'])==e-b,'exact nonoverlapping body proof batch')
   for r in p0['actualRows']:need(r['index'] not in rows,'distinct source actor receipt');rows[r['index']]=r
  proof.append(rows)
 accepted=sorted(i for i in proof[0] if not proof[0][i]['held'] and not proof[1][i]['held']);need(len(accepted)==26 and set(proof[0])==set(proof[1]),'actual complete 26 two-fan physical source qualified')
 with np.load(a.source,allow_pickle=False) as z:O=z['donor_open'];C=z['donor_fold']
 with np.load(a.world,allow_pickle=False) as z:W=z['new_source_world_xyz']
 rows=[]
 for x in q['actualRows']:
  i=x['index']
  if i not in accepted:continue
  r=R[i];s=r['actualSourceRow'];orig=s['actualNewFixedSourceRow'];M=np.asarray(r['actualSourcePoseMatrix']);w=r['actualRelativeFold'];Y=W[lookup[i]].copy();need(F(Y,'<f8')==x['actualOriginalWorldPoseSHA256'] and np.array_equal(Y[662:667],x['actualOriginalRootFirstFiveWorldXYZ']),'exact original body source')
  Y[662:667]=x['actualNewRootFirstFiveWorldXYZ'];need(all(F(Y,'<f8')==v[i]['actualCorrectedWorldPoseSHA256'] and v[i]['actualRootCompactCountAndExactLabelsMatch'] for v in proof),'exact complete physically qualified source both fans')
  localpose=(1-w)*O.astype(float)+w*C.astype(float);n=(Y[662:667]-M[:3,3])@np.linalg.inv(M[:3,:3]).T;delta=n-localpose[662:667]
  A=O.copy();B=C.copy();A[662:667]=(A[662:667].astype(float)+delta).astype('<f4');B[662:667]=(B[662:667].astype(float)+delta).astype('<f4')
  need(np.array_equal(A[:662],O[:662]) and np.array_equal(A[667:],O[667:]) and np.array_equal(B[:662],C[:662]) and np.array_equal(B[667:],C[667:]),'all actual original other local open/fold geometry exact')
  m=M.astype('<f4').astype(float);L=((1-w)*A.astype(float)+w*B.astype(float));V=L@m[:3,:3].T+m[:3,3];error=float(np.max(np.linalg.norm(V-Y,axis=1)));need(error<4e-6,'same prior native float32 source world tolerance')
  need(Y[:,2].min()>old['actualOldNewChangedRootAndGrassSoilMaximumZM']+1e-9,'actual previous root/soil/grass max below new crown')
  cl=dict(sourceBirth=orig['birth'],sourceOpeningSpan=s['actualSourceOpenSpan'],sourceExitSpan=s['actualSourceExitSpan'],sourceDrop=orig['drop'],sourceEnd=orig['end'],sourceScale=s['actualSourceSceneScaleF166'],sourceHostReach=s['actualOwnerReachF166'],sourceHostSeat=orig['seat'])
  b,m0,c,d=timing(orig,cl['sourceOpeningSpan'],cl['sourceExitSpan']);v=local(orig,cl['sourceOpeningSpan'],cl['sourceExitSpan'],166.);need(abs(v[0]-w)<1e-14 and v[1]==0 and v[3],'exact actual f166 local source age/original attach clock')
  rows.append({'index':i,'actualOwner':orig['owner'],'actualOriginalNewFixedSourceRow':orig,'actualOriginalGrowthClockFields':cl,'actualOriginalSourcePoseMatrix':M.tolist(),'actualRelativeFold':w,'actualActualOriginalLocalOpenFoldKeySourceIDs':[662,663,664,665,666],'actualNewLocalOpenRootFiveXYZ':A[662:667].tolist(),'actualNewLocalFoldRootFiveXYZ':B[662:667].tolist(),'actualOpenDonorFloat32SHA256':F(A,'<f4'),'actualFoldDonorFloat32SHA256':F(B,'<f4'),'actualCorrectedWorldPoseSHA256':F(Y,'<f8'),'actualProspectiveFloat32ReplayMaxErrorM':error,'actualWorldBoundsM':[Y.min(0).tolist(),Y.max(0).tolist()],'actualOriginalAgePigmentWeightsAt166':{'opening':v[0],'dry':v[1],'matureLime':v[2]},'actualSourceMaterialTimelineKnots':[b,m0,c,d,orig['end']]})
 result={'kind':'Actual f166 additional 26 physically seat-rooted verified whole current source leaf actors, exact old source root material geometry/clock. Original 711 plus previous five preserved; total742 actual source actors, native not started. Later world pose and continuous contact held. Source-local pigment based on individual source age, no botanical spectroscopy claim.','actualSourcePins':P,'actualFullBodyProofPins':BODY,'actualPreviousFiveSourceActorRows':old['actualAppendRows'],'actualOriginalActorCount':711,'actualPriorNewActorCount':5,'actualAdditionalNewActorCount':len(rows),'actualCombinedSourceActorCount':711+5+len(rows),'actualSourceMaterialArtistControls':CONTROL,'actualHeldPreviouslyRootedBodyCandidateIndices':sorted(set(proof[0])-set(accepted)),'actualNewRows':rows,'nativeStarted':False,'artAccepted':False};a.out.write_text(json.dumps(result,sort_keys=True,separators=(',',':'))+'\n');print(H(a.out),len(rows),max(r['actualProspectiveFloat32ReplayMaxErrorM'] for r in rows),sum(r['actualOriginalAgePigmentWeightsAt166']['matureLime']>0 for r in rows))
if __name__=='__main__':main()
