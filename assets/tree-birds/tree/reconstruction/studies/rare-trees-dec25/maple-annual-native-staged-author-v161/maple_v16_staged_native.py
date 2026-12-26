"""Future conditional staged native Maple annual author. Exact accepted V15
first. Wood/source candidate and independent stock separate from full
new organ actor source candidate and independent stock. Real native source
ledger preserves all existing 453 original objects and old mesh/material/
actions. No prior master overwrites, no render. Root-only future guarded
scope; do not launch before actual prerequisites and guard review."""
import sys,json,hashlib,importlib.util,runpy
from pathlib import Path
import numpy as np
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;BASE=HERE.parent;sys.path.insert(0,str(BASE/'maple-root-and-growth-combined-native-v15'))
import maple_persistent_growth_native as G
H=G.H;js=G.js;V=G.V
W16='6a123dfb32fdeb75ba7feb18b658064c5a7e362593679a78b9dfcb63504570c5';L16='92a9adcd0cc75e3db06dcded4ac07c3fc524cee30bbca4f2281d12cbcedb787b';F16='7bc92a612fac9bb659475824da38d2ca67e80cb2e5fcc175487d90876189c9ea';NUM='2e9683036615350209e751b640c90ece19de33ce3d67cff0ad0871c975304b0b';MERGE='a856456324e693de777035444f0a1a3c8ddc03b0ed9fad24839f022e95fd4bdb'
SRC=BASE/'japanese-maple';BIND=SRC/'v16-native-prerequisite-v15-full-acceptance.json';ROOT=SRC/'native-author-guarded-annual-growth-v16';OLD=G.ROOT;WROOT=ROOT/'wood-stage';LROOT=ROOT/'organ-stage';WMASTER=WROOT/'Japanese-Maple-Annual-Wood-V16.blend';LMASTER=LROOT/'Japanese-Maple-Living-Annual-Renewal-V16.blend';WAUTH=WROOT/'author-proof.json';LAUTH=LROOT/'author-proof.json';WTEXT='Maple V16 · true annual wood provenance';LTEXT='Maple V16 · annual leaves and winter buds'
def rd(p,h):assert G.disk(p)==h;return json.loads(p.read_bytes())
def load(n,p,h):
    assert G.disk(p)==h;s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
W=load('annual_exact_wood',BASE/'maple-annual-native-wood-module-v162/maple_annual_native_wood.py',W16);L=load('annual_exact_organs',BASE/'maple-annual-native-leaf-bud-module-v161/maple_annual_native_leaf_bud.py',L16)
def source_authority(bcp):
    a=rd(BIND,bcp);mp=a['native_sha256'];ap=a['author_sha256'];assert G.disk(G.MASTER)==mp and G.disk(G.AUTH)==ap and G.disk(G.ROOT/'verify-source/proof.json')==a['independent_source_sha256'] and a['source_exact_V15_combined_sha256']==MERGE
    assert a['actual_V15_all_5_native_same_host_contact_gates_passed']and a['actual_V15_all_7_root_terrain_gates_passed']and a['actual_V12_398_wings_and_full_adult_native_gates_preserved']
    paths={q['scope']:q['sha256']for q in a['actual_V15_complete_all_17_reference_contact_and_root_scopes']};assert set(paths)=={f'{m}-{f:03d}'for m in ('reference','candidate')for f in (140,250,280,312,345)}|{f'root-{f:03d}'for f in (1,20,40,64,366,845,1085)}
    for k,h in paths.items():
        q=rd(OLD/k/'proof.json',h)
        if k.startswith('candidate'):assert q['actual_native_same_host_contact_gate_passed']and not q['actual_native_same_host_contact_violations']
        elif k.startswith('root'):assert q['actual_independent_native_root_physical_gate']
        else:assert q['actual_readonly_diagnostic_complete']and q['mode']=='reference'
    num=rd(BASE/'maple-annual-relative-key-numerics-v16/source-proof.json',NUM);assert num['actual_source_only_numerical_candidate_ready']and num['actual_all365_future_adult_native_f32_source_triangle_witnesses']==1845440
    return a
