"""Actual mature Sweetgum light variation from all original 49035 refined
leaf actors, actual projected leaf area, true source world positions/rest.
Coarse sky-column interception is an explicit visual field, not measured
spectral reflectance or physical canopy ray tracing. Preserve all geometry,
growth clocks, source release, original summer/autumn palette progression.
"""
import argparse,json,hashlib,sys,math
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dig(x,t='<f4'):return hashlib.sha256(np.ascontiguousarray(x,dtype=t).tobytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'actual exact source '+p.name);return json.loads(p.read_bytes())
def unit(x):return x/np.linalg.norm(x)
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--outdir',type=Path,required=True);a=p.parse_args();need(not a.out.exists()and not a.outdir.exists(),'fresh full mature variation source');W=a.workspace
 src=pin(D/'Sweetgum-Dec29-Actual-Mature-Whole-Source.json','79e7357c65b561a42aea93bc873ebe58c2685aa1b76fd0ab390bb9a86ed8cea9');inst=pin(D/'Sweetgum-Dec29-Actual-Mature-Anatomical-Canopy-Instances-Source.json','3edd02f7ddc8c13e40464ca84728c57beb3d58f3962df7ddab092835d441520f');dm=pin(D/'Sweetgum-Dec28-Actual-Original-Donor-Nonconvex-Blade-And-Veins-v3-Manifest.json','ec43099490c3860fb5d824414643d621626311dde797dee96232783fb3d1b9a9');annual=pin(D/'Sweetgum-Dec28-Actual-Mature-Canopy-Season-Binding-Source.json','c9ed1fda16aace70015aecfa6fdf23f6a81df85c5d96132d6cb547b45c613b1c')
 arch=pin(D/'Sweetgum-Dec29-Actual-Mature-Irregular-Arch-Actors-Hull-Source.json','08cec48375a17c514904de78ee302f023b70597303b01f0b35bf72448c890de2');base=W/'sweetgum-dec29-actual-mature-anatomical-canopy-instances';current=W/'sweetgum-dec29-actual-mature-irregular-arch-actors-hull'
 def data(n,t,old=True):
  p=(base if old else current)/n;need(sha(p)==(inst if old else arch)['members'][n]['sha256'],'actual exact mature source '+n);return np.fromfile(p,t)
 ids=data('SourceActorId.i32le','<i4');host=data('SourceHostId.i32le','<i4');var=data('DonorVariant.i32le','<i4');birth=data('SourceBirth.f64le','<f8');phase=data('SourceAnnualPhase.f64le','<f8');weight=data('SourceMatureSummerWeight.f64le','<f8');seat=data('MatureLeafHostPosition.f32le','<f4',False).reshape(-1,3);M=data('MatureLeafRest.f64le','<f8',False).reshape(-1,3,3);B=data('MatureLeafBounds.f32le','<f4',False).reshape(-1,2,3)
 need(len(ids)==49035 and len(np.unique(ids))==len(ids),'actual whole mature original material actors')
 centers=(B[:,0].astype(float)+B[:,1].astype(float))*.5
 # Physical projected role0 lamina area only. Original attached vein
 # relief and petiole aren't additional leaf interception area.
 donor={};proof=[]
 for r in dm['actual_all8_original_source_donors']:
  if r['nursery']:continue
  i=r['source_variant'];q=pin(W/'sweetgum-dec28-original-nonconvex-blade-conforming-vein-donors-v3'/r['actual_output_file'],r['actual_output_sha256']);v=np.asarray(q['vertices'],float);tris=[]
  for f,role in zip(q['faces'],q['roles']):
   if role==0:
    for k in range(1,len(f)-1):tris.append((f[0],f[k],f[k+1]))
  T=v[np.asarray(tris)];A=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])*.5;need(len(A)>0 and np.min(np.linalg.norm(A,axis=1))>0,'actual nonzero source leaf area faces')
  donor[i]=A;proof.append({'variant':i,'actual_source_role0_triangle_count':len(A),'actual_source_role0_surface_area_m2':float(np.linalg.norm(A,axis=1).sum()),'actual_exact_donor_sha256':r['actual_output_sha256']})
 # Five physically interpretable sky directions; actual source leaf
 # projected area from exact donor triangles and original world rest.
 dirs=np.asarray([unit(np.array(x,float))for x in ((0,0,1),(1,0,1),(-1,0,1),(0,1,1),(0,-1,1))]);direction_weights=np.array([.4,.15,.15,.15,.15]);projected=np.zeros((len(ids),5),np.float64);error=np.zeros_like(projected)
 # 1024 near-uniform local sphere sample directions. Actual transformed
 # source normals and nearest query; projected area absolute error bounded
 # exactly by ||d-d_q||*sum triangle area, preserving source donor geometry.
 sampleN=1024;j=np.arange(sampleN,dtype=float);z=1-2*(j+.5)/sampleN;rad=np.sqrt(np.maximum(0,1-z*z));phi=j*np.pi*(3-np.sqrt(5));sample=np.c_[rad*np.cos(phi),rad*np.sin(phi),z];tree=cKDTree(sample);distance=[]
 for i,A in donor.items():
  sel=np.flatnonzero(var==i);local=np.einsum('njk,dj->ndk',M[sel],dirs);need(np.max(abs(np.linalg.norm(local,axis=-1)-1))<1e-10,'actual unit source material ray');dist,nearest=tree.query(local.reshape(-1,3));lookup=np.empty(sampleN)
  for k in range(0,sampleN,64):lookup[k:k+64]=np.sum(np.abs(A@sample[k:k+64].T),axis=0)
  projected[sel]=lookup[nearest].reshape(len(sel),5)*weight[sel,None]**2;error[sel]=dist.reshape(len(sel),5)*np.linalg.norm(A,axis=1).sum()*weight[sel,None]**2;distance.extend(dist.tolist())
 need(np.all(projected>0),'actual estimated projected material area positive')
 # Estimate above-leaf projected area per parallel sky column. Multiple
 # staggered grids reduce hard bin seams. No invented leaf position randomization.
 cell=.48;opacity=.76;exposure=np.zeros_like(projected);exposure_lo=np.zeros_like(projected);exposure_hi=np.zeros_like(projected);columns=[]
 for d,direction in enumerate(dirs):
  u=unit(np.cross(direction,np.array([0.,1.,0.])))if abs(direction[1])<.9 else unit(np.cross(direction,np.array([1.,0.,0.])));v=np.cross(direction,u);xy=np.c_[centers@u,centers@v];depth=centers@direction;tr=np.zeros(len(ids));tl=np.zeros(len(ids));th=np.zeros(len(ids))
  for sx,sy in ((0.,0.),(.5,0.),(0.,.5),(.5,.5)):
   bins=np.floor(xy/cell+[sx,sy]).astype(np.int32);order=np.lexsort((ids,-depth,bins[:,1],bins[:,0]));bb=bins[order];ar=projected[order,d];prefix=np.cumsum(ar);start=np.r_[True,np.any(bb[1:]!=bb[:-1],axis=1)];startidx=np.maximum.accumulate(np.where(start,np.arange(len(ids)),0));before=prefix-ar;baseline=before[startidx];above=np.maximum(0,before-baseline);tau=np.exp(-opacity*above/(cell*cell));tr[order]+=tau*.25
   for ar0,target in ((np.maximum(0,ar-error[order,d]),th),(ar+error[order,d],tl)):
    pre=np.cumsum(ar0)-ar0;ab=np.maximum(0,pre-pre[startidx]);target[order]+=np.exp(-opacity*ab/(cell*cell))*.25
   columns.append({'direction_index':d,'grid_offset':[sx,sy],'actual_source_nonempty_columns':int(start.sum()),'actual_max_accumulated_source_projected_area_m2':float(above.max())})
  exposure[:,d]=tr;exposure_lo[:,d]=tl;exposure_hi[:,d]=th
 sky=exposure@direction_weights;sky_lo=exposure_lo@direction_weights;sky_hi=exposure_hi@direction_weights;need(np.all(sky_lo<=sky+1e-12)and np.all(sky<=sky_hi+1e-12),'actual bounded exposure estimate');need(np.min(sky)>0 and np.max(sky)<=1+1e-12,'actual coarse source exposure bounds')
 # Actual deterministic light field, no change to leaf life. Material
 # design bins (/shader alternative) are based on continuous source sky
 # transmittance and fixed ranges, not random per leaf.
 bins=np.minimum(4,np.floor(np.clip(sky,0,1)*5).astype(np.int32));palette=[]
 for s in (.5,.685):
  for i in range(4):
   r=next(x for x in src['actual_source_two_sided_species_material_recipe']if x['source_season']==s and x['source_donor_variant']==i)
   for b in range(5):
    q=np.clip((b+.5)/5,0,1);old=np.asarray(r['actual_original_source_upper_pigment_linear_by_role']);lower=np.asarray(r['source_design_paler_abaxial_pigment_linear'])
    # Preserve variant and phase-derived seasonal chromatic key. Small
    # neutral/exposure-dependent optical design, not altered phenology:
    # shaded foliage slightly deeper, sun foliage a touch warmer; vein and
    # petiole bounded to the same tissue light field.
    factor=np.asarray([.92+.16*q,.92+.12*q,.92+.08*q]);new=old*factor;low=lower*(.96+.08*q)
    need(np.max(np.abs(new-old))<.16 and np.all(new>=0)and np.all(new<=1),'bounded palette design')
    palette.append({'source_season':s,'source_donor_variant':i,'source_exposure_band':b,'source_exposure_band_center':q,'actual_original_upper_pigment_linear_by_role':old.tolist(),'source_exposure_designed_upper_pigment_linear_by_role':new.tolist(),'source_exposure_designed_lower_pigment_linear':low.tolist(),'source_upper_roughness':r['source_upper_roughness'],'source_lower_roughness_design':r['source_lower_roughness_design'],'source_design_translucent_bsdf_fraction':r['source_design_translucent_bsdf_fraction'],'scope':'bounded visual material design, not measured reflectance; same original annual palette progression'})
 a.outdir.mkdir();members={}
 for n,X,t in [('SourceActorId.i32le',ids,'<i4'),('SourceExposureProjectedArea.f64le',projected,'<f8'),('SourceExposureProjectedAreaErrorBound.f64le',error,'<f8'),('SourceSkyExposureInterval.f64le',np.column_stack((sky_lo,sky_hi)),'<f8'),('SourceExposureSkyDirections.f64le',exposure,'<f8'),('SourceSkyExposure.f64le',sky,'<f8'),('SourceExposureBand.i32le',bins,'<i4')]:
  p=a.outdir/n;np.ascontiguousarray(X,dtype=t).tofile(p);members[n]={'sha256':sha(p),'bytes':p.stat().st_size}
 out={'schema':'anuxeve.sweetgum.dec29.actual_mature_irregular_arch_light_variation','actual_mature_whole_source_sha256':sha(D/'Sweetgum-Dec29-Actual-Mature-Whole-Source.json'),'actual_original_annual_source_sha256':sha(D/'Sweetgum-Dec28-Actual-Mature-Canopy-Season-Binding-Source.json'),'actual_current_arch_actor_source_sha256':sha(D/'Sweetgum-Dec29-Actual-Mature-Irregular-Arch-Actors-Hull-Source.json'),'actual_source_actor_count':len(ids),'actual_local_spherical_direction_sample_count':sampleN,'actual_max_local_direction_chord_error':max(distance),'actual_sky_interval_width_quantiles':np.quantile(sky_hi-sky_lo,[0,.5,.9,1]).tolist(),'actual_source_clock_sha256s':{n:dig(x,t)for n,x,t in [('host',host,'<i4'),('birth',birth,'<f8'),('phase',phase,'<f8'),('weight',weight,'<f8'),('rest',M,'<f8'),('seat',seat,'<f4')]},'actual_source_donor_area_rows':proof,'actual_sky_directions':dirs.tolist(),'source_sky_direction_weights':direction_weights.tolist(),'source_column_width_m':cell,'source_design_leaf_interception_coefficient':opacity,'actual_source_column_rows':columns,'actual_sky_exposure_quantiles':np.quantile(sky,[0,.1,.25,.5,.75,.9,1]).tolist(),'actual_exposure_band_counts':[int(np.sum(bins==b))for b in range(5)],'actual_source_exposure_material_recipe':palette,'members':members,'scope':'Actual all49035 source leaf actors geometry, age, annual release and source rest unchanged. Bounded estimated source projected-area sky interception derives physically interpretable spatial color variation, not full light transport or measured leaf reflectance. Preserves source season pigment progression/identity. Native material integration/optics/contact/artistic acceptance held.'}
 a.out.open('x').write(json.dumps(out,sort_keys=True,indent=2)+'\n');print(sha(a.out),out['actual_exposure_band_counts'],out['actual_sky_exposure_quantiles'],flush=True)
if __name__=='__main__':main()
