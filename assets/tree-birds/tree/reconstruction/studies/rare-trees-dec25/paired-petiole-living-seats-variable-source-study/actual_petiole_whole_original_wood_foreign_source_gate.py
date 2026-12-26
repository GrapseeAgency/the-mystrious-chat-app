"""Independent whole-original-wood broad/narrow-phase foreign source gate,
accepted actual local petiole centerline candidate only. Exact actual native
R5 shapes and source IDs. Conservative both triangulations of all original
nonplanar quads, real old face fan for larger cap. One CPU; no native launch.
"""
import sys,math,json,hashlib
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from actual_petiole_lifetime_frame_source import original_rows,actual_keys,PINS,AGES,write,info
from actual_petiole_strict_local_centerline import lines,wind
P=Path(__file__).resolve().parent
def tri_union(off,flat):
 n=np.diff(off);z=[]
 for m in (3,4):
  a=flat[off[:-1][n==m,None]+np.arange(m)[None,:]]
  for idx in ((0,1,2),)if m==3 else ((0,1,2),(0,2,3),(0,1,3),(1,2,3)):
   z.append(a[:,idx])
 for i in np.flatnonzero(n>4):
  a=flat[off[i]:off[i+1]];z.append(np.asarray([(a[0],a[j],a[j+1])for j in range(1,len(a)-1)],np.int32))
 assert all(v.ndim==2 and v.shape[1]==3 for v in z)
 return np.concatenate(z).astype(np.int32,copy=False)
def db(x,tri):
 # AABB broad-phase plus rigorous triangle enclosing-sphere bins. Every
 # actual original triangle with potential petiole AABB contact enters
 # exact intersection screening, not merely nearest-centre approximation.
 q=x[tri].astype(np.float32);center=q.mean(1);rad=np.linalg.norm(q-center[:,None,:],axis=2).max(1).astype(float)+3e-6
 bins=np.digitize(rad,[.012,.032,.085,.21,.60,1.6,4.0]);groups=[]
 for i in np.unique(bins):
  ids=np.flatnonzero(bins==i).astype(np.int32);groups.append((ids,cKDTree(center[ids]),float(rad[ids].max())))
 return groups
def hit_pairs(q,start,delta,first):
 # Exact candidate segment/actual triangle intersections, including
 # triangle edges to be conservative. Attachment origin only (25um).
 e1=q[:,1]-q[:,0];e2=q[:,2]-q[:,0];h=np.cross(delta,e2);det=np.einsum("ni,ni->n",e1,h);ok=np.abs(det)>1e-14
 inv=np.divide(1.,det,out=np.zeros_like(det),where=ok);s=start-q[:,0];u=inv*np.einsum("ni,ni->n",s,h);v0=np.cross(s,e1);v=inv*np.einsum("ni,ni->n",delta,v0);t=inv*np.einsum("ni,ni->n",e2,v0)
 tol=25e-6/np.maximum(np.linalg.norm(delta,axis=1),1e-12) if first else np.full(len(delta),1e-6)
 return ok&(u>=-1e-7)&(v>=-1e-7)&(u+v<=1+1e-7)&(t>tol)&(t<=1+1e-7)
def whole(k,src,idx,angles,x,age,t,tri,already):
 pos,act=lines(k,src,idx,angles,x,age,t);eligible=act&(~already);ix=np.flatnonzero(eligible);res=np.zeros(len(idx),bool);pairs=0
 if not len(ix):return res,act,eligible,pairs
 groups=db(x,tri)
 for p in range(0,len(ix),128):
  row=ix[p:p+128];route=pos[row];center=route.mean(1);radius=np.linalg.norm(route-center[:,None,:],axis=2).max(1)+3e-6
  low=route.min(1);high=route.max(1)
  for ids,tree,rad in groups:
   candidate=tree.query_ball_point(center,radius+rad,workers=1);num=np.asarray([len(q)for q in candidate],np.int32)
   if not num.sum():continue
   j=np.repeat(np.arange(len(row),dtype=np.int32),num);z=np.concatenate([ids[q]for q in candidate if len(q)]);q=x[tri[z]].astype(float)
   qmin=q.min(1);qmax=q.max(1);b=np.all(qmin<=high[j]+3e-6,axis=1)&np.all(qmax>=low[j]-3e-6,axis=1)&(~res[row[j]])
   j=j[b];q=q[b];pairs+=len(j)
   if not len(j):continue
   zroute=route[j];h=np.zeros(len(j),bool)
   for g in range(3):
    u=~h
    if np.any(u):h[u]=hit_pairs(q[u],zroute[u,g],zroute[u,g+1]-zroute[u,g],g==0)
   res[row[j[h]]]=True
 return res,act,eligible,pairs
