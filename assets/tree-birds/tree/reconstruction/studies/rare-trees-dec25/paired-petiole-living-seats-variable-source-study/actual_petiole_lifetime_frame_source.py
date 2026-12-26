"""Actual source-only local petiole growth direction correction. The true
curved first petiole segment is used, not a guessed flat leaf normal. No
new foliage, donor scale, anchor/host change, camera, clock, or native run.
"""
import sys,math,hashlib,json
from pathlib import Path
from collections import defaultdict
import numpy as np
P=Path(__file__).resolve().parent;B=P.parent;R=B/"paired-r5-rounded-buttress-source-study";sys.path[:0]=[str(R),str(B/"paired-fine-root-garden-r3-source-study")]
from r5_exact_native_inputs import read_inputs,R3,AGES
from selective_native_key_read import extract_keys
PINS={
"ginkgo":{"d":"autumn-gold-ginkgo-v52r5-rounded-root-bodies","stem":"Autumn-Gold-Ginkgo-Rounded-Root-Bodies-v5.2r5","encoded_sha":"543a057960a4078ffee219d9c6519d8b7e45383f19030f349b004380f896c8aa","encoded_bytes":72115862,"decoded_bytes":231118894,"frames":293,"vertices":529964,"readback_sha":"6ab8e1534d87da86c432dc933cb741b4f2699b1aaed53d133b956680401dd13b"},
"sweetgum":{"d":"american-sweetgum-v41r5-rounded-root-bodies","stem":"American-Sweetgum-Rounded-Root-Bodies-v4.1r5","encoded_sha":"625a90e9f5204d446470f1beeaa9828cdb56123c033b730a6e5c0e1d67b46cdd","encoded_bytes":47818500,"decoded_bytes":143318612,"frames":201,"vertices":290447,"readback_sha":"89975edb0235bc876e11646a2492457de9e36e97e4160b24c1ff98193766ee8e"}}
def dig(b):return hashlib.sha256(b).hexdigest()
def info(p):return {"bytes":p.stat().st_size,"sha256":dig(p.read_bytes())}
def write(p,obj):
 with p.open("x")as f:json.dump(obj,f,separators=(",",":"),allow_nan=False);f.write("\n")
