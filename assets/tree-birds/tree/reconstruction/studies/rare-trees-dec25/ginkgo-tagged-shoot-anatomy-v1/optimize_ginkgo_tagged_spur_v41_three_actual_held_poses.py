"""Target only the three actual V4 held petiole/lamina donors. Keep exact
source woody terminal repair, twelve stable host identities and nine safe
poses. Search real angular petiole axis and blade orientation against actual
all source nearby wood and original flutter at held dates, then all active
integer source dates. No arbitrary reduction of original donor scales."""
import argparse,json,math,sys,time,itertools
from pathlib import Path
import numpy as np
from ginkgo_tagged_short_spur_cluster_seats_v4 import CACHE,CLOCK,sha,need,digest,prepare_geometry,keypos,layout,evaluate,wind,rotation,repair,sm,unit,aligned,euler
P=Path(__file__).resolve().parent.parent/'paired-native-reconstructed-seasonal-landing-source-v1';sys.path.insert(0,str(P/'ginkgo-native-first-autumn-application-v4'))
from audit_ginkgo_actual_nursery_bole_release_contact_points_v2 import triangles,cross
PLAN='b3ce2c30bb891907eccbb20146a649d6a6a1563eeef1f29cacbf9d007f96d0cb'
NEG='f19178ecce8623f3b0d0f7e1727a1ff125e1414d3f35afa05bdfe5b2c1ad8069'
POINT='a716ff2a0d549c7ba22e6c036cd94112afd59b44ca8506b1fc2364e9ceed881b'
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','stage','clock','plan','point-proof','negative','out-plan','out-proof'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out_plan.exists()and not a.out_proof.exists()and sha(a.clock)==CLOCK and sha(a.plan)==PLAN and sha(a.point_proof)==POINT and sha(a.negative)==NEG,'exact negative and original corrected source')
 cm=a.cache/'Reconstructed-Cambial-Source-Cache.json';need(sha(cm)==CACHE,'actual native raw cache');j=json.loads(cm.read_text());L,_=json.loads((a.cache/'Original-Organ-Rows.json').read_text());by={r['index']:r for r in L};ages,keys,_=prepare_geometry(a.cache,j)
 plan=json.loads(a.plan.read_text());neg=json.loads(a.negative.read_text());need(neg['actual_far_contact_points']==35904 and neg['actual_source_plan_sha256']==PLAN,'exact negative source')
 bad=sorted({r['stable_id']for r in neg['actual_far_contact_witnesses']});need(bad==[21644,21645,21648],'exact only three failed actual source actors')
 sys.path.insert(0,str(a.stage));from botanical_presets import SPEC
 from botanical_geometry import lamina
 spec=SPEC['ginkgo'];clock=json.loads(a.clock.read_text())['actual_native_growth_season_fcurves'];g=layout(clock['["Growth age"]']['actual_native_key_rows']);s=layout(clock['["Season clock"]']['actual_native_key_rows']);frames=np.arange(1,641);ga=evaluate(g,frames,0);ys=evaluate(s,frames,0)
 axisplan={m['axis']:np.array(m['actual_source_ring_ids'])for m in plan['actual_tagged_persistent_spur_axes']};actby={r['stable_id']:(m,r)for m in plan['actual_tagged_persistent_spur_axes']for r in m['actual_new_unique_petiole_seats']}
 actors={}
 for sid in bad:
  m,r=actby[sid];src=by[sid];v,f,_=lamina('ginkgo',src['variant']);v=np.asarray(v,np.float32).astype(float);tri=[np.asarray([x for y in f for x in triangles(y,d)],np.int32)for d in (0,1)];actors[sid]={'axis':m['axis'],'act':r,'src':src,'v':v,'tri':tri,'rad':float(np.linalg.norm(v,axis=1).max()*src['scale']),'frames':[]}
 # Actual attached source seats per frame and conservative sphere broad
 # selection for any possible rotated actual full donor (no pose prefilter).
 allbounds=[];active={}
 for f,age,y in zip(frames,ga,ys):
  woods={}
  for idx,rr in axisplan.items():
   raw=keypos(keys,ages,np.full(18,age),rr.ravel()).reshape(3,6,3);n=next(m['actual_original_leaf_count']for m in plan['actual_tagged_persistent_spur_axes']if m['axis']==idx);Q=repair(raw,age,n).astype(np.float32);W=wind(Q.reshape(-1,3),age,f/24,spec['height']).reshape(Q.shape);woods[idx]=(Q,W)
  yes=[]
  for sid,x in actors.items():
   src=x['src'];k=x['act']['new_surface_side'];idx=x['axis'];Q,W=woods[idx];phase=np.float32(src['phase']);p=float(y%1);drop=spec['fall_base']+phase*spec['fall_spread'];flush=spec['flush']+phase*spec['flush_spread'];en=sm(np.float32(src['age']),np.float32(src['age'])+.071,age)*sm(.055,.175,W[-1,k,2]);fac=np.float32(src['scale'])*en*sm(flush,flush+.068,p)
   if p>=drop or fac<=.018:continue
   seat=W[-1,k].astype(float);radial=unit(W[-1,k]-W[-1].mean(0));theta=f/24*5.75+phase*12.;flutter=np.array([.26*math.sin(theta),.26*.66*math.sin(theta+.87),0.]);record={'frame':int(f),'age':float(age),'seat':seat,'radial':radial,'fac':float(fac),'flutter':flutter}
   yes.append((sid,record));x['frames'].append(record);rad=x['rad']+.001;allbounds.append([seat-rad,seat+rad])
  if yes:active[f]=(age,woods,yes)
 bound=np.asarray(allbounds);lo=bound[:,0].min(0)-.34;hi=bound[:,1].max(0)+.34
 off=np.fromfile(a.cache/'Face-Offsets.i32le',dtype='<i4');flat=np.fromfile(a.cache/'Face-Indices.i32le',dtype='<i4');take=np.zeros(len(off)-1,bool);start=max(0,int(np.searchsorted(ages,min(x[0]for x in active.values()),side='right')-1))
 for k in range(start,len(keys)-1):
  q0=np.asarray(keys[k][flat],np.float32);q1=np.asarray(keys[k+1][flat],np.float32);mn=np.minimum.reduceat(np.minimum(q0,q1),off[:-1],axis=0);mx=np.maximum.reduceat(np.maximum(q0,q1),off[:-1],axis=0);take|=np.all((mn<=hi)&(mx>=lo),axis=1)
 idsf=np.flatnonzero(take);fs=[flat[off[i]:off[i+1]].tolist()for i in idsf];wt=[np.asarray([t for f in fs for t in triangles(f,d)],np.int32)for d in (0,1)];ids=np.unique(np.concatenate([t.ravel()for t in wt]));tri0=[np.searchsorted(ids,t)for t in wt];need(all(np.all(np.isin(rr[-1],ids))for rr in axisplan.values()),'actual source local repaired spur caps')
 for f,(age,woods,yes)in active.items():
  V=keypos(keys,ages,np.full(len(ids),age),ids)
  for idx,rr in axisplan.items():V[np.searchsorted(ids,rr[-1])]=woods[idx][0][-1]
  W=wind(V,age,f/24,spec['height']).astype(float);WT=[W[t]for t in tri0];lb=[x.min(1)for x in WT];ub=[x.max(1)for x in WT]
  for sid,r in yes:
   radius=actors[sid]['rad']+.001;seat=r['seat'];r['near']=[WT[d][np.all((lb[d]<=seat+radius)&(ub[d]>=seat-radius),axis=1)]for d in (0,1)]
 print('actual local frame triangles prepared',len(active),len(fs),flush=True)
 report=[];held=[]
 for sid,x in actors.items():
  src=x['src'];r=x['act'];m=actby[sid][0];rr=axisplan[x['axis']];q=repair(np.asarray(keys[-1][rr],np.float32),1.,m['actual_original_leaf_count']);C=q.mean(1);T=unit(C[-1]-C[-2]);rad=unit(q[-1,r['new_surface_side']]-C[-1]);side=unit(np.cross(T,rad));old=np.asarray(r['new_actual_rest_angles']);oldO=rotation(*old);v=x['v'];tri=x['tri'];heldframes=sorted({z['frame']for z in neg['actual_far_contact_witnesses']if z['stable_id']==sid});allrows=x['frames'];badrows=[z for z in allrows if z['frame']in heldframes]
  sampled=[badrows[k]for k in np.unique(np.linspace(0,len(badrows)-1,min(12,len(badrows))).astype(int))]
  def score(angle,frames,stop=None):
   total=0;maxfar=0.;outmin=1.;witness=[]
   for a0 in frames:
    M=rotation(*(np.asarray(angle)+a0['flutter']));dot=float(np.dot(M[:,1],a0['radial']));outmin=min(outmin,dot)
    if dot<=.25:return 10**8,1.,outmin,[a0['frame']]
    D=(v@M.T)*a0['fac']+a0['seat'];mn=D.min(0);mx=D.max(0);h=0
    for d0 in (0,1):
     B=a0['near'][d0];sel=np.all((B.min(1)<=mx+1e-9)&(B.max(1)>=mn-1e-9),axis=1)
     for d1 in (0,1):
      pts=cross(D[tri[d1]],B[sel])
      if len(pts):
       ds=np.linalg.norm(pts-a0['seat'],axis=1);h+=int((ds>.0025).sum());maxfar=max(maxfar,float(ds.max()))
    if h:witness.append(a0['frame'])
    total+=h
    if stop is not None and total>stop:return total,maxfar,outmin,witness
   return total,maxfar,outmin,witness
  candidates=[old]
  for pitch in (.22,.43,.65,.86,1.02):
   for azi in (-.40,-.20,0.,.20,.40):
    d=unit(rad*math.cos(pitch)*math.cos(azi)+side*math.cos(pitch)*math.sin(azi)+T*math.sin(pitch));O=aligned(oldO,d)
    for twist in (-.48,0.,.48):
     c=math.cos(twist);s0=math.sin(twist);R=np.array(((c,0.,s0),(0.,1.,0.),(-s0,0.,c)));candidates.append(euler(O@R))
  first=[]
  for ang in candidates:
   q0=score(ang,sampled);first.append((q0[0],q0[1],float(np.linalg.norm(ang-old)),ang,q0))
  first.sort(key=lambda z:z[:3]);second=[]
  for _,_,_,ang,_ in first[:12]:
   q0=score(ang,badrows);second.append((q0[0],q0[1],float(np.linalg.norm(ang-old)),ang,q0))
  second.sort(key=lambda z:z[:3]);final=[]
  for _,_,_,ang,_ in second[:7]:
   q0=score(ang,allrows);final.append((q0[0],q0[1],float(np.linalg.norm(ang-old)),ang,q0));print(sid,'all frames candidate',q0[0],round(q0[1],4),flush=True)
   if q0[0]==0 and q0[2]>.25:break
  final.sort(key=lambda z:z[:3]);best=final[0];cnt,mx,_,ang,q0=best;oldscore=score(old,allrows);print('selected',sid,oldscore[0],cnt,round(q0[2],4),flush=True)
  if cnt or q0[2]<=.25:held.append({'stable_id':sid,'actual_remaining_far_contacts':cnt,'actual_remaining_held_frames':q0[3]})
  r['new_actual_rest_angles']=ang.tolist();r['actual_v41_old_pose_far_contacts']=oldscore[0];r['actual_v41_new_pose_far_contacts']=cnt;r['actual_v41_new_pose_minimum_live_outward_dot']=q0[2]
  report.append({'stable_id':sid,'old_far_contacts':oldscore[0],'new_far_contacts':cnt,'old_pose_angles':old.tolist(),'new_pose_angles':ang.tolist(),'new_min_live_outward_dot':q0[2],'actual_all_source_attached_frames':len(allrows),'actual_old_held_frames':heldframes,'actual_candidates_screened':len(candidates),'actual_final_candidate_full_frames':len(final),'actual_new_worst_intersection_distance_m':mx})
 plan.update(schema='anuxeve.ginkgo.actual-tagged-short-spur-v41-three-pose-corrected-source-plan',source_prior_v4_plan_sha256=PLAN,source_original_v4_far_contact_negative_sha256=NEG,actual_v41_only_three_pose_corrections=report,actual_v41_held_source_poses=held,scope='Three held original V4 leaf poses only; actual full donor geometry and source tree wind angular candidate search over prior held and all source attached integer frames. Exact V4 terminal ring/unique petiole hosts, all other nine source poses retained. Full independent V41 source screen required.')
 a.out_plan.write_text(json.dumps(plan,sort_keys=True,separators=(',',':'))+'\n')
 proof={'schema':'anuxeve.ginkgo.actual-tagged-short-spur-v41-three-pose-source-proof','actual_new_plan_sha256':sha(a.out_plan),'actual_original_negative_source_sha256':NEG,'actual_three_targeted_pose_results':report,'actual_held':held,'actual_original_other_nine_poses_exact':True,'scope':'Actual new candidate targeted donor angle optimization; independent full actual source all12 donor/wood screen separate. No native.'}
 a.out_proof.write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n');print(sha(a.out_plan),sha(a.out_proof),len(held))
 if held:sys.exit(3)
if __name__=='__main__':main()
