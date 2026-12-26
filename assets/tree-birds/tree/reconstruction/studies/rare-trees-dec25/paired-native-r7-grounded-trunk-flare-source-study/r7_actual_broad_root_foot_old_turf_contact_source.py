"""Actual previous native R6 grass and all old rooted positions exact.
New true broad trunk foot may require only earlier physical contact fade.
Conservative full existing native ground-grid triangle footprint and actual
source wind envelope over all 39 age dates, no camera mask or soil raised."""
import sys,json,hashlib
from pathlib import Path
import numpy as np,scipy
from scipy.spatial import cKDTree
from actual_r7_rooted_trunk_foot_native_source_pilot import P,B,read_inputs,extract_keys,source_arrays,local_face_triangles,sha,digest,reshape
from actual_petiole_lifetime_frame_source import AGES
from r6_living_side_root_body_v2 import soil_grid
from grounded_root_relief import grade
from r5_existing_turf_contact_source import inputs,witness,apply_records
def contact(spec,rows,tri,keys):
 from grounded_tuft_field_r3 import footprints
 ids,blo,bhi,anchor=footprints(spec,rows);center=(blo+bhi)*.5;half=(bhi-blo)*.5;radius=np.linalg.norm(half,axis=1);tree=cKDTree(center);u=soil_grid();grid=grade(u[None,:],u[:,None]);assert abs(grid[70,51]-grade(u[51],u[70]))<1e-15;first=np.full(len(ids),2.,float);samples=[];prev=None
 def hit(q):
  mx=q[:,:,:2].max(1);mn=q[:,:,:2].min(1);i0=np.searchsorted(u,mn,side="right")-1;i1=np.searchsorted(u,mx,side="right");assert np.all(i0>=0)and np.all(i1<len(u));low=np.asarray([np.min(grid[b:d+1,a:c+1])for (a,b),(c,d)in zip(i0,i1)])
  q=q[q[:,:,2].max(1)>low-.0002,:,:2];found=np.zeros(len(ids),bool)
  if not len(q):return found
  mn=q.min(1);mx=q.max(1);ct=(mn+mx)*.5;rad=np.linalg.norm((mx-mn)*.5,axis=1);near=tree.query_ball_point(ct,rad+float(radius.max())+.0002,workers=1)
  for j,ar in enumerate(near):
   v=np.asarray(ar,np.int64)
   if not len(v):continue
   v=v[np.all((blo[v]<=mx[j]+.0002)&(bhi[v]>=mn[j]-.0002),axis=1)]
   if not len(v):continue
   T=q[j];e=np.roll(T,-1,axis=0)-T;ax=np.column_stack((-e[:,1],e[:,0]));ax=ax[np.linalg.norm(ax,axis=1)>1e-12]
   if len(ax):
    tt=T@ax.T;pp=center[v]@ax.T;ex=half[v]@np.abs(ax).T;valid=np.all((pp-ex<=tt.max(0)+.0002*np.linalg.norm(ax,axis=1))&(pp+ex>=tt.min(0)-.0002*np.linalg.norm(ax,axis=1)),axis=1);v=v[valid]
   found[v]=True
  return found
 for i,(age,xyz)in enumerate(keys):
  q=xyz[tri].astype(float);test=[(age,q)]if prev is None else[(.5*(age+AGES[i-1]),.5*(prev+q)),(age,q)]
  for a,z in test:
   f=hit(z);first=np.minimum(first,np.where(f,a,2.));samples.append({"age":a,"actual_possible_root_turf_footprint_contact_count":int(f.sum())})
  prev=q
 end=np.full(len(rows),2.,float)
 for i,x in zip(ids,first):
  if x<1.5:
   earlier=[q["age"]for q in samples if q["age"]<x];end[i]=max(0.,earlier[-1]if earlier else 0.)
 return end,{"actual_true_floor_source_samples":samples,"actual_old_wind_envelope_xy_sha256":digest(np.column_stack((blo,bhi))),"actual_contact_end_sha256":digest(end),"actual_possible_contact_rows":int(np.count_nonzero(first<1.5))}
