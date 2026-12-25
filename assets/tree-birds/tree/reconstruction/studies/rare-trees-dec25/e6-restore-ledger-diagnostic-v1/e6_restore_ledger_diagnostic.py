"""Read-only exact existing E6 saved-scene ledger restoration diagnosis.
Trace exact per-object source/action/RNA rows and mesh/group digests before and
after the same nine already accepted seasonal/root evaluations. No author,
save, renderer, retries, autoexec change or relaxation of verification.
"""
import bpy,sys,hashlib,json,collections,math
from pathlib import Path
from mathutils import Vector
sys.dont_write_bytecode=True
base,out=map(Path,sys.argv[sys.argv.index('--')+1:]);assert not out.exists()
A=base/'eucalyptus-e6-structural-v1';sys.path.insert(0,str(A))
import e6_author_cached_legacy as E
import e6_original_driver_ledger as C
def disk(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
master=base/'rainbow-eucalyptus/native-author-guarded-e6-cache-legacy-v1/Rainbow-Eucalyptus-Native-E6.blend'
author=master.parent/'author-proof.json';failed=master.parent/'reopen.log'
diag=base/'rainbow-eucalyptus/native-driver-diagnostic-e5-for-e6/driver-proof.json'
assert Path(bpy.data.filepath)==master and disk(master)=='98c7c5ba537bc327183b8c3a075ce9b50cf2c94168c73083fe80e94f58d9fe3d'
assert disk(author)=='9c2734d0fb9e8033f9c05df8ead9996ed364f37f8cb92f558ddb3c55a4ab8e38'
assert disk(failed)=='87572eafffd3f697a0204bd1eddd581cf397077bc89ef72739a3bbd36d9ffdbf' and disk(diag)==C.DIAG
z=json.loads(author.read_bytes());embedded=json.loads(bpy.data.texts[E.TEXT].as_string());assert all(z[k]==v for k,v in embedded.items())
assert z['native_sha256']==disk(master)and z['native_bytes']==master.stat().st_size
assert not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False)
C.bind(bpy,diag)
S=bpy.context.scene;t=bpy.data.objects['Wood continuous bole · shared annual rings'];clock=bpy.data.objects['Clock · plant age apart from local weather']
peels=[bpy.data.objects[f'Actual loose bark ribbon E {i:03d}']for i in range(48)]
pnames={o.name for o in peels}
old=base/'rainbow-eucalyptus/native-reopen-clean-e5/reopen-clean.json';cache=base/'rainbow-eucalyptus/e5-pure-expectations/source-expectations.json'
assert disk(old)==E.E.E5_READBACK and disk(cache)==E.E.E5_CACHE;oldproof=json.loads(old.read_bytes());Q=json.loads(cache.read_bytes())
def group_rows(group):
    def socket(q):
        d=dict(name=q.name,identifier=q.identifier,type=q.bl_idname,enabled=q.enabled)
        if hasattr(q,'default_value'):d['default']=E.primitive(q.default_value)
        return d
    nodes=[]
    for n in group.nodes:
        row=dict(name=n.name,type=n.bl_idname,inputs=[socket(q)for q in n.inputs],outputs=[socket(q)for q in n.outputs])
        for k in ('operation','data_type','domain','input_type','mode','transform_space','vector_type','integer','boolean','string','active_index','is_active_output'):
            if hasattr(n,k):row[k]=E.primitive(getattr(n,k))
        if hasattr(n,'node_tree')and n.node_tree is not None:row['nested_group']=n.node_tree.name
        nodes.append(row)
    it=[]
    for v in group.interface.items_tree:
        q=dict(name=v.name,item_type=v.item_type)
        for k in ('identifier','socket_type','in_out','default_value','attribute_domain','hide_value','force_non_field'):
            if hasattr(v,k):q[k]=E.primitive(getattr(v,k))
        it.append(q)
    return dict(name=group.name,nodes=nodes,interface=it,links=[dict(from_node=l.from_node.name,from_socket=l.from_socket.identifier,to_node=l.to_node.name,to_socket=l.to_socket.identifier)for l in group.links],drivers=E.drivers(group),action=E.action(group))
