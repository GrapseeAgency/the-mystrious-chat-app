"""Actual larger .345 source-ground and original seeded meadow restoration.
No new random scatter: exact prior yard RNG and blade shapes, conservatively
reject blade XY envelopes over corrected root/low bole. Ground coordinates
from original source function; native mesh/ray and visual acceptance pending."""
import argparse,json,hashlib,math,random
from pathlib import Path
import numpy as np
from derive_sweetgum_dec28_actual_established_shoot_and_root_grade_source import sha,need,BASE,grade
KEY='97146e8b2d8eb19a1b89e6a7d2bbedd933a0c46073de69162fd4eb57bdfa41a2'
ROOT='c2b58381a471dd818c35c30473407408a7ae856a009b4922b3a66e5e5aa4c025'
PRIOR='fe47237b530e2d392b2cbc5fef46cbbbcda4ff8aee50ae0f9d024716dc2c3544'
STAGE='90be7489da8dcb5c5b2dd5763491ea86b28f24059553744da936e503ddde91bb'
def main():
 p=argparse.ArgumentParser()
 for n in ('cold','key','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();g=a.cold/'geometry';st=a.cold/'stage';need(not a.out.exists() and sha(a.key)==KEY and sha(g/'Reconstructed-Cambial-Source-Cache.json')==BASE and sha(st/'source-stage-manifest.json')==STAGE,'actual source and original terrain/grass author')
 need(sha(Path(__file__).resolve().parent/'Sweetgum-Dec28-Actual-Five-V27-Age-Root-Grade-Source.json')==ROOT and sha(Path(__file__).resolve().parent/'Sweetgum-Dec28-Actual-Original-Yard-Near-Grass-Source-Restore.json')==PRIOR,'actual later root grade and existing meadow source');j=json.loads((g/'Reconstructed-Cambial-Source-Cache.json').read_bytes());s=json.loads((st/'source-stage-manifest.json').read_bytes())
 for n in ('Source-Geometry-Metadata.json','Dense-Vertex-Map.i32le'):need(sha(g/n)==j['members'][n]['sha256'],'actual original source topology')
 for n in ('author_rare_tree.py','botanical_presets.py'):need(sha(st/n)==s['files'][n]['sha256'],'actual original source yard and seed')
 m=json.loads((g/'Source-Geometry-Metadata.json').read_bytes());d=np.fromfile(g/'Dense-Vertex-Map.i32le',dtype='<i4');V=np.fromfile(a.key,dtype='<f4').reshape(-1,3)
 # Conservative root/low stem projected capsule union: exact source ring
 # centre and maximum XY radius; capsule width max adjacent radius.
 spans=[]
 for q in m['axes'][:8]:
  i=q['id'];start=m['offset'][i];N=q['rings'] if i else 5
  rr=d[start:start+N*q['sides']].reshape(N,q['sides']);pts=[V[x[x>=0],:2].astype(float) for x in rr]
  c=np.array([x.mean(0) for x in pts]);rad=np.array([np.linalg.norm(x-y,axis=1).max() for x,y in zip(pts,c)])
  for k in range(N-1):spans.append((c[k],c[k+1],max(rad[k],rad[k+1])+0.002))
 A=np.array([x[0] for x in spans]);B=np.array([x[1]for x in spans]);R=np.array([x[2]for x in spans]);D=B-A;den=np.sum(D*D,axis=1)
 def clear(v):
  P=np.array(v)[:,:2];center=P.mean(0);extra=np.linalg.norm(P-center,axis=1).max();t=np.divide(np.sum((center-A)*D,axis=1),den,out=np.zeros(len(A)),where=den>0);t=np.clip(t,0,1);dist=np.linalg.norm(center-(A+t[:,None]*D),axis=1)-R-extra
  return float(dist.min())
 # Exact initial ordinary yard() source RNG; reproduce full sequence even
 # when filtering near field. Existing source seeded grass only.
 random0=random.Random(25077111+555);rows=[];rejected=0;near=0;total=0
 def land(x,y):return .008*math.cos(.71*x+.48*y)-.008+.026*math.sin(.14*x)*math.sin(.12*y)-.016*(1-math.exp(-.22*(x*x+y*y)))
 for j0 in range(6300):
  small=j0<1400;rg=2.65 if small else 13.;x,y=random0.uniform(-rg,rg),random0.uniform(-rg,rg);rr=x*x+y*y;prob=.71+.17*math.sin(2.2*x+1.43*y)+.11*math.sin(.91*x-2.73*y)
  if rr<.025 or random0.random()>prob*(.82 if not small else .92):continue
  for l in range(3):
   xx=x+random0.uniform(-.024,.025);yy=y+random0.uniform(-.024,.025);zz=land(xx,yy);a0=random0.uniform(0,math.tau);h=random0.uniform(.025,.087);wing=random0.uniform(.011,.052);s0=random0.uniform(.0018,.0065);dx,dy=math.cos(a0),math.sin(a0);gx,gy=-dy*s0,dx*s0
   vs=[(xx+gx,yy+gy,zz),(xx-gx,yy-gy,zz),(xx-gx*.5+dx*wing*.32,yy-gy*.5+dy*wing*.32,zz+h*.62),(xx+gx*.5+dx*wing*.32,yy+gy*.5+dy*wing*.32,zz+h*.62),(xx+dx*wing,yy+dy*wing,zz+h)]
   total+=1
   if xx*xx+yy*yy>2.65**2:continue
   near+=1;gap=clear(vs)
   if gap<=0:rejected+=1;continue
   rows.append({'original_yard_tuft_id':j0,'blade_ordinal':l,'material_role':j0%5,'original_vertices':vs,'source_root_envelope_clearance_m':gap,'source_grade_at_true_base_m':zz})
 need(len(rows)>100,'actual original near grass source coverage')
 # Same fine core native ground grid, extended to original yard bounds.
 # Outside core use original source yard long range stations; no edge on
 # portrait background. Near core spacing remains 20mm.
 grid=sorted(set([-220.,-150.,-98.,-65.,-43.,-29.,-19.,-12.,-9.,-7.,-5.5,-4.5,-3.5,-2.5,-2.,-1.8,*np.linspace(-1.5,1.5,151).tolist(),1.8,2.,2.5,3.5,4.5,5.5,7.,9.,12.,19.,29.,43.,65.,98.,150.,220.]))
 proof={'schema':'anuxeve.sweetgum.dec28.actual_0345_original_yard_near_meadow','actual_corrected_wood_sha256':KEY,'actual_five_v27_root_grade_source_sha256':ROOT,'actual_prior_meadow_source_sha256':PRIOR,'original_yard_author_sha256':s['files']['author_rare_tree.py']['sha256'],'actual_original_generated_blades':total,'actual_near_original_blades':near,'actual_root_envelope_rejects':rejected,'actual_retained_original_near_blades':len(rows),'actual_min_conservative_root_clearance_m':min(x['source_root_envelope_clearance_m']for x in rows),'near_grass_radius_m':2.65,'original_terrain_formula':'0.008*cos(.71*x+.48*y)-.008+.026*sin(.14*x)*sin(.12*y)-.016*(1-exp(-.22*(x*x+y*y)))','true_source_ground_grid_axes_m':grid,'native_ground_faces':(len(grid)-1)**2,'source_grass_rows':rows,'scope':'Exact old seeded yard blades within true original small-yard radius2.65m, enlarged from prior near field for larger 3.17m stage, no new random scatter. Existing source structure and palette roles; no source new fake foliage. Conservative real projected root envelope at static pose only. Native mesh and per-blade base reseating on actual terrain triangulation, optic and continuous growth pending.'}
 with a.out.open('x')as f:json.dump(proof,f,indent=2,sort_keys=True);f.write('\n')
 print(sha(a.out),len(rows),rejected,flush=True)
if __name__=='__main__':main()
