"""Exact original native adult donor geometry/host and actual soil grid.
True mature settled leaf source field uses actual same released leaf scale,
nonfloating terrain contact with a conservative entire donor triangle
Lipschitz bound and real existing root contact. No native launcher/write."""
from __future__ import annotations
import sys,json,hashlib,math
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;B=P.parent;sys.path[:0]=[str(B/"first-cycle-juvenile-r6-current-lineage-source-study"),str(B/"paired-native-r7-curved-true-root-surface-source-study"),str(B/"paired-petiole-living-seats-variable-source-study"),str(B/"paired-r5-rounded-buttress-source-study"),str(B/"paired-r6-real-rounded-root-grade-source-study"),str(B/"grounded-cambial-pair-v52-v41-source")]
from actual_r6_mature_litter_donor_floor_census import oldground,sm,digest,sha
from r6_living_side_root_body_v2 import soil_grid,soil_floor_bounds
from grounded_root_relief import grade
from actual_petiole_lifetime_frame_source import rot,read_inputs,R3
from selective_native_key_read import extract_keys
from first_cycle_native_true_ground_contact import root_contact,cell_bound
from exact_local_crossing import local_face_triangles
from grounded_root_relief import source_arrays
GROUND="mature_exact_ground_contact";ENABLE="mature_actual_release_enable"
def floor_lipschitz(u,grid):
 # Actual native original non-planar soil-grid quads are rendered as one
 # of the two possible triangle pairs. Every affine slope computed from
 # their real four source corners. Max of both possible continuous
 # interpolants is globally Lipschitz with the same true bound.
 a=grid[:-1,:-1];b=grid[:-1,1:];c=grid[1:,1:];d=grid[1:,:-1];dx=np.diff(u)[None,:];dy=np.diff(u)[:,None];gx0=(b-a)/dx;gx1=(c-d)/dx;gy0=(d-a)/dy;gy1=(c-b)/dy
 return float(np.maximum.reduce([np.hypot(gx0,gy0),np.hypot(gx0,gy1),np.hypot(gx1,gy0),np.hypot(gx1,gy1)]).max())
def donor_diameter(v,faces):
 # True maximum of all vertex pairs within each actual source polygon
 # bounds every possible source donor loop triangle's physical diameter.
 mx=0.
 for f in faces:
  p=v[np.asarray(f,np.int32)].astype(float);mx=max(mx,float(np.linalg.norm(p[:,None,:]-p[None,:,:],axis=2).max()))
 return mx