def object_row(o,ngcache):
    q=dict(name=o.name,type=o.type,parent=o.parent.name if o.parent else None,matrix=[list(r)for r in o.matrix_local],hide_render=o.hide_render,hide_viewport=o.hide_viewport,drivers=E.drivers(o),action=E.action(o),properties={str(k):E.primitive(o[k])for k in o.keys()if k not in ('E6 root surface revision','E6 lip surface revision')})
    if o.type=='CAMERA':q['camera']=dict(type=o.data.type,ortho=o.data.ortho_scale,lens=o.data.lens,sensor_fit=o.data.sensor_fit,clip_start=o.data.clip_start,clip_end=o.data.clip_end,shift_x=o.data.shift_x,shift_y=o.data.shift_y,action=E.action(o.data),drivers=E.drivers(o.data))
    if o.type=='LIGHT':q['light']=[o.data.type,o.data.energy,list(o.data.color)]
    q['modifier_sources']=[E.modifier_signature(m,ngcache)for m in o.modifiers]
    return q
def snap():
    h=hashlib.sha256();hmesh=hashlib.sha256();seen={};n=0;ngcache={};groups={};rows={};cnt=collections.Counter()
    for o in sorted(S.objects,key=lambda x:x.name):
        q=object_row(o,ngcache)
        for x in q['modifier_sources']:cnt[x['type']+(' supported IDProperties'if x['IDProperties']['supported']else ' RNA rejects IDProperties')]+=1
        h.update(E.js(q));rows[o.name]=q
        if o.type=='MESH':
            key=o.data.name
            if key not in seen:seen[key]=E.mesh_digest(o,t,pnames)
            hmesh.update(E.js([o.name,key,seen[key]]));n+=1
    for name,v in ngcache.items():
        g=bpy.data.node_groups[name];groups[name]=group_rows(g);assert E.H(E.js(groups[name]))==v
    q=dict(frame_current=S.frame_current,timeline=[S.frame_start,S.frame_end,S.render.fps],camera=S.camera.name,objects=len(S.objects),mesh_objects=n,unique_meshes=len(seen),same_scene_object_and_action_ledger_sha256=h.hexdigest(),all_original_mesh_source_data_ledger_sha256=hmesh.hexdigest(),actual_modifier_RNA_IDProperties_census=dict(cnt),actual_original_native_modifier_group_sha256=ngcache)
    return q,rows,seen,groups
before,objects0,mesh0,group0=snap()
assert before==z['actual_same_original_all_other_native_data']and S.frame_current==43
# Same nine date evaluation as the failed original independent reopen, in the
# same order, including source root/peel mesh and dormant legacy phase reads.
observations=[];prev={q['frame']:q for q in oldproof['bark_ribbon_visibility']['native_time_observations']}
ground=bpy.data.objects['Uneven continuous terrain under and beyond real roots']
for f in (43,85,241,261,423,506,593,672,696):
    S.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();C0=clock.evaluated_get(dg);age=float(C0['Years']);day=float(C0['Day']);visible=[]
    for i,o in enumerate(peels):
        d=(day+float(o['strip_clock_offset']))%365;ev=o.evaluated_get(dg);assert bool(ev.hide_render)==bool(ev.hide_viewport)==(age<7.8 or d<299)
        if not ev.hide_render:visible.append(i)
    if f in prev:assert age==prev[f]['age'] and day==prev[f]['day'] and len(visible)==prev[f]['visible_ribbons']
    ev=t.evaluated_get(dg);m=ev.to_mesh();G=ground.evaluated_get(dg);a=-1.;b=-1.
    try:
        for j in Q['blueprint']['root_outer_ring']:
            p=ev.matrix_world@m.vertices[j].co;hit,z0,_,_=G.ray_cast(Vector((p.x,p.y,4.)),Vector((0,0,-1)),distance=9.);assert hit;a=max(a,p.z-z0.z)
        assert a<.006
        if age>=27.49:
            for j in sum(Q['blueprint']['root_new_loops'][:-1],[]):
                p=ev.matrix_world@m.vertices[j].co;hit,z0,_,_=G.ray_cast(Vector((p.x,p.y,4.)),Vector((0,0,-1)),distance=9.);assert hit;b=max(b,p.z-z0.z)
            assert b>.05
    finally:ev.to_mesh_clear()
    observations.append(dict(frame=f,age_years=age,local_day=day,actual_visible_peel_ids=visible,actual_root_tip_highest_above_grade_m=a,actual_mature_root_crest_m=b,exact_dormant_legacy_state=C.phase(bpy,dg)))
