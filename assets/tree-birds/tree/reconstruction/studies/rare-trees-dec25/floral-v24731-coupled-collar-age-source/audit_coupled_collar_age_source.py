"""Source-only actual previous optical bound audit of coupled young cambium.

No bpy, Blender or native launch. Compare exact prior V246 geometry/clock,
physical local radial profiles, mixed-seam child-parent radius ratios and
original real source owners whose current visible geometry requires the
same native shape-key translation. A physical source candidate only.
"""
import pathlib,sys,json,hashlib,math,struct,argparse,time,collections
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parent
for p in (ROOT/'floral-pair-engine-v2.3-root-ribs',ROOT/'floral-v246-mature-cambial-union-source',ROOT/'floral-v247-local-cambial-age-source',ROOT/'floral-v2421-apical-runtime-source',ROOT/'floral-v243-branch-flush-bark-source',ROOT/'floral-v245-young-branch-anatomy-source',D):sys.path.insert(0,str(p))
from plant_graph import graph,length_fraction,depth_fraction,reach_frame
from sealed_cambial_skin_v246 import SealedSkinV246
from coupled_collar_age_skin_v24731 import CoupledCollarAgeSkinV24731,SPEC
from audit_v247_local_radial_age import actual_observed,rowsha
def need(x,m):
 if not x:raise RuntimeError(m)
def shpframes():
 # Exact original native_anatomy.shape_frames() source, no bpy import needed.
 return sorted({1,36,85,140,180,205,258,263,321,322,365,407,430,533,648,720,*range(9,336,8)})
def interp(rows,f):
 if f<=rows[0][0]:return rows[0][1]
 for (a,x),(b,y)in zip(rows,rows[1:]):
  if a<=f<=b:
   t=(f-a)/(b-a);return tuple(v+t*(w-v)for v,w in zip(x,y))
 return rows[-1][1]
