"""Additive coherent first-cycle and later annual living leaf actors.
Only a future separately guarded native author invokes this module. Exact
original stable IDs/donor/source fields/cameras/clocks and original wood
are kept. New first-year physically rooted settled fields come only from
the independently bound actual R10C same original source proof; no app
or native launch. No current-root/soil/ground modifications here."""
from __future__ import annotations
import inspect,hashlib,json,math
import numpy as np
import juvenile_native_single_identity_r6_operation_v2 as ji
import annual_true_leaf_cohort_operation as an
import first_autumn_native_mature_identity_operation as fa
from actual_first_year_leaf_frozen_field_rebuild import vector_clock,field0,mature_field
from first_autumn_actual_native_release_fields import keypos,wind,curve_clock,digest,RELEASE,GROUND,ENABLE
from live_seated_petiole_handoff import ATTR,HANDOFF
from juvenile_organ_plan import build
from native_physically_seated_petiole_author_reopen import expected_angles
R1=an.R1;R2=an.R2;ADULT_GROUND=an.ADULT_GROUND;ADULT_ENABLE=an.ADULT_ENABLE
NEW_FIRST_ANGLE='first_cycle_physically_seated_rest_angles';NEW_FIRST_GROUND='first_cycle_strict_actual_ground_seat';NEW_FIRST_RELEASE='first_cycle_true_original_release_origin'
ALL_MATURE_FIELDS=(*an.NEW_FIELDS,ATTR)
def need(b,m):
 if not bool(b):raise RuntimeError(m)
def clone(fn,subs,env=None):
 source=inspect.getsource(fn)
 for a,b in subs:
  need(source.count(a)==1,('exact earlier readable source anchor',fn.__name__,a));source=source.replace(a,b)
 ns=dict(vars(inspect.getmodule(fn)))
 if env:ns.update(env)
 exec(compile(source,'exact_current_additive_original_plant_leaf_source.py','exec'),ns);return ns[fn.__name__]
def original_fields(o,fac):
 return {n:digest(fac(o.data,n,t))for n,t in (('original_host','INT'),('stable_organ_id','INT'),('branch_id','INT'),('spur_id','INT'),('leaf_scale','FLOAT'),('leaf_phase','FLOAT'),('born_age','FLOAT'),('rest_angles','FLOAT_VECTOR'),('ground_seat','FLOAT_VECTOR'))}
def actual_native_clock_witness(scene,clockdoc,stock,ages,inv):
 # Actual independently evaluated native FCurves against pinned stored
 # clock source across supported release representative dates. Geometry
 # follows exact source F32 fields; native float evaluation is not
 # incorrectly claimed byte-identical to pure Bezier at arbitrary subframe.
 f=np.asarray(ages,float);nf,ng=curve_clock(scene,f);sf,sg=inv(f);need(float(np.max(np.abs(nf-sf)))<.001 and float(np.max(np.abs(ng-sg)))<2e-6,'actual native real source release clock agreement');return {'actual_source_native_max_release_frame_delta':float(np.max(np.abs(nf-sf))),'actual_source_native_max_release_growth_age_delta':float(np.max(np.abs(ng-sg))),'actual_samples':len(f)}