def old_context(bpy,a):
    c=rd(G.HERE/'native-contract.json',G.CONTRACT);cc=rd(G.HERE/'combined-native-contract.json',G.CCON);old=rd(G.OLD/'author-proof.json',G.A12)
    S=bpy.context.scene;w=bpy.data.objects[c['actual_old_wood_object']];l=bpy.data.objects[c['actual_old_leaf_object']];ad=bpy.data.objects[c['actual_separate_adult_leaf_object']];p12=rd(SRC/'v12-adult-phenology-source-proof.json',V.QSHA);proto=next(n.inputs['Object'].default_value for n in l.modifiers[0].node_group.nodes if n.bl_idname=='GeometryNodeObjectInfo');assert proto.name==p12['actual_existing_leaf_prototype']
    A=runpy.run_path(str(BASE/'japanese-maple-structural-v7/author_structural_maple.py'),run_name='V16_original_native_authority');OW=np.frombuffer((SRC/'v11-native-expectations/wood-poses.f32').read_bytes(),'<f4').reshape(15,53505,3);assert [H(v.tobytes())for v in OW]==c['actual_exact_original_wood_pose_hashes']
    assert S.frame_current==484 and S.frame_start==1 and S.frame_end==1085 and A['camera_digest'](S)==old['original_exact_camera_sha256']
    return dict(cn=c,cc=cc,S=S,wood=w,leaf=l,adult=ad,proto=proto,A=A,q=p12,OW=OW,old_author=old)
def previous_ledger(bpy,c,inventory):
    # Same exact original G.ledger algorithm, but normalize only declared
    # object count addition by selecting all exact prior original names;
    # original wood donor retained as actual mesh for original row replay.
    names=c['cn']['actual_all_453_original_object_names'];assert len(names)==453
    if inventory is None:groups=sorted(g.name for g in bpy.data.node_groups);mats=sorted(m.name for m in bpy.data.materials);inventory=dict(groups=groups,materials=mats)
    else:
        assert set(inventory['groups'])<=set(g.name for g in bpy.data.node_groups)and set(inventory['materials'])<=set(m.name for m in bpy.data.materials)
    wname=c['cn']['actual_old_wood_mesh_name'];oldwood=bpy.data.meshes[wname];masked={wname,c['leaf'].data.name};mesh={};obj={}
    for o in [bpy.data.objects[n]for n in sorted(names)]:
        d=oldwood if o==c['wood']else o.data;row=dict(name=o.name,type=o.type,data=d.name if d else None,parent=o.parent.name if o.parent else None,matrix_basis=list(map(list,o.matrix_basis)),matrix_world=list(map(list,o.matrix_world)),matrix_parent_inverse=list(map(list,o.matrix_parent_inverse)),hide_render=o.hide_render,hide_viewport=o.hide_viewport,hide_set=o.hide_get(),collections=sorted(x.name for x in o.users_collection),animation=G.animation(o),modifiers=[G.modifier(m)for m in o.modifiers],properties={str(k):V.primitive(o[k])for k in o.keys()})
        if o.type=='MESH':
            if d.name not in mesh:mesh[d.name]=G.mesh_ledger(d,d.name in masked,c if d.name==wname else None,True)
            row['actual_normalized_mesh_sha256']=mesh[d.name]
        elif o.type=='CAMERA':row['camera']=[d.type,d.lens,d.ortho_scale,d.clip_start,d.clip_end,d.sensor_fit,d.shift_x,d.shift_y,G.animation(d)]
        elif o.type=='LIGHT':row['light']=[d.type,d.energy,list(d.color),G.animation(d)]
        obj[o.name]=H(js(row))
    groups={n:G.graph(bpy.data.node_groups[n])for n in inventory['groups']};mats={n:H(js([n,list(bpy.data.materials[n].diffuse_color),G.graph(bpy.data.materials[n].node_tree)if bpy.data.materials[n].node_tree else None]))for n in inventory['materials']}
    S=c['S'];q=dict(actual_all_453_object_ids_and_transforms_actions_visibility_material_group_ledger_sha256=H(js(obj)),actual_all_source_meshes_normalized_only_two_early_shape_coordinate_sets_sha256=H(js(mesh)),actual_original_material_and_node_graph_ledger_sha256=H(js([groups,mats])),actual_original_all_453_row_hashes=obj,actual_exact_unchanged_camera_sha256=c['A']['camera_digest'](S),actual_frame_span=[S.frame_start,S.frame_end],actual_453_objects=len(obj),actual_masked_only_two_explicit_mesh_IDs=sorted(masked))
    return q,inventory
def prior_verify(bpy,c,a,inv):
    old=rd(G.AUTH,a['author_sha256']);l,inv=previous_ledger(bpy,c,inv);assert l==old['actual_exact_original_noncoordinate_scene_ledger'];org=G.organs(bpy,c);assert org==old['actual_exact_original_adult_annual_and_flight_source']
    return dict(actual_original_453_object_source_and_action_ledger_exact=l,actual_original_source_group_and_material_name_inventory=inv,actual_original_all_V12_adult_buds_flowers_samara_and_early_leaf_source_exact=org)
