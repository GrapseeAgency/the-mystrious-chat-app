"""Dense source-only physical root-tip grade audit, actual native planned
shape dates and their linear in-between interpolation. Both possible
terrain quad diagonals; no Blender or native/image run."""
import argparse,hashlib,json,sys
from pathlib import Path
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--engine',type=Path,required=True);p.add_argument('--species',required=True,choices=['rhododendron-arboreum','camellia-japonica']);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 E=a.engine.resolve();doc=json.loads((D/'prepared-source-hashes.json').read_text());assert all(sha(E/n)==h for n,h in doc['prepared_source_sha256'].items()) and not a.output.exists();sys.path.insert(0,str(E))
 from plant_graph import graph
 from native_anatomy import shape_frames
 from vascular_skin_final import Skin
 from root_refinement import RootTerrain
 from surface_floor import MeshGrade
 c,axes,sites=graph(a.species);skin=Skin(c,axes,a.species);root_ids={x.id for x in axes if x.kind=='root'}
 skin.plans={i:p for i,p in skin.plans.items() if i in root_ids|{0}}
 skin.descriptors=[t for t in skin.descriptors if t[0] in root_ids and t[1]==len(skin.plans[t[0]]['us'])-1]
 assert len(skin.descriptors)==16*len(root_ids)
 grd=RootTerrain(c,axes);g=grd.grid();grade=MeshGrade(g,[(x,y,grd.height(x,y)) for x in g for y in g])
 fs=shape_frames();table={f:skin.positions(f) for f in fs};witness=[];holds=[];samples=0
 maxima={i:(-999.,0.,-1) for i in root_ids}
 # Native raw shape weights are linear between neighboring source states.
 # The grade intersection of each moving tip vertex is checked twice per
 # calendar source frame in actual metre coordinates and conservative low
 # terrain diagonal. This is not a rendered surface or final contact test.
 dates=[]
 for lo,hi in zip(fs,fs[1:]):
  for k in range(lo*2,hi*2):
   f=k/2;u=(f-lo)/(hi-lo);dates.append((f,lo,hi,u))
 dates.append((float(fs[-1]),fs[-1],fs[-1],0.))
 for f,lo,hi,u in dates:
  for j,(axis,ring,az) in enumerate(skin.descriptors):
   q0=table[lo][j];q1=table[hi][j];x,y,z=(x*(1-u)+y*u for x,y in zip(q0,q1))
   gap=z-grade.pair(x,y)[0];samples+=1
   if gap>maxima[axis][0]:maxima[axis]=(gap,f,az)
   if gap>0:holds.append(dict(frame=f,root_axis=axis,azimuth=az,gap_m=gap))
 result=dict(scope='Actual source tip raw ring linear interpolation, sampled every half frame at both conservative terrain triangulations. Native evaluated subd/visual review still required.',species=a.species,source_engine_sha256=doc['prepared_source_sha256'],shape_date_count=len(fs),actual_sampled_half_frames=len(dates),actual_raw_tip_grade_point_samples=samples,all_source_tip_points_below_grade=not holds,actual_by_root_maximum_gap_m=[dict(axis=i,max_gap_m=gap,frame=f,azimuth=az) for i,(gap,f,az) in sorted(maxima.items())],actual_source_root_tip_grade_holds=holds,native_validated=False,render_validated=False)
 a.output.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
 print('SEALED INTERPOLATED SOURCE ROOT GRADE',sha(a.output),a.output.stat().st_size,'holds',len(holds),'max',max(x[0] for x in maxima.values()),flush=True)
if __name__=='__main__':main()
