"""Compact exact first-autumn application plan; no Blender invocation."""
import argparse, json, hashlib, math
from pathlib import Path
import numpy as np
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def arrsha(a): return hashlib.sha256(a.tobytes()).hexdigest()
def require(ok,msg):
 if not ok: raise RuntimeError(msg)
def smooth(t): return t*t*(3.-2.*t)
def route(f,origin,ground):
 # C1-continuous horizontal freeze at f=.78; positive, C1-continuous
 # vertical final approach. Late proof exact XY/orientation/full scale.
 u=min(max(f/.78,0.),1.);v=min(max((f-.78)/.22,0.),1.)
 h=max(.06,min(.42,float(origin[2]-ground[2])*.20))
 if f<=.78:
  q=smooth(u);z=origin[2]*(1.-q)+(ground[2]+h)*q
  return np.array([*(origin[:2]*(1.-q)+ground[:2]*q),z])
 return np.array([*ground[:2],ground[2]+h*(1.-smooth(v))])
def main():
 p=argparse.ArgumentParser()
 for n in ('plans','clock','rows','stage','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args()
 proof=a.plans/'First-Autumn-Late-Vertical-Approach-Proof.json'
 require(sha(proof)=='e8153799e696a33d791b1913f751ce1be6a3a0ddbf98944acfa41452f2db3a9e','exact V3 proof')
 require(sha(a.clock)=='16ad06a22e877daec7e5b749456211c4e1430c54a2577a08490fe742d2cb686e','exact clock')
 doc=json.loads(proof.read_text());clock=json.loads(a.clock.read_text());L,_=json.loads(a.rows.read_text())
 # Exact proven input authored source and spec constants.
 import sys
 sys.path.insert(0,str(a.stage));from botanical_presets import SPEC
 spec=SPEC['sweetgum']; output={'source_master_sha256':doc['actual_native_master_sha256'],'source_clock_sha256':sha(a.clock),'source_late_proof_sha256':sha(proof),'spec':{k:spec[k]for k in ('fall_base','fall_spread','fall_time')},'actors':[]}
 total=0;maximum_native_f32_route_endpoint_error=0.;minimum_late_vertical_height=1e9;minimum_phase_margin=1e9
 for q in doc['actor_plans']:
  f=a.plans/q['name']; require(sha(f)==q['sha256'],'exact actor plan')
  j=json.loads(f.read_text());i=j['variant'];nursery=j['mode']=='nursery';src=[r for r in L if r['variant']==i and (r['spur']==-1)==nursery]
  expected=clock['actual_exact_native_leaf_actors'][j['actual_original_actor_name']]
  require(len(src)==j['actual_actor_source_row_count']==expected['actual_rows'],'exact actor rows')
  require(arrsha(np.array([r['index']for r in src],np.int32))==j['actual_original_actor_ids_sha256'],'exact actor ids')
  require(arrsha(np.array([r['host']for r in src],np.int32))==j['actual_original_actor_host_sha256'],'exact actor hosts')
  actor={'name':j['actual_original_actor_name'],'variant':i,'mode':j['mode'],'source_fields':expected['actual_original_source_field_sha256s'],'source_row_count':len(src),'rows':[]}
  for x in j['actual_first_autumn_planned_rows']:
   k=x['actual_native_actor_row'];r=src[k];require(r['index']==x['stable_id'] and r['host']==x['original_host'],'exact indexed actor row')
   phase=float(np.float32(r['phase']));origin=np.array(x['source_frozen_release_origin_m'],np.float32).astype(float);ground=np.array(x['source_new_f32_ground_m'],np.float32).astype(float)
   theta=x['actual_saved_clock_release_frame']/24.*4.25+phase*12.;a0=np.asarray([np.float32(r['tilt'])+.20*math.sin(theta),np.float32(r['roll'])+.132*math.sin(theta+.87),np.float32(r['spin'])],np.float32)
   a1=np.asarray([.14*math.sin(phase),.12*math.sin(phase*13.),math.tau*phase],np.float32)
   d=spec['fall_base']+phase*spec['fall_spread'];dt=spec['fall_time']*(.76+.24*phase)
   require(x['source_frozen_release_scale']>.018 and d+dt<1. and x['actual_late_approach_and_persistence_root_clearance_m']>0,'proven eligible route')
   # Source-only floating point endpoints and finite sampled actual late floor.
   require(np.array_equal(route(0,origin,ground),origin) and np.array_equal(route(1,origin,ground),ground),'exact route endpoints')
   for t in np.linspace(.78,1,33):
    v=route(float(t),origin,ground)
    require(np.array_equal(v[:2],ground[:2]) and v[2]>=ground[2],'late route vertical fixed XY')
    minimum_late_vertical_height=min(minimum_late_vertical_height,float(v[2]-ground[2]))
   minimum_phase_margin=min(minimum_phase_margin,1.-d-dt)
   actor['rows'].append({'row':k,'stable_id':x['stable_id'],'host':x['original_host'],'phase':phase,'release':d,'duration':dt,'origin':origin.tolist(),'ground':ground.tolist(),'release_euler':a0.astype(float).tolist(),'settled_euler':a1.astype(float).tolist(),'scale':x['source_frozen_release_scale']})
  total+=len(actor['rows']);output['actors'].append(actor)
 require(total==478 and len(output['actors'])==8,'exact proven total')
 output['source_validation']={'exact_rows':total,'late_fixed_xy':True,'late_height_nonnegative':True,'minimum_late_height_m':minimum_late_vertical_height,'minimum_season_margin_before_year_rollover':minimum_phase_margin,'scope':'Pure plans and late endpoint geometry only; early route contact/actual native GN/optics not proven.'}
 require(not a.out.exists(),'fresh output');a.out.write_text(json.dumps(output,sort_keys=True,separators=(',',':'))+'\n');print(sha(a.out),total)
if __name__=='__main__':main()
