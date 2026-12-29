"""Actual source-ground extension and original seeded meadow blade restoration.
No new random scatter: exact prior yard RNG and blade shapes, conservatively
reject blade XY envelopes over corrected root/low bole. Ground coordinates
from original source function; native mesh/ray and visual acceptance pending."""
import argparse,json,hashlib,math,random
from pathlib import Path
import numpy as np
from derive_sweetgum_dec28_actual_established_shoot_and_root_grade_source import sha,need,BASE,grade
KEY='3ae3dec0287cab06b77374a7473eb7062ab6280abc82519a62d506ed91541fd9'
STOCK=Path(__file__).resolve().parent.parent/'american-sweetgum-v4-cambial-crown'
def main():
 p=argparse.ArgumentParser()
 for n in ('cold','key','out','outdir'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();g=a.cold/'geometry';st=a.cold/'stage';need(not a.out.exists() and sha(a.key)==KEY and sha(g/'Reconstructed-Cambial-Source-Cache.json')==BASE,'actual source and original terrain/grass author')
 prev=Path(__file__).resolve().parent/'Sweetgum-Dec29-Actual-Mature-Whole-Source.json';need(sha(prev)=='79e7357c65b561a42aea93bc873ebe58c2685aa1b76fd0ab390bb9a86ed8cea9' and json.loads(prev.read_bytes())['members']['MatureWoodVertices.f32le']['sha256']==KEY,'actual mature bark and root packed source');need(not a.outdir.exists(),'fresh original whole yard');j=json.loads((g/'Reconstructed-Cambial-Source-Cache.json').read_bytes());stage=st/'source-stage-manifest.json';need(sha(stage)=='90be7489da8dcb5c5b2dd5763491ea86b28f24059553744da936e503ddde91bb','exact previously qualified source stage');s=json.loads(stage.read_bytes())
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
   if xx*xx+yy*yy<=2.65**2:near+=1
   gap=clear(vs)
   if gap<=0:rejected+=1;continue
   rows.append({'original_yard_tuft_id':j0,'blade_ordinal':l,'material_role':j0%5,'original_vertices':vs,'source_root_envelope_clearance_m':gap,'source_grade_at_true_base_m':zz})
 need(len(rows)>100,'actual original grass source coverage')
 # Same fine core native ground grid, extended to original yard bounds.
 # Outside core use original source yard long range stations; no edge on
 # portrait background. Near core spacing remains 20mm.
 D0=Path(__file__).resolve().parent
 priorpath=D0/'Sweetgum-Dec28-Actual-Mature-Original-Yard-Meadow-Source.json';need(sha(priorpath)=='9ba11777e9e6c3a5e294a5f053b62560bcc78d4c71d26c3af038b931878c185c','actual existing original near yard');prior=json.loads(priorpath.read_bytes());basegrid=prior['true_source_ground_grid_axes_m']
 # Keep original root support grid exact. Original source yard grass is
 # preserved all the way to its real +/-13m range. Beyond visible yard,
 # small natural rolling ground contour replaces artificial sharp plane
 # edge. This is environmental art design, not measured outdoor site.
 near_now={(q['original_yard_tuft_id'],q['blade_ordinal']) for q in rows};near_old={(q['original_yard_tuft_id'],q['blade_ordinal'])for q in prior['source_grass_rows']};need(near_old<=near_now,'actual all prior original clear grass source preserved');extras=sorted(set(np.linspace(-13.,13.,131).tolist()+[float(k)for k in range(-45,46)]));grid=list(basegrid)
 for x in extras:
  if abs(x)>1.5 and min(abs(x-y)for y in grid)>1e-8:grid.append(x)
 grid=sorted(grid);need(min(np.diff(grid))>.0001,'actual distinct physical terrain stations')
 need(all(x in grid for x in basegrid),'actual all original terrain stations unchanged')
 def hillside(x,y):
  r=math.hypot(x,y);t=max(0.,min(1.,(r-14.)/20.));t=t*t*(3-2*t)
  return t*(.42+.24*math.sin(.12*x+.08*y)+.19*math.cos(.10*x-.17*y)+.15*math.sin(.09*x+.10*y))
 terrain=np.asarray([(x,y,land(x,y)+hillside(x,y))for y in grid for x in grid],'<f4');N=len(grid);F=np.asarray([(y*N+x,y*N+x+1,(y+1)*N+x+1,(y+1)*N+x)for y in range(N-1)for x in range(N-1)],'<i4')
 # Actual original leaf grass source reseat onto exact native diagonal0
 # terrain surface, not analytic function mismatch. Preserve relative
 # five source blade geometry coordinates; per blade translate vertically
 # by physical actual base at its original central point.
 G=np.asarray(grid);Z=terrain[:,2].reshape(N,N)
 def terrain_grade(x,y):
  i=int(np.clip(np.searchsorted(G,x)-1,0,N-2));j0=int(np.clip(np.searchsorted(G,y)-1,0,N-2));u=(x-G[i])/(G[i+1]-G[i]);v=(y-G[j0])/(G[j0+1]-G[j0]);z00=Z[j0,i];z10=Z[j0,i+1];z01=Z[j0+1,i];z11=Z[j0+1,i+1]
  return float(z00+u*(z10-z00)+v*(z11-z10))if u>=v else float(z00+v*(z01-z00)+u*(z11-z01))
 B=[];shift=[]
 for q in rows:
  P0=np.asarray(q['original_vertices'],float);c=(P0[0]+P0[1])*.5;z=terrain_grade(*c[:2]);delta=z-c[2];B.append(np.asarray(P0+[0.,0.,delta],'<f4'));shift.append(delta)
 outdir=a.outdir;outdir.mkdir();members={}
 for n,X,t in [('FullOriginalTerrainVertices.f32le',terrain,'<f4'),('FullOriginalTerrainFaces.i32le',F,'<i4'),('FullOriginalYardGrassVertices.f32le',np.asarray(B),'<f4'),('FullOriginalYardGrassMaterial.i32le',np.asarray([q['material_role']for q in rows]),'<i4'),('FullOriginalYardGrassIds.i32le',np.asarray([[q['original_yard_tuft_id'],q['blade_ordinal']]for q in rows]),'<i4')]:
  p=outdir/n;np.ascontiguousarray(X,dtype=t).tofile(p);members[n]={'sha256':sha(p),'bytes':p.stat().st_size}
 proof={'schema':'anuxeve.sweetgum.dec29.actual_mature_full_rooted_yard_source','actual_prior_near_yard_source_sha256':sha(priorpath),'actual_corrected_wood_sha256':KEY,'original_yard_author_sha256':s['files']['author_rare_tree.py']['sha256'],'actual_original_generated_blades':total,'actual_near_original_blades':near,'actual_root_envelope_rejects':rejected,'actual_retained_all_original_yard_blades':len(rows),'actual_min_conservative_root_clearance_m':min(x['source_root_envelope_clearance_m']for x in rows),'actual_original_yard_rooted_grass_max_vertical_reseat_m':max(abs(x)for x in shift),'original_terrain_formula':'0.008*cos(.71*x+.48*y)-.008+.026*sin(.14*x)*sin(.12*y)-.016*(1-exp(-.22*(x*x+y*y)))','actual_original_ground_station_count':len(basegrid),'true_source_ground_grid_axes_m':grid,'native_ground_faces':len(F),'actual_distant_hillside_start_m':14.,'actual_distant_hillside_design':'bounded continuous low rolling environmental terrain, original source grass root support and core terrain formula retained; not measured topography','actual_source_grass_rows':rows,'members':members,'scope':'Actual original seeded whole yard grass across original source +/-13m, exact root envelope reject, original blade relative shape and material roles, actual terrain diagonal0 base reseat. Original core root terrain formula preserved, smooth distant rolling contour actual geometry; no visual/native/artistic acceptance. No added fake foliage.'}
 with a.out.open('x')as f:json.dump(proof,f,indent=2,sort_keys=True);f.write('\n')
 print(sha(a.out),len(rows),rejected,flush=True)
if __name__=='__main__':main()