def first_cycle(scene,spec,wood,meta,dense,original_rows,keys,source_plan,groundproof,clockdoc,prior_stock,base):
 import bpy
 k=spec['kind'];inv=vector_clock(clockdoc,prior_stock);oldprotected=ji.protected_scene(scene,wood);old={name:original_fields(scene.objects[name],ji.get_attr)for name in ji.OLD_ACTORS}
 nv=len(keys[-1])-96;sub=[q[:nv]for q in keys];pure=build(spec,meta,dense,original_rows,sub,[digest(q)for q in sub],lambda p:float(inv(np.asarray([p]))[1][0]));known=source_plan['actual_current_and_proposed_same_native_clock_source_plan'];addr=lambda x:[[r[n]for n in ('index','branch','source_ring','host','opposite','birth_age')]for r in x['new_juvenile_rows']]
 need(addr(pure)==addr(known)and source_plan['actual_same_original_first_cycle_stable_candidate_address_sha256']==hashlib.sha256(json.dumps(addr(pure),separators=(',',':')).encode()).hexdigest(),'same real original first-cycle juvenile source host/birth identities')
 # Pure native stored source scalar vs vector floating diagnostics may
 # differ below float precision; original source authored actor props
 # and physically proved F32 fields are bound by stable IDs exactly.
 nursery=[dict(r)for r in known['corrected_original_nursery']];fresh=[dict(r)for r in known['new_juvenile_rows']];rows=nursery+fresh;by={r['stable_id']:r for r in groundproof['actual_first_cycle_nursery_and_juvenile_physical_landing_rows']};need(len(by)==len(rows)and set(by)=={r['index']for r in rows},'same actual strict physically settled first-cycle stable row set')
 selected={r['index']:r for r in pure['corrected_original_nursery']+pure['new_juvenile_rows']}
 for row in rows:
  s=selected[row['index']]
  for n in ('host','opposite','variant','source_kind','birth_age','phase','scale','tilt','roll','spin','early_leaf_shape'):
   need((n in row and n in s and np.array_equal(np.asarray(row[n],np.float32),np.asarray(s[n],np.float32))) if n in ('birth_age','phase','scale','tilt','roll','spin') else row.get(n)==s.get(n),'same actual native first cycle source values '+n)
  if row['source_kind']=='nursery-existing':need(np.array_equal(np.asarray(row['old_angles'],np.float32),np.asarray(s['old_angles'],np.float32)),'same original old nursery angle source')
  q=by[row['index']];need(q['actual_swept_old_and_new_root_wind_union_clear']and q['actual_true_lowest_whole_donor_vs_conservative_root_clearance_m']>=.00010 and q['actual_new_source_physical_floor_gap_m']>=q['actual_true_full_donor_triangle_bound_required_m'],'same strict real ground and actual whole donor direct-root clearance')
  row['land']=q['actual_new_exact_native_f32_physical_seat_m']
 phases=np.asarray([r['phase']for r in rows],np.float32).astype(float);drop=spec['fall_base']+phases*spec['fall_spread'];times,ages=inv(drop);host=np.asarray([r['host']for r in rows],np.int32);origin=wind(keypos(keys,ages,host),ages,times/24.,spec['height']).astype(np.float32);rel={row['index']:v for row,v in zip(rows,origin)}
 clockproof=actual_native_clock_witness(scene,clockdoc,prior_stock,drop,inv)
 patch=clone(ji.patch_rows,[('mesh_attr(mesh,"rest_angles","FLOAT_VECTOR",','mesh_attr(mesh,NEW_FIRST_ANGLE,"FLOAT_VECTOR",'),('mesh_attr(mesh,"ground_seat","FLOAT_VECTOR",','mesh_attr(mesh,NEW_FIRST_GROUND,"FLOAT_VECTOR",')],{'NEW_FIRST_ANGLE':NEW_FIRST_ANGLE,'NEW_FIRST_GROUND':NEW_FIRST_GROUND})
 freshrows=clone(ji.new_rows,[('("ground_seat","FLOAT_VECTOR",[x["land"] for x in rows]),("rest_angles","FLOAT_VECTOR",','(NEW_FIRST_GROUND,"FLOAT_VECTOR",[x["land"] for x in rows]),(NEW_FIRST_ANGLE,"FLOAT_VECTOR",')],{'NEW_FIRST_ANGLE':NEW_FIRST_ANGLE,'NEW_FIRST_GROUND':NEW_FIRST_GROUND})
 seasonal=clone(ji.seasonal_nodes,[('ori=g.attr("rest_angles","FLOAT_VECTOR");land=g.attr("ground_seat","FLOAT_VECTOR");','ori=g.attr(NEW_FIRST_ANGLE,"FLOAT_VECTOR");land=g.attr(NEW_FIRST_GROUND,"FLOAT_VECTOR");'),('pos=g.V("ADD",g.mix(seat,land,q),','release=g.attr(NEW_FIRST_RELEASE,"FLOAT_VECTOR");locked=g.mix(seat,release,g.smooth(f,0.,.08));pos=g.V("ADD",g.mix(locked,land,q),')],{'NEW_FIRST_ANGLE':NEW_FIRST_ANGLE,'NEW_FIRST_GROUND':NEW_FIRST_GROUND,'NEW_FIRST_RELEASE':NEW_FIRST_RELEASE})
 living=scene.collection.children['01 | The same living plant'];bank=scene.collection.children['02 | Editable anatomical source organ meshes']
 def donor(i,shallow):
  live=scene.objects[f'Nursery-only fewer shallow lobes | {i}']if shallow else scene.objects[f'True {k} leaf {i} | lamina and veins'];dry=scene.objects[f'Verified persistence {k} leaf {i}'];return ji.derivative_donor(scene,bank,live,dry,spec,i,shallow)
 witness={}
 def install(o,rr,i,shallow):
  ji.mesh_attr(o.data,NEW_FIRST_RELEASE,'FLOAT_VECTOR',[rel[x['index']]for x in rr]);seasonal(o,scene,wood,donor(i,shallow),spec);o.data.update();witness[o.name]={'rows':len(rr),'stable_ids':digest(ji.get_attr(o.data,'stable_organ_id','INT')),'new_physical_poses':{n:digest(ji.get_attr(o.data,n,'FLOAT_VECTOR'))for n in (NEW_FIRST_ANGLE,NEW_FIRST_GROUND,NEW_FIRST_RELEASE)},'new_group':base.ngraph(o.modifiers[0].node_group)}
 for i in range(4):
  x=[r for r in nursery if r['variant']==i];o=scene.objects[f'Nursery form {i}'];by2={r['index']:r for r in x};ordered=[by2[int(v)]for v in ji.get_attr(o.data,'stable_organ_id','INT')];patch(o,ordered);install(o,ordered,i,k=='sweetgum')
  for shallow in ((False,True)if k=='sweetgum'else(False,)):
   xx=[r for r in fresh if r['variant']==i and bool(r['early_leaf_shape'])==shallow]
   if not xx:continue
   o2=freshrows(scene,living,ji.PREFIX+f"Living alternate {i} | {'shallow' if shallow else 'mature-outline'}",xx,sub[-1]);install(o2,xx,i,shallow)
 need(ji.protected_scene(scene,wood)==oldprotected and all(original_fields(scene.objects[n],ji.get_attr)==v for n,v in old.items()),'all old actual first-cycle original fields including original angles/ground, all remaining same native geometry, materials, clocks and old graphs retained')
 return {'original_first_cycle_actor_fields':old,'actual_new_native_first_cycle_fields':witness,'all_new_first_cycle_original_source_stable_rows':len(rows),'actual_same_source_clock_witness':clockproof,'actual_remaining_scene_protected_digest':oldprotected}
