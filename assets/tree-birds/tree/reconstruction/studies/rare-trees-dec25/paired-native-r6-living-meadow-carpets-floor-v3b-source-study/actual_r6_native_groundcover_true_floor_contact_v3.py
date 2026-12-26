"""Actual stock-native R6 root body and old physical grass source exact.
New real folded curved blades contact conservative native wind/root envelope
all 20 original keys +19 linear midpoints, old grass always unchanged.
"""
import sys,json,hashlib
from pathlib import Path
import numpy as np,scipy
P=Path(__file__).resolve().parent;B=P.parent;R=B/"paired-r6-real-rounded-root-grade-source-study";R5=B/"paired-r5-rounded-buttress-source-study";sys.path[:0]=[str(R),str(R5),str(B/"paired-petiole-living-seats-variable-source-study"),str(B/"grounded-cambial-pair-v52-v41-source")]
from actual_petiole_lifetime_frame_source import read_inputs,AGES
from selective_native_key_read import extract_keys
from real_near_meadow_clumped_grass import centers,footprint,mesh,witness,digest
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(k):
 assert np.__version__=="2.3.5" and scipy.__version__=="1.17.0"
 from scipy.spatial import cKDTree
 from grounded_root_relief import grade,source_arrays
 from exact_local_crossing import local_face_triangles
 from r5_existing_turf_contact_source import inputs,witness as oldwitness,apply_records
 _,_,meta,dense,off,flat,roles,hosts,spec=read_inputs(B,k)
 neutral=json.loads((B/"paired-r6-side-root-mantle-matched-optical-source"/"Paired-R6-Actual-Native-Local-Neutral-Proof.json").read_bytes())[k]["actual_master"]
 stem="Autumn-Gold-Ginkgo-Living-Crests-and-Fissures-v5.2r6"if k=="ginkgo"else"American-Sweetgum-Living-Crests-and-Fissures-v4.1r6";base="autumn-gold-ginkgo-v52r6-living-crests-and-fissures"if k=="ginkgo"else"american-sweetgum-v41r6-living-crests-and-fissures"
 a=B/(base+"-native-author-first")/(stem+".blend");r=B/(base+"-native-reopen-first")/"Native-Lifecycle-Readback.json";keys,actual=extract_keys(a,r,neutral,list(range(20)));rb=json.loads(r.read_bytes());roots,rids,trunk,_=source_arrays(meta,dense,off,flat)
 g=B/"paired-fine-root-garden-r3-source-study";r4=B/"paired-r4-curvilinear-root-source-study";old,ends4,older=inputs(k,spec,g,r4);p5=R5/f"{k}-r5-actual-existing-turf-contact-proof.json";p6=R/f"{k}-R6-Actual-Existing-Turf-Contact-Proof.json";d5=json.loads(p5.read_bytes());d6=json.loads(p6.read_bytes());ends5=apply_records(old,ends4,d5["earlier_actual_blade_contact_records"]);ends6=apply_records(old,ends5,d6["updated_earlier_root_contact_only_records"]);fade6,w6=oldwitness(spec,old,ends6);assert w6==d6["actual_future_native_mesh_witness"] and all(w6[q]==rb["actual_grass"][q]for q in w6 if q in rb["actual_grass"])
 rows,sites,patches=centers(spec,old,ends6);lo,hi=footprint(rows);center=(lo+hi)*.5;half=(hi-lo)*.5;radius=np.linalg.norm(half,axis=1);tree=cKDTree(center)
 tri,_=local_face_triangles(neutral["vertices"],off,flat,rids,trunk[:10][trunk[:10]>=0]);first=np.full(len(rows),2.,float);sample=[]
 from r6_living_side_root_body_v2 import soil_grid
 u=soil_grid();grid=grade(u[None,:],u[:,None])
 assert abs(grid[70,51]-grade(u[51],u[70]))<1e-15 and abs(grid[51,70]-grade(u[70],u[51]))<1e-15
 def hit(q):
  # Actual native floor is piecewise triangulated on this exact grid.
  # For each root triangle, include all original soil grid vertices in
  # every cell touched by its projected bounding box. Their minimum is
  # a rigorous lower height for either native quad diagonal through the
  # entire footprint, even where all three root vertices are below the
  # analytic land function. Broad-phase conservatively keeps triangles
  # with any possible physical root/soil entry across their interior.
  mn=q[:,:,:2].min(1);mx=q[:,:,:2].max(1);i0=np.searchsorted(u,mn,side="right")-1;i1=np.searchsorted(u,mx,side="right");assert np.all(i0>=0) and np.all(i1<len(u))
  low=np.asarray([np.min(grid[b:d+1,a:c+1])for (a,b),(c,d) in zip(i0,i1)])
  tr=q[q[:,:,2].max(1)>low-.0002,:,:2]
  if not len(tr):return np.zeros(len(rows),bool)
  lt=tr.min(1);ht=tr.max(1);ct=(lt+ht)*.5;rad=np.linalg.norm((ht-lt)*.5,axis=1);near=tree.query_ball_point(ct,rad+float(radius.max())+.0002,workers=1);found=np.zeros(len(rows),bool)
  for j,n in enumerate(near):
   ids=np.asarray(n,np.int64)
   if not len(ids):continue
   ok=np.all((lo[ids]<=ht[j]+.0002)&(hi[ids]>=lt[j]-.0002),axis=1);ids=ids[ok]
   if not len(ids):continue
   T=tr[j];ed=np.roll(T,-1,axis=0)-T;ax=np.column_stack((-ed[:,1],ed[:,0]));ax=ax[np.linalg.norm(ax,axis=1)>1e-12]
   if len(ax):
    tt=T@ax.T;pp=center[ids]@ax.T;ext=half[ids]@np.abs(ax).T;ok=np.all((pp-ext<=tt.max(0)+.0002*np.linalg.norm(ax,axis=1))&(pp+ext>=tt.min(0)-.0002*np.linalg.norm(ax,axis=1)),axis=1);ids=ids[ok]
   found[ids]=True
  return found
 prev=None
 for i,age in enumerate(AGES):
  q=keys[i][tri].astype(float);tests=[(age,q)]if prev is None else[(.5*(AGES[i-1]+age),.5*(prev+q)),(age,q)]
  for t,z in tests:
   f=hit(z);first=np.minimum(first,np.where(f,t,2.));sample.append({"age":t,"actual_new_covered_blade_wind_envelopes":int(f.sum())})
  prev=q
 ends=np.full(len(rows),2.,float)
 for i,v in enumerate(first):
  if v<1.5:
   earlier=[q["age"]for q in sample if q["age"]<v];ends[i]=max(0.,earlier[-1]if earlier else 0.)
 active=int(np.sum(ends>1.));need=active>3000;assert need
 newproof=witness(spec,rows,ends);records=[[int(q[0]),int(q[1]),float(e)]for q,e in zip(rows,ends)if e<1.5]
 # Quantified visible source density over true style, no fake pixels.
 oldadult=[q for q,e in zip(old,ends6)if q[-1]and e>1. and .70**2<q[2]**2+q[3]**2<2.35**2];newadult=[q for q,e in zip(rows,ends)if e>1.]
 old_area_proxy=sum(q[5]*q[7]*2 for q in oldadult);new_area_proxy=sum(q[5]*q[6]*2 for q in newadult)
 j={"schema":"anuxeve.rare-tree.actual-R6-original-ground-meadow-folded-blade-source.v1","species":k,"actual_current_r6_master_sha256":neutral["encoded_sha"],"actual_current_r6_native_stock_sha256":neutral["readback_sha"],"actual_current_native_root_key_source":actual,"actual_exact_old_r6_turf_proof_sha256":sha(p6),"actual_exact_old_native_grass_source_witness":w6,"actual_new_true_folded_blade_rows":len(rows),"actual_new_ecological_clump_centres":len(sites),"actual_new_source_rows_sha256":digest(np.asarray(rows,float)),"actual_new_source_patch_centres_sha256":digest(np.asarray(sites,float)),"actual_new_source_native_mesh_witness":newproof,"actual_new_contact_records":records,"actual_earlier_root_contact_retirement_count":len(records),"actual_new_adult_visible_root_clear_blades":active,"actual_old_same_annulus_adult_visible_source_rows":len(oldadult),"actual_new_same_annulus_adult_source_blade_area_proxy_m2":new_area_proxy,"actual_old_same_annulus_adult_source_blade_area_proxy_m2":old_area_proxy,"actual_new_adult_density_fraction_added":active/max(1,len(oldadult)),"actual_contact_key_and_midpoint_samples":sample,"actual_new_full_contact_ends_sha256":digest(ends),"actual_new_exact_footprint_wind_envelope_sha256":digest(np.column_stack((lo,hi))),"scope":"Actual verified current R6 original root source keys and retained original grass exactly replayed. Genuine new folded curved living turf from fixed irregular ecological clumps outside root collar. Exact native piecewise planar XY oriented soil cell lower bounds for entire physical triangle footprint and original full wind envelope. Conservative physical root contact 39 dates. No original ground/grass/donor/clock changed, no Blender or optical acceptance."};f=P/f"{k}-Actual-R6-Living-Meadow-Folded-Blades-True-Floor-Contact-v3-Proof.json"
 with f.open("x")as q:json.dump(j,q,sort_keys=True,indent=2);q.write("\n")
 print(k,len(rows),active,len(records),len(oldadult),new_area_proxy/old_area_proxy,sha(f),flush=True)
if __name__=="__main__":run(sys.argv[1])
