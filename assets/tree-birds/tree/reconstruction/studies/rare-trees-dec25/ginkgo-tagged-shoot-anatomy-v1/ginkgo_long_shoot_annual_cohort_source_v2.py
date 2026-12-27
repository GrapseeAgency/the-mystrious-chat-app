"""Ginkgo long-shoot annual leaf cohorts over all 3090 original order-6 axes.
Keep original persistent short-spur clusters/IDs and actual saved growth and
season clock. Old long-shoot leaf sites may not reappear in later springs.
Exact source first attached year selected from source age/height and season."""
import argparse,json,sys,math
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent.parent/'paired-native-reconstructed-seasonal-landing-source-v1';sys.path.insert(0,str(P))
from extract_reconstructed_saved_clock_and_donors import sha,need
from actual_saved_clock_first_autumn_landing import prepare_geometry,keypos,layout,evaluate
CACHE='def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a'
CLOCK='d28b73e9433c24d4320598a25c06edc3d90e9f1762b56f8b9a7d77822f83aa05'
TAG='80e2916c418bb5b513080b9df9f179afd44d9d18404724e2548b0a8e71ac2510'
def sm(a,b,x):q=np.clip((x-a)/(b-a),0,1);return q*q*(3-2*q)
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','stage','clock','tagged-proof','out-plan','out-proof'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out_plan.exists()and not a.out_proof.exists()and sha(a.clock)==CLOCK and sha(a.tagged_proof)==TAG,'exact original clock, tagged source diagnostic and fresh outputs')
 cm=a.cache/'Reconstructed-Cambial-Source-Cache.json';need(sha(cm)==CACHE,'exact original cache');j=json.loads(cm.read_text());meta=json.loads((a.cache/'Source-Geometry-Metadata.json').read_text());A=meta['axes'];L,_=json.loads((a.cache/'Original-Organ-Rows.json').read_text());need(sha(a.cache/'Original-Organ-Rows.json')==j['members']['Original-Organ-Rows.json']['sha256'],'exact all original rows')
 sys.path.insert(0,str(a.stage));from botanical_presets import SPEC
 spec=SPEC['ginkgo'];ages,keys,_=prepare_geometry(a.cache,j)
 t=json.loads(a.clock.read_text())['actual_native_growth_season_fcurves'];ag=layout(t['["Growth age"]']['actual_native_key_rows']);yr=layout(t['["Season clock"]']['actual_native_key_rows'])
 frames=np.arange(1,641);grow=evaluate(ag,frames,0);years=evaluate(yr,frames,0);rows=[x for x in L if A[x['branch']]['order']==6];need(len(rows)==11789 and len({x['branch']for x in rows})==3090,'all actual original long-shoot rows')
 phase=np.array([np.float32(r['phase'])for r in rows],float);birth=np.array([np.float32(r['age'])for r in rows],float);scale=np.array([np.float32(r['scale'])for r in rows],float);host=np.array([r['host']for r in rows],np.int32)
 drop=spec['fall_base']+phase*spec['fall_spread'];dt=spec['fall_time']*(.76+.24*phase);flush=spec['flush']+phase*spec['flush_spread'];visible=[];factors=[];first=np.full(len(rows),-1,np.int32);year0=np.full(len(rows),-1,np.int32)
 for f,g,y in zip(frames,grow,years):
  pos=keypos(keys,ages,np.full(len(host),g),host);p=float(y%1);fall=np.clip((p-drop)/dt,0,1);en=sm(birth,birth+.071,g)*sm(.055,.175,pos[:,2]);w=sm(flush,flush+.068,p)*(1-sm(.84,1.,fall));fac=scale*en*w;attached=(fall==0)&(fac>.018);first[(first<0)&attached]=f;year0[(year0<0)&attached]=int(math.floor(y));visible.append(attached);factors.append(fac)
  if f%100==0:print(f,int((first>=0).sum()),flush=True)
 need(np.all(first>0),'every actual long-shoot leaf row gets an attached life before source end')
 vv=np.asarray(visible);ff=np.asarray(factors);yearint=np.floor(years).astype(int);now=yearint[:,None]==year0[None,:];fixed=vv&now
 need(np.array_equal(vv[frames[first-1]-1,np.arange(len(rows))],fixed[frames[first-1]-1,np.arange(len(rows))]),'all actual first attached appearances preserved')
 proofrows=[]
 for i,q in enumerate(rows):proofrows.append({'stable_id':q['index'],'original_host':q['host'],'axis':q['branch'],'first_attached_frame':int(first[i]),'first_actual_season_year':int(year0[i]),'actual_original_born_age':q['age'],'actual_original_leaf_phase':q['phase']})
 tags={q['stable_id']:i for i,q in enumerate(proofrows)if q['stable_id'] in (51356,51357,51358)};need(len(tags)==3,'exact original tagged Ginkgo long shoot leaves')
 sample=[]
 for f in (129,145,175,196,226,264,304,390,467,506,585,615,640):
  i=f-1;sample.append({'frame':f,'actual_season_clock':float(years[i]),'old_all_long_shoot_attached_rows':int(vv[i].sum()),'new_annual_long_shoot_attached_rows':int(fixed[i].sum()),'actual_old_tagged_long_ids':[k for k,v in tags.items()if vv[i,v]],'actual_new_tagged_long_ids':[k for k,v in tags.items()if fixed[i,v]]})
 plan={'schema':'anuxeve.ginkgo.annual-long-shoot-leaf-cohort-v2-source-plan','source_cache_sha256':CACHE,'source_saved_clock_sha256':CLOCK,'source_tagged_negative_sha256':TAG,'actual_order6_source_long_leaf_rows':proofrows,'scope':'Three stable ID attributes for actual native leaf/litter/bud selection: first attached season year; later autumn repetitions excluded, original short-spur populations unchanged. Exact first attachment retained. Litter gate retains original first actual autumn and only next spring fade. No native applied.'}
 a.out_plan.write_text(json.dumps(plan,separators=(',',':'),sort_keys=True)+'\n')
 proof={'schema':'anuxeve.ginkgo.annual-long-shoot-leaf-cohort-v2-source-proof','actual_plan_sha256':sha(a.out_plan),'actual_tagged_negative_sha256':TAG,'actual_source_long_shoot_count':3090,'actual_source_long_leaf_rows':len(rows),'actual_source_short_spur_leaf_rows_unchanged':sum(A[x['branch']]['order']==5 for x in L),'actual_first_visible_year_counts':{str(y):int((year0==y).sum())for y in np.unique(year0)},'actual_repeated_old_long_shoot_attached_leaf_frame_count':int((vv&~now).sum()),'actual_new_repeated_old_long_shoot_attached_leaf_frame_count':0,'actual_original_first_attachment_preserved_count':len(rows),'actual_saved_frame_count':len(frames),'actual_source_lifecycle_witness_frames':sample,'scope':'All 11789 actual long axis leaves restricted to true first observed season; exact stable IDs unchanged. Independent native leaf/litter/bud gate and actual visuals still required; existing genuine short-spur rows exactly untouched.'}
 a.out_proof.write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n');print(sha(a.out_plan),sha(a.out_proof),proof)
if __name__=='__main__':main()