def annual_cohorts(scene,spec,wood,original_rows,keys,roottri,clockdoc,prior_stock,first_records,mature_old,prior_deltas,strict_deltas,pose_records,base):
 k=spec['kind'];inv=vector_clock(clockdoc,prior_stock);actors=[scene.objects[f'Leaf and falling cohort {i}']for i in range(4)];history=[]
 def fields(scene0,spec0,keys0,host,phase,birth,size,variants,donors,tri):
  need(scene0==scene and spec0==spec and keys0 is keys,'actual exact source operation identity')
  out={n:[]for n in ALL_MATURE_FIELDS};first=0;mature=0;offset=0;drop_samples=[]
  for i,o in enumerate(actors):
   m=o.data;n=len(m.vertices);M={n0:fa.attr(m,n0,t)for n0,t in (('original_host','INT'),('stable_organ_id','INT'),('born_age','FLOAT'),('leaf_scale','FLOAT'),('leaf_phase','FLOAT'),('rest_angles','FLOAT_VECTOR'),('ground_seat','FLOAT_VECTOR'))};rn=[q for q in original_rows if q['spur']!=-1 and q['variant']==i];old,new=expected_angles(rn,pose_records[i]);need(np.array_equal(old,M['rest_angles']) and np.array_equal(M['original_host'],host[offset:offset+n]),'same original exact physical petiole source rows and prior actor fields')
   f0,g0,e0,fr,ag=field0(spec,keys,M,first_records[i],inv);ground,enable,r=mature_field(spec,keys,M,mature_old[i],prior_deltas[i],strict_deltas[i],inv);count=len(first_records[i]['actual_active_full_ground_source_rows']);first+=count;mature+=strict_deltas[i]['actual_same_mature_released_rows'];offset+=n
   ph=M['leaf_phase'].astype(float);drop=spec['fall_base']+ph*spec['fall_spread'];selected=np.r_[np.linspace(0,len(ph)-1,min(32,len(ph))).astype(np.int32),np.flatnonzero(M['leaf_scale']*e0>.018)];drop_samples.extend(drop[selected].tolist());drop_samples.extend((1.+drop[selected[:32]]).tolist());drop_samples.extend((2.+drop[selected[:32]]).tolist())
   f={RELEASE:f0,GROUND:g0,ENABLE:e0,ADULT_GROUND:ground,ADULT_ENABLE:enable,R1:r[0][0],R2:r[1][0],ATTR:new}
   for v in out:out[v].append(f[v])
   history.append({'actor':o.name,'original_fields':original_fields(o,fa.attr),'native_first_actual_released_rows':count,'native_same_mature_released_rows':strict_deltas[i]['actual_same_mature_released_rows'],'new_supported_living_angles_rows':len(pose_records[i]),'new_native_field_hashes':{n0:digest(x)for n0,x in f.items()}})
  need(offset==len(host),'same native full original leaf actor row count')
  c=actual_native_clock_witness(scene,clockdoc,prior_stock,np.asarray(drop_samples,float),inv)
  return {n:np.concatenate(v,axis=0)for n,v in out.items()},{'actual_first_year_eligible_rows':first,'actual_mature_eligible_rows':mature,'actual_source_actual_native_clock_witness':c,'actual_original_native_actor_field_closure':history}
 # Exact older annual graph, improve attached native pose without changing
 # original matrix after its natural first .64 fall; no overwrite of old
 # rest_angles field. Existing same physical landing/preceding annual carry
 # uses previous genuine original source resting angle and scale.
 def pose_lines():
  return '''old_rot=(rx,ry,rz);live_rot=g.split(g.attr(ATTR,"FLOAT_VECTOR"));pose_handoff=g.smooth(f,0.,HANDOFF)
 def exact_switch(flag,false,true):
  q=g.node("GeometryNodeSwitch","Exact corrected attached pose and old original flight endpoint");q.input_type="FLOAT";g.set(socket(q.inputs,"Switch","BOOLEAN"),flag);g.set(socket(q.inputs,"False","VALUE"),false);g.set(socket(q.inputs,"True","VALUE"),true);return socket(q.outputs,"Output","VALUE")
 vals=[]
 for nw,old in zip(live_rot,old_rot):
  d=g.minus(old,nw);delta=g.M("ARCTAN2",g.sin(d),g.M("COSINE",d));blend=g.plus(nw,g.times(pose_handoff,delta));returned=exact_switch(g.M("GREATER_THAN",f,HANDOFF),blend,old);vals.append(exact_switch(g.M("LESS_THAN",f,1.e-8),returned,nw))
 rx,ry,rz=vals
 '''
 group=clone(an.groups,[('theta=g.plus(g.times(t,5.75',pose_lines()+'theta=g.plus(g.times(t,5.75')],{'ATTR':ATTR,'HANDOFF':HANDOFF})
 source=clone(fa.apply,[],{'actual_release_fields':fields,'material_donor':an.material_donor,'groups':group})
 result=source(scene,spec,wood,original_rows,keys,roottri)
 need(all(original_fields(scene.objects[q['actor']],fa.attr)==q['original_fields']for q in history),'all original source leaf actor fields unchanged after additive actual annual clock/ground and physical live petiole operation')
 return result
