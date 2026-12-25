"""Exact source-vs-derived runtime transform authority for existing E6.
All stored Object source transforms are already byte-equal E5→E6, while
Blender matrix_local is a derived parent inverse and demonstrably NaN/
ill-conditioned for dormant hierarchy rows. No actual source, camera, live
transform, driver, geometry or action assertion may be relaxed.
"""
import json,math,hashlib,collections
from pathlib import Path
import numpy as np
import e6_author_cached_legacy as E
def disk(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def flat(m):return [float(v)for r in m for v in r]
def fv(x):return [float(v)for v in x]
def finite(m):return all(math.isfinite(x)for x in flat(m))
def static_transform(o):
    q=dict(parent=o.parent.name if o.parent else None,parent_type=o.parent_type,parent_bone=o.parent_bone,matrix_parent_inverse=flat(o.matrix_parent_inverse),matrix_basis=flat(o.matrix_basis),location=fv(o.location),rotation_mode=o.rotation_mode,rotation_euler=fv(o.rotation_euler),rotation_quaternion=fv(o.rotation_quaternion),rotation_axis_angle=fv(o.rotation_axis_angle),scale=fv(o.scale),delta_location=fv(o.delta_location),delta_rotation_euler=fv(o.delta_rotation_euler),delta_rotation_quaternion=fv(o.delta_rotation_quaternion),delta_scale=fv(o.delta_scale))
    assert all(math.isfinite(v)for x in q.values()if isinstance(x,list)for v in x),(o.name,'nonfinite persistent source transform RNA')
    return q
def object_row(o,ngcache):
    q=dict(name=o.name,type=o.type,parent=o.parent.name if o.parent else None,matrix=[list(r)for r in o.matrix_local],hide_render=o.hide_render,hide_viewport=o.hide_viewport,drivers=E.drivers(o),action=E.action(o),properties={str(k):E.primitive(o[k])for k in o.keys()if k not in ('E6 root surface revision','E6 lip surface revision')})
    if o.type=='CAMERA':q['camera']=dict(type=o.data.type,ortho=o.data.ortho_scale,lens=o.data.lens,sensor_fit=o.data.sensor_fit,clip_start=o.data.clip_start,clip_end=o.data.clip_end,shift_x=o.data.shift_x,shift_y=o.data.shift_y,action=E.action(o.data),drivers=E.drivers(o.data))
    if o.type=='LIGHT':q['light']=[o.data.type,o.data.energy,list(o.data.color)]
    q['modifier_sources']=[E.modifier_signature(m,ngcache)for m in o.modifiers]
    return q
def ownership(o):
    x=o
    while x is not None:
        if 'native_axis_id'in x:return int(x['native_axis_id'])
        x=x.parent
    return None
def evaluated(bpy,A,dg,complete=False):
    S=bpy.context.scene;C=bpy.data.objects['Clock · plant age apart from local weather'].evaluated_get(dg);age=float(C['Years']);day=float(C['Day']);world=hashlib.sha256();active=hashlib.sha256();data={};active_count=0;dormant_count=0;active_axes=0;max_parent_error=0.;world_count=0
    for o in sorted(S.objects,key=lambda x:x.name):
        e=o.evaluated_get(dg);assert finite(e.matrix_world),(S.frame_current,o.name,'nonfinite evaluated actual world matrix')
        assert finite(e.matrix_basis),(S.frame_current,o.name,'nonfinite evaluated local basis')
        axis=ownership(o);hidden=bool(o.hide_render or e.hide_render or any(x.hide_render for x in o.users_collection))
        unborn=False;retired=False
        if axis is not None:
            q=A[axis];unborn=age<=float(q['birth']);retired=age>=float(q['retirement'])
        is_live=not (hidden or unborn or (retired and not o.name.startswith('Wood scar ')))
        if 'native_axis_id'in o and is_live and max(e.scale)>.01:
            active_axes+=1
            if o.parent:
                pe=o.parent.evaluated_get(dg);gap=(pe.matrix_world@e.location-e.matrix_world.translation).length;assert gap<1e-4
                max_parent_error=max(max_parent_error,gap)
        wm=flat(e.matrix_world);bm=flat(e.matrix_basis);row=dict(object=o.name,actual_evaluated_world=wm,actual_evaluated_basis=bm,actual_render_hidden=hidden,actual_axis=axis,actual_axis_unborn=unborn,actual_axis_retired=retired,actual_source_live=is_live)
        world.update(E.js(row));world_count+=1
        if is_live:active.update(E.js(row));active_count+=1
        else:dormant_count+=1
        if complete:
            if o.parent:
                pm=np.asarray([list(r)for r in o.parent.evaluated_get(dg).matrix_world],dtype='f8')[:3,:3]
                row['parent_world_abs_determinant']=abs(float(np.linalg.det(pm)));row['parent_world_min_column_norm']=float(np.min(np.linalg.norm(pm,axis=0)))
            else:row['parent_world_abs_determinant']=None;row['parent_world_min_column_norm']=None
            data[o.name]=row
    assert world_count==6416 and active_count+dormant_count==6416 and active_axes>1
    return dict(frame=S.frame_current,age_years=age,local_day=day,actual_all_6416_evaluated_world_and_basis_finite=True,actual_world_and_evaluated_basis_sha256=world.hexdigest(),actual_live_world_and_basis_sha256=active.hexdigest(),actual_live_objects=active_count,actual_dormant_or_render_hidden_objects=dormant_count,actual_active_source_axes=active_axes,actual_max_active_parent_axil_error_m=max_parent_error),data
def snapshot(bpy,trunk,peels,A):
    S=bpy.context.scene;h=hashlib.sha256();hs=hashlib.sha256();ht=hashlib.sha256();hm=hashlib.sha256();rows={};transforms={};seen={};n=0;ng={};cnt=collections.Counter()
    for o in sorted(S.objects,key=lambda x:x.name):
        q=object_row(o,ng);h.update(E.js(q));rows[o.name]=q;hs.update(E.js({k:v for k,v in q.items()if k!='matrix'}))
        st=static_transform(o);transforms[o.name]=st;ht.update(E.js([o.name,st]))
        for x in q['modifier_sources']:cnt[x['type']+(' supported IDProperties'if x['IDProperties']['supported']else ' RNA rejects IDProperties')]+=1
        if o.type=='MESH':
            key=o.data.name
            if key not in seen:seen[key]=E.mesh_digest(o,trunk,peels)
            hm.update(E.js([o.name,key,seen[key]]));n+=1
    raw=dict(frame_current=S.frame_current,timeline=[S.frame_start,S.frame_end,S.render.fps],camera=S.camera.name,objects=len(S.objects),mesh_objects=n,unique_meshes=len(seen),same_scene_object_and_action_ledger_sha256=h.hexdigest(),all_original_mesh_source_data_ledger_sha256=hm.hexdigest(),actual_modifier_RNA_IDProperties_census=dict(cnt),actual_original_native_modifier_group_sha256=ng)
    phase,world=evaluated(bpy,A,bpy.context.evaluated_depsgraph_get(),True)
    return dict(raw=raw,source_excluding_only_derived_matrix_local_sha256=hs.hexdigest(),source_persistent_transform_RNA_and_basis_sha256=ht.hexdigest(),rows=rows,transforms=transforms,world=world,phase=phase)
def restore(first,last,expected,diagnostic,pure):
    assert first['raw']==expected and first['raw']['frame_current']==last['raw']['frame_current']==43
    assert {k:v for k,v in first['raw'].items()if k!='same_scene_object_and_action_ledger_sha256'}=={k:v for k,v in last['raw'].items()if k!='same_scene_object_and_action_ledger_sha256'}
    assert first['source_excluding_only_derived_matrix_local_sha256']==last['source_excluding_only_derived_matrix_local_sha256']
    if first['transforms']!=last['transforms']:
        bad=[(k,[f for f in first['transforms'][k]if first['transforms'][k][f]!=last['transforms'][k][f]])for k in first['transforms']if first['transforms'][k]!=last['transforms'][k]]
        print('PERSISTENT SOURCE RNA DIFFERENCE HOLD',len(bad),bad[:30],flush=True)
    assert first['source_persistent_transform_RNA_and_basis_sha256']==last['source_persistent_transform_RNA_and_basis_sha256'] and first['transforms']==last['transforms']
    if first['world']!=last['world']:
        bad=[(k,[f for f in first['world'][k]if first['world'][k][f]!=last['world'][k][f]])for k in first['world']if first['world'][k]!=last['world'][k]]
        print('ACTUAL EVALUATED WORLD RESTORE DIFFERENCE HOLD',len(bad),bad[:40],flush=True)
    assert first['phase']==last['phase'],(first['phase'],last['phase'])
    assert first['world']==last['world']
    assert len(first['rows'])==len(last['rows'])==6416 and set(first['rows'])==set(last['rows'])
    known=set(diagnostic['actual_changed_object_names']);assert len(known)==100 and diagnostic['actual_changed_object_field_census']=={'matrix':100}and diagnostic['actual_changed_mesh_digest_count']==diagnostic['actual_changed_group_count']==0
    cases=[]
    for name in sorted(first['rows']):
        a,b=first['rows'][name],last['rows'][name]
        assert {k:v for k,v in a.items()if k!='matrix'}=={k:v for k,v in b.items()if k!='matrix'}
        fa,fb=finite(a['matrix']),finite(b['matrix']);different=E.js(a['matrix'])!=E.js(b['matrix'])
        if fa and fb and not different:continue
        assert name in known,(name,'uncatalogued derived local difference')
        w=first['world'][name];assert not w['actual_source_live'] and (w['actual_render_hidden']or w['actual_axis_unborn']or w['actual_axis_retired']),(name,'actual live matrix_local abnormal')
        assert first['transforms'][name]==last['transforms'][name] and first['world'][name]==last['world'][name]
        cases.append(dict(object=name,actual_initial_matrix_local_finite=fa,actual_restored_matrix_local_finite=fb,canonical_derived_matrix_local_changed=different,actual_render_hidden=w['actual_render_hidden'],actual_axis_unborn=w['actual_axis_unborn'],actual_axis_retired=w['actual_axis_retired'],actual_parent_world_abs_determinant=w['parent_world_abs_determinant'],actual_parent_world_min_column_norm=w['parent_world_min_column_norm'],actual_same_exact_persistent_transform_and_evaluated_world=True))
    assert cases and set(x['object']for x in cases)<=known
    assert pure['actual_all_6416_saved_Object_persistent_transform_records_exact'] and pure['actual_all_saved_transform_floats_finite'] and pure['actual_saved_transform_differences']==0 and pure['matrix_local_is_not_persisted_SDna_Object_field']
    return dict(scope='Exact initial full author ledger retained; all 6416 source object fields, persistent transforms, evaluated world/basis and nonruntime driver/action/mesh/group values exactly restored. Only documented derived dormant matrix_local may be nonfinite/inconsistent; no active world transformation nonfinite.',source_actual_exact_saved_transform_ledger_sha256=pure['actual_saved_transform_identical_ledger_sha256'],actual_initial_strict_full_ledger=first['raw'],actual_restored_raw_full_ledger=last['raw'],actual_all_source_fields_except_only_nonpersisted_matrix_local_exact_sha256=first['source_excluding_only_derived_matrix_local_sha256'],actual_all_persistent_RNA_transforms_and_basis_exact_sha256=first['source_persistent_transform_RNA_and_basis_sha256'],actual_all_6416_evaluated_world_basis_before_after_exact=True,actual_same_age_frame43_world_basis_proof=first['phase'],actual_abnormal_derived_inactive_rows=cases,actual_derived_inactive_row_count=len(cases),actual_canonical_derived_matrix_local_changed_count=sum(x['canonical_derived_matrix_local_changed']for x in cases),actual_no_active_derived_matrix_local_abnormality=True,actual_all_original_driver_geometry_camera_and_source_fields_exact=True)