def vnorm(a):return math.sqrt(sum(x*x for x in a))
def run(slug):
 obs=actual_observed(slug);t=time.monotonic();cfg,axes,sites=graph(slug);old=SealedSkinV246(cfg,axes,slug);skin=CoupledCollarAgeSkinV24731(cfg,axes,slug,sites)
 need(old.descriptors==skin.descriptors and old.faces==skin.faces and old.proof==skin.proof,'actual exact original source topology differs');root_ids={a.id for a in axes if a.kind=='root'}
 # True paired radial data at original body shape keys; every accepted
 # integrated physical child ratio is compared against its true parent.
 # Source collision/QC is separate from eventual native evaluated surface.
 frames=shpframes();states={};radial=[];collars=[];radial_bad=[];minor_tracks=collections.defaultdict(list)
 for f in frames:
  fronts,depths,effective,radii,offset0,offset=skin.source_state(f)
  old_all={};new_all={}
  for a in axes:
   if a.id in offset:old_all[a.id]=offset0[a.id];new_all[a.id]=offset[a.id]
   else:old_all[a.id]=old_all[a.parent];new_all[a.id]=new_all[a.parent]
   minor_tracks[a.id].append((f,new_all[a.id]))
  need(all(old_all[i]==new_all[i]for i in root_ids),'root source attachment shift')
  # New radial profile must introduce no extra reverse-taper pinches along
  # the exposed main source stem (old mild source irregularity allowed).
  active=[(u,*radii(0,u))for u in skin.plans[0]['us']if u<=fronts[0]+1e-9]
  for (u,a,b),(v,c,d)in zip(active,active[1:]):
   if max(0.,d-b)>max(0.,c-a)+1e-10:radial_bad.append((f,u,v,a,b,c,d))
  result=[]
  for aid,hv in skin.holes.items():
   a=axes[aid];parent,h=hv
   if a.kind=='root' or f<a.birth or skin.start[aid]>fronts[aid]+1e-9:continue
   pre,post=radii(parent,a.station);x,y=radii(aid,skin.start[aid])
   # Actual centerline attachment radius ratio including real source
   # terminal taper. No reduction of existing physical source gate.
   result.append(dict(frame=f,child=aid,parent=parent,old_child_parent_radius_ratio=x/pre,new_child_parent_radius_ratio=y/post,old_parent_radius_m=pre,new_parent_radius_m=post,old_child_m=x,new_child_m=y,actual_existing_child_offset_delta_m=math.dist(offset0[aid],offset[aid])))
  collars.extend(result)
  if f in (85,140,180,205,258,263):
   p=skin.paths[0];samples=[]
   for lag in (.025,.05,.10,.20,.30,.40,.50,.60,.80,1.,1.5):
    u=fronts[0]-lag/p.length
    if u<0.:continue
    x,y=radii(0,u)
    samples.append(dict(frame=f,distance_behind_actual_tip_m=lag,actual_source_age=f-reach_frame(axes[0],u),old_diameter_mm=2000*x,new_diameter_mm=2000*y))
   radial.extend(samples)
 geometry={}
 for f in (1,85,140,180,205,365,720):
  a=old.positions(f);b=skin.positions(f);need(len(a)==len(b),'vertex count differs')
  moved=[]
  for i,(x,y)in enumerate(zip(a,b)):
   if x!=y:moved.append(i)
  need(all(skin.descriptors[i][0]not in root_ids for i in moved),'exact old physical root vertices changed')
  if f in (365,720):need(not moved,'prior adult exact physical body changed')
  displacement=max((math.dist(a[i],b[i])for i in moved),default=0.)
  geometry[str(f)]=dict(source_total_control_points=len(a),prior_sha256=rowsha(a),candidate_sha256=rowsha(b),changed_existing_control_points=len(moved),affected_existing_axes=sorted({skin.descriptors[i][0]for i in moved}),max_source_displacement_m=displacement,all_original_root_points_exact=True)
 # Existing axis curve is visible only if not welded/edit-skeleton-only.
 # Existing site actor uses source seat only after true birth. Juvenile
 # six and replaced main leader sites have their own actual bark supports
 # and remain handled by the prior dedicated source pipeline.
 true_site=collections.defaultdict(list)
 for i,s in enumerate(sites):
  if s.get('juvenile')or(s.get('interim')and s['axis']==0):continue
  true_site[s['axis']].append((i,s['birth']))
 needed=[];max_visible=0.
 for a in axes:
  begin=a.birth if a.id not in skin.plans else 999
  entries=true_site[a.id];begin=min(begin,min((f for i,f in entries),default=999))
  if begin==999:continue
  rows=minor_tracks[a.id]
  nonzero=[(f,vnorm(interp(rows,f)))for f in range(max(1,begin),366)if vnorm(interp(rows,f))>1e-6]
  if not nonzero:continue
  max_visible=max(max_visible,max(x[1]for x in nonzero))
  # All existing native linked seat actors on this source axis must use the
  # same parent translation when their own original visible source clock begins.
  actual_sites=[i for i,start in entries if any(f>=start for f,z in nonzero)]
  livecurve=a.id not in skin.plans and any(f>=a.birth for f,z in nonzero)
  needed.append(dict(source_axis=a.id,actual_original_visible_minor_curve=livecurve,actual_original_visible_site_ids=actual_sites,first_existing_visible_actor_birth=begin,visible_owner_nonzero_frames=len(nonzero),maximum_source_actual_owner_shift_m=max(z for f,z in nonzero),body_shape_key_frames=rows))
 affected=[x for x in collars if x['new_child_parent_radius_ratio']>x['old_child_parent_radius_ratio']+.015]
 need(not radial_bad,'new source candidate induces a local axial taper pinch')
 need(max(x['new_child_parent_radius_ratio']for x in collars)<=max(x['old_child_parent_radius_ratio']for x in collars)+1.e-8,'actual max source parent/child structure ratio worsened')
 return dict(species=slug,actual_prior_native_optics_and_stock_evidence=obs,exact_original_v246_control_topology=True,source_age_model=SPEC[slug],source_exact_old_new_body_shape_states=geometry,source_true_local_radius_and_clock_witnesses=radial,source_full_physical_collar_ratio_comparisons=len(collars),source_max_prior_child_parent_radius_ratio=max(x['old_child_parent_radius_ratio']for x in collars),source_max_candidate_child_parent_radius_ratio=max(x['new_child_parent_radius_ratio']for x in collars),source_child_parent_radius_ratio_worsen_count=len(affected),source_child_parent_ratio_worse_cases=affected,source_new_axial_reverse_taper_count=len(radial_bad),source_actual_existing_real_cambial_leaf_receptor_count=len(skin.v2473_support_nodes),source_axial_reverse_taper_cases=radial_bad,source_existing_visible_actors_needing_true_owner_translation_axes=len(needed),source_actual_visible_minor_curves_needing_original_owner_translation=sum(x['actual_original_visible_minor_curve']for x in needed),source_actual_visible_original_shoot_sites_needing_owner_translation=sum(len(x['actual_original_visible_site_ids'])for x in needed),source_owner_translation_maximum_m=max_visible,source_owner_translation_exact_body_key_tracks=needed,source_elapsed_seconds=round(time.monotonic()-t,3),scope='Pure V247.3.1 actual-source bound anatomy candidate; genuine physical adjacent surface, support/leaf/fall and native proof still required. No native launch or art acceptance.')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--species',required=True,choices=tuple(SPEC));p.add_argument('--output',required=True);a=p.parse_args()
 out=pathlib.Path(a.output);need(not out.exists(),'fresh source evidence path required');result=run(a.species)
 out.write_text(json.dumps(result,indent=2)+'\n');print(a.species,'source candidate',hashlib.sha256(out.read_bytes()).hexdigest(),result['source_child_parent_radius_ratio_worsen_count'],result['source_new_axial_reverse_taper_count'],result['source_existing_visible_actors_needing_true_owner_translation_axes'])