def wood_verify(bpy,c,w0):
    o=c['wood'];m=o.data;assert m.name==W.NEWN and bpy.data.meshes[W.OLDN].use_fake_user;w=W.load();W.topology_check(m,w,True);K=m.shape_keys;old=bpy.data.meshes[W.OLDN].shape_keys;keys=list(K.key_blocks);assert len(keys)==26 and K.use_relative and K.animation_data.action==old.animation_data.action
    assert [W.hashb(W.shape(k).tobytes())for k in keys[:15]]==[W.hashb(v.tobytes())for v in w['W']]and [W.keyrow(k)for k in keys[:15]]==[W.keyrow(k)for k in old.key_blocks]
    assert V.action_rows(K.animation_data.action)==V.action_rows(old.animation_data.action) and len(K.animation_data.drivers)==11
    r=w0['actual_new_annual_mature_relative_shapes'];assert len(r)==11
    for z,k in zip(r,keys[15:]):
        assert k.name==z['name'] and k.relative_key.name==z['actual_relative_key_name']and W.hashb(W.shape(k).tobytes())==z['source_full_shape_sha256']
        f=next(f for f in K.animation_data.drivers if f.data_path=='key_blocks["'+k.name+'"].value');assert f.driver.expression==z['source_driver_expression']and f.driver.is_simple_expression and f.driver.is_valid and f.is_valid and not f.mute
    assert len(m.materials)==2 and m.materials[0]==bpy.data.meshes[W.OLDN].materials[0] and m.materials[1].name==w['M'].LABEL
    cache=w['C'];metrics=w0['actual_exact_new_annual_cortex_field_sha256']
    for n,h in metrics.items():
        a=m.attributes[n];prop='vector'if a.data_type=='FLOAT_VECTOR'else'value';width=3 if prop=='vector'else 1;d=np.empty(len(a.data)*width,'f4');a.data.foreach_get(prop,d);assert H(d.tobytes())==h
    return dict(actual_26_shape_keys_and_11_native_valid_simple_relative_drivers_exact=True,actual_initial_15_original_source_coordinates_and_actions_exact=True,actual_new_continuous_welded_topology_and_domain_mapping_exact=True,actual_future_annual_cortex_native_graph_sha256=G.graph(m.materials[1].node_tree),actual_existing_original_cortex_material_exact=True,actual_7_new_temporal_metric_fields_exact=metrics,actual_old_recoverable_native_mesh_name=W.OLDN)
def save_new(bpy,p,out,text,z):
    assert not p.exists()and not out.exists()and bpy.data.texts.get(text)is None and not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False)
    bpy.data.texts.new(text).write(json.dumps(dict(actual_exact_author_ledger_sha256=H(js(z))),sort_keys=True));bpy.context.preferences.filepaths.save_version=0;assert bpy.ops.wm.save_as_mainfile(filepath=str(p),compress=True,check_existing=False)=={'FINISHED'};z.update(native_sha256=G.disk(p),native_bytes=p.stat().st_size)
    write(out,z)
def write(out,z):
    with out.open('x')as f:json.dump(z,f,sort_keys=True,indent=2);f.write('\n')
def stored(bpy,master,author,mp,ap,text):
    assert Path(bpy.data.filepath)==master and G.disk(master)==mp;r=rd(author,ap);assert r['native_sha256']==mp and r['native_bytes']==master.stat().st_size
    q=json.loads(bpy.data.texts[text].as_string());assert q['actual_exact_author_ledger_sha256']==H(js({k:v for k,v in r.items()if k not in ('native_sha256','native_bytes')}));return r
