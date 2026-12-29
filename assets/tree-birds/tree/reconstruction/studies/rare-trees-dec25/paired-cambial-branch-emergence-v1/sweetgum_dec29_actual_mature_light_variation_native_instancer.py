"""Root-only building block, not a native launcher.
Actual mature source leaf instances across 20 species-donor/exposure classes,
source geometry/material seat/rest/season clocks exact, linked GN instances
not realized. Exposure bands are derived from actual source projected area.
"""
import hashlib,json
from pathlib import Path
import numpy as np
import bpy
from mathutils import Matrix,Euler
D=Path(__file__).resolve().parent
from sweetgum_dec29_actual_mature_full_canopy_native_instancer import pin,need,sha,attribute,instancer,donor_mesh
def author_light_variation_leaf_instances(W,collection,bank,season=.5):
 W=Path(W);need(season in (.5,.685),'actual source optical seasons')
 full=pin(D/'Sweetgum-Dec29-Actual-Mature-Whole-Source.json','79e7357c65b561a42aea93bc873ebe58c2685aa1b76fd0ab390bb9a86ed8cea9')
 inst=pin(D/'Sweetgum-Dec29-Actual-Mature-Anatomical-Canopy-Instances-Source.json','3edd02f7ddc8c13e40464ca84728c57beb3d58f3962df7ddab092835d441520f')
 dm=pin(D/'Sweetgum-Dec28-Actual-Original-Donor-Nonconvex-Blade-And-Veins-v3-Manifest.json','ec43099490c3860fb5d824414643d621626311dde797dee96232783fb3d1b9a9')
 light=pin(D/'Sweetgum-Dec29-Actual-Mature-Crown-Light-Variation-Source.json','3a35dc29c81bc004ee800cc42aab259284ec45d915df9af5ed28b293a97cf608')
 source=W/'sweetgum-dec29-actual-mature-anatomical-canopy-instances';whole=W/'sweetgum-dec29-actual-mature-whole-source';field=W/'sweetgum-dec29-actual-mature-crown-light-variation'
 def data(n,t,where=source,manifest=inst):
  q=where/n;need(sha(q)==manifest['members'][n]['sha256'],'actual source exact '+n);return np.fromfile(q,t)
 ids=data('SourceActorId.i32le','<i4');host=data('SourceHostId.i32le','<i4');branch=data('BranchId.i32le','<i4');var=data('DonorVariant.i32le','<i4');phase=data('SourceAnnualPhase.f64le','<f8');birth=data('SourceBirth.f64le','<f8');weight=data('SourceMatureSummerWeight.f64le','<f8');seat=data('HostPosition.f32le','<f4').reshape(-1,3);rest=data('MatureLeafRest.f64le','<f8',whole,full).reshape(-1,3,3)
 Fids=data('SourceActorId.i32le','<i4',field,light);sky=data('SourceSkyExposure.f64le','<f8',field,light);band=data('SourceExposureBand.i32le','<i4',field,light);need(np.array_equal(ids,Fids)and len(ids)==49035,'actual exact source leaf exposure binding')
 rr=np.asarray([list(Matrix(x.tolist()).to_euler('XYZ'))for x in rest],np.float32);error=max(float(np.max(np.abs(np.asarray(Euler(x.tolist(),'XYZ').to_matrix())-M)))for x,M in zip(rr,rest));need(error<2e-6,'actual original native pose retained')
 result=[];seen=[]
 for i in range(4):
  R=next(x for x in dm['actual_all8_original_source_donors']if not x['nursery']and x['source_variant']==i);donor=pin(W/'sweetgum-dec28-original-nonconvex-blade-conforming-vein-donors-v3'/R['actual_output_file'],R['actual_output_sha256'])
  for b in range(5):
   pick=np.flatnonzero((var==i)&(band==b));need(len(pick)>0,'actual source class nonempty')
   rec=next(x for x in light['actual_source_exposure_material_recipe']if x['source_season']==season and x['source_donor_variant']==i and x['source_exposure_band']==b)
   # Existing material factory receives only proven visual design palette.
   # The original source palette remains separately preserved in rec.
   r=dict(rec);r['actual_original_source_upper_pigment_linear_by_role']=rec['source_exposure_designed_upper_pigment_linear_by_role'];r['source_design_paler_abaxial_pigment_linear']=rec['source_exposure_designed_lower_pigment_linear'];d=donor_mesh(i,donor,r)
   src=bpy.data.objects.new(f'Actual Sweetgum mature source donor {i} exposure {b}',d);bank.objects.link(src);src.location=(0,0,-180)
   mesh=bpy.data.meshes.new(f'Actual Sweetgum mature leaf source seats {i} exposure {b}');mesh.vertices.add(len(pick));mesh.vertices.foreach_set('co',seat[pick].reshape(-1));mesh.update()
   for n,x,t in [('stable_organ_id',ids,'INT'),('original_host',host,'INT'),('branch_id',branch,'INT'),('born_age',birth,'FLOAT'),('leaf_phase',phase,'FLOAT'),('actual_source_display_weight',weight,'FLOAT'),('actual_source_rest_euler',rr,'FLOAT_VECTOR'),('actual_source_sky_exposure',sky,'FLOAT'),('actual_source_exposure_band',band,'INT')]:attribute(mesh,n,x[pick],t)
   o=bpy.data.objects.new(f'Actual Sweetgum mature leaf variant {i} exposure {b}',mesh);collection.objects.link(o);instancer(o,src)
   seen.extend(ids[pick].tolist());result.append({'source_variant':i,'source_exposure_band':b,'actual_source_actor_count':len(pick),'source_donor_vertex_count':len(donor['vertices']),'source_donor_face_count':len(donor['faces']),'actual_native_rest_max_error':error,'source_sky_exposure_min':float(sky[pick].min()),'source_sky_exposure_max':float(sky[pick].max())})
 need(len(seen)==49035 and sorted(seen)==sorted(ids.tolist()),'every original source leaf actor exactly once with material exposure variation')
 return result
