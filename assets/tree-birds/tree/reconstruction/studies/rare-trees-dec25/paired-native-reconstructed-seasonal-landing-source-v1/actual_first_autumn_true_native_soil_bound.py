#!/usr/bin/env python3
"""Refine the actual first-autumn source plan against the actual saved
native soil mesh, not analytic grade alone. Both possible quad
triangulations covered by a conservative Hessian bound and actual
float32 native soil positions. Original root clearance only improves on
upward microscopic seat correction, all original IDs and XY preserved.
No Blender launch or native GN changes."""
import argparse,hashlib,json,math,sys
from pathlib import Path
import numpy as np
from extract_reconstructed_saved_clock_and_donors import Native,need,sha,digest,arrsha
from actual_saved_clock_first_autumn_landing import grade,rotation,max_edge,HESSIAN
NAME="Continuous textured near soil through far meadow"
def actual_soil(native):
 r=native.mesh(NAME);u=np.asarray([-220,-150,-98,-65,-43,-29,-19,-12,-9,-7,*np.linspace(-5.5,5.5,96),7,9,12,19,29,43,65,98,150,220],np.float64);N=len(u)
 # Actual Blender Mesh source author creates exactly this grid, read raw
 # stored CustomData position and corner topology.
 nv=native.i32(r,"Mesh","totvert");nf=native.i32(r,"Mesh","totpoly");nl=native.i32(r,"Mesh","totloop")
 need((nv,nf,nl)==(N*N,(N-1)*(N-1),4*(N-1)*(N-1)),"actual stored original soil grid topology counts")
 raw=native.layer(r,"vdata","position",nv*12);xyz=np.frombuffer(raw,dtype="<f4").reshape(N,N,3)
 expected=np.asarray([(x,y,float(.008*math.cos(.71*x+.48*y)-.008+.026*math.sin(.14*x)*math.sin(.12*y)-.016*(1-math.exp(-.22*(x*x+y*y)))))for y in u for x in u],np.float32).reshape(N,N,3)
 need(np.array_equal(xyz,expected),"actual stored soil triangle-grid position exact original author")
 loops=native.layer(r,"ldata",".corner_vert",nl*4);f=np.asarray([(y*N+x,y*N+x+1,(y+1)*N+x+1,(y+1)*N+x)for y in range(N-1)for x in range(N-1)],dtype="<i4")
 need(loops==f.tobytes(),"actual exact native soil quad corner topology")
 off=native.payload(native.u64(r,"Mesh","*poly_offset_indices"),size=4*(nf+1))
 need(off==np.arange(0,4*(nf+1),4,dtype="<i4").tobytes(),"actual native soil face offset topology")
 g=xyz[:,:,2].astype(float);uf=xyz[0,:,0].astype(float);round_error=float(np.max(np.abs(g-grade(uf[None,:],uf[:,None]))))
 return uf,round_error,{"actual_native_vertices":nv,"actual_native_quads":nf,"actual_native_position_sha256":digest(raw),"actual_native_corner_sha256":digest(loops),"actual_native_face_offset_sha256":digest(off),"float32_actual_soil_vertex_vs_analytic_max_error_m":round_error,"grid_station_count":N,"near_grid_spacing_m":float(np.max(np.diff(uf[(uf>=-5.5)&(uf<=5.5)])))}
def patch_bound(v,u,round_error):
 lo=v.min(0);hi=v.max(0);bounds=[]
 for k in range(2):
  i=max(0,int(np.searchsorted(u,lo[k],side="right")-1));j=min(len(u)-2,int(np.searchsorted(u,hi[k],side="left")))
  need(i<=j and lo[k]>=u[0] and hi[k]<=u[-1],"entire actual donor footprint on native ground grid")
  bounds.append(float(np.diff(u)[i:j+1].max()))
 # Any point in either triangulation of the actual grid cell has error
 # <= .5*Hessian*(cell diagonal)^2 plus actual stored f32 vertex error.
 return .5*HESSIAN*(bounds[0]**2+bounds[1]**2)+round_error,bounds
