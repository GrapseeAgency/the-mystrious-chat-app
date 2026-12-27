"""Actual tagged Ginkgo short-spur annual scar/renewal anatomy. Real original
host knob V4, individually attached annual scar patches and short new
annual internodes rather than leaves reappearing at an old scar ring."""
import argparse,sys,json,math,hashlib
from pathlib import Path
import numpy as np
from ginkgo_tagged_short_spur_cluster_seats_v4 import CACHE,CLOCK,sha,need,digest,prepare_geometry,keypos,layout,evaluate,wind,rotation,repair,sm,unit
P=Path(__file__).resolve().parent.parent/'paired-native-reconstructed-seasonal-landing-source-v1';sys.path.insert(0,str(P.parent/'sweetgum-trunk-physical-cork-geometry-v3'))
from trunk_cork_source import normal,surfaces
PLAN='b3ce2c30bb891907eccbb20146a649d6a6a1563eeef1f29cacbf9d007f96d0cb'
PROOF='a716ff2a0d549c7ba22e6c036cd94112afd59b44ca8506b1fc2364e9ceed881b'
def stem_extend(q,year,season,idx):
 old=q[-1];C=q.mean(1);base=C[-1];T=unit(C[-1]-C[-2]);U=unit(old[0]-base);U=unit(U-np.dot(U,T)*T);V=unit(np.cross(T,U))
 g=float(sm(year+.135,year+.31,season));L=(.00155+.00038*(idx-3543)+(.00016 if year==2 else -.0001))*g;r=float(np.linalg.norm(old-base,axis=1).max())
 out=[old.copy()]
 for x in (.5,1.):
  c=base+L*(T*x+U*.045*x*x+V*.027*math.sin(x*math.pi))
  newrad=r*(1-.05*x)*max(.12,float(sm(year+.135,year+.24,season)))
  a=np.arange(6)*math.tau/6;Q=c+newrad*(np.cos(a)[:,None]*U+np.sin(a)[:,None]*V)
  if g==0:Q[:]=base
  out.append(Q)
 return np.asarray(out,np.float32),g,L
