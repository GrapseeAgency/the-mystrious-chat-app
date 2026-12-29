"""Actual raw material node feasibility: why fresh juvenile attachment
on original leaf witness may lie inside another actual wood host. True
closed source ray seat both fans, outside measured other original wood
volumes. Same original station first, then bounded same internode; no
leaf geometry or prior source moved. Actual full actor contact later."""
import sys,json
from pathlib import Path
import numpy as np
import vtk
from vtk.util.numpy_support import numpy_to_vtk
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,unit,hits
from compose_dec28_jac_fresh_mature_static_canopy_seasonal_v3 import wire
from compose_dec29_silk_jac_fresh_combined_juvenile_adult_stage_broad_v1 import load
from compose_dec29_jac_actual_lower_living_branch_cohort_v1 import poly
PINS={'silk':'7cab8168e3422b543abd93ab3391cb10f27fed9c3e103edf0516557298410782','jac':'6cb763b2042285e8008cb4baae38ae3f86cdcff1047aa6c0446f03152015d'}
def main(s,out):
 f=362.;files,recs,ca,cj,wood,S=load(s,f);p=need(D/f'dec29-{s}-fresh-combined-juvenile-adult-stage-host-f362-v1/{s}-fresh-combined-juvenile-adult-stage-host-receipt.json',PINS[s]);J=json.loads(p.read_bytes());Y=np.load(files[5]);k=int(np.flatnonzero(Y['source_age_frames']==f)[0]);idx={r['id']:r for r in recs};bad={}
 for r in J['actual_rows']:
  if r['actual_scope_pass']or r['actual_first_nonseat_contact']is None:continue
  bad.setdefault(r['actual_actor'],set()).add(r['actual_first_nonseat_contact'][0])
 metrics=[];paths={}
 def sdf(ax,fan):
  key=(ax,fan)
  if key not in paths:
   q=vtk.vtkImplicitPolyDataDistance();q.SetInput(poly(wood[ax],wire(*S[ax],fan)));paths[key]=q
  return paths[key]
 for id,other in bad.items():
  rec=idx[id];assert rec['cohort']=='fresh_later_juvenile';host=rec['host'];i=rec['source_index'];u=float(Y['actual_source_station'][i]);pet=float(Y['actual_new_material_radius_and_petiole'][k,i,1]);w=wood[host].reshape(*S[host],3);cc=w.mean(1);ht=[wood[host][wire(*S[host],fan)]for fan in(0,1)];allstation=Y['actual_source_station'][Y['actual_source_axis']==host];upper=float(min([1.]+[x for x in allstation if x>u+1e-9]));lower=float(max([0.]+[x for x in allstation if x<u-1e-9]));maxu=(u+upper)/2;minu=(u+lower)/2
  j=min(len(cc)-2,int(u*(len(cc)-1)));t=u*(len(cc)-1)-j;c0=cc[j]*(1-t)+cc[j+1]*t;T0=unit(cc[j+1]-cc[j]);rad0=rec['loc']-c0;rad0=unit(rad0-T0*(rad0@T0));w0=unit(np.cross(T0,rad0));start=[];candidates=[]
  for ax in sorted(other):
   if ax==host:continue
   start.append([ax,[float(sdf(ax,fan).EvaluateFunction(rec['loc']))for fan in(0,1)]])
  for st in np.unique([u]+np.linspace(u,maxu,5).tolist()+np.linspace(u,minu,3).tolist()):
   j=min(len(cc)-2,int(st*(len(cc)-1)));t=st*(len(cc)-1)-j;c=cc[j]*(1-t)+cc[j+1]*t;T=unit(cc[j+1]-cc[j]);rad=rad0-T*(rad0@T);rad=unit(rad);right=unit(np.cross(T,rad))
   for deg in (0.,7.5,-7.5,15.,-15.,22.5,-22.5,30.,-30.,45.,-45.,60.,-60.,90.,-90.,135.,-135.,180.):
    theta=np.radians(deg);ray=unit(rad*np.cos(theta)+right*np.sin(theta));e=[hits(v,c,ray)for v in ht]+[hits(v,c,-ray)for v in ht]
    if not all(len(x)%2 for x in e):continue
    r0=min(float(e[0][0]),float(e[1][0]));ifpet=min(pet,.32*r0);seat=c+ray*(r0-.65*ifpet);ds=[float(sdf(ax,fan).EvaluateFunction(seat))for ax in sorted(other)if ax!=host for fan in(0,1)];mind=min(ds)if ds else 999.
    if mind>ifpet*.5:candidates.append(dict(source_station=float(st),source_station_delta=float(st-u),actual_azimuth_degrees=deg,actual_outside_external_wood_min_signed_distance_m=mind,actual_finite_root_radius_m=ifpet,actual_true_seat_world=seat.tolist()))
  candidates.sort(key=lambda x:(abs(x['source_station_delta'])>1e-9,abs(x['source_station_delta']),abs(x['actual_azimuth_degrees']),-x['actual_outside_external_wood_min_signed_distance_m']));metrics.append(dict(actual_source_actor=id,actual_original_station=u,actual_neighbor_internode_bounds=[minu,maxu],actual_original_external_wood_signed_distance_m=start,actual_same_station_feasible_count=sum(abs(x['source_station_delta'])<1e-9 for x in candidates),actual_bounded_internode_feasible_count=len(candidates),actual_first_feasible_rows=candidates[:18]));print(s,id,start,metrics[-1]['actual_same_station_feasible_count'],len(candidates),flush=True)
 assert not out.exists();out.mkdir();r=out/f'{s}-f362-juvenile-buried-node-physical-feasibility-receipt.json';r.write_text(json.dumps(dict(scope='Distinct V2 corrects receipt source path shadow; V1 partial receipt absent. Actual fresh source actor material node feasibility against real old wood at f362, both source fans true signed distances and actual physical ray. Only potential seat feasibility, not whole body/peer clearance. Original old actor station retained; prospective bounded same-internode alternative explicit; actual source opposite pair cohort must share same new node if ever moved.',source_hashes={str(v.relative_to(R)):sha(v)for v in(*files,p)},actual_rows=metrics),indent=2)+'\n');print(sha(r),flush=True)
if __name__=='__main__':main(sys.argv[1],Path(sys.argv[2]))