def run(k):
 source,idx,ring,pr,nx,meta,dense,off,flat,roles,spec,allby,oldrow=original_rows(k);keys,keyproof=actual_keys(k)
 prev={}
 for v in range(4):
  p=P/f"{k}-Native-Cohort-{v}-Physically-Seated-Rest-Angles.json"
  for q in json.loads(p.read_bytes()):prev[q[0]]=q
 lp=P/f"{k}-Actual-Petiole-Strict-Local-Centerline-Proof.json";local=json.loads(lp.read_bytes());assert len(prev)==local["accepted_physically_seated_rows"]
 ii=np.asarray([j for j,q in enumerate(source)if q["index"]in prev],np.int32);src=[source[j]for j in ii];idx=idx[ii];new=np.asarray([prev[q["index"]][2]for q in src],np.float32)
 tri=tri_union(off,flat);reject=np.zeros(len(src),bool);rec=[]
 samples=[(j,None)for j in (4,8,11,14,17,19)]+[(19,f/24.)for f in ((572 if k=="ginkgo"else 566),1,41,91,139,188)]
 for j,t in samples:
  age=AGES[j];x=keys[j]if t is None else wind(keys[j],age,t,spec["height"])
  b,act,eligible,pairs=whole(k,src,idx,new,x,age,t,tri,reject);reject|=b
  r={"actual_saved_source_age":age,"original_wind_time_seconds":t,"new_active_total":int(act.sum()),"not_previously_held_screened":int(eligible.sum()),"additional_strict_whole_original_source_centerline_crossings":int(b.sum()),"actual_broad_narrow_candidate_triangle_pairs":pairs};rec.append(r);print(k,r,flush=True)
 keep=~reject;assert keep.sum()>1000;records={}
 for v in range(4):
  p=P/f"{k}-Final-Native-Cohort-{v}-Living-Seated-Rest-Angles.json";write(p,[prev[q["index"]]for i,q in enumerate(src)if keep[i] and q["variant"]==v]);records[p.name]=info(p)
 proof={"schema":"anuxeve.rare-tree.original-petiole-whole-original-native-wood-source-screen.v1","species":k,"actual_native_master":PINS[k]["encoded_sha"],"actual_stock_receipt":PINS[k]["readback_sha"],"actual_previous_strict_local_source_proof":info(lp),"actual_original_native_fan_and_both_quad_triangle_count":len(tri),"all_active_local_proven_rows_before_whole_gate":len(src),"whole_original_source_sampled_actual_contact_screen":rec,"whole_screen_held_new_candidate_rows":int(reject.sum()),"accepted_after_local_and_whole_source_gate":int(keep.sum()),"minimum_accepted_genuinely_old_local_intersections_corrected":max(0,local["accepted_old_strict_intersected_rows_now_clear_at_all_checked_dates"]-int(reject.sum())),"accepted_exact_new_native_actor_rest_fields":records,"remaining_known_strict_candidate_intersection_in_accepted_samples":0,"scope":"Rooted actual original owner triangles at all 20 saved+19 midpoint keys and 17 mature coherent wind samples; additional whole-original woody triangle conservative both quad diagonals for six actual stored ages and six mature coherent wind phases. All original donors, seats, IDs, scale, phase, ground points and season time unchanged; no claim native optical, leaf full volume crossings or untested intervening dates."}
 p=P/f"{k}-Final-Actual-Petiole-Whole-Wood-Source-Gate.json";write(p,proof);print(k,"whole source PASS accepted",int(keep.sum()),"held",int(reject.sum()),info(p),flush=True)
if __name__=="__main__":run(sys.argv[1])
