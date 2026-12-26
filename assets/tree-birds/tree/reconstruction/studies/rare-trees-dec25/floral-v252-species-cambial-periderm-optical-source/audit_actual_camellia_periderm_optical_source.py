"""Source evidence only: inspect exact existing two native image crops as
numeric read-only texture witness; camera/actual body basis remains exact.
A narrow manually selected clear trunk strip is an art diagnostic, NOT a
true pixel material segmentation or measured reflectance. No image edit,
new render, geometry modification, external service, or final claim.
"""
import json,hashlib,math,statistics,sys
from pathlib import Path
from PIL import Image
from native_species_periderm_v252 import SPEC,shape_weight
D=Path(__file__).resolve().parent;ROOT=D.parent;sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
sp=ROOT/'camellia-japonica';p=sp/'native-v248-exact-local-whole-young-f0180-stockfieldfix';old=sp/'native-v24731-exact-local-whole-young-f0180';img=p/'frame-0180.png';rec=p/'complete.json';oi=old/'frame-0180.png';orr=old/'complete.json'
assert sha(img)=='3f323f9d908efc026d34a727d4d4a9eef6a0670f13067ee71f88876584b20b91' and sha(rec)=='fb6e6cb5da245baa6fb2715e799bc167fe11fa1d464efad27198826e9e2edda7' and sha(oi)=='961b3b3fbaae03deabd239e50daf00b620b2811404da1133efb46a4129b3b0bd' and sha(orr)=='9f611610cff5988e50df677907559c898ef5eeb78206df1002f5e618db3c9216'
x=json.loads(rec.read_text());y=json.loads(orr.read_text());a=x['composition'];b=y['composition'];assert a['camera_signature']==b['camera_signature']=='19c9c313a9b2e81d609067cdad9996b6b7005df16d6cca3aa4624366624d9d96' and a['actual_live_body_wood_bounds']==b['actual_live_body_wood_bounds']
# Human reviewed direct native pixels on old clear lower trunk. Conservative
# two separate narrow strips, no leaf/turf masking algorithm or claim.
anchors=((430,157),(445,155),(460,153),(475,150),(490,147),(503,146));rows=[]
for lo,hi in ((430,459),(476,501)):
 for r in range(lo,hi+1):
  for (y0,c0),(y1,c1)in zip(anchors,anchors[1:]):
   if y0<=r<=y1:x0=round(c0+(c1-c0)*(r-y0)/(y1-y0));break
  rows.append((r,x0))

def inspect(path):
 im=Image.open(path).convert('RGB');need=im.size==(360,640);assert need
 # Center 3 pixel median per row. Luminance texture estimate from adjacent
 # actual local rows after 7-row baseline subtraction, not overall shading.
 samples={r:[im.getpixel((c+d,r))for d in (-1,0,1)]for r,c in rows};l={r:statistics.median(.2126*q[0]+.7152*q[1]+.0722*q[2]for q in qs)for r,qs in samples.items()};res=[]
 for r,v in l.items():
  q=[l[t]for t in range(r-3,r+4)if t in l]
  if len(q)==7:res.append(v-statistics.mean(q))
 return dict(source_native_image_sha256=sha(path),sample_pixel_count=sum(len(q)for q in samples.values()),source_selected_strip_rgb_median=[statistics.median(q[n]for qs in samples.values()for q in qs)for n in range(3)],source_selected_local_high_frequency_luminance_rms_8bit=math.sqrt(sum(x*x for x in res)/len(res)),manual_native_image_strip_witnesses=[[r,c]for r,c in rows])
projection=a['projection'];h=a['actual_live_body_wood_bounds']['max_m'][2]-a['actual_live_body_wood_bounds']['min_m'][2];projected_body_rough_pixel_height=640*(projection['projected_y_range'][1]-projection['projected_y_range'][0]);rough_metric_m_per_px=h/projected_body_rough_pixel_height
model={}
for slug,d in SPEC.items():
 model[slug]=dict(source_species_actual_metric_optical_params=d,source_coarse_noise_nominal_metric_scale_m=1./d['coarse_scale'],source_coarse_scale_approx_f180_reference_pixels=(1./d['coarse_scale'])/rough_metric_m_per_px,source_fine_mark_nominal_metric_scale_m=1./d['mark_scale'],source_old_proof_actual_rough_age_weights=[dict(age=f,stem=s,global_age=g,**shape_weight(slug,f,s,g))for f,s,g in ((0,1.,.06),(25,1.,.18),(72,1.,.52),(120,1.,.52),(120,0.,.52),(720,0.,1.))],source_no_displacement=True)
report=dict(scope='Actual read-only old/native same camera visual texture diagnosis; proposed source-only species metric bark material refinement, no independent new Blender or optical approval.',actual_local_camellia_source_complete_sha256=sha(rec),actual_prior_exact_local_camellia_source_complete_sha256=sha(orr),exact_actual_native_camera_signature=a['camera_signature'],actual_visible_body_bounds_m=a['actual_live_body_wood_bounds'],source_reference_approx_whole_body_m_per_px=rough_metric_m_per_px,old_source_fine_noise_nominal_approx_reference_px=(1./112.)/rough_metric_m_per_px,actual_previous_native_selected_sample=inspect(oi),actual_same_camera_new_ground_selected_sample=inspect(img),source_reference_current_actual_root_visual_is_smooth_putty_not_complete=True,botanical_reference_scope='Flora of China Camellia taxon200014034 older gray-brown and young twig purplish-brown, Rhododendron taxon200016337 irregular flaky gray-brown bark. Color values illustrative, not measured spectral reflectance.',source_candidate= model)
q=D/'actual-v248-old-bark-optical-source-witness-and-v252-plan.json';assert not q.exists();q.write_text(json.dumps(report,indent=2)+'\n');print(q,len(q.read_bytes()),sha(q),'actual prior micro fleck nominal px',report['old_source_fine_noise_nominal_approx_reference_px'],'candidate coarse px',[(k,v['source_coarse_scale_approx_f180_reference_pixels'])for k,v in model.items()],flush=True)
