#!/usr/bin/env python3
"""Actual first autumn source release and conservative donor terrain/root
seating for newly reconstructed S/G native source. Use exact saved native
Bezier clock and native donor/actor source data, independent raw shape-key
stock proof, actual welded source triangles and source wind bounds.
No native actor mutation or render. All planned rows retain original ID.
"""
import argparse,hashlib,json,math,sys,time
from pathlib import Path
import numpy as np
from extract_reconstructed_saved_clock_and_donors import Native,need,sha,digest,arrsha
HERE=Path(__file__).resolve().parent
BEZ=HERE.parent/"paired-native-r10C-first-year-true-donor-root-clear-source-study"
sys.path.insert(0,str(BEZ))
from actual_stored_bezier_vectorized import layout,evaluate
def sm(a,b,x):
 q=np.clip((x-a)/(b-a),0.,1.);return q*q*(3.-2.*q)
def grade(x,y):return .008*np.cos(.71*x+.48*y)-.008+.026*np.sin(.14*x)*np.sin(.12*y)-.016*(1-np.exp(-.22*(x*x+y*y)))
# Analytic global terrain Hessian norm bound:
# .008 * (.71^2 + .48^2) + .026 * (.14+.12)^2
# + .016 * .44 * max_{r^2>=0} (1+.44*r^2)e^{-.22*r^2}
# < .02/m. This bounds linear face interior terrain curvature without
# artificially lifting an entire settled leaf by its full height.
HESSIAN=.020
def wind(v,age,t,height):
 x,y,z=np.asarray(v,float).T;by=np.clip(z/height,0.,1.)**1.72
 tender=.046*sm(.08,1.65,z)*(1.-sm(.23,.53,age));w=.28*by+tender
 a=.63*np.sin(t*1.31-z*.27+x*.4);b=.25*np.sin(t*2.13+y*.73-z*.15);c=.12*np.sin(t*3.12+x*.71+y*.55)
 return np.asarray([x+w*(a+b+c),y+w*.42*np.sin(t*1.53+x*.70-z*.24),z]).T
def keypos(keys,ages,a,host):
 z=np.asarray(a,float);idx=np.clip(np.searchsorted(ages,z,side="right")-1,0,len(ages)-2)
 t=(z-ages[idx])/(ages[idx+1]-ages[idx]);v=np.empty((len(host),3),np.float32)
 # Actual input keys independently byte-exact against saved native. Linear
 # shape key interpolation and source formula, not arbitrary-frame exact
 # evaluated-layer Float32 identity claim.
 for i in range(len(ages)-1):
  sel=np.flatnonzero(idx==i)
  if not len(sel):continue
  h=host[sel];q=t[sel,None].astype(np.float32)
  v[sel]=keys[i][h]*(1.-q)+keys[i+1][h]*q
 return v
def prepare_geometry(cache,j):
 ages=np.array(j["keyages"],float);nv,nf,na,nl,nr=j["expected_source_counts"];meta=json.loads((cache/"Source-Geometry-Metadata.json").read_bytes())
 for n in ("Source-Geometry-Metadata.json","Dense-Vertex-Map.i32le","Face-Offsets.i32le","Face-Indices.i32le","Original-Organ-Rows.json"):
  need(sha(cache/n)==j["members"][n]["sha256"],"exact source native-stock-bound geometry member "+n)
 dense=np.fromfile(cache/"Dense-Vertex-Map.i32le",dtype="<i4");off=np.fromfile(cache/"Face-Offsets.i32le",dtype="<i4");flat=np.fromfile(cache/"Face-Indices.i32le",dtype="<i4")
 keys=[]
 for a in ages:
  n="Wood-Age-"+format(a,".3f").replace(".","p")+".f32le";p=cache/n;need(sha(p)==j["members"][n]["sha256"],"exact raw independently native-stocked shape key")
  keys.append(np.memmap(p,dtype="<f4",mode="r",shape=(nv,3)))
 # Complete actual low trunk 0..12 and all original root ring/collar faces.
 selected=np.zeros(nv,bool);tr=meta["axes"][0];q=dense[:13*tr["sides"]];selected[q[q>=0]]=True
 for b in meta["axes"]:
  if b["order"]!=-1:continue
  z=meta["offset"][b["id"]];q=dense[z:z+b["rings"]*b["sides"]];selected[q[q>=0]]=True
  for z in meta["collar_offsets"][b["id"]]:
   q=dense[z:z+b["sides"]];selected[q[q>=0]]=True
 tris=[]
 for i in range(nf):
  f=flat[off[i]:off[i+1]]
  if np.all(selected[f]):
   for k in range(1,len(f)-1):tris.append([f[0],f[k],f[k+1]])
 return ages,keys,np.asarray(tris,np.int32)