def run(k):
 assert np.__version__=="2.3.5"and scipy.__version__=="1.17.0"
 _,_,meta,dense,off,flat,roles,hosts,spec=read_inputs(B,k);n=json.loads((B/"paired-r6-side-root-mantle-matched-optical-source"/"Paired-R6-Actual-Native-Local-Neutral-Proof.json").read_bytes())[k]["actual_master"];stem="Autumn-Gold-Ginkgo-Living-Crests-and-Fissures-v5.2r6"if k=="ginkgo"else"American-Sweetgum-Living-Crests-and-Fissures-v4.1r6";base="autumn-gold-ginkgo-v52r6-living-crests-and-fissures"if k=="ginkgo"else"american-sweetgum-v41r6-living-crests-and-fissures";a=B/(base+"-native-author-first")/(stem+".blend");r=B/(base+"-native-reopen-first")/"Native-Lifecycle-Readback.json";keys,p=extract_keys(a,r,n,list(range(20)));rb=json.loads(r.read_bytes());roots,rids,trunk,_=source_arrays(meta,dense,off,flat);tri,_=local_face_triangles(len(keys[19]),off,flat,rids,trunk[:10][trunk[:10]>=0])
 R5=B/"paired-r5-rounded-buttress-source-study";R6=B/"paired-r6-real-rounded-root-grade-source-study";R4=B/"paired-r4-curvilinear-root-source-study";G=B/"paired-fine-root-garden-r3-source-study";rows,ends4,fine=inputs(k,spec,G,R4);p5=R5/f"{k}-r5-actual-existing-turf-contact-proof.json";p6=R6/f"{k}-R6-Actual-Existing-Turf-Contact-Proof.json";a5=json.loads(p5.read_bytes());a6=json.loads(p6.read_bytes());ends5=apply_records(rows,ends4,a5["earlier_actual_blade_contact_records"]);ends6=apply_records(rows,ends5,a6["updated_earlier_root_contact_only_records"]);fade6,w6=witness(spec,rows,ends6);assert w6==a6["actual_future_native_mesh_witness"]and all(w6[q]==v for q,v in rb["actual_grass"].items()if q in w6)
 cert=P/f"{k}-Actual-R7-Broad-Rooted-Trunk-Foot-All-Age-Stock-Proof.json";c=json.loads(cert.read_bytes());assert not c["failures"];exp={z["index"]:z["candidate_sha256"]for z in c["actual_all_age_rows"]if z["kind"]=="saved_key"}
 new=[]
 for i,age in enumerate(AGES):
  z,d=reshape(keys[i],roots,trunk,hosts,age,k);assert digest(z)==exp[i];new.append((age,z))
 before,w0=contact(spec,rows,tri,[(a,keys[i])for i,a in enumerate(AGES)]);after,w1=contact(spec,rows,tri,new);ends=np.minimum(ends6,after)
 rec=[[int(rows[i][0]),int(rows[i][1]),float(x),float(y)]for i,(x,y)in enumerate(zip(ends6,ends))if y<x]
 assert np.array_equal(apply_records(rows,ends6,rec),ends);fade,w=witness(spec,rows,ends);assert all(w[q]==v for q,v in w6.items()if q!="fade_sha256")and np.all(fade<=fade6)
 z={"schema":"anuxeve.rare-tree.r7-broad-rooted-foot-native-old-turf-contact-source.v1","species":k,"actual_current_R6_master_sha256":n["encoded_sha"],"actual_current_R6_readback_sha256":n["readback_sha"],"actual_old_R6_turf_proof_sha256":sha(p6),"actual_new_broad_root_geometry_sha256":sha(cert),"actual_old_native_grass_witness":w6,"actual_new_native_grass_witness":w,"actual_old_exact_floor_contact_source":w0,"actual_new_exact_floor_contact_source":w1,"actual_earlier_original_blade_contact_rows":rec,"actual_new_contact_end_sha256":digest(ends),"actual_earlier_affected_blades":len(rec),"actual_new_earlier_due_to_broader_root_vs_same_grid":int(np.count_nonzero(after<before)),"actual_old_R6_previous_contact_conservative_bound_would_require_earlier":int(np.count_nonzero(before<ends6)),"actual_changed_native_fade_vertices":int(np.count_nonzero(fade!=fade6)),"scope":"Actual R6 existing grass geometry/origins, all old positions/roles/wind and source contact earlier retirement preserved. True new broadened root foot compared using same whole original native soil-grid triangle conservative lower bounds and all 39 old/new actual source dates."}
 f=P/f"{k}-Actual-R7-Broad-Rooted-Foot-Existing-Turf-Contact-Proof.json"
 with f.open("x")as q:json.dump(z,q,sort_keys=True,indent=2);q.write("\n")
 print(k,sha(f),"old actual earlier ground bounds",z["actual_old_R6_previous_contact_conservative_bound_would_require_earlier"],"new real broader earlier",z["actual_new_earlier_due_to_broader_root_vs_same_grid"],"retire",len(rec),flush=True)
if __name__=="__main__":run(sys.argv[1])
