"""Read actual R5 native root/stock, recompute exact R6 actual candidate key,
project every original visible root/trunk sample through actual R5 native
same lens and crop. No native launch, no new image or art acceptance."""
import sys,json,hashlib
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;B=P.parent;R=B/"paired-r6-real-rounded-root-grade-source-study";sys.path[:0]=[str(R),str(B/"paired-petiole-living-seats-variable-source-study")]
from actual_petiole_lifetime_frame_source import PINS,read_inputs
from selective_native_key_read import extract_keys
def unit(x):return x/np.linalg.norm(x)
def main(k):
 c=PINS[k];_,_,meta,dense,off,flat,roles,hosts,spec=read_inputs(B,k)
 from grounded_root_relief import source_arrays,grade
 from r6_living_side_root_body_v2 import reshape
 from r6_actual_basal_cambial_mantle import real_layout,mantle
 roots,rids,trunk,_=source_arrays(meta,dense,off,flat)
 p=B/(c["d"]+"-native-author-first")/(c["stem"]+".blend");r=B/(c["d"]+"-native-reopen-exact-scene-id-first")/"Native-Lifecycle-Readback.json";keys,w=extract_keys(p,r,c,[19]);old=keys[19];root,_=reshape(old,roots,meta,1.,k);prot,near=real_layout(trunk,rids,hosts,off,flat);new,relief=mantle(old,root,trunk,prot,near,1.,k)
 gp=R/f"{k}-R6-Actual-Side-Root-Mantle-All-Age-Stock-Proof.json";d=json.loads(gp.read_bytes());assert not d["failures"] and hashlib.sha256(new.tobytes()).hexdigest()==d["actual_adult_key_sha256"]
 name="ginkgo_cambial_close_review_plan_v51.json"if k=="ginkgo"else"cambial_close_review_plan_v2.json";cfg=json.loads((B/"paired-r5-rounded-root-matched-optical-source"/name).read_bytes())["species"][k];shot=cfg["shots"]["adult-root-front"];op=B/("ginkgo-v52r5-native-root-crop-f0506-first"if k=="ginkgo"else"sweetgum-v41r5-native-root-front-f0506-first")/"Native-Cambial-Review-Receipt.json";pr=json.loads(op.read_bytes());assert pr["source_sha256"]==c["encoded_sha"] and pr["source_unchanged"]
 eye=np.array(pr["camera"]["location"]);target=np.array(shot["target"]);f=unit(target-eye);u=unit(np.cross(f,[0.,0.,1.]));v=unit(np.cross(u,f));W,H=768,512;lens=pr["camera"]["lens_mm"];crop=(96,32,618,448)if k=="ginkgo"else(0,0,W,H)
 def calc(x):
  ex=lambda a:np.asarray([i for lo,hi in a for i in range(lo,hi+1)],np.int32);vs=[];counts={}
  for a in cfg["root_axis_ranges"]:
   q=x[ex(a["index_ranges"])].astype(float);t=q[q[:,2]>grade(q[:,0],q[:,1])+.004];vs.append(t);counts[str(a["axis"])]=len(t)
  t=x[ex(cfg["trunk_index_ranges"])].astype(float);vs.append(t[(t[:,2]>=0)&(t[:,2]<.78)]);q=np.concatenate(vs)-eye;dep=q@f;uv=np.column_stack((.5+(q@u)/(dep*(24/lens)*W/H),.5+(q@v)/(dep*(24/lens))));lo=uv.min(0);hi=uv.max(0);x0,y0,x1,y1=crop
  return {"actual_visible_root_source_counts":counts,"inside_fraction":float(np.mean(np.all((uv>=0)&(uv<=1),axis=1))),"original_same_crop_margins_pixels":[float(lo[0]*W-x0),float(lo[1]*H-y0),float(x1-hi[0]*W),float(y1-hi[1]*H)],"sampled_native_source_points":len(uv)}
 j={"schema":"anuxeve.rare-tree.r6-saved-source-same-root-lens-crop-projection.v1","species":k,"actual_previous_R5_native_master":c["encoded_sha"],"actual_previous_R5_optical_receipt":hashlib.sha256(op.read_bytes()).hexdigest(),"actual_prior_same_camera":pr["camera"],"candidate_r6_exact_adult_key_sha256":d["actual_adult_key_sha256"],"actual_R6_geometry_proof_sha256":hashlib.sha256(gp.read_bytes()).hexdigest(),"before_saved_r5":calc(old),"candidate_saved_r6":calc(new),"scope":"Actual exact prior native source and R6 source-proved candidate body at prior genuine physical lens. Native evaluated wind/image not claimed."};q=P/f"{k}-R6-Exact-Root-Saved-Source-Same-Lens-Projection.json"
 assert j["candidate_saved_r6"]["inside_fraction"]==1 or j["candidate_saved_r6"]["inside_fraction"]>=.99
 assert min(j["candidate_saved_r6"]["actual_visible_root_source_counts"].values())>10 and min(j["candidate_saved_r6"]["original_same_crop_margins_pixels"])>=16
 with q.open("x")as z:json.dump(j,z,sort_keys=True,indent=2);z.write("\n")
 print(k,j["candidate_saved_r6"],hashlib.sha256(q.read_bytes()).hexdigest(),flush=True)
if __name__=="__main__":main(sys.argv[1])
