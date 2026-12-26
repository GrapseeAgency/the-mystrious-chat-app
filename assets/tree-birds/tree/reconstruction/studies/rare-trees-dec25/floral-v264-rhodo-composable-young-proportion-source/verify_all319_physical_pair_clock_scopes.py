"""Root-only helper for one actual native scope covering all319 genuine
physical leaf pairs after 135 retained + old other164 + new20 exist, and
again after complete disjoint biological retiming. Exact same actor/mesh,
whole metric visibility, actual original world seat/quaternion and actual
root-aware ground tissue. No bpy import/launch, scene save or full-frame
evaluation here. Independent source body/owner/native optics separate."""
import math
from exact_metric_handoff_by_scope import scoped_role_owners,curve,need,digest
from juvenile_living_organs_v241 import root_rotation,root_position
from fast_exact_fcurve_clock_v264 import old_age,new_frame
from struct import pack,unpack
def f32(x):return unpack('<f',pack('<f',x))[0]
def values(o,path,t,n):return tuple(curve(o,path,i).evaluate(t)for i in range(n))
def proof_all319(s,grade,Vector,Quaternion,stage,*,mapped=False):
 op=lambda f:f32(new_frame(f))if mapped else float(f);rows=[];angles=[];errors=[];gh=[];gl=[];names=[];newcount=0;oldlow=0;oldother=0
 for a,p,role,key in scoped_role_owners(s,'319-all-final'):
  old=int(a[key]);landkey='ground_contact_frame'if role.startswith('V24 attached')else('v242_landing_frame'if role.startswith('V242')else'v245_landing_frame');oldland=int(p[landkey]);expect=op(old);oa=curve(a,'hide_render',0);op0=curve(p,'hide_render',0)
  ac=[k.co[0]for k in oa.keyframe_points if abs(k.co[0]-expect)<1e-4 and k.co[1]>.5];bc=[k.co[0]for k in op0.keyframe_points if abs(k.co[0]-expect)<1e-4 and k.co[1]<.5];need(len(ac)==len(bc)==1 and ac[0]==bc[0]and abs(ac[0]-expect)<1e-4,'actual same original source real paired detach event exact stored clock mismatch');f=float(ac[0]);land=op(oldland);holds=[]
  for t in (f-.25,f-.05,f-.005,f+.005,f+.05,f+.25):
   pre=t<f;va=values(a,'scale',t,3);vp=values(p,'scale',t,3);need(max(abs(v-(1. if pre else .00001))for v in va)<2e-6 and max(abs(v-(.00001 if pre else 1.))for v in vp)<2e-6 and oa.evaluate(t)==(0. if pre else 1.)and op0.evaluate(t)==(1. if pre else 0.),'actual genuine same metric attached leaf contracts before original exact detach or fallen source differs');holds.append((t,va,vp))
  need(oa.evaluate(f)==1. and op0.evaluate(f)==0. and max(abs(v-1.)for v in values(p,'scale',f,3))<2e-6,'actual real same-world source exactly detached visibility moment differs');support=a.parent;need(support is not None and support.parent is None and p.parent is None and a.data==p.data,'actual original true lower/apical/branch physical source ownership differs')
  if role.startswith('V24 attached'):
   q=root_rotation(support,f,Quaternion);loc=Vector(values(a,'location',f,3));need((loc-Vector(a['v24_pivot_m'])).length<3e-6,'actual original retained woody source leaf prior pivot geometry changed');seat=root_position(support,f,Vector)+q@loc;oldlow+=1
  else:
   q=support.rotation_quaternion.normalized();seat=Vector(values(support,'location',f,3));need(max(abs(x)for x in values(a,'rotation_euler',f,3)+values(a,'delta_rotation_euler',f,3))<2e-5,'actual same attached native leaf pitch/wind pose differs at physical detach')
   if role.startswith('V242')and int(a['v242_leaf_id'])>=26000:newcount+=1
   else:oldother+=1
  start=Vector(values(p,'location',f,3));pq=Quaternion(values(p,'rotation_quaternion',f,4)).normalized();e=(start-seat).length;ang=pq.rotation_difference(q).angle;ang=min(abs(ang),abs(2*math.pi-ang));need(e<3e-6 and ang<.008,'actual real same-metric source leaf full world handoff pose differs')
  end=Vector(values(p,'location',land,3));eq=Quaternion(values(p,'rotation_quaternion',land,4)).normalized();vs=[end+eq@x.co for x in p.data.vertices];lo=min(x.z-grade.pair(x.x,x.y)[0]for x in vs);hi=min(x.z-grade.pair(x.x,x.y)[1]for x in vs);need(hi>=-.003 and lo<=.0009,'actual existing root-aware soil grade contact changed at new old/native time')
  rows.append(dict(attached=a.name,fallen=p.name,actual_same_native_mesh=a.data.name,actual_original_biological_detach=old,actual_current_native_detach=f,actual_original_biological_land=oldland,actual_current_native_land=land,actual_true_world_handoff_gap_m=e,actual_true_world_handoff_rotation_rad=ang,actual_same_source_ground_lower_m=lo,actual_same_source_ground_upper_m=hi,actual_same_metric_native_visible_size_witnesses=holds));names.append((a.name,p.name));angles.append(ang);errors.append(e);gh.append(hi);gl.append(lo)
  if len(rows)%60==0:stage('actual_full319_physical_pair_scope_exact_native_world',mapped=mapped,physical_pairs=len(rows))
 need((len(rows),oldlow,oldother,newcount)==(319,135,164,20),'actual all genuine original/new source leaf scope roster differs');return dict(actual_native_all319_physical_pair_handoff_verified=True,actual_native_scope_is_original_unretimed_biological_clock=not mapped,actual_native_scope_is_mapped_dense_common_clock=mapped,actual_native_all_original_old135_plus164_and_new20=[oldlow,oldother,newcount],actual_native_all319_true_leaf_pair_names_sha256=digest(names),actual_native_max_real_same_pair_world_handoff_gap_m=max(errors),actual_native_max_real_same_pair_world_handoff_rotation_rad=max(angles),actual_native_min_ground_upper_m=min(gh),actual_native_max_ground_lower_m=max(gl),actual_native_complete_physical_pair_evidence_sha256=digest(rows),actual_native_all319_physical_pair_rows=rows)
