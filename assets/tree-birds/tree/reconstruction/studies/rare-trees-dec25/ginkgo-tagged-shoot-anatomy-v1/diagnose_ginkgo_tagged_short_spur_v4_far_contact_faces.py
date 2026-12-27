"""Actual short-spur donor triangle vs complete swept local true mother/crown
wood with corrected physical petiole seat and actual original wind/flutter.
Contact points only within actual initial petiole support <2.5mm permitted;
no broad waiver of source blade intersection."""
import argparse,json,sys,time,math
from pathlib import Path
import numpy as np
from ginkgo_tagged_short_spur_cluster_seats_v4 import CACHE,CLOCK,sha,need,digest,prepare_geometry,keypos,layout,evaluate,wind,rotation,repair,sm,unit
P=Path(__file__).resolve().parent.parent/'paired-native-reconstructed-seasonal-landing-source-v1';sys.path.insert(0,str(P/'ginkgo-native-first-autumn-application-v4'))
from audit_ginkgo_actual_nursery_bole_release_contact_points_v2 import triangles,segpoints
PLAN='b3ce2c30bb891907eccbb20146a649d6a6a1563eeef1f29cacbf9d007f96d0cb'
PROOF='a716ff2a0d549c7ba22e6c036cd94112afd59b44ca8506b1fc2364e9ceed881b'
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','stage','clock','plan','proof','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists()and sha(a.clock)==CLOCK and sha(a.plan)==PLAN and sha(a.proof)==PROOF,'exact actual source corrective short-spur plan')
 cm=a.cache/'Reconstructed-Cambial-Source-Cache.json';need(sha(cm)==CACHE,'exact source cache');j=json.loads(cm.read_text());m=json.loads((a.cache/'Source-Geometry-Metadata.json').read_text());L,_=json.loads((a.cache/'Original-Organ-Rows.json').read_text());ages,keys,_=prepare_geometry(a.cache,j)
 sys.path.insert(0,str(a.stage));from botanical_presets import SPEC
 from botanical_geometry import lamina
 spec=SPEC['ginkgo'];clock=json.loads(a.clock.read_text())['actual_native_growth_season_fcurves'];g=layout(clock['["Growth age"]']['actual_native_key_rows']);s=layout(clock['["Season clock"]']['actual_native_key_rows'])
 frames=np.asarray([225,250,550]);ga=evaluate(g,frames,0);ys=evaluate(s,frames,0);plan=json.loads(a.plan.read_text());by={x['index']:x for x in L};actors=[];axisplan={}
 for r in plan['actual_tagged_persistent_spur_axes']:
  rr=np.array(r['actual_source_ring_ids']);axisplan[r['axis']]=rr
  for act in r['actual_new_unique_petiole_seats']:
   src=by[act['stable_id']];v,f,_=lamina('ginkgo',src['variant']);v=np.asarray(v,np.float32).astype(float);tri=[np.asarray([x for y in f for x in triangles(y,d)],np.int32)for d in (0,1)];actors.append((r['axis'],act,src,v,tri))
 # Replay actual full donor geometry and exact source seat age/wind at all
 # original frame dates, then conservative swept local source face selection.
 records=[];bounds=[];act_count=0
 for f,g,y in zip(frames,ga,ys):
  woods={};leafs=[]
  for idx,rr in axisplan.items():
   raw=keypos(keys,ages,np.full(18,g),rr.ravel()).reshape(3,6,3);num=sum(x[0]==idx for x in actors);Q=repair(raw,g,num).astype(np.float32);W=wind(Q.reshape(-1,3),g,f/24,spec['height']).reshape(Q.shape);woods[idx]=(Q,W)
  for idx,act,src,v,tri in actors:
   Q,W=woods[idx];k=act['new_surface_side'];phase=np.float32(src['phase']);p=float(y%1);drop=spec['fall_base']+phase*spec['fall_spread'];flush=spec['flush']+phase*spec['flush_spread'];en=sm(np.float32(src['age']),np.float32(src['age'])+.071,g)*sm(.055,.175,W[-1,k,2]);fac=np.float32(src['scale'])*en*sm(flush,flush+.068,p)
   if p>=drop or fac<=.018:continue
   theta=f/24*5.75+phase*12.;ang=np.asarray(act['new_actual_rest_angles'])+np.array([.26*math.sin(theta),.26*.66*math.sin(theta+.87),0.]);seat=W[-1,k].astype(float);D=(v@rotation(*ang).T)*fac+seat
   leafs.append((src['index'],D,tri,seat));bounds.append([D.min(0),D.max(0)]);act_count+=1
  if leafs:records.append((int(f),float(g),woods,leafs))
 need(act_count>0,'actual selected diagnostic frames live')
 bound=np.asarray(bounds);lo=bound[:,0].min(0)-.34;hi=bound[:,1].max(0)+.34;off=np.fromfile(a.cache/'Face-Offsets.i32le',dtype='<i4');flat=np.fromfile(a.cache/'Face-Indices.i32le',dtype='<i4');take=np.zeros(len(off)-1,bool);first_age=records[0][1];start=max(0,int(np.searchsorted(ages,first_age,side='right')-1))
 for k in range(start,len(keys)-1):
  q0=np.asarray(keys[k][flat],np.float32);q1=np.asarray(keys[k+1][flat],np.float32);mn=np.minimum.reduceat(np.minimum(q0,q1),off[:-1],axis=0);mx=np.maximum.reduceat(np.maximum(q0,q1),off[:-1],axis=0);take|=np.all((mn<=hi)&(mx>=lo),axis=1)
 take=np.flatnonzero(take);fs=[flat[off[i]:off[i+1]].tolist()for i in take];wt=[np.asarray([t for f in fs for t in triangles(f,d)],np.int32)for d in (0,1)];tri_face=[np.asarray([int(fid) for fid,f in zip(take,fs)for t in triangles(f,d)],np.int32)for d in (0,1)];ids=np.unique(np.concatenate([t.ravel()for t in wt]));tri0=[np.searchsorted(ids,t)for t in wt];need(all(np.all(np.isin(rr[-1],ids))for rr in axisplan.values()),'actual three repaired spur mother tips in swept candidate')
 t0=time.monotonic();res=[];bad=[];maxcontact=0.;contactcount=0;farcount=0
 for f,g,woods,leafs in records:
  V=keypos(keys,ages,np.full(len(ids),g),ids)
  for idx,rr in axisplan.items():V[np.searchsorted(ids,rr[-1])]=woods[idx][0][-1]
  W=wind(V,g,f/24,spec['height']).astype(float);WT=[W[t]for t in tri0];lb=[x.min(1)for x in WT];ub=[x.max(1)for x in WT];max0=0.;contacts=0;far=0
  for sid,D,dt,seat in leafs:
   mn=D.min(0);mx=D.max(0)
   for d0 in (0,1):
    near=np.all((lb[d0]<=mx+1e-9)&(ub[d0]>=mn-1e-9),axis=1)
    for d1 in (0,1):
     A=D[dt[d1]];B=WT[d0][near];fid=tri_face[d0][near];ok=np.all((A.min(1)[:,None,:]<=B.max(1)[None,:,:]+1e-9)&(A.max(1)[:,None,:]>=B.min(1)[None,:,:]-1e-9),axis=2);ia,ib=np.nonzero(ok);pp=[];detail=[]
     for k0,k1 in zip(ia,ib):
      aa=A[k0:k0+1];bb=B[k1:k1+1];pieces=[]
      for e in range(3):pieces.extend([segpoints(aa[:,e],aa[:,(e+1)%3],bb),segpoints(bb[:,e],bb[:,(e+1)%3],aa)])
      xx=np.concatenate(pieces)
      if len(xx):
       pp.append(xx);detail.append({'original_source_face':int(fid[k1]),'source_wood_triangle':B[k1].tolist(),'actual_contact_points':xx.tolist()})
     pts=np.concatenate(pp)if pp else np.empty((0,3));count=len(pts)
     if not count:continue
     ds=np.linalg.norm(pts-seat,axis=1);v=float(ds.max());contacts+=count;max0=max(max0,v);far0=int((ds>.0025).sum());far+=far0
     if far0:bad.append({'frame':f,'stable_id':sid,'actual_max_contact_distance_m':v,'actual_far_intersections':far0,'source_wood_diagonal':d0,'donor_diagonal':d1,'actual_crossing_face_detail':detail})
  maxcontact=max(maxcontact,max0);contactcount+=contacts;farcount+=far;res.append({'frame':f,'actual_attached_donors':len(leafs),'actual_strict_contact_points':contacts,'actual_max_contact_from_true_seat_m':max0,'actual_strict_far_contact_count':far})
  if f%25==0:print(f,len(leafs),contacts,far,flush=True)
 doc={'schema':'anuxeve.ginkgo.actual-tagged-short-spur-v4-live-donor-wood-diagnostic-source','actual_source_plan_sha256':PLAN,'actual_source_point_proof_sha256':PROOF,'actual_swept_original_wood_faces':len(fs),'actual_swept_original_wood_vertices':len(ids),'actual_attached_donor_frame_witness_count':act_count,'actual_strict_contact_points':contactcount,'actual_max_contact_from_true_seat_m':maxcontact,'actual_far_contact_points':farcount,'actual_far_contact_witnesses':bad,'actual_frame_results':res,'scope':'Actual full source lamina/petiole triangles versus true full swept local original crown/three corrected spur caps at all attached integer saved-clock frames. Both original donor/wood diagonals and real source wind/flutter. Strict contacts >2.5mm from physical seat held; near actual petiole base contacts explicitly retained. Native/optical separate.','elapsed_s':round(time.monotonic()-t0,3)}
 a.out.write_text(json.dumps(doc,sort_keys=True,indent=2)+'\n');print(sha(a.out),farcount,len(bad),flush=True)
 if farcount:sys.exit(3)
if __name__=='__main__':main()