def unit(x):return x/np.maximum(1e-20,np.linalg.norm(x,axis=-1,keepdims=True))
def sm(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def rot(e):
 x,y,z=np.asarray(e,dtype=float).T;cx,sx=np.cos(x),np.sin(x);cy,sy=np.cos(y),np.sin(y);cz,sz=np.cos(z),np.sin(z)
 a=np.stack((cz*cy,cz*sy*sx-sz*cx,cz*sy*cx+sz*sx,sz*cy,sz*sy*sx+cz*cx,sz*sy*cx-cz*sx,-sy,cy*sx,cy*cx),axis=1)
 return a.reshape(-1,3,3)
def euler(m,reference):
 y=np.arcsin(np.clip(-m[:,2,0],-1,1));cy=np.cos(y)
 x=np.arctan2(m[:,2,1],m[:,2,2]);z=np.arctan2(m[:,1,0],m[:,0,0])
 g=np.abs(cy)<1e-7
 # Finite limit at the XYZ singularity; true rotation still checked below.
 x[g]=0;z[g]=np.arctan2(-m[g,0,1],m[g,1,1])
 a=np.column_stack((x,y,z))
 a+=np.rint((reference-a)/(math.tau))*math.tau
 b=a.astype(np.float32)
 assert np.max(np.abs(rot(b)-m))<2.5e-5
 return b
def vector(r,d):return np.einsum("nij,nj->ni",r,d)
def minimal_rotate(r,a,b):
 # Exact shortest rotation between actual old and desired first segment axes.
 v=np.cross(a,b);c=np.clip(np.sum(a*b,axis=1),-1.,1.);x,y,z=v.T;zero=np.zeros(len(x))
 K=np.stack((zero,-z,y,z,zero,-x,-y,x,zero),axis=1).reshape(-1,3,3);I=np.eye(3)
 D=I+K+np.matmul(K,K)/np.maximum(1e-14,1+c)[:,None,None]
 q=c<-1+1e-8
 if np.any(q):
  axis=unit(np.cross(a[q],r[q,:,0]));D[q]=2*axis[:,:,None]*axis[:,None,:]-I
 assert np.max(np.linalg.norm(vector(D,a)-b,axis=1))<.00015
 return np.matmul(D,r)
def original_rows(k):
 _,_,meta,dense,off,flat,roles,hosts,spec=read_inputs(B,k);p=R3[k];cache=B/p["cache"]
 if k=="ginkgo":members=json.loads((cache/"Exact-Ginkgo-Cambial-Cache-Manifest.json").read_bytes())["members"]
 else:members=json.loads((B/"grounded-cambial-pair-v52-v41-source"/p["proof"]).read_bytes())["original_topology_members"]
 f=cache/"Original-Organ-Rows.json";assert info(f)=={i:members[f.name][i]for i in ("bytes","sha256")}
 rows,repro=json.loads(f.read_bytes());allby={int(q["index"]):q for q in rows};by=defaultdict(list)
 for q in rows:
  if q["kind"]=="leaf" and q["spur"]==0 and (k=="sweetgum" or meta["axes"][q["branch"]]["order"]==6):by[q["branch"]].append(q)
 source=[];rings=[];prev=[];next0=[];hosts=[]
 for i,rs in by.items():
  a=meta["axes"][i];r=dense[meta["offset"][i]:meta["offset"][i]+a["rings"]*a["sides"]].reshape(a["rings"],a["sides"])
  for q in rs:
   hit=np.argwhere(r==q["host"])
   if len(hit)!=1:continue
   j,s=map(int,hit[0]);rr=r[j]
   if j==0 or np.count_nonzero(rr>=0)<3:continue
   source.append(q);hosts.append(q["host"]);rings.append(rr[rr>=0]);prev.append(r[max(0,j-1)][r[max(0,j-1)]>=0]);next0.append(r[min(len(r)-1,j+1)][r[min(len(r)-1,j+1)]>=0])
 def pack(v):
  n=max(map(len,v));a=np.full((len(v),n),-1,np.int32)
  for i,x in enumerate(v):a[i,:len(x)]=x
  return a
 return source,np.asarray(hosts,np.int32),pack(rings),pack(prev),pack(next0),meta,dense,off,flat,roles,spec,allby,info(f)
def centers(x,ids):
 mask=ids>=0;return np.sum(x[np.maximum(0,ids)].astype(float)*mask[:,:,None],axis=1)/np.maximum(1,mask.sum(1))[:,None]
def normals(x,idx,rings,prev,next0):
 c=centers(x,rings);a=centers(x,prev);b=centers(x,next0);axis=unit(b-a);rad=x[idx].astype(float)-c;rad=rad-axis*np.sum(rad*axis,axis=1)[:,None];return unit(rad),np.linalg.norm(rad,axis=1)
def actual_keys(k):
 c=PINS[k];a=B/(c["d"]+"-native-author-first")/(c["stem"]+".blend");r=B/(c["d"]+"-native-reopen-exact-scene-id-first")/"Native-Lifecycle-Readback.json";keys,p=extract_keys(a,r,c,list(range(20)));return keys,p
def first_segment(k,variant):
 v=np.asarray(variant,np.int32);pet=(.050 if k=="ginkgo"else .066)*np.asarray([.92,1.,1.11,.88])[v]
 return unit(np.column_stack((np.zeros(len(v)),pet*.46,np.full(len(v),-.006*math.sin(math.pi*.46)))))
def lifetime_normals(keys,idx,ring,pr,nx,birth,scale):
 ns=[];active=[];radii=[];agevals=[]
 for j in range(39):
  if j%2==0:age=AGES[j//2];x=keys[j//2]
  else:age=(AGES[j//2]+AGES[j//2+1])*.5;x=(keys[j//2]+keys[j//2+1])*.5
  a,r=normals(x,idx,ring,pr,nx);act=scale*sm((age-birth)/.071)*sm((x[idx,2]-.055)/.120)>.018
  ns.append(a.astype(np.float32));active.append(act&(r>=.00005));radii.append(r.astype(np.float32));agevals.append(age)
 return np.asarray(ns),np.asarray(active),np.asarray(radii),agevals
def worst(d,n,active):
 v=np.einsum("ani,ni->an",n,d);v[~active]=2.;j=np.argmin(v,axis=0);return v[j,np.arange(len(d))],j
def select(k,src,idx,ring,pr,nx,keys):
 old=np.asarray([[q["tilt"],q["roll"],q["spin"]]for q in src],np.float32);birth=np.asarray([q["age"]for q in src]);scale=np.asarray([q["scale"]for q in src]);variant=np.asarray([q["variant"]for q in src])
 v0=first_segment(k,variant);R=rot(old);d=vector(R,v0)
 ns,active,radii,ages=lifetime_normals(keys,idx,ring,pr,nx,birth,scale)
 # Species-specific lower rest direction margin is deliberately conservative,
 # and variable by the ORIGINAL stable leaf phase to avoid a uniform posed
 # radial comb. Real sampled original wind/local triangle gate follows.
 floor=.66 if k=="ginkgo"else .58
 phase=np.asarray([q["phase"]for q in src]);margin=floor+.125*(.20+.80*phase)
 vs,j=worst(d,ns,active);need=(vs<.12)&np.any(active,axis=0)
 target=d.copy();valid=np.flatnonzero(need);q=np.arange(len(d))
 # Only repair original source where actual first segment tends into its own
 # wood. Minimize changes to true donor orientation, do not create radial
 # target spokes when existing direction already safely natural.
 for _ in range(24):
  vv,jj=worst(target,ns,active);fix=(vv<margin)&need
  if not np.any(fix):break
  t=ns[jj,q].astype(float);t=unit(t);u=target-np.sum(target*t,axis=1)[:,None]*t;zero=np.linalg.norm(u,axis=1)<1e-8
  if zero.any():u[zero]=np.cross(t[zero],R[zero,:,0]);z2=np.linalg.norm(u,axis=1)<1e-8;u[z2]=np.cross(t[z2],R[z2,:,2])
  p=unit(u)*np.sqrt(1-margin**2)[:,None]+margin[:,None]*t;target[fix]=p[fix]
 final,_=worst(target,ns,active);candidate=need&(final>=margin-2e-6)&np.any(active,axis=0)
 ids=np.flatnonzero(candidate)
 D=minimal_rotate(R[ids],d[ids],target[ids]);angles=euler(D,old[ids]);new=old.copy();new[ids]=angles
 actual=vector(rot(new),v0);actual_min,_=worst(actual,ns,active)
 # Exact float32 assignment roundoff must still meet the conservative floor;
 # discard any source not proven instead of altering the criterion.
 bad=candidate&(actual_min<margin-3e-5);new[bad]=old[bad];candidate[bad]=False
 assert np.all(np.isfinite(new)) and np.array_equal(new[~candidate],old[~candidate])
 return old,new,candidate,need,vs,actual_min,ns,active,radii,ages,v0,margin
def run(k):
 src,idx,ring,pr,nx,meta,dense,off,flat,roles,spec,allby,oldrow=original_rows(k);keys,keyproof=actual_keys(k)
 old,new,accepted,need,vs,actual_min,ns,active,radii,ages,v0,margin=select(k,src,idx,ring,pr,nx,keys)
 # Adult exact actual per-node proof: every candidate existing donor's true
 # first petiole tangent, static same original rooted vertex, all physical
 # visible-age source radial directions (sampled 20 saved +19 midpoints).
 idxs=np.flatnonzero(accepted);assert len(idxs)>1000
 summary={"species":k,"actual_exact_native_master_sha256":PINS[k]["encoded_sha"],"actual_independent_native_stock_sha256":PINS[k]["readback_sha"],"actual_key_witness":keyproof,"exact_original_organ_rows":oldrow,"eligible_actual_single_leaf_rows":len(src),"actual_source_age_samples":ages,"original_true_first_segment_active_outward_below_0p12":int(need.sum()),"original_true_first_segment_worst_active_inward_count":int((vs<0).sum()),"candidate_static_all_age_bound_count":int(accepted.sum()),"remaining_inward_held_count":int(np.sum((vs<0)&~accepted)),"held_due_to_incompatible_lifetime_normal_count":int(np.sum(need&~accepted)),"candidate_minimum_sampled_active_rest_dot":float(actual_min[accepted].min()),"candidate_target_margin_range":np.asarray([np.min(margin[accepted]),np.max(margin[accepted])]).tolist(),"candidate_old_rest_worst_percentiles":np.percentile(vs[accepted],[1,10,50,90,99]).tolist(),"candidate_new_rest_worst_percentiles":np.percentile(actual_min[accepted],[1,10,50,90,99]).tolist(),"candidate_actually_sampled_source_visible_age_rows":int(active[:,accepted].sum()),"candidate_minimum_sourced_branch_radius_m":float(radii[:,accepted][active[:,accepted]].min()),"scope":"Proposed source direction candidates. Actual strict local original mesh petiole centerline contact at native keys and foreign host proof still required. No native launch or change."}
 p=P/f"{k}-Actual-Petiole-Lifetime-Candidate-Direction.json"
 write(p,summary)
 # This candidate is not final until strict native original wood contact gate.
 # Persist exact original row IDs and original/new values, keyed by true source actor.
 for i in range(4):
  h=[int(j)for j in idxs if src[j]["variant"]==i]
  v=[[int(src[j]["index"]),[float(x)for x in old[j]],[float(x)for x in new[j]],float(vs[j]),float(actual_min[j])]for j in h]
  write(P/f"{k}-candidate-native-leaf-cohort-{i}-rest-angle-records.json",v)
 print(k,json.dumps(summary,sort_keys=True))
if __name__=="__main__":run(sys.argv[1])
