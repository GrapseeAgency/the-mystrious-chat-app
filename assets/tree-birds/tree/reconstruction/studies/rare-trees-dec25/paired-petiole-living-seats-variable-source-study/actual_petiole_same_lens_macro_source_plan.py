"""Choose a genuinely corrected native old petiole local-root crossing pocket;
derive matched anatomical macro lens from actual existing source host/ring.
Same original donor before/after, no camera-driven pose, no native render.
"""
import sys,json,math,hashlib
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from actual_petiole_lifetime_frame_source import original_rows,actual_keys,rot,vector,sm,PINS,info,write
from actual_petiole_strict_local_centerline import wind,screen,local_axes,lines
P=Path(__file__).resolve().parent
def unit(x):return x/max(np.linalg.norm(x),1e-15)
def run(k):
 src,idx,ring,pr,nx,meta,dense,off,flat,roles,spec,allby,original=original_rows(k);keys,kp=actual_keys(k)
 from botanical_geometry import lamina
 gate=P/f"{k}-Final-Actual-Petiole-Whole-Wood-Source-Gate.json";j=json.loads(gate.read_bytes());rows={}
 for v in range(4):
  p=P/f"{k}-Final-Native-Cohort-{v}-Living-Seated-Rest-Angles.json";assert info(p)==j["accepted_exact_new_native_actor_rest_fields"][p.name]
  for q in json.loads(p.read_bytes()):rows[q[0]]=q
 good=np.asarray([i for i,q in enumerate(src)if q["index"]in rows],np.int32);src=[src[i]for i in good];idx=idx[good];ring=ring[good];pr=pr[good];nx=nx[good]
 old=np.asarray([rows[q["index"]][1]for q in src],np.float32);new=np.asarray([rows[q["index"]][2]for q in src],np.float32);frame=506;t=frame/24.;x=wind(keys[19],1.,t,spec["height"]);local=local_axes(meta,dense,off,flat,set(q["branch"]for q in src));hits,act=screen(k,src,idx,old,x,1.,t,local);newh,_=screen(k,src,idx,new,x,1.,t,local)
 oldp,_=lines(k,src,idx,old,x,1.,t);newp,_=lines(k,src,idx,new,x,1.,t)
 tree=cKDTree(x[np.asarray([q["host"]for q in allby.values()if q["spur"]!=-1],np.int32)])
 choices=[]
 for i in np.flatnonzero(hits&act&~newh):
  h=x[idx[i]];rad=float(np.linalg.norm(h-x[ring[i][ring[i]>=0]].mean(0)))
  if not (.27*spec["height"]<h[2]<.76*spec["height"] and rad>=.0015):continue
  nb=len(tree.query_ball_point(h,.20,workers=1))
  if not 2<=nb<=40:continue
  axis=meta["axes"][src[i]["branch"]];quality=(min(rad,.012)*1000+1.2*min(1.,-rows[src[i]["index"]][3])+.35*min(1.,np.linalg.norm(h[:2])/3))-(.07*abs(nb-10))
  choices.append((quality,int(src[i]["index"]),i,rad,nb))
 assert choices
 _,_,i,rad,nb=max(choices);q=src[i];host=x[idx[i]];r=x[ring[i][ring[i]>=0]];center=r.mean(0);n=unit(host-center);a=x[pr[i][pr[i]>=0]].mean(0);b=x[nx[i][nx[i]>=0]].mean(0);tangent=unit(b-a)
 do=unit(oldp[i,1]-host);dn=unit(newp[i,1]-host)
 view=np.cross(n,dn)
 if np.linalg.norm(view)<.10:view=np.cross(tangent,n)
 view=unit(view);view=unit(.54*n+.84*view+np.array([0.,0.,.12]))
 # Same source callback takes actual evaluated native host, and applies
 # fixed relative lens/target. Fit actual full real donor extents before and
 # after without cropping or posing for the macro.
 target=host+.036*(do+dn)+.008*tangent
 V,F,M=lamina(k,q["variant"]);V=np.asarray(V,float);ph=q["phase"];theta=t*(5.75 if k=="ginkgo"else 4.25)+ph*12;aw=.26 if k=="ginkgo"else .20
 phaseoff=np.array([aw*math.sin(theta),aw*.66*math.sin(theta+.87),0.]);fac=q["scale"]*float(sm((1.-q["age"])/.071))*float(sm((host[2]-.055)/.120))
 beforeV=V@rot((old[i]+phaseoff)[None,:])[0].T*fac+host
 afterV=V@rot((new[i]+phaseoff)[None,:])[0].T*fac+host
 w=640;h=512;lens=62.
 localwood=np.concatenate((r,x[pr[i][pr[i]>=0]],x[nx[i][nx[i]>=0]]))
 # Adjacent physical local wood extent from same real host 18cm radius.
 localwood=localwood[np.linalg.norm(localwood-host,axis=1)<.18]
 probes=np.concatenate((beforeV,afterV,localwood))
 def projection(dist):
  eye=target+dist*view;f=unit(target-eye);u=unit(np.cross(f,[0.,0.,1.]));v=np.cross(u,f);p=probes-eye;dep=p@f
  uv=np.column_stack((.5+(p@u)/(dep*(24/lens)*w/h),.5+(p@v)/(dep*(24/lens))))
  return uv,eye
 dist=.48 if k=="ginkgo"else .72
 while True:
  uv,eye=projection(dist)
  if np.all((uv>=.09)&(uv<=.91)):break
  dist*=1.075;assert dist<=1.4
 plan={"schema":"anuxeve.rare-tree.exact-original-corrected-petiole-same-lens-macro-source-plan.v1","species":k,"source_r5_master_sha256":PINS[k]["encoded_sha"],"source_accepted_whole_proof":info(gate),"actual_exact_adult_key_sha256":kp["actual_exact_key_sha256s"][-1],"frame":frame,"original_source_wind_seconds":frame/24.,"original_stable_leaf_id":q["index"],"actual_original_host":q["host"],"actual_original_axis":q["branch"],"actual_native_leaf_variant":q["variant"],"actual_original_source_old_rest_angles":rows[q["index"]][1],"actual_corrected_source_rest_angles":rows[q["index"]][2],"actual_old_local_native_source_centerline_crossing_at_this_date":True,"corrected_same_source_local_centerline_clear":True,"actual_source_host_m":host.tolist(),"actual_original_source_radius_m":rad,"actual_neighbor_real_leaf_rows_20cm":nb,"actual_source_ring_outward":n.tolist(),"actual_source_ring_tangent":tangent.tolist(),"original_same_rooted_source_lens":{"lens_mm":lens,"sensor_height_mm":24.,"resolution":[w,h],"aim_offset_from_same_actual_native_host":(target-host).tolist(),"eye_offset_from_same_actual_native_host":(eye-host).tolist(),"distance_m":dist,"min_projected_source_before_after_margin":float(np.min(np.minimum(uv,1-uv))),"camera_dof":False},"scope":"True selected original actual native branch vertex whose old centerline intersects original owner source at f506 source motion. Same original full physical old/new native donor extent and local woody source ring within same fitted lens. Native evaluated host and actual before/after visual are still required."}
 p=P/f"{k}-Actual-Physically-Seated-Petiole-Macro-Plan.json";write(p,plan);print(k,q["index"],q["branch"],q["host"],rad,nb,dist,info(p),flush=True)
if __name__=="__main__":run(sys.argv[1])