def root_sweeps(ages,keys,tri,height):
 scopes=[]
 for i in range(len(ages)-1):
  v=np.concatenate((keys[i][tri],keys[i+1][tri]),axis=1).astype(float);top=v[:,:,2].max(1)
  z=np.maximum(top,0.);w=.28*np.clip(z/height,0.,1.)**1.72+.046*sm(.08,1.65,z)*(1.-sm(.23,.53,ages[i]))
  lo=v[:,:,:2].min(1)-np.stack((w,w*.42),axis=1)-.00025;hi=v[:,:,:2].max(1)+np.stack((w,w*.42),axis=1)+.00025
  # All source triangular sweeps retained; neither broad root shape nor
  # grass/soil is substituted for actual original physical triangles.
  scopes.append((ages[i],ages[i+1],lo,hi,top))
 return scopes
def rotation(x,y,z):
 s,c=np.sin((x,y,z)),np.cos((x,y,z));sx,sy,sz=s;cx,cy,cz=c
 return np.array(((cz*cy,cz*sy*sx-sz*cx,cz*sy*cx+sz*sx),(sz*cy,sz*sy*sx+cz*cx,sz*sy*cx-cz*sx),(-sy,cy*sx,cy*cx)))
def max_edge(V,F):
 return max(float(np.linalg.norm(V[x]-V[y]))for f in F for x in f for y in f)
def settle(phase,scale,origin,age0,age1,V,F,sweeps,height):
 # Actual original rest pose formula and actual donor geometry. Stabilize
 # the new ground leaf in physical world without reusing adult-host seats.
 R=rotation(.14*math.sin(phase),.12*math.sin(phase*13.),math.tau*phase);v=(V.astype(float)@R.T)*scale
 D=max_edge(V,F)*scale
 # The original directional seed still supplies variation; travel is
 # proportional to actual release height for young/juvenile leaves.
 drift_strength=np.clip(math.sqrt(max(float(origin[2]),.025)/2.5),.16,1.35)
 drift=np.asarray((.87+.68*math.sin(17.2*phase)+.25*origin[2],.56*math.cos(16.3*phase)))*drift_strength
 nominal=origin[:2]+drift
 scopes=[x for x in sweeps if x[0]<=age1+1e-6 and x[1]>=age0-1e-6]
 need(scopes,"actual source root-swept interval through settled winter")
 m0=np.min(np.stack([x[2].min(0)for x in scopes]),axis=0);m1=np.max(np.stack([x[3].max(0)for x in scopes]),axis=0)
 bound=.5*HESSIAN*D*D+.00025
 def test(xy):
  xy=np.asarray(xy,np.float32).astype(float);p=v[:,:2]+xy;lo=p.min(0);hi=p.max(0);h=(grade(p[:,0],p[:,1])-v[:,2]).max()+bound
  seat=np.array((xy[0],xy[1],h),np.float32);zmin=float(v[:,2].min()+seat[2]);top=-1.
  if not (np.any(hi<m0)or np.any(lo>m1)):
   for _,_,l,r,t in scopes:
    ok=np.all((hi>=l)&(lo<=r),axis=1)
    if ok.any():top=max(top,float(t[ok].max()))
  floor=float(np.min(v[:,2]+seat[2]-grade(p[:,0],p[:,1])))
  return top<=zmin-.0001 and floor>=bound-.000001,seat,top,floor,zmin
 dr=drift/max(float(np.linalg.norm(drift)),1e-12)
 outward=nominal-(m0+m1)*.5;outward/=max(float(np.linalg.norm(outward)),1e-12)
 found=None
 for step in (0.,.025,.05,.075,.10,.15,.20,.30,.45,.65,.88,1.15):
  for ang in (0.,.55,-.55,1.1,-1.1,1.8,-1.8,math.pi):
   q=outward if np.linalg.norm(outward)>.5 else dr;cs,sn=math.cos(ang),math.sin(ang);dir=np.array((cs*q[0]-sn*q[1],sn*q[0]+cs*q[1]));ok,seat,top,floor,zmin=test(nominal+step*dir)
   if ok:found=(seat,top,floor,zmin);break
  if found is not None:break
 need(found is not None,"first-cycle physical donor cannot settle near actual swept roots")
 seat,top,floor,zmin=found;shift=float(np.linalg.norm(seat[:2]-nominal))
 need(shift<=1.151 and floor>=bound-.000001 and zmin-top>=.0001,"actual conservative donor triangle floor and swept root separation")
 return seat,{"actual_root_interval_count":len(scopes),"actual_nominal_landing_xy_m":nominal.astype(float).tolist(),"actual_nearby_root_clear_deflection_m":shift,"actual_entire_donor_vs_root_top_clearance_m":zmin-top,"actual_donor_vertex_floor_margin_m":floor,"actual_triangle_floor_minimum_bound_m":bound}