def main():
 p=argparse.ArgumentParser();p.add_argument("--species",choices=("sweetgum","ginkgo"),required=True);p.add_argument("--master",type=Path,required=True);p.add_argument("--master-sha",required=True)
 p.add_argument("--cache",type=Path,required=True);p.add_argument("--cache-sha",required=True);p.add_argument("--stock-source",type=Path,required=True);p.add_argument("--v1",type=Path,required=True);p.add_argument("--v1-proof-sha",required=True);p.add_argument("--out",type=Path,required=True);a=p.parse_args()
 need(not a.out.exists() and sha(a.master)==a.master_sha,"actual unchanged native master and fresh proof")
 prev=a.v1/"First-Autumn-Aggregate-Source-Proof.json";need(sha(prev)==a.v1_proof_sha,"exact current actual original source landing plan")
 v1=json.loads(prev.read_bytes());need(v1["actual_native_master_sha256"]==a.master_sha and v1["actual_source_cache_sha256"]==a.cache_sha and v1["all_eligible_root_and_true_donor_terrain_bounds_clear"],"same actual previous root/analytic ground source")
 cm=a.cache/"Reconstructed-Cambial-Source-Cache.json";need(sha(cm)==a.cache_sha,"same actual source cache");m=json.loads(cm.read_bytes());org=a.cache/"Original-Organ-Rows.json"
 need(sha(org)==m["members"][org.name]["sha256"] and sha(a.stock_source/"botanical_geometry.py")==m["original_stock_source_sha256"]["botanical_geometry.py"],"same original exact native donor and actor rows")
 sys.path.insert(0,str(a.stock_source));from botanical_geometry import lamina
 L,R=json.loads(org.read_bytes());native=Native(a.master,a.master_sha);u,round_err,soil=actual_soil(native)
 a.out.mkdir(mode=0o700);metrics=[];total=0
 for rec in v1["actor_plans"]:
  f=a.v1/rec["name"];need(sha(f)==rec["sha256"],"exact previous actual landing source actor")
  data=json.loads(f.read_bytes());i=data["variant"];mode=data["mode"];rows=[r for r in L if r["variant"]==i and (r["spur"]==-1)==(mode=="nursery")]
  V,F,M=lamina(a.species,i,mode=="nursery") if a.species=="sweetgum" else lamina(a.species,i);V=np.asarray(V,np.float32)
  D=max_edge(V,F);outrows=[];n=0
  for q in data["actual_first_autumn_planned_rows"]:
   z=rows[q["actual_native_actor_row"]];need(z["index"]==q["stable_id"] and z["host"]==q["original_host"],"exact original actor identity")
   phase=float(np.float32(z["phase"]));scale=q["source_frozen_release_scale"];rot=rotation(.14*math.sin(phase),.12*math.sin(phase*13.),math.tau*phase)
   donor=(V.astype(float)@rot.T)*scale;old=np.asarray(q["source_new_f32_ground_m"],np.float32);xy=donor[:,:2]+old[:2]
   terrain_bound,cell=patch_bound(xy,u,round_err);donor_bound=.5*HESSIAN*(D*scale)**2
   target=float(np.max(grade(xy[:,0],xy[:,1])-donor[:,2])+terrain_bound+donor_bound+.0002)
   seat=old.copy();seat[2]=np.float32(max(float(old[2]),target))
   if float(seat[2])<target:seat[2]=np.nextafter(seat[2],np.float32(np.inf))
   floor=float(np.min(donor[:,2]+float(seat[2])-grade(xy[:,0],xy[:,1]))-terrain_bound-donor_bound)
   delta=float(seat[2]-old[2]);need(floor>=.000199 and delta>=0. and np.array_equal(seat[:2],old[:2]),"actual full donor triangles above exact saved terrain upper envelope")
   n+=delta>0;qq=dict(q);qq["source_previous_analytic_ground_m"]=old.astype(float).tolist();qq["source_new_f32_ground_m"]=seat.astype(float).tolist()
   qq["actual_native_soil_cell_max_span_m"]=cell;qq["actual_native_soil_quad_triangle_upper_error_bound_m"]=terrain_bound;qq["source_full_donor_vs_actual_native_soil_min_clearance_bound_m"]=floor;qq["source_actual_native_soil_microseat_raise_m"]=delta
   qq["actual_entire_donor_vs_root_top_clearance_m"]=q["actual_entire_donor_vs_root_top_clearance_m"]+delta
   outrows.append(qq)
  data["actual_first_autumn_planned_rows"]=outrows;data["actual_native_soil_triangle_upper_bound_proved"]=True;data["source_previous_actor_proof_sha256"]=rec["sha256"]
  p0=a.out/rec["name"].replace(".json","-Actual-Native-Soil.json");p0.write_text(json.dumps(data,sort_keys=True,indent=2)+"\n")
  total+=len(outrows);metrics.append({"name":p0.name,"sha256":sha(p0),"bytes":p0.stat().st_size,"actual_eligible_rows":len(outrows),"microseat_rows_raised":n,
  "max_microseat_raise_m":max((q["source_actual_native_soil_microseat_raise_m"]for q in outrows),default=0.),
  "min_actual_entire_donor_native_soil_clear_bound_m":min((q["source_full_donor_vs_actual_native_soil_min_clearance_bound_m"]for q in outrows),default=None),
  "min_actual_entire_donor_root_clear_bound_m":min((q["actual_entire_donor_vs_root_top_clearance_m"]for q in outrows),default=None)})
 need(total==v1["actual_first_autumn_total_eligible_original_rows"] and sha(a.master)==a.master_sha,"all exact source original landing rows and native immutable")
 proof={"schema":"anuxeve.reconstructed-native.actual-first-autumn-native-soil-v2","species":a.species,"actual_native_master_sha256":a.master_sha,"actual_source_cache_sha256":a.cache_sha,
 "actual_analytic_and_root_swept_v1_source_sha256":a.v1_proof_sha,"actual_native_soil_mesh":soil,"actual_all_landing_eligible_rows":total,"actor_plans":metrics,
 "all_actual_full_donor_triangle_vs_real_native_soil_and_previous_root_clear":True,
 "scope":"Original stored native physical terrain vertices/quads exact, both possible actual grid triangulations full donor conservative bound. Preserved actual original root-swept first-autumn source plans, all IDs/XY and frozen scales. Source-only; GN and optical acceptance separate."}
 p0=a.out/"First-Autumn-Actual-Native-Soil-Aggregate-Proof.json";p0.write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n");print(sha(p0),total,max(q["max_microseat_raise_m"] for q in metrics))
if __name__=="__main__":main()