S.frame_set(43)
after,objects1,mesh1,group1=snap()
def changed(a,b):return [k for k in sorted(set(a)|set(b))if a.get(k)!=b.get(k)]
assert set(objects0)==set(objects1)and set(mesh0)==set(mesh1)and set(group0)==set(group1)
keys=changed(before,after)
names=changed(objects0,objects1);mesh_names=changed(mesh0,mesh1);group_names=changed(group0,group1)
diff_fields=collections.Counter();details=[];matrix_max=0.
for name in names:
    a,b=objects0[name],objects1[name];ks=changed(a,b);diff_fields.update(ks)
    if 'matrix'in ks:matrix_max=max(matrix_max,max(abs(x-y)for A,B in zip(a['matrix'],b['matrix'])for x,y in zip(A,B)))
    details.append(dict(native_object=name,fields=ks,before={k:a[k]for k in ks},after={k:b[k]for k in ks}))
group_detail=[dict(group=k,fields=changed(group0[k],group1[k]),before={n:group0[k][n]for n in changed(group0[k],group1[k])},after={n:group1[k][n]for n in changed(group0[k],group1[k])})for k in group_names]
# Check whether an explicit ordinary view-layer update changes the specific
# previously discrepant runtime state. No source check is replaced by this
# observation and no second native job or source modification is performed.
bpy.context.view_layer.update()
ng={};updated=[]
for name in names:
    now=object_row(bpy.data.objects[name],ng);updated.append(dict(native_object=name,now_equal_to_initial=now==objects0[name],fields_still_changed=changed(objects0[name],now)))
group_updated={k:E.group_digest(bpy.data.node_groups[k])for k in group_names}
mesh_updated={}
for o in sorted(S.objects,key=lambda x:x.name):
    if o.type=='MESH'and o.data.name in mesh_names and o.data.name not in mesh_updated:mesh_updated[o.data.name]=E.mesh_digest(o,t,pnames)
assert S.frame_current==43 and disk(master)==z['native_sha256']
result=dict(scope='Exact read-only E6 authored source and failed post-phase ledger investigation; no verification acceptance or save.',source_native_sha256=disk(master),source_author_receipt_sha256=disk(author),source_previous_failed_reopen_sha256=disk(failed),exact_initial_ledger_before=before,actual_ledger_after_nine_dates_and_frame43=after,actual_changed_ledger_top_level_fields=keys,actual_changed_object_count=len(names),actual_changed_object_field_census=dict(diff_fields),actual_changed_object_names=names,actual_all_object_field_difference_sha256=E.H(E.js(details)),actual_first_80_object_differences=details[:80],actual_max_matrix_component_delta=matrix_max,actual_changed_mesh_digest_count=len(mesh_names),actual_changed_mesh_names=mesh_names,actual_changed_mesh_digests=[dict(name=k,before=mesh0[k],after=mesh1[k],after_explicit_view_update=mesh_updated.get(k))for k in mesh_names],actual_changed_group_count=len(group_names),actual_changed_group_fields=group_detail,actual_changed_group_after_explicit_view_update_sha256=group_updated,actual_changed_object_after_explicit_view_update=updated,actual_still_changed_object_count_after_explicit_view_update=sum(not x['now_equal_to_initial']for x in updated),all_actual_source_phase_witnesses=observations,source_frame_restored=43)
with out.open('x')as f:json.dump(result,f,sort_keys=True,indent=2);f.write('\n')
print('E6 exact restored ledger field comparison',keys,len(names),len(mesh_names),len(group_names),flush=True)