def main():
 p=argparse.ArgumentParser();p.add_argument("--species",choices=("sweetgum","ginkgo"),required=True)
 for n in ("master","clock-donor","author","stock","cache","stock-source","out"):p.add_argument("--"+n,type=Path,required=True)
 for n in ("master-sha","clock-donor-sha","author-sha","stock-sha","cache-sha"):p.add_argument("--"+n,required=True)
 a=p.parse_args();need(not a.out.exists(),"fresh source-only landing output")
 for q,h in ((a.master,a.master_sha),(a.clock_donor,a.clock_donor_sha),(a.author,a.author_sha),(a.stock,a.stock_sha)):
  need(sha(q)==h,"actual exact source input "+q.name)
 doc=json.loads(a.clock_donor.read_bytes());ar=json.loads(a.author.read_bytes());stock=json.loads(a.stock.read_bytes());cm=a.cache/"Reconstructed-Cambial-Source-Cache.json";need(sha(cm)==a.cache_sha,"exact source cache manifest")
 j=json.loads(cm.read_bytes());need(doc["actual_native_master_sha256"]==stock["master_sha256"]==ar["native_master_sha256"]==a.master_sha and doc["actual_native_source_cache_sha256"]==stock["actual_source_cache_sha256"]==a.cache_sha and stock["scope"]=="static","actual raw-stocked same saved source")
 # Bind every original 20 actual source arrays against independent native static readback.
 for x,y in zip(j["keyages"],stock["actual_static_source_stock"]["actual_20_native_shape_keys"]):
  n="Wood-Age-"+format(x,".3f").replace(".","p")+".f32le";need(y["age"]==x and y["sha256"]==j["members"][n]["sha256"],"actual independent native shape key identity")
 need(sha(a.stock_source/"botanical_geometry.py")==j["original_stock_source_sha256"]["botanical_geometry.py"],"exact original source donors")
 sys.path.insert(0,str(a.stock_source));from botanical_geometry import lamina
 from botanical_presets import SPEC
 spec=SPEC[a.species];ages,keys,tri=prepare_geometry(a.cache,j);sweep=root_sweeps(ages,keys,tri,spec["height"])
 curves=doc["actual_native_growth_season_fcurves"];g=layout(curves['["Growth age"]']["actual_native_key_rows"]);s=layout(curves['["Season clock"]']["actual_native_key_rows"])
 def actual_age(season):
  f=evaluate(s,season,1);return f,evaluate(g,f,0)
 L,R=json.loads((a.cache/"Original-Organ-Rows.json").read_bytes());native=Native(a.master,a.master_sha)
 a.out.mkdir(mode=0o700);total=0;metrics=[];t0=time.monotonic();fade=float(actual_age(np.asarray([1.32]))[1][0])
 for i in range(4):
  for mode,rows in (("leaf",[r for r in L if r["variant"]==i and r["spur"]!=-1]),("nursery",[r for r in L if r["variant"]==i and r["spur"]==-1])):
   if not rows:continue
   name=f"Leaf and falling cohort {i}" if mode=="leaf" else f"Nursery form {i}"
   old,old_land=native.actor(name,rows);need(old==doc["actual_exact_native_leaf_actors"][name],"actual stored native original actor rows")
   V,F,M=lamina(a.species,i,mode=="nursery") if a.species=="sweetgum" else lamina(a.species,i);V=np.asarray(V,np.float32)
   dn=f"Nursery-only fewer shallow lobes | {i}" if mode=="nursery" and a.species=="sweetgum" else f"True {a.species} leaf {i} | lamina and veins"
   need(arrsha(V)==doc["actual_exact_native_donor_variants"][dn]["actual_native_position_sha256"],"actual native donor vertex identity")
   ids=np.asarray([r["index"]for r in rows],np.int32);host=np.asarray([r["host"]for r in rows],np.int32);birth=np.asarray([r["age"]for r in rows],np.float32).astype(float);phase=np.asarray([r["phase"]for r in rows],np.float32).astype(float);size=np.asarray([r["scale"]for r in rows],np.float32)
   drop=spec["fall_base"]+phase*spec["fall_spread"];duration=spec["fall_time"]*(.76+.24*phase);f,age=actual_age(drop);_,arrival=actual_age(drop+duration)
   origin=wind(keypos(keys,ages,age,host),age,f/24.,spec["height"])
   enable=(1.-sm(.30,.50,age)) if mode=="nursery" else sm(birth,birth+.071,age)*sm(.055,.175,origin[:,2])
   scale=(size*enable).astype(np.float32);active=np.flatnonzero(scale>.018);outrows=[]
   if mode=="leaf":need(not np.any((birth>=age)&(scale>.018)),"no future unborn prior litter source row")
   for k in active:
    seat,w=settle(float(phase[k]),float(scale[k]),origin[k],float(arrival[k]),fade,V,F,sweep,spec["height"])
    old_dist=float(np.linalg.norm(old_land[k,:2]-origin[k,:2]));new_dist=float(np.linalg.norm(seat[:2]-origin[k,:2]))
    outrows.append({"actual_native_actor_row":int(k),"stable_id":int(ids[k]),"original_host":int(host[k]),"actual_saved_clock_release_frame":float(f[k]),"source_release_age":float(age[k]),
    "source_arrival_age":float(arrival[k]),"source_frozen_release_origin_m":origin[k].astype(np.float32).astype(float).tolist(),"source_frozen_release_scale":float(scale[k]),"source_new_f32_ground_m":seat.astype(float).tolist(),
    "actual_previous_native_ground_m":old_land[k].astype(float).tolist(),"actual_previous_release_to_ground_xy_m":old_dist,"source_new_release_to_ground_xy_m":new_dist,**w})
   d={"species":a.species,"variant":i,"mode":mode,"actual_original_actor_name":name,"actual_actor_source_row_count":len(rows),"actual_original_actor_ids_sha256":arrsha(ids),"actual_original_actor_host_sha256":arrsha(host),
      "actual_first_autumn_eligible_rows":len(active),"source_original_noneligible_rows":len(rows)-len(active),"actual_first_autumn_planned_rows":outrows}
   file=a.out/f"{a.species}-{mode}-{i}-First-Autumn-Landing.json";file.write_text(json.dumps(d,sort_keys=True,indent=2)+"\n")
   total+=len(active);metrics.append({"name":file.name,"sha256":sha(file),"bytes":file.stat().st_size,"actual_eligible_rows":len(active),"actual_old_mean_xy_travel_m":float(np.mean([q["actual_previous_release_to_ground_xy_m"]for q in outrows]))if len(active) else None,"source_new_mean_xy_travel_m":float(np.mean([q["source_new_release_to_ground_xy_m"]for q in outrows]))if len(active) else None,
   "source_minimum_entire_donor_vs_root_top_m":min((q["actual_entire_donor_vs_root_top_clearance_m"]for q in outrows),default=None),"source_maximum_root_clear_deflection_m":max((q["actual_nearby_root_clear_deflection_m"]for q in outrows),default=None)})
   print(name,len(active),metrics[-1]["actual_old_mean_xy_travel_m"],metrics[-1]["source_new_mean_xy_travel_m"],flush=True)
 need(total>0,"actual first autumn eligible original organ rows")
 proof={"schema":"anuxeve.reconstructed-native.actual-saved-clock-first-autumn-landing-source-v1","species":a.species,"actual_native_master_sha256":a.master_sha,"actual_clock_donor_actor_receipt_sha256":a.clock_donor_sha,"actual_native_static_stock_sha256":a.stock_sha,"actual_source_cache_sha256":a.cache_sha,
 "actual_original_root_trunk_source_triangles":len(tri),"actual_source_root_sweep_age_intervals":len(sweep),"actual_first_autumn_total_eligible_original_rows":total,"source_actual_triangle_floor_hessian_bound":HESSIAN,"actual_source_first_winter_fade_age":fade,
 "actor_plans":metrics,"all_eligible_root_and_true_donor_terrain_bounds_clear":True,"elapsed_s":round(time.monotonic()-t0,3),"scope":"Actual stored native Bezier clock, independently native-stocked source shape arrays, original exact donor/actor source rows and conservative full interpolated root triangle wind-swept AABBs. Source first-cycle landing/scale/origin plan only; no native GN application/in-flight collision/optical acceptance."}
 q=a.out/"First-Autumn-Aggregate-Source-Proof.json";q.write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
 print(sha(q),total,flush=True)
if __name__=="__main__":main()