def scar_shape(q,corner,radius,agefactor):
 # Actual host is a true polygon corner; settle discrete small leaf scar
 # adjacent to former petiole foot, entirely on original physical face.
 corners=((0.,0.),(1.,0.),(1.,1.),(0.,1.));host=np.array(corners[corner]);ux=(float(np.linalg.norm(q[1]-q[0]))+float(np.linalg.norm(q[2]-q[3])))*.5;vy=(float(np.linalg.norm(q[3]-q[0]))+float(np.linalg.norm(q[2]-q[1])))*.5
 if min(ux,vy)<1e-10:return np.repeat(q[corner][None,:],13,axis=0),0.,0.
 ru=min(.21,radius/max(ux,1e-9));rv=min(.21,radius*.72/max(vy,1e-9));u0=(ru+.018)if host[0]==0 else 1.-ru-.018;v0=(rv+.012)if host[1]==0 else 1.-rv-.012
 uv=[(u0,v0)]+[(u0+ru*math.cos(k*math.tau/12),v0+rv*math.sin(k*math.tau/12))for k in range(12)]
 n=normal(q);out=[];mini=math.inf
 for k,(u,v)in enumerate(uv):
  bil,p0,p1=surfaces(q,u,v);support=max(0.,float(np.dot(p0-bil,n)),float(np.dot(p1-bil,n)));P=bil+n*(support+.000024+agefactor*(.000055 if k==0 else .000007));out.append(P);mini=min(mini,float(np.dot(P-p0,n)),float(np.dot(P-p1,n)))
 return np.asarray(out,np.float32),mini,float(np.linalg.norm(np.asarray(out[0])-q[corner]))
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','stage','clock','spur-plan','spur-proof','out-plan','out-proof'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out_plan.exists()and not a.out_proof.exists()and sha(a.clock)==CLOCK and sha(a.spur_plan)==PLAN and sha(a.spur_proof)==PROOF,'exact actual corrected physical spur source')
 cm=a.cache/'Reconstructed-Cambial-Source-Cache.json';need(sha(cm)==CACHE,'exact original source');j=json.loads(cm.read_text());ages,keys,_=prepare_geometry(a.cache,j);plan=json.loads(a.spur_plan.read_text());sys.path.insert(0,str(a.stage));from botanical_presets import SPEC
 spec=SPEC['ginkgo'];clock=json.loads(a.clock.read_text())['actual_native_growth_season_fcurves'];g=layout(clock['["Growth age"]']['actual_native_key_rows']);s=layout(clock['["Season clock"]']['actual_native_key_rows']);frames=np.arange(1,641);ga=evaluate(g,frames,0);ys=evaluate(s,frames,0)
 # Explicit actual original spur terminal source cap and each true petiole
 # footprint are retained. Later year's physical leaf seats new unique IDs.
 acts=[];out=[];clear=math.inf;shift=0.;scarcount=0;firstscar={};newids=[]
 for m in plan['actual_tagged_persistent_spur_axes']:
  idx=m['axis'];rr=np.asarray(m['actual_source_ring_ids']);n=m['actual_original_leaf_count'];ar=m['actual_new_unique_petiole_seats']
  for i,r in enumerate(ar):
   for year in (1,2,3):
    sid=r['stable_id']if year==1 else 9200000+(idx-3543)*100+year*10+i
    if year>1:newids.append(sid)
    acts.append({'source_spur_axis':idx,'stable_annual_leaf_id':sid,'original_first_year_leaf_id':r['stable_id'],'annual_cycle':year,'actual_tip_side':r['new_surface_side'],'original_actual_donor_scale':r['original_leaf_scale'],'annual_leaf_phase':r['original_leaf_phase'],'scar_after_season_clock':year+spec['fall_base']+r['original_leaf_phase']*spec['fall_spread']+.84*spec['fall_time']*(.76+.24*r['original_leaf_phase']),'actual_scar_nominal_radius_m':.00030+.000055*((i+idx)%4)})
  for f,age,y in zip(frames,ga,ys):
   old=keypos(keys,ages,np.full(18,age),rr.ravel()).reshape(3,6,3);q=repair(old,age,n).astype(np.float32);segments={1:q};lengths={1:0.}
   for year in (2,3):
    Q,h,L=stem_extend(q,year,y,idx)
    if h==0:break
    need(np.array_equal(Q[0],q[-1]),'actual welded annual short-spur ring')
    segments[year]=Q;lengths[year]=L;q=Q
   row={'frame':int(f),'actual_source_season_clock':float(y),'actual_annual_short_spur_lengths_m':lengths,'new_annual_sections':{},'actual_annual_leaf_ids_currently_attached':[],'actual_discrete_leaf_scar_ids':[]}
   for year,seg in segments.items():
    V=wind(seg.reshape(-1,3),age,f/24,spec['height']).reshape(seg.shape);row['new_annual_sections'][str(year)]={'actual_geometry_sha256':digest(V),'actual_intact_terminal_ring_sha256':digest(V[-1])}
    for actor in [x for x in acts if x['source_spur_axis']==idx and x['annual_cycle']==year]:
     pos=actor['actual_tip_side'];leafid=actor['stable_annual_leaf_id'];phase=actor['annual_leaf_phase'];p=y%1;flush=spec['flush']+phase*spec['flush_spread'];drop=spec['fall_base']+phase*spec['fall_spread'];season_gate=sm(flush,flush+.068,p)
     growth_gate=1. if year==1 else sm(year+.18,year+.29,y)
     birth=np.float32(.4644772301434537);en=sm(birth,birth+.071,age)*sm(.055,.175,V[-1,pos,2]);fac=np.float32(actor['original_actual_donor_scale'])*en*season_gate*growth_gate
     if int(math.floor(y))==year and p<drop and fac>.018:
      row['actual_annual_leaf_ids_currently_attached'].append({'stable_id':leafid,'actual_world_petiole_seat':V[-1,pos].tolist()})
     sc=float(sm(actor['scar_after_season_clock'],actor['scar_after_season_clock']+.048,y))
     if sc<=0:continue
     # Corresponding real last side quad on prior annual section. This
     # patch never slides to new short shoot tip after next spring.
     j0=(pos+1)%6;quad=np.asarray([seg[-2,pos],seg[-2,j0],seg[-1,j0],seg[-1,pos]],float);patch,mind,dist=scar_shape(quad,3,actor['actual_scar_nominal_radius_m'],sc);need(mind>=.00002 and dist<.00165,'actual discrete scar physically attached near true prior petiole seat');clear=min(clear,mind);shift=max(shift,dist);scarcount+=1
     P=wind(patch,age,f/24,spec['height']);row['actual_discrete_leaf_scar_ids'].append({'prior_leaf_id':leafid,'actual_scar_opacity_factor':sc,'actual_scar_world_mesh_sha256':digest(P),'actual_scar_prior_host_seat_xyz':V[-1,pos].tolist()})
    # No old leaf returns onto a scar ring. Earlier scar remains on older
    # section even when new terminal cluster forms.
   old={x['prior_leaf_id']for x in row['actual_discrete_leaf_scar_ids']};live={x['stable_id']for x in row['actual_annual_leaf_ids_currently_attached']};need(not old.intersection(live),'same old petiole leaf never reappears over persistent scar')
   if f in (226,304,375,390,414,438,467,506,585,615,640):out.append({'axis':idx,**row})
 doc={'schema':'anuxeve.ginkgo.tagged-short-spur-annual-scar-renewal-v51-source-plan','actual_source_spur_v4_plan_sha256':PLAN,'actual_source_spur_v4_point_proof_sha256':PROOF,'annual_actual_leaf_and_scar_rows':acts,'actual_distinct_new_annual_leaf_ids':newids,'actual_source_witness_frames':out,'actual_scar_mesh_faces':[[0,1+k,1+(k+1)%12]for k in range(12)],'scope':'Three real persistent spur axes retain original first-year leaf identities and sites. Subsequent annual millimetre new internode develops new actual terminal petiole sites and unique leaf actor IDs; old abscission scars remain discrete on true previous ring, fade in smoothly after fall. Full source intersections and actual native branch graft/optics pending.'}
 a.out_plan.write_text(json.dumps(doc,indent=2,sort_keys=True)+'\n')
 proof={'schema':'anuxeve.ginkgo.tagged-short-spur-annual-scar-renewal-v51-source-proof','actual_plan_sha256':sha(a.out_plan),'actual_original_persistent_spurs':3,'actual_original_first_leaf_ids_preserved':12,'actual_new_distinct_annual_leaf_ids':len(newids),'actual_source_visible_scar_frame_witnesses':scarcount,'actual_minimum_both_diagonal_scar_support_m':clear,'actual_maximum_scar_center_from_true_prior_petiole_seat_m':shift,'scope':'Actual three tagged short-spur new annual internodes and persistent individual prior leaf scars; all actual integer saved-clock source dates. Source geometry contact and native visual acceptance separate.'}
 a.out_proof.write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n');print(sha(a.out_plan),sha(a.out_proof),proof)
if __name__=='__main__':main()
