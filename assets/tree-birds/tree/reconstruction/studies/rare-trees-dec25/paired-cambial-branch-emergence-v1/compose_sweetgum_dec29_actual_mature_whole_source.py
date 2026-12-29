"""Actual mature Sweetgum coherent rooted whole-tree source: existing screened
mature trunk relief, exact all49,035 refined donor instances (only four prior
qualified axis12 rest corrections), real seasonal current fruit cohort180,
full tree portrait fit. No actual native or complete physical/visual claim.
"""
import argparse,json,hashlib,sys,itertools,math
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;S=D.parent/'american-sweetgum-v4-cambial-crown';sys.path.insert(0,str(S))
from botanical_presets import SPEC
from compose_actual_mature_wood_bark_patch_native_source_sweetgum_pin_v2 import compose,manifest
from derive_actual_mature_reproductive_lifecycle_source_pivot_v2 import pure_geom,female_shape
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import euler
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'actual source '+p.name);return json.loads(p.read_bytes())
def dig(x,t='<f4'):return hashlib.sha256(np.ascontiguousarray(x,dtype=t).tobytes()).hexdigest()
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def smooth5(x):x=np.clip(x,0,1);return x*x*x*(x*(6*x-15)+10)
def srgb(x):a=np.asarray(x,float)/255.;return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--outdir',type=Path,required=True);a=p.parse_args();W=a.workspace;need(not a.out.exists()and not a.outdir.exists(),'fresh actual coherent mature source')
 inst=pin(D/'Sweetgum-Dec29-Actual-Mature-Anatomical-Canopy-Instances-Source.json','3edd02f7ddc8c13e40464ca84728c57beb3d58f3962df7ddab092835d441520f');rad=pin(D/'Sweetgum-Dec29-Actual-Mature-Axis12-Radial-Material-Rest-Source.json','c726922cb90a643fc4ab2c496d35cc666017e1920172b517e0fc433fb5206394');woodpath=D/'Sweetgum-Dec28-Actual-Mature-Wood-Bark-Native-Source-Composition.json';mp=pin(woodpath,'9e222a94e90e7093b1f346306cf25a9430dcfc4d02286d90f6c3683fd87189ec') # exact literal pin patched below
 repropath=D/'Sweetgum-Dec28-Actual-Mature-Same-Fruit-Lineage-Source.json';fruit=pin(repropath,'5bcd56a1321c8e83ecf9506ed666b9c517d329610f59798fc1ce1ef3e206a382') # exact literal pin patched below
 annual=pin(D/'Sweetgum-Dec28-Actual-Mature-Canopy-Season-Binding-Source.json','c9ed1fda16aace70015aecfa6fdf23f6a81df85c5d96132d6cb547b45c613b1c')
 yard=pin(D/'Sweetgum-Dec28-Actual-Mature-Original-Yard-Meadow-Source.json','9ba11777e9e6c3a5e294a5f053b62560bcc78d4c71d26c3af038b931878c185c');dm=pin(D/'Sweetgum-Dec28-Actual-Original-Donor-Nonconvex-Blade-And-Veins-v3-Manifest.json','ec43099490c3860fb5d824414643d621626311dde797dee96232783fb3d1b9a9')
 need(not rad['actual_held_rows'] and rad['actual_source_corrected_inward_or_tangent_actor_count']==4,'actual four prior physically checked source root rests')
 Q,fo,f,role,fid,fields,nv,nnew=compose('sweetgum',W);need(manifest(Q,fo,f,role,fid,fields,nv,nnew,'sweetgum')==mp,'actual original mature bark relief and root source composition exact')
 dat=W/'sweetgum-dec29-actual-mature-anatomical-canopy-instances'
 def read(n,t):q=dat/n;need(sha(q)==inst['members'][n]['sha256'],'actual coherent adult instance member');return np.fromfile(q,t)
 ids=read('SourceActorId.i32le','<i4');host=read('SourceHostId.i32le','<i4');br=read('BranchId.i32le','<i4');var=read('DonorVariant.i32le','<i4');phase=read('SourceAnnualPhase.f64le','<f8');birth=read('SourceBirth.f64le','<f8');weight=read('SourceMatureSummerWeight.f64le','<f8');M=read('RestMatrix.f64le','<f8').reshape(-1,3,3);seat=read('HostPosition.f32le','<f4').reshape(-1,3);bounds=read('WorldBounds.f32le','<f4').reshape(-1,2,3)
 need(len(ids)==49035 and np.array_equal(Q[host],seat),'all actual canopy material seats exactly on new bark-patched adult wood')
 donor={}
 for q in dm['actual_all8_original_source_donors']:
  if q['nursery']:continue
  v=pin(W/'sweetgum-dec28-original-nonconvex-blade-conforming-vein-donors-v3'/q['actual_output_file'],q['actual_output_sha256']);donor[q['source_variant']]=v
 changed=[]
 for q in rad['actual_all_mature_first_primary_actors']:
  if 'actual_current_rest_matrix'not in q:continue
  k=int(np.flatnonzero(ids==q['source_actor_id'])[0]);need(host[k]==q['source_host'] and br[k]==q['source_branch'],'same original current actor and material seat')
  M[k]=np.asarray(q['actual_current_rest_matrix']);v=np.asarray(donor[int(var[k])]['vertices']);P=np.asarray(v*weight[k]@M[k].T+seat[k],'<f4');need(dig(P)==q['actual_exact_original_donor_world_sha256'],'exact prior qualified corrected actor actual world')
  bounds[k]=[P.min(0),P.max(0)];changed.append(int(ids[k]))
 need(len(changed)==4,'no extra source pose changes')
 # Real same current female→fruit source at summer. Original male/previous
 # season absent in this source; no duplicate fruit or inferred flight.
 cache=W/'sweetgum-dec28-cold-source/geometry';j=pin(cache/'Reconstructed-Cambial-Source-Cache.json','6fd14674c54216f47101f4df4838010f16abbfa81db5b733e71275784d241ceb');org=pin(cache/'Original-Organ-Rows.json',j['members']['Original-Organ-Rows.json']['sha256']);orig={r['index']:r for r in org[1]};src=S/'author_rare_tree.py';need(sha(src)==j['original_stock_source_sha256']['author_rare_tree.py'],'exact original reproductive pure geometry only')
 caps=pure_geom(src,'sweetgum')('capsule','sweetgum');fv,g,r0=female_shape(np.asarray(caps.v,float),caps.record,.5);fs=next(q for q in fruit['actual_same_female_to_mature_fruit_geometry_rows']if q['season']==.5);need(dig(fv,'<f8')==fs['actual_same_capsule_source_body_sha256'],'exact actual source summer current fruit geometry')
 ff=caps.f;fr=caps.m;need(dig([i for q in ff for i in q],'<i4')==fruit['actual_original_source_bodies']['capsule']['actual_original_face_sha256'],'exact original reproductive topology')
 fruits=[];fb=[]
 for q in fruit['actual_original_source_actor_rows']:
  if q['source_kind']!='capsule' or q['actual_mature_source_biological_enabled_weight']<=.018:continue
  r=orig[q['source_id']];h=r['host'];need(np.array_equal(np.asarray(q['actual_mature_source_site_m'],'<f4'),Q[h]),'actual mature fruit host unchanged by trunk patch')
  # Static calm source gravity-pendant rest: original source rz retained,
  # source live wind offsets deliberately zero for this optical specimen.
  M0=euler(0.,0.,r['spin']);w=q['actual_mature_source_biological_enabled_weight'];X=np.asarray(fv*w@M0.T+Q[h],'<f4');fb.append([X.min(0),X.max(0)])
  fruits.append({'source_id':q['source_id'],'source_host':h,'source_birth':q['source_birth'],'source_phase':q['source_phase'],'source_weight':w,'source_calm_pendant_rest':M0.tolist(),'actual_source_world_sha256':dig(X)})
 need(len(fruits)==180,'exact actual summer visible reproductive cohort180')
 # Real species double sided appearance: preserve original source upper
 # pigment linear by role, lower slightly paler/less glossy based on botanical
 # description. Values are visual material design not measured reflectance.
 c=SPEC['sweetgum'];material=[]
 for t in (.5,.685):
  for i in range(4):
   base=c['leaf_green'][i];fall=c['leaf_fall'][i];role_a=[base,(109,98,56),tuple(round(x*.83+y*.17)for x,y in zip(base,(162,179,91)))];role_f=[fall,(159,125,43),tuple(round(x*.79+y*.21)for x,y in zip(fall,(230,177,70)))];blend=smooth5((t-c['autumn_start']-.013*i)/c['colour_span']);upper=[(srgb(x)*(1-blend)+srgb(y)*blend).tolist()for x,y in zip(role_a,role_f)]
   # Paling under surface uses same original pigment with restrained
   # linear luminance lift: not an invented alternate autumn species.
   u=np.asarray(upper[0]);under=(.87*u+.13*np.asarray([.32,.34,.28])).tolist()
   material.append({'source_season':t,'source_donor_variant':i,'actual_original_source_upper_pigment_linear_by_role':upper,'source_design_paler_abaxial_pigment_linear':under,'source_upper_roughness':.42,'source_lower_roughness_design':.61,'source_design_translucent_bsdf_fraction':.12,'source_abaxial_pigment_is_design_not_measured':True})
 # Entire full actual tree extent from mature bark-patched wood, all exact
 # source fan world bounds, and actual source fruit bounds. Root/soil retained.
 B=np.concatenate((bounds,np.asarray(fb,'<f4')));corners=np.array([[q[k,i]for i,k in enumerate(bits)]for q in B for bits in itertools.product((0,1),repeat=3)]);X=np.vstack((Q,corners));center=(X.min(0)+X.max(0))*.5;D0=np.asarray([2.8,-3.6,.55]);D0/=np.linalg.norm(D0);right=np.cross(-D0,[0.,0.,1.]);right/=np.linalg.norm(right);up=np.cross(right,-D0);R=X-center;x=R@right;y=R@up;z=R@D0;tv=36/(2*52);th=tv*(360/540);fraction=.88;dist=float(np.max(np.maximum(z+np.abs(x)/(th*fraction),z+np.abs(y)/(tv*fraction))));depth=dist-z;ndc=np.column_stack((x/(depth*th),y/(depth*tv)));need(np.min(depth)>0 and np.max(np.abs(ndc))<=fraction+1e-12,'complete mature tree and every actual source donor fits')
 a.outdir.mkdir();members={}
 for n,A,t in [('MatureWoodVertices.f32le',Q,'<f4'),('MatureWoodOffsets.i32le',fo,'<i4'),('MatureWoodFaceIndices.i32le',f,'<i4'),('MatureWoodRoles.i32le',role,'<i4'),('MatureLeafRest.f64le',M,'<f8'),('MatureLeafBounds.f32le',bounds,'<f4'),('MatureFruitDonor.f64le',fv,'<f8')]:
  p=a.outdir/n;np.ascontiguousarray(A,dtype=t).tofile(p);members[n]={'bytes':p.stat().st_size,'sha256':sha(p)}
 result={'schema':'anuxeve.sweetgum.dec29.actual_mature_whole_source','actual_mature_wood_native_source_sha256':sha(woodpath),'actual_mature_wood_current_geometry_sha256':dig(Q),'actual_mature_wood_original_vertex_count':nv,'actual_mature_trunk_relief_new_vertices':nnew,'actual_mature_source_leaf_instances':len(ids),'actual_only_prior_qualified_leaf_rest_changed_ids':changed,'actual_mature_current_fruit_instances':len(fruits),'actual_mature_current_fruit_rows':fruits,'actual_mature_current_fruit_donor_sha256':dig(fv,'<f8'),'actual_mature_current_fruit_pigment_linear_by_role':fs['actual_source_pigment_linear_by_role'],'actual_mature_current_fruit_face_topology':ff,'actual_mature_current_fruit_face_roles':fr,'actual_original_root_clear_yard_blades':len(yard['source_grass_rows']),'actual_source_two_sided_species_material_recipe':material,'actual_source_camera_fit':{'actual_source_tree_bounds_m':[X.min(0).tolist(),X.max(0).tolist()],'actual_camera_location_m':(center+dist*D0).tolist(),'actual_camera_target_m':center.tolist(),'actual_lens_mm':52,'actual_sensor_fit':'VERTICAL','actual_sensor_height_mm':36,'actual_normalized_screen_bounds':[ndc.min(0).tolist(),ndc.max(0).tolist()]},'actual_botanical_leaf_material_reference':'https://landscapeplants.oregonstate.edu/plants/liquidambar-styraciflua','members':members,'scope':'Coherent editable actual full mature summer wood+leaf+current fruit source and root-clear terrain, original source pigmentation and true full camera. Preserves 49,035 actual source actors and only four prior scoped radial corrections. Fruit/local wood and remaining crown physical contact, full season optical, native and artistry held. Static calm pendant fruit source rest not live wind.'}
 a.out.open('x').write(json.dumps(result,indent=2,sort_keys=True)+'\n');print(sha(a.out),len(ids),len(fruits),flush=True)
if __name__=='__main__':main()