def fields(kind,rows,adult,coords,faces,roottri):
 coords=np.asarray(coords,np.float32);u=soil_grid();grid=grade(u[None,:],u[:,None]);assert abs(grid[70,51]-grade(u[51],u[70]))<1e-15
 L=floor_lipschitz(u,grid);D=donor_diameter(coords,faces);old=oldground(rows,adult);out=old.copy();host=np.asarray([q["host"]for q in rows],np.int32);birth=np.asarray([q["age"]for q in rows],np.float32).astype(float);size=np.asarray([q["scale"]for q in rows],np.float32).astype(float);phase=np.asarray([q["phase"]for q in rows],np.float32).astype(float);stable=np.asarray([q["index"]for q in rows],np.int32);eligible=sm(birth,birth+.071,1.)*sm(.055,.175,adult[host,2].astype(float));scale=eligible*size;active=np.flatnonzero(scale>.018)
 q=adult[roottri].astype(float);lo=q[:,:,:2].min(1);hi=q[:,:,:2].max(1);low=cell_bound(u,grid,lo,hi,"min");keep=q[:,:,2].max(1)>low-.0003;root=[(1.,q[keep],lo[keep]-.002,hi[keep]+.002)];rmn=lo[keep].min(0)-.003;rmx=hi[keep].max(0)+.003
 gaps=[];oldgaps=[];shifts=[];rootrests=[];wood_avoidance=[];bounding_exit=0;rootcheck=0;V=coords.astype(float)
 for st in range(0,len(active),128):
  ix=active[st:st+128];ph=phase[ix];R=rot(np.column_stack((.14*np.sin(ph),.12*np.sin(ph*13.),ph*math.tau)));d=np.einsum("nij,kj->nki",R,V)*scale[ix,None,None];xy=d[:,:,:2]+old[ix,None,:2].astype(float);mn=xy.min(1)-.00025;mx=xy.max(1)+.00025;near=np.flatnonzero(np.all((mn<=rmx)&(mx>=rmn),axis=1));contact=np.full(len(ix),-1.,float);xy0=old[ix,:2].astype(float).copy()
  for j in near:
   rootcheck+=1;src=xy0[j].copy();travel=src-adult[host[ix[j]],:2].astype(float);travel/=max(np.linalg.norm(travel),1e-12);cands=[]
   def try_xy(z,reason):
    C=d[j,:,:2]+z;bd=(C.min(0)-.00025,C.max(0)+.00025)
    if np.any(bd[1]<rmn)or np.any(bd[0]>rmx):top=-1.
    else:top=root_contact(bd,root,u,grid,1.,1.)
    floor=float(cell_bound(u,grid,np.asarray([bd[0]]),np.asarray([bd[1]]),"max")[0]);clear=top<=floor+.0003;cands.append((clear,float(np.linalg.norm(z-src)),z,C,top,reason));return clear
   safe=False
   for step in (0.,.025,.05,.075,.10,.125,.15,.20,.25):
    if try_xy(src+step*travel,"original fall drift"):safe=True;break
   # A leaf cannot be left hovering against a 1m-high trunk merely
   # because conservative root triangles share its footprint. A real
   # fall hitting woody tissue deflects to the neighboring clear soil.
   # Choose the nearest locally clear alternative around the actual root
   # envelope; do not invent a camera-facing ground location.
   if not safe:
    normal=src-(rmn+rmx)*.5;normal/=max(np.linalg.norm(normal),1e-12)
    if np.linalg.norm(normal)<.5:normal=travel
    dirs=[normal]
    for a0 in (.55,-.55,1.05,-1.05,1.55,-1.55,math.pi):
     cs,sn=math.cos(a0),math.sin(a0);dirs.append(np.array([cs*normal[0]-sn*normal[1],sn*normal[0]+cs*normal[1]]))
    for step in (.08,.13,.19,.26,.34,.43,.55,.68,.82):
     for direction in dirs:
      if try_xy(src+step*direction,"local physical wood deflection"):safe=True;break
     if safe:break
   if not safe:
    # Rigorous geometrically clear bounding exit. Among four cardinal
    # directions choose nearest exit for the entire actual physical donor
    # bbox. Real mature leaves can slide clear of a coarse trunk shoulder.
    l=d[j,:,:2].min(0);h=d[j,:,:2].max(0);c=[
     np.array([rmn[0]-(src[0]+h[0])-.012,0.]),np.array([rmx[0]-(src[0]+l[0])+.012,0.]),
     np.array([0.,rmn[1]-(src[1]+h[1])-.012]),np.array([0.,rmx[1]-(src[1]+l[1])+.012])]
    delta=min(c,key=lambda v:np.linalg.norm(v));assert try_xy(src+delta,"minimum true donor bounding exit");bounding_exit+=1;safe=True
   clear,step,z,C,top,reason=next(x for x in cands if x[0]);xy[j]=C;xy0[j]=z
   assert clear and safe and step<1.8,"actual mature source physically clear old trunk/root at bounded near fall deflection"
   if step:shifts.append([int(stable[ix[j]]),float(step)]);wood_avoidance.append([int(stable[ix[j]]),float(step),reason])
  l,h=soil_floor_bounds(xy[:,:,0],xy[:,:,1]);need=np.max(h-d[:,:,2],axis=1)+L*D*scale[ix]+.00035
  safe=np.maximum(need,np.where(contact>-1.,contact-d[:,:,2].min(1)+.00035,need));rawz=safe.astype(np.float32)
  # All donor points and faces above true original ground. Bound:
  # for any point in source donor triangle, its source terrain upper
  # height differs from barycentric vertex height by at most L*diameter.
  # Triangle z is affine. Hence max(vertex_floor-z) + L*D is rigorous.
  # Include f32 save rounding and real root physically raised surfaces.
  out[ix,:2]=xy0.astype(np.float32);out[ix,2]=rawz
  y=d[:,:,:2]+out[ix,None,:2].astype(float);_,ht=soil_floor_bounds(y[:,:,0],y[:,:,1]);gap=np.min(d[:,:,2]+out[ix,2,None].astype(float)-ht,axis=1)
  assert np.all(gap>=L*D*scale[ix]+.00034),"whole donor triangular ground clearance bound"
  gaps.extend(gap.tolist());original=d+old[ix,None,:].astype(float);_,h0=soil_floor_bounds(original[:,:,0],original[:,:,1]);oldgaps.extend(np.min(original[:,:,2]-h0,axis=1).tolist())
 w={"species":kind,"actual_original_rows":len(rows),"actual_mature_released_eligible_rows":len(active),"actual_source_original_skin_host_and_stable_ids_sha256":digest(stable),"actual_original_sampled_old_mature_eligible_rows":int(np.count_nonzero((stable%4==0)&(scale>.018))),"actual_exact_original_ground_field_sha256":digest(old),"actual_exact_mature_new_ground_field_sha256":digest(out),"actual_same_original_release_enable_field_sha256":digest(eligible.astype(np.float32)),"actual_original_donor_max_surface_triangle_diameter_m":D,"actual_native_terrain_global_lipschitz_slope_bound":L,"actual_old_adult_source_floor_gap_percentiles":np.quantile(oldgaps,[0,.01,.1,.5,.9,.99,1]).tolist(),"actual_new_ground_contact_floor_gap_percentiles":np.quantile(gaps,[0,.01,.1,.5,.9,.99,1]).tolist(),"actual_clear_ground_root_footprint_candidate_rows":rootcheck,"actual_near_root_drift_adjustments":shifts,"actual_real_root_rest_stable_ids":rootrests,"actual_physical_wood_deflection_records":wood_avoidance,"actual_minimum_root_bounding_exits":bounding_exit,"actual_max_wood_avoidance_shift_m":max((q[1]for q in wood_avoidance),default=0.),"actual_new_zero_foreign_ground_vertex_penetration":True,"scope":"Actual same original leaf donor and emitted mature scale. Exact global maximum physical original soil-grid affine gradient bounds every possible triangle interpolation; each actual donor triangle remains above it, source near real existing exposed root footprint moves by bounded nearest actual physical wood deflection to clear original soil. No tall trunk-rest hovering. Native and optics separate."}
 return out,eligible.astype(np.float32),w
