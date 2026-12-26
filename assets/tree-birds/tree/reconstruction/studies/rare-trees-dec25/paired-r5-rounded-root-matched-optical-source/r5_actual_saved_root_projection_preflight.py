"""Exact saved R5 candidate source projected through actual preceding R4
physical camera/crop, before any new native render. All root/trunk source
sample boundaries disclosed; not evaluated wind or art proof.
"""
import sys,json,hashlib
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;B=P.parent;R=B/"paired-r5-rounded-buttress-source-study";sys.path.insert(0,str(R))
from r5_exact_native_inputs import actual_r4
from r5_original_body_sparse_source import load_original_subset
def unit(x):return x/np.linalg.norm(x)
def main(k):
 keys,ex,roots,rids,trunk,meta,dense,off,flat,roles,hosts,spec,m,rb=actual_r4(k,[19])
 from grounded_root_relief import grade
 import r5_rounded_original_root_body as geom
 old=keys[19];new,_=geom.reshape(old,load_original_subset(k,roots,old,19),roots,meta,1.,k)
 rootproof=json.loads((R/f"{k}-r5-rounded-original-root-body-all-age-stock-proof.json").read_bytes());ck=next(q["candidate_sha256"] for q in rootproof["all_age_witnesses"] if q.get("index")==19);assert hashlib.sha256(new.tobytes()).hexdigest()==ck
 name="ginkgo_cambial_close_review_plan_v51.json" if k=="ginkgo" else "cambial_close_review_plan_v2.json";plan=json.loads((B/"paired-r4-root-grain-matched-optical-source"/name).read_bytes())["species"][k];s=plan["shots"]["adult-root-front"]
 op=B/("ginkgo-v52r4-native-root-crop-f0506-first" if k=="ginkgo" else "sweetgum-v41r4-native-root-front-f0506-first")/"Native-Cambial-Review-Receipt.json";pr=json.loads(op.read_bytes());eye=np.array(pr["camera"]["location"]);target=np.array(s["target"]);f=unit(target-eye);u=unit(np.cross(f,np.array([0.,0.,1.])));v=unit(np.cross(u,f));W,H=768,512;lens=pr["camera"]["lens_mm"];crop=(96,32,618,448) if k=="ginkgo" else (0,0,W,H)
 def calc(x):
  def expand(ranges):return np.asarray([q for lo,hi in ranges for q in range(lo,hi+1)],np.int32)
  vs=[];cnt={}
  for a in plan["root_axis_ranges"]:
   q=x[expand(a["index_ranges"])].astype(np.float64);z=q[q[:,2]>grade(q[:,0],q[:,1])+.004];vs.append(z);cnt[str(a["axis"])]=len(z)
  t=x[expand(plan["trunk_index_ranges"])].astype(np.float64);vs.append(t[(t[:,2]>=0)&(t[:,2]<.78)]);q=np.concatenate(vs)-eye;z=q@f
  uv=np.column_stack((.5+(q@u)/(z*(24/lens)*W/H),.5+(q@v)/(z*(24/lens))))
  lo=uv.min(0);hi=uv.max(0);x0,y0,x1,y1=crop;mar=[lo[0]*W-x0,lo[1]*H-y0,x1-hi[0]*W,y1-hi[1]*H]
  return {"actual_saved_source_root_counts":cnt,"samples":len(uv),"inside_fraction":float(np.mean(np.all((uv>=0)&(uv<=1),axis=1))),"same_crop_margin_pixels":list(map(float,mar))}
 j={"schema":"anuxeve.rare-tree.r5-source-before-after-same-root-lens-projection.v1","species":k,"actual_prior_r4_optical_receipt_sha256":hashlib.sha256(op.read_bytes()).hexdigest(),"actual_prior_r4_camera":pr["camera"],"actual_current_stock_candidate_adult_sha256":ck,"before_saved_r4":calc(old),"after_saved_r5":calc(new),"scope":"Exact current R4 saved and independently stock-proved proposed R5 saved shape coordinates through actual previous physical camera. Not actual evaluated wind or raster."}
 p=P/f"{k}-R5-Same-Lens-Saved-Source-Projection.json";p.open("x").write(json.dumps(j,sort_keys=True,indent=2)+'\n');print(k,j["after_saved_r5"],hashlib.sha256(p.read_bytes()).hexdigest())
if __name__=="__main__":main(sys.argv[1])
