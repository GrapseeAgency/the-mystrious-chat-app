"""Exact finite geometry first-unfolding source correction for actual
predicted local physical ray witnesses in the new coupled cambium.
No leaf enlargement, source clock change, weaker seating or native launch.
"""
import argparse,pathlib,json,math,hashlib,sys
D=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(D))
# Shared pure donor/mathutils compatibility and actual prior visible
# geometry source; importing invokes single-CPU/memory cap, no bpy/native.
import audit_actual_source_v24731_physical_leaves as a
from animation_plan import scale_rows
from apical_node_plan import sample_curve
from physical_apical_emergence_pitch_v246 import display_node as prior_display
def need(x,m):
 if not x:raise RuntimeError(m)
def exterior(n,d,f,pitch,depth):
 start=n['emergence_frame'];drop=n['abscission_frame'];i=n['id'];sc=sample_curve(scale_rows(n['attached_scale_rows']),f)
 if sc<=.05:return None
 fs=sorted({1,start,drop-1,drop,720,*range(start,drop,8)});wind=[]
 for x in fs:
  e=max(0.,min(1.,(x-start)/6,(drop-x)/8))if start<x<drop else 0.
  wind.append((x,(.014*e*math.sin(x*.11+i*1.7),.025*e*math.sin(x*.14+i*2.1),.012*e*math.cos(x*.10+i*.9))))
 dv=tuple(sample_curve([(x,q[j])for x,q in wind],f)for j in range(3));mx=max(math.cos(pitch)*v[0]+math.sin(pitch)*v[2]for v in d.v);rad=max(math.sqrt(sum(x*x for x in v))for v in d.v)
 return sc*(mx-rad*sum(abs(v)for v in dv))-max(depth)
def rows_with_opening(n,opening):
 start=n['emergence_frame'];out=[]
 for f,v in n['attached_pitch_rows']:
  if f in (1,start):v=opening
  elif f==start+3:v=max(v,opening)
  out.append((f,v))
 need(all(y[1]>=x[1]for x,y in zip(out,out[1:])), 'real early leaf opening may not close again')
 return out

def run(slug,proofpath,expected):
 need(a.sha(proofpath)==expected,'exact coupled real source support proof changed')
 d=json.loads(proofpath.read_text());need(d['species']==slug,'source species differs')
 failures=d['source_predicted_failures'];need(d['source_predicted_native_contact_fall_failure_count']==len(failures) and all(len(x)==5 and x[1]==0 and x[3]=='real_donor_exterior' for x in failures),'source physical issue is not limited to genuine initial individual opening: cannot substitute pose to hide physical insertion/fall problem')
 rows={n['id']:n for n in d['source_node_comparison_and_physics']}
 m=json.loads(a.mainpaths[slug].read_text())['active_nodes'];m={n['id']:prior_display(n,slug)for n in m};cfg,axes,sites=a.graph(slug);rho=slug.startswith('rho')
 outputs=[]
 for i in sorted({x[0]for x in failures}):
  node=m[i];failed=[x for x in failures if x[0]==i];start=node['emergence_frame']
  need(all(x[2]==start for x in failed),'pose specifically supported only for earliest emergence failure')
  donor=a.make_leaf_donor(cfg,rho,node,a.M);w=rows[i]['source_recalibrated_physical_witnesses']
  oldrows=node['attached_pitch_rows'];oldpitch=sample_curve(oldrows,start)
  before=[]
  for x in w:
   f=x['frame'];b=exterior(node,donor,f,sample_curve(oldrows,f),x['candidate_local_depths_m']);stored=x['conservative_physical_exterior_m']
   need(b is None and stored is None or b is not None and abs(b-stored)<1e-11,'exact original local finite leaf exterior proof differs');before.append((f,b))
  selected=None
  for k in range(101):
   opening=round(oldpitch+k*.005,4)
   if opening>-.265:break
   newrows=rows_with_opening(node,opening);after=[]
   for x in w:
    f=x['frame'];z=exterior(node,donor,f,sample_curve(newrows,f),x['candidate_local_depths_m']);after.append((f,z))
   if all(z is None or z>.0025 for f,z in after) and all(z>.00265 for f,z in after if f==start):
    selected=(opening,newrows,after);break
  need(selected is not None,('real first opening physical source cannot be corrected at same scale/clock',slug,i))
  opening,newrows,after=selected
  need(tuple(newrows[-1])==tuple(oldrows[-1])and tuple(newrows[-2])==tuple(oldrows[-2])and [f for f,z in oldrows]==[f for f,z in newrows],'actual mature pose or source opening time changed')
  outputs.append(dict(node_id=i,source_frame=start,original_initial_pitch_rad=oldpitch,new_initial_pitch_rad=opening,original_pose_rows=oldrows,new_pose_rows=newrows,actual_source_original_dimensions_unchanged=True,original_leaf_growth_clock_unchanged=True,original_actual_native_physical_insertion_requirement_unchanged=True,source_same_body_finite_donor_witnesses=[dict(frame=f,old_exterior_bound_m=b,new_exterior_bound_m=z)for (f,b),(q,z)in zip(before,after)]))
 return dict(species=slug,scope='Pure actual-source finite donor projection before future native; corrected genuine first unfolding angles only, not enlargement or new physical native proof.',source_physical_leaf_candidate_proof_sha256=expected,exact_original_physical_source_failure_count=len(failures),actual_predicted_corrected_first_opening_nodes=len(outputs),physical_insertion_gate_preserved=True,all_original_leaf_size_clock_unchanged=True,source_first_unfolding_corrections=outputs)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--species',required=True,choices=tuple(a.mainpaths));p.add_argument('--proof',required=True);p.add_argument('--proof-sha256',required=True);p.add_argument('--output',required=True);args=p.parse_args()
 out=pathlib.Path(args.output);need(not out.exists(),'fresh proof required');d=run(args.species,pathlib.Path(args.proof),args.proof_sha256)
 out.write_text(json.dumps(d,indent=2)+'\n');print(args.species,'actual pure earliest emergence correction',[(x['node_id'],x['new_initial_pitch_rad'])for x in d['source_first_unfolding_corrections']],a.sha(out),flush=True)
