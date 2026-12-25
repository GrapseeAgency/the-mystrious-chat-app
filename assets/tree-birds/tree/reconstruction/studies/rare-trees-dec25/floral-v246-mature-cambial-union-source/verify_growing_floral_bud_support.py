"""Independent actual stock native V246 real bud/donor attachment check.
All earlier per-site V245 bud/corolla/fruit/clock verification still runs
separately. Verify every changed actual native location channel and actual
visible integer donor/bud coordinates, adult original position unchanged.
Read-only actual local native mesh/pivot witnesses at selected floral sites.
"""
import math
from mathutils import Vector
from growing_floral_bud_support import source_bud_position_plan
from animation_plan import flower_open_rows
from verify_v245_chronology_and_branch import fc,ev,hidden,exact_channel
def need(x,m):
 if not x:raise RuntimeError(m)
def length(fo):
 # exact existing first native central tube has four rings of 8 vertices
 points=fo.data.vertices
 need(len(points)>32,'real original central wood donor missing')
 rows=[sum((points[8*k+j].co.copy()for j in range(8)),Vector((0,0,0)))/8 for k in range(4)]
 L=rows[-1].z
 need(L>0 and all(abs(x.z-L*z)<4e-7 and math.hypot(x.x,x.y)<2e-7 for x,z in zip(rows,(0.,.32,.68,1.))),'real original woody donor centerline geometry changed')
 return float(L)
def actual_world_contact(scene,fo,bu,dg):
 e=fo.evaluated_get(dg);b=bu.evaluated_get(dg);rows=[[e.matrix_world@fo.data.vertices[8*k+j].co for j in range(8)]for k in range(4)]
 c=[sum(r,Vector((0,0,0)))/8 for r in rows];rads=[sum((p-o).length for p in r)/8 for r,o in zip(rows,c)]
 z=(c[-1]-c[0]).normalized();L=(c[-1]-c[0]).length;p=b.matrix_world.translation;ax=(p-c[0]).dot(z);u=max(0.,min(1.,ax/L));gap=max(0.,ax-L);rad=(p-c[0]-z*ax).length;radius=rads[-1]
 for i,(a,b1)in enumerate(zip((0.,.32,.68),(.32,.68,1.))):
  if u<=b1:radius=rads[i]+(rads[i+1]-rads[i])*(u-a)/(b1-a);break
 need(gap<=.0005 and rad<=radius+.0005 and not b.hide_render and b.scale.x>.00001,'actual real bud still disconnected from actual growing native donor')
 return dict(actual_source_frame=scene.frame_current,actual_native_bud_scale=float(b.scale.x),actual_native_current_wood_length_m=float(L),actual_native_axial_gap_beyond_true_donor_tip_m=float(gap),actual_native_bud_radial_position_m=float(rad),actual_native_current_donor_radius_m=float(radius))
def verify_actual_v246_growing_bud_support(bpy,scene,sites,slug):
 rho=slug.startswith('rho');need(scene.get('v246_growing_bud_support_source')is True,'actual V246 growing floral bud support model absent')
 count=0;checks=0;maximum=0.;maxfull=0.;posrows=0;dynamic=[]
 for i,s in enumerate(sites):
  if not s['flower']:continue
  owner=scene.objects['Shoot seat %04d | axis %d'%(i,s['axis'])];fo=scene.objects['Evergreen leaf cohort %04d'%i];bu=scene.objects['Resting bud %04d'%i];co=scene.objects['Open flower %04d'%i];fr=scene.objects['Fruit capsule %04d'%i]
  need(fo.parent==bu.parent==co.parent==fr.parent==owner,'actual examined floral parent source differs')
  L=length(fo);p=source_bud_position_plan(s,rho,L);old=p['source_original_adult_position'];end=p['source_donor_full_frame']
  need(bool(bu['v246_actual_growing_shoot_bud_seat'])==p['dynamic']and bu['v246_real_supporting_donor_full_frame']==end and math.dist(tuple(bu['v246_mature_original_flower_local_position']),old)<3e-6,'actual native growing bud metadata source identity differs')
  need(math.dist(tuple(co.location),old)<3e-6 and math.dist(tuple(fr.location),old)<3e-6 and not any(q.data_path=='location'for o in (co,fr)for q in o.animation_data.action.fcurves),'original visible corolla/fruit exact mature source local positions changed')
  if p['dynamic']:
   count+=1;dynamic.append(i);rows=p['rows'];posrows+=len(rows)
   for j in range(3):exact_channel(fc(bu,'location',j),[(f,v[j])for f,v in rows],'LINEAR')
  else:
   need(math.dist(tuple(bu.location),old)<3e-6 and not any(f.data_path=='location'for f in bu.animation_data.action.fcurves),'unaffected actual mature original floral position changed')
  bs=fc(bu,'scale',0);bh=fc(bu,'hide_render',0);fs=fc(fo,'scale',0)
  for f in range(1,721):
   if bh.evaluate(f)>.5 or bs.evaluate(f)<=.0000101:continue
   current=ev(bu,'location',f,3)if p['dynamic']else tuple(bu.location)
   expected=tuple(v*fs.evaluate(f)for v in old);err=math.dist(current,expected);maximum=max(maximum,err);checks+=1
   need(err<3e-6,'actual visible floral bud no longer follows true native growing donor')
   if f>=end:maxfull=max(maxfull,math.dist(current,old));need(math.dist(current,old)<3e-6,'actual adult bud local source moved')
 target=2133 if rho else 1726;frames=(333,340,358)if rho else (308,315,333);w=[]
 for f in frames:
  scene.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
  fo=scene.objects['Evergreen leaf cohort %04d'%target];bu=scene.objects['Resting bud %04d'%target]
  w.append(actual_world_contact(scene,fo,bu,dg))
 need(count==scene['v246_actual_dynamic_bud_support_count']==(142 if rho else 199),'actual physically grown bud support count differs from exact source')
 return dict(actual_native_dynamic_support_actor_count=count,actual_all_visible_integer_bud_donor_position_checks=checks,actual_max_source_bud_attachment_position_error_m=maximum,actual_source_mature_original_local_position_error_m=maxfull,actual_dynamic_position_key_rows_per_axis_total=posrows,actual_original_corolla_fruit_positions_preserved=True,actual_original_flower_sites=sum(s['flower']for s in sites),actual_source_requested_site=target,actual_native_physical_contact_witnesses=w,actual_dynamic_source_sites=dynamic)