def main(bpy,mode,bcp,mp,ap,stock,out):
    a=source_authority(bcp);out=Path(out);assert not out.exists();c=old_context(bpy,a);S=c['S']
    if mode=='wood-author':
        assert mp==a['native_sha256']and ap==a['author_sha256']and stock=='-'and Path(bpy.data.filepath)==G.MASTER and len(bpy.data.objects)==453 and out==WAUTH
        old=prior_verify(bpy,c,a,None);print('V16 prior exact V15 453 original source rows independently rebound',flush=True);x=W.author_wood(bpy,c['wood'],W.load(),V.action_rows);S.frame_set(484);bpy.context.view_layer.update();assert old==prior_verify(bpy,c,a,old['actual_original_source_group_and_material_name_inventory']);v=wood_verify(bpy,c,x);print('V16 exact new welded native wood and source checks',flush=True)
        z=dict(scope='V16 isolated native annual wood-stage candidate. All prior actual source preserved. Native independent stock and organ stage pending.',source_V15_full_acceptance_sha256=bcp,source_V15_native_sha256=mp,source_V15_author_sha256=ap,actual_prior_exact_source=old,actual_wood_author=x,actual_wood_source_native=v,actual_artist_acceptance=False);save_new(bpy,WMASTER,WAUTH,WTEXT,z)
    elif mode=='wood-stock':
        assert stock=='-'and len(bpy.data.objects)==453;r=stored(bpy,WMASTER,WAUTH,mp,ap,WTEXT);assert r['source_V15_full_acceptance_sha256']==bcp
        old=prior_verify(bpy,c,a,r['actual_prior_exact_source']['actual_original_source_group_and_material_name_inventory']);v=wood_verify(bpy,c,r['actual_wood_author']);assert old==r['actual_prior_exact_source']and v==r['actual_wood_source_native']
        write(out,dict(scope='Exact independent V16 wood-stage native stock readback, original prior source, real new cambium and cortex fields.',native_sha256=mp,source_author_sha256=ap,source_V15_full_acceptance_sha256=bcp,actual_independent_exact_wood_source=True,actual_wood_source_native=v))
    elif mode=='organ-author':
        r=stored(bpy,WMASTER,WAUTH,mp,ap,WTEXT);s=rd(WROOT/'verify-source/proof.json',stock);assert s['native_sha256']==mp and s['source_author_sha256']==ap and s['actual_independent_exact_wood_source']and r['source_V15_full_acceptance_sha256']==bcp and len(bpy.data.objects)==453 and out==LAUTH
        old=prior_verify(bpy,c,a,r['actual_prior_exact_source']['actual_original_source_group_and_material_name_inventory']);v=wood_verify(bpy,c,r['actual_wood_author']);assert old==r['actual_prior_exact_source']and v==r['actual_wood_source_native']==s['actual_wood_source_native']
        x=L.author(bpy,L.load());p=rd(BASE/'maple-annual-native-leaf-bud-module-v161/source-proof.json',F16);expected={q['name']:q for q in p['actual_384_exact_native_source_curve_recipes']};assert x['actual_native_scalar_curve_key_total']==p['actual_all_native_scalar_curve_key_count']
        for q in x['actual_384_exact_source_actor_records']:
            want=expected[q['object']];assert q['actual_source_curve_sha256']==want['actual_exact_native_f32_source_curve_sha256']and q['actual_exact_native_scalar_curve_key_count']==want['actual_native_scalar_curve_key_count']
        assert len(bpy.data.objects)==837 and old==prior_verify(bpy,c,a,old['actual_original_source_group_and_material_name_inventory'])and v==wood_verify(bpy,c,r['actual_wood_author']);z=dict(scope='V16 isolated full annual living source candidate, new wood/leaf/bud anatomy and physical release; independent full native dynamic and optical acceptance pending.',source_V15_full_acceptance_sha256=bcp,source_wood_stage_native_sha256=mp,source_wood_stage_author_sha256=ap,source_wood_stage_independent_sha256=stock,actual_prior_exact_source=old,actual_wood_source_native=v,actual_organ_source_native=x,actual_exact_pure_actor_curve_receipt_sha256=F16,actual_artist_acceptance=False);save_new(bpy,LMASTER,LAUTH,LTEXT,z)
    elif mode=='organ-stock':
        assert stock=='-'and len(bpy.data.objects)==837;r=stored(bpy,LMASTER,LAUTH,mp,ap,LTEXT);assert r['source_V15_full_acceptance_sha256']==bcp
        w=rd(WAUTH,r['source_wood_stage_author_sha256']);assert G.disk(WMASTER)==r['source_wood_stage_native_sha256'];s=rd(WROOT/'verify-source/proof.json',r['source_wood_stage_independent_sha256']);assert s['actual_independent_exact_wood_source']
        old=prior_verify(bpy,c,a,r['actual_prior_exact_source']['actual_original_source_group_and_material_name_inventory']);v=wood_verify(bpy,c,w['actual_wood_author']);x=L.verify_source(bpy,L.load());assert old==r['actual_prior_exact_source']and v==r['actual_wood_source_native']and x==r['actual_organ_source_native']
        write(out,dict(scope='Exact independent native V16 static wood + 384 real organ actor source, dynamic lifecycle and actual optics separately required.',native_sha256=mp,source_author_sha256=ap,source_V15_full_acceptance_sha256=bcp,actual_independent_exact_full_source=True,actual_wood_source_native=v,actual_organ_source_native=x,actual_prior_453_original_source_exact=True))
    else:raise AssertionError(mode)
if __name__=='__main__':
    import bpy
    main(bpy,*sys.argv[sys.argv.index('--')+1:])
