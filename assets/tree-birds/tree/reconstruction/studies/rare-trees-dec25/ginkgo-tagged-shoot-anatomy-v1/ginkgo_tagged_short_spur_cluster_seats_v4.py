"""Actual three tagged Ginkgo persistent short shoot bud/leaf seat repair.
Old twig source placed 3/4/5 leaves on one single needle-tip vertex each.
Real terminal bud shoulder and distinct circumferential petiole seats on
the actual spur cap ring, retaining original leaf IDs, donor size and phase."""
import argparse,json,sys,math,itertools,hashlib
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent.parent/'paired-native-reconstructed-seasonal-landing-source-v1';sys.path.insert(0,str(P))
from extract_reconstructed_saved_clock_and_donors import sha,need
from actual_saved_clock_first_autumn_landing import prepare_geometry,keypos,layout,evaluate,wind,rotation
CACHE='def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a'
CLOCK='d28b73e9433c24d4320598a25c06edc3d90e9f1762b56f8b9a7d77822f83aa05'
TAG='80e2916c418bb5b513080b9df9f179afd44d9d18404724e2548b0a8e71ac2510'
def digest(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
def unit(x):return x/max(float(np.linalg.norm(x)),1e-12)
def sm(a,b,x):u=np.clip((x-a)/(b-a),0.,1.);return u*u*(3-2*u)
def repair(q,age,n):
 q=q.astype(float).copy();C=q.mean(1);r=np.linalg.norm(q-C[:,None,:],axis=2).max(1)
 # Distinct actual petiole scars/bases form a short shoot terminal knob,
 # unlike an artificial spear. Diameter never exceeds basal actual spur.
 target=max(r[-1],min(r[0]*.86,max(r[-2]*.83,.00034*n*sm(.45,.68,age)))*sm(.38,.55,age))
 if r[-1]>1e-11:q[-1]=C[-1]+(q[-1]-C[-1])*(target/r[-1])
 return q
def euler(M):
 y=math.asin(float(np.clip(-M[2,0],-1,1)));x=math.atan2(M[2,1],M[2,2]);z=math.atan2(M[1,0],M[0,0]);return np.array([x,y,z])
def aligned(O,d):
 a=O[:,1];b=unit(d);x=np.cross(a,b);c=float(np.clip(np.dot(a,b),-1,1));s=float(np.linalg.norm(x))
 if s<1e-10:
  if c>0:return O
  k=unit(np.cross(a,np.array([1.,.2,.4])));return (2*np.outer(k,k)-np.eye(3))@O
 k=x/s;K=np.array(((0,-k[2],k[1]),(k[2],0,-k[0]),(-k[1],k[0],0)));R=np.eye(3)+s*K+(1-c)*(K@K);return R@O
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','stage','clock','tagged-proof','out-plan','out-proof'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out_plan.exists()and not a.out_proof.exists()and sha(a.clock)==CLOCK and sha(a.tagged_proof)==TAG,'exact original source and new output')
 cm=a.cache/'Reconstructed-Cambial-Source-Cache.json';need(sha(cm)==CACHE,'exact native original source');j=json.loads(cm.read_text());meta=json.loads((a.cache/'Source-Geometry-Metadata.json').read_text());A=meta['axes'];dense=np.fromfile(a.cache/'Dense-Vertex-Map.i32le',dtype='<i4');L,_=json.loads((a.cache/'Original-Organ-Rows.json').read_text());ages,keys,_=prepare_geometry(a.cache,j);sys.path.insert(0,str(a.stage));from botanical_presets import SPEC
 spec=SPEC['ginkgo'];clock=json.loads(a.clock.read_text())['actual_native_growth_season_fcurves'];g=layout(clock['["Growth age"]']['actual_native_key_rows']);s=layout(clock['["Season clock"]']['actual_native_key_rows']);frames=np.arange(1,641);ga=evaluate(g,frames,0);ys=evaluate(s,frames,0)
 out=[];minout=1.;maxshift=0.;totalattached=0
 for idx in (3543,3544,3545):
  axis=A[idx];need(axis['order']==5 and axis['parent']==3542 and axis['rings']==3 and axis['sides']==6,'actual original persistent spur')
  rr=dense[meta['offset'][idx]:meta['offset'][idx]+18].reshape(3,6);rows=[x for x in L if x['branch']==idx];n=len(rows);need(len({x['host']for x in rows})==1 and rows[0]['host']in rr[-1],'actual old collapsed cluster all same tip host')
  V=np.asarray(keys[-1][rr],np.float32);Q=repair(V,1.,n);C=Q.mean(1);T=unit(C[-1]-C[-2]);rad=np.asarray([unit(x-C[-1])for x in Q[-1]]);O=[rotation(*[x['tilt'],x['roll'],x['spin']])for x in rows]
  score=np.asarray([[float(np.dot(M[:,1],v))for v in rad]for M in O]);assignment=max(itertools.permutations(range(6),n),key=lambda p:sum(score[i,k]for i,k in enumerate(p)));need(len(set(assignment))==n,'actual unique radial tip scar/leaf seats')
  actor=[]
  for i,(r,k)in enumerate(zip(rows,assignment)):
   d=unit(rad[k]*.92+T*.39);M=aligned(O[i],d);angles=euler(M);need(np.max(np.abs(rotation(*angles)-M))<1e-9,'actual Euler pose exact reconstructed')
   actor.append({'stable_id':r['index'],'old_source_host':r['host'],'new_actual_radial_tip_host':int(rr[-1,k]),'old_source_angles':[r['tilt'],r['roll'],r['spin']],'new_actual_rest_angles':angles.tolist(),'original_leaf_scale':r['scale'],'original_leaf_phase':r['phase'],'new_surface_side':int(k),'old_direction_dot_new_radial':float(score[i,k]),'new_direction_dot_new_radial':float(np.dot(M[:,1],rad[k]))})
  keysout=[]
  for age,V in zip(ages,keys):
   raw=np.asarray(V[rr],np.float32);Q=repair(raw,age,n).astype(np.float32);need(np.array_equal(Q[:-1],raw[:-1]),'actual first two spur rings unchanged');keysout.append({'age':age,'old_actual_terminal_ring_sha256':digest(raw[-1]),'new_actual_terminal_ring_sha256':digest(Q[-1]),'new_actual_terminal_ring_xyz':Q[-1].tolist()})
  frameout=[];localmin=1.;localmax=0.;old_host_index=int(np.flatnonzero(rr[-1]==rows[0]['host'])[0]);minspacing=math.inf
  for f,ag,y in zip(frames,ga,ys):
   raw=keypos(keys,ages,np.full(18,ag),rr.ravel()).reshape(3,6,3);Q=repair(raw,ag,n).astype(np.float32);W=wind(Q.reshape(-1,3),ag,f/24,spec['height']).reshape(Q.shape);C=W.mean(1);att=[]
   for i,(r,act,k)in enumerate(zip(rows,actor,assignment)):
    p=y%1;phase=np.float32(r['phase']);flush=spec['flush']+phase*spec['flush_spread'];drop=spec['fall_base']+phase*spec['fall_spread'];en=sm(np.float32(r['age']),np.float32(r['age'])+.071,ag)*sm(.055,.175,W[-1,k,2]);vis=r['scale']*en*sm(flush,flush+.068,p)
    if p>=drop or vis<=.018:continue
    theta=f/24*5.75+phase*12.;ang=np.asarray(act['new_actual_rest_angles'])+np.asarray([.26*math.sin(theta),.26*.66*math.sin(theta+.87),0.]);M=rotation(*ang);radial=unit(W[-1,k]-C[-1]);dot=float(np.dot(M[:,1],radial));need(dot>.25,'actual live petiole points outward throughout flutter')
    dist=float(np.linalg.norm(W[-1,k]-wind(raw[-1,old_host_index][None,:],ag,f/24,spec['height'])[0]));localmax=max(localmax,dist);localmin=min(localmin,dot);minout=min(minout,dot);maxshift=max(maxshift,dist);totalattached+=1;att.append((r['index'],W[-1,k].tolist(),dot))
   for x,y0 in itertools.combinations(att,2):minspacing=min(minspacing,float(np.linalg.norm(np.asarray(x[1])-np.asarray(y0[1]))))
   if f in (145,175,196,226,264,304,390,467,506,585,615,640):frameout.append({'frame':int(f),'actual_source_clock':float(y),'actual_attached_unique_spur_petiole_seats':att})
  out.append({'axis':idx,'original_parent':3542,'actual_source_ring_ids':rr.tolist(),'actual_old_shared_host':rows[0]['host'],'actual_original_leaf_count':n,'actual_new_unique_petiole_seats':actor,'actual_source_20_tip_repair_keys':keysout,'minimum_live_outward_petiole_direction_dot':localmin,'maximum_source_petiole_host_shift_m':localmax,'actual_minimum_distinct_live_petiole_seat_spacing_m':minspacing,'actual_source_frame_witnesses':frameout})
 doc={'schema':'anuxeve.ginkgo.actual-tagged-short-spur-cluster-radial-seats-v4-source-plan','source_cache_sha256':CACHE,'source_saved_clock_sha256':CLOCK,'source_tagged_negative_sha256':TAG,'actual_tagged_persistent_spur_axes':out,'scope':'Actual existing persistent spur morphology corrected at its true terminal knob and unique host ring seats. All original stable leaf IDs, sizes, phases remain. New old-host changes explicit; source full donor/wood strict and native independent stock pending.'}
 a.out_plan.write_text(json.dumps(doc,sort_keys=True,separators=(',',':'))+'\n')
 proof={'schema':'anuxeve.ginkgo.actual-tagged-short-spur-cluster-radial-seats-v4-source-proof','actual_plan_sha256':sha(a.out_plan),'actual_tagged_spur_axes':3,'actual_original_stable_leaf_ids':12,'actual_live_petiole_frame_witnesses':totalattached,'actual_new_min_live_petiole_outward_dot':minout,'actual_max_leaf_host_shift_m':maxshift,'actual_original_leaf_ids_scale_phase_preserved':True,'scope':'Actual original three tagged spurs, 12 distinct physical petiole seats, source all actual 640 clocks and attached flutter direction. Full donor against actual wood, annual scar geometry and native optical still pending.'}
 a.out_proof.write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n');print(sha(a.out_plan),sha(a.out_proof),proof)
if __name__=='__main__':main()
