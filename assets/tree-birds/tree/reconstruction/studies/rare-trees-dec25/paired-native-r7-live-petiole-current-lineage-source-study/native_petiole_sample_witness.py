"""Independent actual original stock frame leaf-transform sample, no extra
scene frame or render. Native existing f506 mature attached corrected
pose and any original visible f585 late-flight return source occurrences
matched by exact original point/scale/rotation. All original stock counts
and 11 life dates remain checked; not a blanket native collision proof."""
import hashlib,math
import numpy as np
from mathutils import Euler
from live_seated_petiole_handoff import HANDOFF
def need(v,m):
 if not bool(v):raise RuntimeError(m)
def sm(x,l,h):
 z=np.clip((x-l)/(h-l),0.,1.);return z*z*(3.-2.*z)
def sample(s,dep,vs,frame,spec,targets,attr):
 out={};epoch=float(s["Season clock"]);p=epoch%1.;age=float(s["Growth age"]);k=spec["kind"];wood=s.objects["Original seed topology | anatomical rings and rooted flares"]
 need(np.max(np.abs(np.asarray(wood.matrix_world,float)-np.eye(4)))<1e-7,"actual original native wood source matrix identity and exact original donor source world seats")
 for v,name,rows,old,new,records in targets:
  ob=s.objects[f"Leaf and falling cohort {v}"];m=ob.data;sid=attr(m,"stable_organ_id","INT");hi=attr(m,"original_host","INT");ph=attr(m,"leaf_phase","FLOAT").astype(float);sz=attr(m,"leaf_scale","FLOAT").astype(float);birth=attr(m,"born_age","FLOAT").astype(float);ground=attr(m,"ground_seat","FLOAT_VECTOR").astype(float);host=vs[hi]
  drop=spec["fall_base"]+ph*spec["fall_spread"];dt=spec["fall_time"]*(.76+.24*ph);ff=np.clip((p-drop)/dt,0.,1.);en=sm(age,birth,birth+.071)*sm(host[:,2],.055,.175);leaf=sm(p,spec["flush"]+ph*spec["flush_spread"],spec["flush"]+ph*spec["flush_spread"]+.068);sc=sz*en*leaf*(1.-sm(ff,.84,1.));sel=np.isin(sid,np.asarray([r[0]for r in records],np.int32));sel &= sc>.019
  if frame==506:sel &= ff<1e-6
  else:sel &= ff>HANDOFF+.002
  eligible=np.flatnonzero(sel)
  if frame==506:need(len(eligible)>=3,"actual mature visible physically corrected original source actor rows")
  pick=eligible[np.linspace(0,len(eligible)-1,min(3,len(eligible)),dtype=int)]if len(eligible)else np.empty(0,np.int32)
  oldr=old.astype(float);newr=new.astype(float);angle=newr if frame==506 else oldr
  theta=(frame/24.)*(5.75 if k=="ginkgo"else 4.25)+ph*12.;aw=.26 if k=="ginkgo"else .20
  r=angle+np.column_stack((aw*np.sin(theta)+5.9*ff,aw*.66*np.sin(theta+.87)+7.1*ff,5.7*ff))
  q=ff**1.62;crest=np.sin(math.pi*ff)*np.sin(ff*10.3+ph*14.3);pos=host+(ground-host)*q[:,None]+np.column_stack((.56*crest,.31*crest,np.zeros(len(ff))))
  rr={int(i):{"stable_organ_id":int(sid[i]),"expected_position":pos[i],"expected_scale":sc[i],"expected_rotation_matrix":Euler(tuple(r[i]),"XYZ").to_matrix(),"matches":[]}for i in pick}
  out[ob.name]={"actual_actor_original_eligible_source_rows":len(eligible),"sample":rr}
 for inst in dep.object_instances:
  if not inst.is_instance or inst.parent is None:continue
  name=inst.parent.original.name
  if name not in out or not out[name]["sample"]:continue
  mx=inst.matrix_world;v=np.asarray(mx.translation,float);sc=np.asarray(mx.to_scale(),float)
  for q in out[name]["sample"].values():
   dist=float(np.linalg.norm(v-q["expected_position"]));se=float(np.max(np.abs(sc-q["expected_scale"])))
   if dist>.0007 or se>.001:continue
   ro=mx.to_3x3().normalized();ref=q["expected_rotation_matrix"];err=max(abs(ro[a][b]-ref[a][b])for a in range(3)for b in range(3))
   if err<.006:q["matches"].append([dist,se,err])
 result={}
 for name,x in out.items():
  rows=[]
  for q in x["sample"].values():
   need(len(q["matches"])==1,"actual native original sampled leaf occurrence unique correct physical pose, not assumed")
   v=q["matches"][0];rows.append({"actual_original_stable_id":q["stable_organ_id"],"actual_native_position_error_m":v[0],"actual_native_scale_error":v[1],"actual_native_rotation_matrix_max_error":v[2]})
  result[name]={"actual_original_eligible_source_rows":x["actual_actor_original_eligible_source_rows"],"actual_native_samples":rows}
 return {"frame":frame,"scope":"Actual sampled original attached corrected orientation at mature native source date"if frame==506 else"Actual eligible visible late-fall original rotation samples after exact handoff, zero eligible explicitly retained","actual_native_actor_witnesses":result}
def stock_with_samples(script,scriptsha,s,kind,nv,spec,targets,attr):
 body=script.read_bytes();need(hashlib.sha256(body).hexdigest()==scriptsha,"exact existing previous biological native stock source")
 txt=body.decode();needle='mt=np.array(e.matrix_world,dtype=np.float64);vs=xyz@mt[:3,:3].T+mt[:3,3]';need(txt.count(needle)==1,"exact existing actual native evaluated world wood source stock anchor")
 txt=txt.replace(needle,needle+'\n   if f in (506,585): PETIOLE_SAMPLE(s,d,vs,f)')
 result=[]
 def do(scene,dep,vs,f):result.append(sample(scene,dep,vs,f,spec,targets,attr))
 env={"__file__":str(script),"__name__":"exact_existing_native_life_stock_with_paired_pose_sample","PETIOLE_SAMPLE":do};exec(compile(txt,script.name,"exec"),env);frames,anatomy=env["check"](s,kind,nv);need([x["frame"]for x in result]==[506,585],"actual original native dates reused without extra frame");return frames,anatomy,result
