"""Actual original nursery leaf birth bug: stock GN nursery overrides
born_age/host-height gate with senescence only. Correct real phyllotactic
birth/height and gradual leaf growth, preserving exact fall release IDs,
host stations and scale. Optional Ginkgo proven outward yaw prior to
abscission. Actual raw native clock/geometry source; no native launch.
"""
import argparse,json,math,sys
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent.parent/'paired-native-reconstructed-seasonal-landing-source-v1';sys.path.insert(0,str(P))
from extract_reconstructed_saved_clock_and_donors import need,sha
from actual_saved_clock_first_autumn_landing import prepare_geometry,keypos,wind,rotation,layout,evaluate,grade
def sm(a,b,x):u=np.clip((x-a)/(b-a),0,1);return u*u*(3-2*u)
CACHES={'ginkgo':'def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a','sweetgum':'6fd14674c54216f47101f4df4838010f16abbfa81db5b733e71275784d241ceb'}
def main():
 p=argparse.ArgumentParser();p.add_argument('--species',choices=('ginkgo','sweetgum'),required=True)
 for n in ('cache','stage','clock','out'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--ginkgo-outward-plan',type=Path)
 a=p.parse_args();need(not a.out.exists(),'fresh ordinary source proof');cm=a.cache/'Reconstructed-Cambial-Source-Cache.json';need(sha(cm)==CACHES[a.species],'exact original source cache');j=json.loads(cm.read_text());clock=json.loads(a.clock.read_text());need(clock['actual_native_source_cache_sha256']==CACHES[a.species],'actual saved native source clock/cache lineage')
 genes=a.cache/'Original-Organ-Rows.json';need(sha(genes)==j['members'][genes.name]['sha256'],'exact actual original organ rows');L,R=json.loads(genes.read_text());nur=[r for r in L if r['spur']==-1];need(len(nur)==10,'exact all original nursery leaf actors')
 sys.path.insert(0,str(a.stage));from botanical_geometry import lamina
 from botanical_presets import SPEC
 spec=SPEC[a.species];ages,keys,_=prepare_geometry(a.cache,j);curves=clock['actual_native_growth_season_fcurves'];g=layout(curves['["Growth age"]']['actual_native_key_rows']);s=layout(curves['["Season clock"]']['actual_native_key_rows'])
 gplan={}
 if a.ginkgo_outward_plan:
  need(a.species=='ginkgo'and sha(a.ginkgo_outward_plan)=='f2c6294202cd1c6baccd1fe3f6a1db1327b00dace17cd77de8e76a28b11e5340','actual exact corrected nursery release yaw source');q=json.loads(a.ginkgo_outward_plan.read_text());gplan={r['stable_id']:r for actor in q['actors']if actor['mode']=='nursery'for r in actor['rows']}
 rows=[];held=[];timeline={}
 for r in nur:
  variant=r['variant'];V,F,M=(lamina(a.species,variant,True)if a.species=='sweetgum'else lamina(a.species,variant));V=np.asarray(V,np.float32).astype(float)
  phase=float(np.float32(r['phase']));sz=float(np.float32(r['scale']));birth=float(np.float32(r['age']));tilt=float(np.float32(r['tilt']));roll=float(np.float32(r['roll']));spin=float(np.float32(r['spin']));release=spec['fall_base']+phase*spec['fall_spread'];rf=float(evaluate(s,np.asarray([release]),1)[0]);frames=np.r_[np.arange(1,math.floor(rf)+1),rf];ag=evaluate(g,frames,0);yr=evaluate(s,frames,0);host=np.full(len(frames),r['host'],np.int32)
  raw=keypos(keys,ages,ag,host);seats=np.asarray([wind(raw[i:i+1],ag[i],frames[i]/24.,spec['height'])[0]for i in range(len(frames))]);budtime=spec['flush']+phase*spec['flush_spread'];leaf=sm(budtime,budtime+.068,yr);old=sz*(1-sm(.30,.50,ag))*leaf
  # Genuine branch/leaf birth age and actual physical above-grade seat;
  # leaf blade expands smoothly rather than full donor on collapsed seed.
  gate=sm(birth,birth+.052,ag)*sm(.035,.09,seats[:,2]);new=old*gate
  original_prebirth=int(np.count_nonzero((old>.018)&(ag<birth)));new_prebirth=int(np.count_nonzero((new>.018)&(ag<birth)));need(new_prebirth==0,'actual no born-age violation')
  delta_yaw=(gplan[r['index']]['release_euler'][2]-spin)if r['index']in gplan else 0.;yaw=spin+delta_yaw*sm(birth,birth+.052,ag)
  oldlow=[];newlow=[]
  for f,a0,y0,seat,s0,s1,z0 in zip(frames,ag,yr,seats,old,new,yaw):
   theta=f/24.*(5.75 if a.species=='ginkgo'else 4.25)+phase*12.;aw=.26 if a.species=='ginkgo'else .20;rx=tilt+aw*math.sin(theta);ry=roll+aw*.66*math.sin(theta+.87)
   if s0>.018:
    d=(V@rotation(rx,ry,spin).T)*s0+seat;oldlow.append(float(np.min(d[:,2]-grade(d[:,0],d[:,1]))))
   if s1>.018:
    d=(V@rotation(rx,ry,z0).T)*s1+seat;newlow.append(float(np.min(d[:,2]-grade(d[:,0],d[:,1]))))
  for frame,s0,s1 in zip(frames[:-1],old[:-1],new[:-1]):
   fi=int(frame)
   if fi in (1,8,16,24,32,40,48,56,64,72,82,96,111,128,150,175,200):
    rec=timeline.setdefault(fi,{'actual_old':[],'actual_new':[]})
    if s0>.018:rec['actual_old'].append({'variant':variant,'stable_id':r['index'],'scale':float(s0)})
    if s1>.018:rec['actual_new'].append({'variant':variant,'stable_id':r['index'],'scale':float(s1)})
  same=abs(float(old[-1]-new[-1]))<2e-6
  if not same or not newlow or min(newlow)<-.001:held.append({'id':r['index'],'release_scale_preserved':same,'actual_corrected_min_donor_vertex_grade_m':min(newlow)if newlow else None})
  rows.append({'stable_id':r['index'],'actual_original_host':r['host'],'actual_original_birth_age':birth,'actual_original_release_frame':rf,'actual_release_growth_age':float(ag[-1]),'actual_old_seed_frame_scale':float(old[0]),'actual_new_seed_frame_scale':float(new[0]),'actual_old_prebirth_visible_integer_frames':original_prebirth,'actual_new_prebirth_visible_integer_frames':new_prebirth,'actual_old_visible_integer_frames':int(np.count_nonzero(old>.018)),'actual_new_visible_integer_frames':int(np.count_nonzero(new>.018)),'actual_old_min_visible_donor_vertex_grade_m':min(oldlow)if oldlow else None,'actual_new_min_visible_donor_vertex_grade_m':min(newlow)if newlow else None,'actual_original_release_scale':float(old[-1]),'actual_new_release_scale':float(new[-1]),'actual_outward_yaw_delta_rad':delta_yaw,'actual_new_release_yaw_rad':float(yaw[-1]),'actual_visible_source_frames':len(frames)})
 proof={'schema':'anuxeve.paired.actual-nursery-birth-and-unfolding-source-v11','species':a.species,'actual_original_native_clock_receipt_sha256':sha(a.clock),'actual_original_source_cache_sha256':CACHES[a.species],'actual_original_nursery_rows':len(rows),'actual_old_before_birth_visible_leaf_frames':sum(q['actual_old_prebirth_visible_integer_frames']for q in rows),'actual_new_before_birth_visible_leaf_frames':sum(q['actual_new_prebirth_visible_integer_frames']for q in rows),'actual_original_release_scale_preserved_all':all(abs(q['actual_original_release_scale']-q['actual_new_release_scale'])<2e-6 for q in rows),'actual_birth_growth_span':.052,'actual_above_grade_height_gate_m':[.035,.09],'actual_ginkgo_outward_release_plan_sha256':sha(a.ginkgo_outward_plan)if a.ginkgo_outward_plan else None,'rows':rows,'actual_nursery_selected_frame_instance_scale_source':timeline,'held_source_rows':held,'scope':'Actual original saved native GN source nursery initial pose bug (birth/seat height overwritten by senescence), corrected smooth birth/height gate, original fall scale/host/IDs retained. Ginkgo source outward yaw blend through actual leaf emergence. Actual donor vertex-vs-analytic grade samples only; true triangle/solid wood continuous/native/optics separate.'}
 a.out.write_text(json.dumps(proof,indent=2,sort_keys=True)+'\n');print(sha(a.out),proof['actual_old_before_birth_visible_leaf_frames'],proof['actual_new_before_birth_visible_leaf_frames'],len(held));need(not held,'actual source juvenile nursery growth hold')
if __name__=='__main__':main()