def run(k):
 assert np.__version__=="2.2.4"
 _,_,meta,dense,off,flat,roles,hosts,spec=read_inputs(B,k);from botanical_geometry import lamina
 n=json.loads((B/"paired-r6-side-root-mantle-matched-optical-source"/"Paired-R6-Actual-Native-Local-Neutral-Proof.json").read_bytes())[k]["actual_master"];stem="Autumn-Gold-Ginkgo-Living-Crests-and-Fissures-v5.2r6"if k=="ginkgo"else"American-Sweetgum-Living-Crests-and-Fissures-v4.1r6";base="autumn-gold-ginkgo-v52r6-living-crests-and-fissures"if k=="ginkgo"else"american-sweetgum-v41r6-living-crests-and-fissures";a=B/(base+"-native-author-first")/(stem+".blend");r=B/(base+"-native-reopen-first")/"Native-Lifecycle-Readback.json";keys,p=extract_keys(a,r,n,[19]);adult=keys[19];roots,rids,trunk,_=source_arrays(meta,dense,off,flat);tri,_=local_face_triangles(len(adult),off,flat,rids,trunk[:10][trunk[:10]>=0]);cache=B/R3[k]["cache"]/"Original-Organ-Rows.json";rows=[q for q in json.loads(cache.read_bytes())[0]if q["spur"]!=-1]
 check=P/f"{k}-Actual-R6-Mature-Litter-Donor-Soil-Source-Census.json";old=json.loads(check.read_bytes());rs=[]
 for i in range(4):
  v,fo,mt=lamina(k,i);coords=np.asarray(v,np.float32);assert digest(coords)==old["exact_native_donor_and_old_ground_field_matches"][f"actual_original_donor_{i}"]["sha256"]
  q=[r for r in rows if r["variant"]==i];land,elig,w=fields(k,q,adult,coords,fo,tri);assert w["actual_exact_original_ground_field_sha256"]==old["exact_native_donor_and_old_ground_field_matches"][f"actual_old_mature_live_ground_{i}"]["sha256"];w["variant"]=i;rs.append(w)
  print(k,i,"eligible",w["actual_mature_released_eligible_rows"],"root",w["actual_clear_ground_root_footprint_candidate_rows"],"new gap",w["actual_new_ground_contact_floor_gap_percentiles"],flush=True)
 rb=json.loads(r.read_bytes());d={"schema":"anuxeve.rare-tree.r6-mature-adult-donor-ground-physical-contact-source.v1","species":k,"actual_native_exact_current_R6":p,"actual_existing_native_census_sha256":sha(check),"actual_original_ground_field_source_authentication":old["exact_native_donor_and_old_ground_field_matches"],"actual_four_original_donor_variant_contact_witnesses":rs,"actual_mature_released_eligible_rows":sum(q["actual_mature_released_eligible_rows"]for q in rs),"actual_mature_existing_native_alive_f506":next(x["native_organ_counts"].get("leaf",0)for x in rb["frames"]if x["frame"]==506),"actual_sampled_mature_same_release_eligible":sum(q["actual_source_original_skin_host_and_stable_ids_sha256"] is not None and q["actual_original_sampled_old_mature_eligible_rows"]for q in rs),"scope":"All actual mature original rows, exact native old donor geometry and old landing field DATA matched. Source field true mature settled donor contact and correct same physical release scale; no native actor, old source edit, transfer or optical acceptance."}
 f=P/f"{k}-Actual-R6-Mature-Physical-Ground-Contact-Source-v2-Proof.json"
 with f.open("x")as z:json.dump(d,z,sort_keys=True,indent=2);z.write("\n")
 print(k,sha(f),d["actual_mature_released_eligible_rows"],d["actual_mature_existing_native_alive_f506"],flush=True)
if __name__=="__main__":run(sys.argv[1])
