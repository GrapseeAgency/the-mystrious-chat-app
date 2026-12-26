"""Distinct E7 native re-author and composable independent stock scopes.
Only two explicitly audited shape-key payloads (root interior and 48 free
lips) plus shared cortex/rind/soil materials change. All 6416 original world
and persistent source identities, canopy, hooks, native clocks and cameras
remain exactly the accepted E6.1. Root executes guarded scopes; no render.
"""
import sys,json,hashlib,collections,math
from pathlib import Path
import numpy as np
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;BASE=HERE.parent;sys.path.insert(0,str(HERE));sys.path.insert(0,str(BASE/'eucalyptus-e61-scar-continuity-v1'))
import e7_cortex_source as P,e7_cortex_material as M,e61_scar_continuity as V
C=V.C;R=C.R;Compat=C.Compat
ROOT=BASE/'rainbow-eucalyptus/native-author-guarded-e7-cortex-id-fixed';MASTER=ROOT/'Rainbow-Eucalyptus-Native-E7.blend';AUTH=ROOT/'author-proof.json';OLD=V.ROOT;CACHE=BASE/'rainbow-eucalyptus/e7-cortex-expectations-v1';PURE='3f220b3533d53a94f8d2dbc8a5f8e22273e7f1454ca7d968ad37da813adc7463'
BASELINE='8f034f3606fc3a939786edc26ffeeabb3a83f56fb576b9575097317dfcded3bf';STATIC='408358323f4c579b741d9a1793546d7b40c47dd1f9d6ff12b7e9f20b1367d603';TEXT='E7 · exact local cortex and rooted shoulder';FRAMES=V.FRAMES
H=lambda b:hashlib.sha256(b).hexdigest();js=C.js;f32=C.f32

def read(p,h):assert P.disk(p)==h;return json.loads(Path(p).read_bytes())
def setup(bpy,new,mp,ap):
    assert P.disk(V.MASTER)==P.E61 and P.disk(V.AUTH)==P.AUTHOR
    oz=read(V.AUTH,P.AUTHOR);prior=read(OLD/'final-native-source-acceptance.json',P.ACCEPT);restore=read(OLD/'restore/proof.json',P.RESTORE);baseline=read(OLD/'baseline/proof.json',BASELINE);static=read(OLD/'static/proof.json',STATIC)
    assert prior['final_native_source_acceptance'] and prior['actual_all_9_pair_dates_passed'] and prior['actual_all_6416_world_basis_parent_rows_exact_after_restore'] and prior['actual_17762_driver_inventory_20_exact_path_substitutions_only_and_old_26_legacy_hidden'] and restore['actual_all_6416_world_and_basis_parent_condition_exact_after_chronology']
    assert prior['native_source_sha256']==P.E61 and prior['native_author_sha256']==P.AUTHOR and prior['baseline_sha256']==BASELINE and prior['static_sha256']==STATIC and prior['final_native_restore_sha256']==P.RESTORE
    old=read(C.AUTHOR,C.AUTHOR_SHA);eb=read(C.EXPECTED,'e71dc2d276a36a4ddebf4b046f4e148520d2cebd1d4ba07de84ec9edc0bd6b57');Q=read(C.CACHE,P.E5);oldstock=read(C.OLD,C.E.E5_READBACK)
    # Bind the exact preexisting 26 dormant legacy rows only; no new legacy
    # expressions permitted. All original actual E6.1 sources remained valid.
    Compat.bind(bpy,C.DRIVER)
    S=bpy.context.scene;assert S.frame_current==43 and S.camera.name=='Profile · same root in the whole portrait'and len(S.objects)==6416
    t=bpy.data.objects['Wood continuous bole · shared annual rings'];clock=bpy.data.objects['Clock · plant age apart from local weather'];peels=[bpy.data.objects[f'Actual loose bark ribbon E {i:03d}']for i in range(48)];A=read(C.GENOME,'bbadb64bd5dcd12f289a2624b7f1fee22ec36cee4524b970d56779abe18beecb')['genome_axes'];assert len(A)==1336 and len([o for o in S.objects if 'native_axis_id'in o])==1336
    assert all(oz[k]==v for k,v in json.loads(bpy.data.texts[V.TEXT].as_string()).items())
    V.verify_changes(bpy,clock,A,oz['actual_scar_exact_driver_replacements']);assert C.group_digest(bpy.data.node_groups[V.NAME])==oz['actual_single_new_node_group_digest']
    q=read(CACHE/'source-proof.json',PURE);assert q['source_E61_sha256']==P.E61 and q['source_E61_complete_acceptance_sha256']==P.ACCEPT
    raw={}
    for a in q['local_source_files']:
        v=CACHE/a['name'];assert v.is_file()and not v.is_symlink()and v.stat().st_size==a['bytes'] and P.disk(v)==a['sha256'];raw[a['name']]=v.read_bytes()
    assert set(raw)=={'root-full.f32','rind-curls.f32','physical-underlay.raw'}
    root=np.frombuffer(raw['root-full.f32'],'<f4').reshape(22913,3);curl=np.frombuffer(raw['rind-curls.f32'],'<f4').reshape(48,902,3);mask=np.frombuffer(raw['physical-underlay.raw'],np.uint8).reshape(3072,768,4);assert H(f32(root))==q['root']['new_root_full_sha256']and [H(f32(a))for a in curl]==[a['new_curl_sha256']for a in q['peels']];assert H(mask.tobytes())==q['actual_physical_underlay']['actual_sheet_lip_atlas_sha256']
    if new:
        assert Path(bpy.data.filepath)==MASTER and P.disk(MASTER)==mp;ar=read(AUTH,ap);assert ar['native_sha256']==mp and ar['native_bytes']==MASTER.stat().st_size and ar['source_E61_sha256']==P.E61 and ar['source_pure_sha256']==PURE
        z=json.loads(bpy.data.texts[TEXT].as_string());assert z['actual_author_ledger_sha256']==H(js({k:v for k,v in ar.items()if k not in ('native_sha256','native_bytes')}))
    else:
        assert Path(bpy.data.filepath)==V.MASTER and mp==P.E61 and ap==P.AUTHOR and not MASTER.exists()and not AUTH.exists();ar=None
    return dict(S=S,t=t,clock=clock,peels=peels,A=A,prior=prior,restore=restore,baseline=baseline,static=static,oz=oz,old=old,oldstock=oldstock,Q=Q,eb=eb,root=root,curl=curl,mask=mask,q=q,ar=ar,grade=P.grade_fun(*Q['terrain']['ground']))

def material_slots(bpy,mapping=None):
    # Normalization is exact explicitly declared five slot name replacements,
    # never skip material indices or independently changed object/mesh rows.
    X=hashlib.sha256();meshes={}
    for o in sorted(bpy.context.scene.objects,key=lambda x:x.name):
        if o.type!='MESH':continue
        m=o.data
        if m.name not in meshes:
            a=[x.name if x else None for x in m.materials]
            if mapping:a=[mapping.get(s,s)for s in a]
            v=np.empty(len(m.polygons),dtype='i4');m.polygons.foreach_get('material_index',v);meshes[m.name]=H(js(a)+v.astype('<i4').tobytes())
        X.update(js([o.name,m.name,meshes[m.name]]))
    return X.hexdigest()
def shader_signature(m):
    t=m.node_tree;assert t is not None
    rows=[]
    for n in t.nodes:
        values={k:C.primitive(getattr(n,k))for k in ('operation','data_type','mode','domain','input_type','uv_map','attribute_name','interpolation','extension','projection','blend_type','feature','distance','noise_dimensions','clamp','interpolation_type','is_active_output')if hasattr(n,k)}
        z=dict(node=n.name,type=n.bl_idname,label=n.label,values=values,inputs=[(q.identifier,q.name,q.bl_idname,C.primitive(q.default_value))for q in n.inputs if hasattr(q,'default_value')],outputs=[(q.identifier,q.name,q.bl_idname,C.primitive(q.default_value))for q in n.outputs if hasattr(q,'default_value')])
        if hasattr(n,'color_ramp'):z['ramp']=[n.color_ramp.interpolation,[(x.position,list(x.color))for x in n.color_ramp.elements]]
        if hasattr(n,'image')and n.image:z['image']=[n.image.name,n.image.colorspace_settings.name,list(n.image.size),n.image.alpha_mode]
        rows.append(z)
    d=dict(material=m.name,diffuse=list(m.diffuse_color),graph=t.name,nodes=rows,links=[(q.from_node.name,q.from_socket.identifier,q.to_node.name,q.to_socket.identifier)for q in t.links],drivers=C.drivers(t),action=C.action(t));return H(js(d))
def mapping(c):
    o=c['old'];return dict(zip(M.MATS,[o['new_living_material']]+o['new_layer_materials']+[o['new_ground_material']]))
def drv_new(bpy,c):
    out=[]
    for name,num in zip(M.MATS,(2,1,1,1,0)):
        t=bpy.data.materials[name].node_tree;d=list(t.animation_data.drivers)if t.animation_data else [];assert len(d)==num
        for f in d:
            assert f.driver.is_simple_expression and f.driver.is_valid and f.is_valid and not f.mute and len(f.driver.variables)==1
            v=f.driver.variables[0];assert v.type=='SINGLE_PROP'and v.targets[0].id==c['clock'] and v.targets[0].data_path in ('["Years"]','["Day"]');assert f.driver.expression in ('d/365+1','d/365','min(1,max(0,(a-2)/6))')
            out.append(Compat.row(t,f,[]))
    assert len(out)==5;return out

def inventory(bpy,c):
    rows=V.all_driver_rows(bpy);rep=c['oz']['actual_scar_exact_driver_replacements'];new=drv_new(bpy,c);actual=collections.Counter(js(x)for x in rows);added=collections.Counter(js(x)for x in new);assert added<=actual
    remain=actual-added;old=[json.loads(x)for x,n in remain.items()for k in range(n)];assert len(old)==17762 and len(rows)==17767 and V.digest_rows(old,rep)==c['oz']['actual_exact_old_17762_driver_inventory_sha256']==c['oz']['actual_new_inventory_after_only_20_exact_path_substitutions_sha256']
    return dict(original_17762_exact_sha256=V.digest_rows(old,rep),actual_new_five_material_driver_rows=new,all_actual_native_driver_count=len(rows),actual_all_new_simple_valid=True)

def compare_baseline(bpy,c):
    q=R.snapshot(bpy,c['t'],{o.name for o in c['peels']},c['A']);old=c['baseline'];digest=C.rows_digest(q);prior=old['actual_new_full_source_and_world_row_digests'];assert set(digest)==set(prior)and len(digest)==6416
    # Exact actual prior accepted source, persistent RNA transforms, world and
    # basis and parent conditions. Derived matrix_local is not stored in the
    # native source; previous E6.1 acceptance enumerated its only known rows.
    # No new dormant or hidden exception: only that exact previous name set.
    known=set(c['restore']['actual_known_nonpersisted_derived_matrix_local_rows']);diff=[]
    assert q['phase']==old['actual_all_6416_world_phase']and q['source_excluding_only_derived_matrix_local_sha256']==old['actual_source_excluding_only_derived_matrix_local_sha256']and q['source_persistent_transform_RNA_and_basis_sha256']==old['actual_persistent_transform_sha256']
    assert {k:v for k,v in q['raw'].items()if k!='same_scene_object_and_action_ledger_sha256'}=={k:v for k,v in old['actual_new_full_raw_ledger'].items()if k!='same_scene_object_and_action_ledger_sha256'}
    for n,a in digest.items():
        p=prior[n];assert a[:3]==p[:3],(n,'actual original source/persistent/world row differs')
        if a[3:]!=p[3:]:
            assert n in known and not q['world'][n]['actual_source_live'],(n,'new uncatalogued derived local difference')
            diff.append(n)
    return dict(actual_all_6416_source_persistent_world_and_basis_exact=True,actual_exact_unchanged_original_full_mesh_source_group_action_geometry_ledger=q['raw']['all_original_mesh_source_data_ledger_sha256'],actual_source_sha256=q['source_excluding_only_derived_matrix_local_sha256'],actual_persistent_transform_sha256=q['source_persistent_transform_RNA_and_basis_sha256'],actual_world_phase=q['phase'],actual_old_6416_unchanged_first_three_row_hashes_sha256=H(js({k:v[:3]for k,v in digest.items()})),only_previous_accepted_nonpersisted_dormant_derived_matrix_difference_names=diff)

def grade_hash(mesh):
    a=mesh.attributes['E6 actual rest height above local soil'];v=np.empty(len(a.data),dtype='f4');a.data.foreach_get('value',v);return H(v.astype('<f4').tobytes())
def rest_hash(mesh):
    a=mesh.attributes['bark_rest_position'];v=np.empty(len(a.data)*3,dtype='f4');a.data.foreach_get('vector',v);return H(v.astype('<f4').tobytes())
def exact_grade(c):
    return np.asarray([float(z)-c['grade'](float(x),float(y))for x,y,z in c['root']],dtype='f4')
def source_geometry(bpy,c):
    t=c['t'];p=c['peels'];o=c['old'];B=c['Q']['blueprint'];S=c['S'];q=c['q'];mp=mapping(c)
    # Exact original structural source independent of E7 geometry payload.
    seen=C.context(bpy,c['oldstock'],C.CACHE,C.LOCAL,c['eb']);assert seen[:4]==(S,c['clock'],t,p)
    root=H(f32(C.vec(t.data.shape_keys.key_blocks[2].data)));assert root==q['root']['new_root_full_sha256']and rest_hash(t.data)==root
    assert grade_hash(t.data)==H(f32(exact_grade(c)))
    assert all(grade_hash(bpy.data.meshes[n])==h for n,h in o['new_grade_field_hashes_by_mesh'].items()if n!=t.data.name)
    assert [C.imagehash(bpy.data.images[n])for n in M.OLD_IMAGES]==[P.RG0,P.RG1]and C.imagehash(bpy.data.images[M.UNDER])==q['actual_physical_underlay']['actual_sheet_lip_atlas_sha256']
    assert [C.imagehash(bpy.data.images[n])for n in ('E5 living cork · first local exposed phase and torn margins','E5 neighbouring exposure phase · natural weather and overlap')]==C.E.E5_PHASE
    assert C.material_users(S,M.MATS[0])==o['actual_living_bark_material_users']and not C.material_users(S,mp[M.MATS[0]])
    old_names=list(mp.values());assert all(bpy.data.materials[n].use_fake_user for n in old_names+[o['old_living_material_retained'],o['old_rind_material_retained'],o['old_ground_material_retained']])
    records=[]
    for i,a in enumerate(p):
        k=a.data.shape_keys.key_blocks[2];h=H(f32(C.vec(k.data)));assert h==q['peels'][i]['new_curl_sha256']
        assert [m.name for m in a.data.materials]==M.MATS[1:4]
        role=[1 if all(x<451 for x in f)else 0 if all(x>=451 for x in f)else 2 for f in B['ribbons'][i]['faces']];assert [f.material_index for f in a.data.polygons]==role
        records.append(h)
    ground=bpy.data.objects['Uneven continuous terrain under and beyond real roots'];assert ground.data.materials[0].name==M.MATS[4]
    m=bpy.data.materials[M.MATS[0]];tree=m.node_tree;tx=[n for n in tree.nodes if n.type=='TEX_IMAGE'];assert len(tx)==5 and sum(n.type=='MATH'and n.operation=='ARCTAN2'for n in tree.nodes)==2 and sum(n.type=='MATH'and n.operation=='FRACT'for n in tree.nodes)==2
    for im in M.OLD_IMAGES:assert sorted(n.interpolation for n in tx if n.image.name==im)==['Closest','Linear']
    assert [(n.image.name,n.interpolation)for n in tx if n.image.name==M.UNDER]==[(M.UNDER,'Linear')]
    for name in M.MATS[1:4]:
        nodes=bpy.data.materials[name].node_tree.nodes;assert sum(n.type=='MATH'and n.operation=='FRACT'for n in nodes)==1 and not any(n.type=='TEX_IMAGE'for n in nodes)
        for n in nodes:
            if n.type=='VALTORGB':assert all(q.color[0]>=q.color[1]>=q.color[2] for q in n.color_ramp.elements)
    return dict(actual_new_root_shape_sha256=root,actual_48_new_physical_free_lip_shape_sha256s=records,actual_two_original_rg_phase_images_exact=[P.RG0,P.RG1],actual_new_exact_physical_free_margin_image_sha256=q['actual_physical_underlay']['actual_sheet_lip_atlas_sha256'],actual_original_thin_full_and_old_attached_lip_core_and_faces_exact=True,actual_original_living_material_user_count=len(o['actual_living_bark_material_users']),actual_142_unchanged_grade_fields_and_new_trunk_field_exact=True,actual_grade_field_sha256=grade_hash(t.data),actual_48_rind_face_material_indices_exact=True,actual_explicit_old_material_slot_normalized_ledger_sha256=material_slots(bpy,mp),actual_5_new_material_graph_sha256={n:shader_signature(bpy.data.materials[n])for n in M.MATS},actual_5_old_exact_retained_material_graph_sha256={n:shader_signature(bpy.data.materials[n])for n in old_names})

def author(bpy,c):
    S=c['S'];t=c['t'];o=c['old'];mp=mapping(c);rev={v:k for k,v in mp.items()};assert len(rev)==5
    # Verify the exact E6.1 authored old source and old physical root/rind,
    # image bytes, material users, 143 grade fields and all old drivers before
    # any new mutation. The author then verifies every original source row
    # against the independently accepted E6.1 actual baseline in one snapshot.
    oldstatic=read(C.ROOT/'static/proof.json',V.STA);prior=V.static_native(bpy,S,c['clock'],t,c['peels'],c['A'],o,oldstatic);assert prior=={k:c['static'][k]for k in prior}
    before=V.all_driver_rows(bpy);assert len(before)==17762 and V.digest_rows(before,c['oz']['actual_scar_exact_driver_replacements'])==c['oz']['actual_exact_old_17762_driver_inventory_sha256'];oldslots=material_slots(bpy);oldgraphs={n:shader_signature(bpy.data.materials[n])for n in mp.values()}
    for n in M.MATS:assert bpy.data.materials.get(n)is None
    for name in mp.values():bpy.data.materials[name].use_fake_user=True
    images=[bpy.data.images[n]for n in M.OLD_IMAGES];mask=M.install_mask(bpy,c['mask']);mats=[M.living(bpy,images,mask,c['clock'])]+[M.rind(bpy,c['clock'],k)for k in ('outer','inner','rim')]+[M.loam(bpy)];assert [m.name for m in mats]==M.MATS
    for m in sorted({a.data for a in S.objects if a.type=='MESH'},key=lambda x:x.name):
        for i,a in enumerate(m.materials):
            if a and a.name in rev:m.materials[i]=bpy.data.materials[rev[a.name]]
    t.data.shape_keys.key_blocks[2].data.foreach_set('co',c['root'].reshape(-1));t.data.attributes['bark_rest_position'].data.foreach_set('vector',c['root'].reshape(-1));t.data.attributes['E6 actual rest height above local soil'].data.foreach_set('value',exact_grade(c));t.data.update()
    for i,p in enumerate(c['peels']):p.data.shape_keys.key_blocks[2].data.foreach_set('co',c['curl'][i].reshape(-1));p.data.update()
    S.frame_set(43);bpy.context.view_layer.update();print('E7 exact actual new material slots, root and physical peel keys authored',flush=True)
    stat=source_geometry(bpy,c);assert stat['actual_explicit_old_material_slot_normalized_ledger_sha256']==oldslots and stat['actual_5_old_exact_retained_material_graph_sha256']==oldgraphs
    inv=inventory(bpy,c);base=compare_baseline(bpy,c)
    z=dict(scope='E7 native physical cortex and grounded root candidate only; old E6.1 complete continuity retained; independent native stock/date/restore and same-camera optics separately required.',source_E61_sha256=P.E61,source_E61_acceptance_sha256=P.ACCEPT,source_E61_matched_rejected_pixels_sha256=P.OPT_PNG,source_pure_sha256=PURE,actual_unchanged_E61_original_slots_sha256=oldslots,actual_source_geometry_and_cortex_static=stat,actual_original_and_new_driver_inventory=inv,actual_source_and_world_baseline=base,actual_artistic_acceptance=False)
    assert not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False)and bpy.data.texts.get(TEXT)is None
    bpy.data.texts.new(TEXT).write(json.dumps(dict(source_E61_sha256=P.E61,source_pure_sha256=PURE,actual_author_ledger_sha256=H(js(z))),sort_keys=True));bpy.context.preferences.filepaths.save_version=0
    assert bpy.ops.wm.save_as_mainfile(filepath=str(MASTER),compress=True,check_existing=False)=={'FINISHED'};z.update(native_sha256=P.disk(MASTER),native_bytes=MASTER.stat().st_size)
    with AUTH.open('x')as f:json.dump(z,f,sort_keys=True,indent=2);f.write('\n')

def normalized_scar_fields(bpy,c,dg):
    # E61's exact old scar field proof includes named surface material slots.
    # E7 intentionally replaces only its previously identified common bark
    # material, not a vertex, face, skin, phase or actual shape/key timeline.
    rep=c['oz']['actual_scar_exact_driver_replacements'];actual=V.scar_fields(bpy,c['A'],dg,rep);mp=mapping(c)
    for name,row in actual.items():
        if row['actual_render_hidden']:continue
        o=bpy.data.objects[name];e=o.evaluated_get(dg);me=e.to_mesh(preserve_all_data_layers=True,depsgraph=dg);assert me is not None
        try:
            names=[x.name if x else None for x in me.materials];assert M.MATS[0]in names
            mat=[mp.get(s,s)for s in names];v=C.vec(me.vertices);f=C.faces(me);idx=[x.material_index for x in me.polygons];h=hashlib.sha256();h.update(f32(v));h.update(C.fh(f).encode());h.update(js(mat));h.update(C.iv(idx));h.update(js([bool(x.use_smooth)for x in me.polygons]))
            for uv in me.uv_layers:
                a=np.empty(len(uv.data)*2,dtype='f4');uv.data.foreach_get('uv',a);h.update(uv.name.encode());h.update(a.astype('<f4').tobytes())
            row['actual_live_mesh_digest']=h.hexdigest()
        finally:e.to_mesh_clear()
    return actual

def date_authority(c,f):
    name=f'rainbow-eucalyptus/native-e61-scar-continuity/date-{f:03d}/proof.json';h=next(a['sha256']for a in c['prior']['actual_source_proof_receipts']if a['path']==name);z=read(BASE/name,h);assert z['complete']and z['frame']==f and z['native_sha256']==P.E61;return z,h

def phase(bpy,c,f):
    S=c['S'];frames=FRAMES[:FRAMES.index(f)+1];old,h=date_authority(c,f)
    for j in frames:S.frame_set(j);bpy.context.evaluated_depsgraph_get()
    dg=bpy.context.evaluated_depsgraph_get();w,rows,other,rh=V.world(bpy,c['A'],dg);assert w==old['actual_complete_all_6416_world_and_basis_phase']and rh==old['actual_all_6416_world_row_hashes']and other==old['actual_6396_other_world_basis_parent_condition_sha256'];del rows
    sc=normalized_scar_fields(bpy,c,dg);assert sc==old['actual_scar_physical_and_visible_geometry']
    p=V.physical(bpy,S,c['clock'],c['t'],c['peels'],dg);p0=old['actual_root_peel_lifecycle_physical'];assert {k:v for k,v in p.items()if k!='actual_mature_root_crest_m'}=={k:v for k,v in p0.items()if k!='actual_mature_root_crest_m'};assert p['actual_mature_root_crest_m']<=p0['actual_mature_root_crest_m']+.012
    return dict(frame=f,actual_prior_E61_exact_date_sha256=h,actual_6416_world_basis_parent_condition_exact=True,actual_all_20_scar_mesh_geometry_and_render_chronology_exact_with_only_declared_bark_material_name_substitution=True,actual_identical_peel_visibility_day_age_and_buried_root_endpoints=True,actual_old_root_crest_m=p0['actual_mature_root_crest_m'],actual_new_native_physical=p,actual_all_6416_world_row_digest_sha256=H(js(rh)))

def actual_root_ray(bpy,c):
    # Exact f261 visible root triangles measured on actual evaluated mesh and
    # real native terrain, not a source-only vertex witness, no camera change.
    from mathutils import Vector
    S=c['S']
    for f in FRAMES[:FRAMES.index(261)+1]:S.frame_set(f);bpy.context.evaluated_depsgraph_get()
    dg=bpy.context.evaluated_depsgraph_get();t=c['t'].evaluated_get(dg);ground=bpy.data.objects['Uneven continuous terrain under and beyond real roots'].evaluated_get(dg);m=t.to_mesh();B=c['Q']['blueprint'];ids=set(sum(B['root_new_loops'][:-1],[]));tris=[(f[0],f[1],f[2])for f in B['faces']if len(f)==4 and any(i in ids for i in f)]+[(f[0],f[2],f[3])for f in B['faces']if len(f)==4 and any(i in ids for i in f)]
    assert len(tris)==2816;P0=[t.matrix_world@v.co for v in m.vertices];c0=sum((P0[i]for i in B['report']['actual_integrated_root_plate']['shared_original_bole_vertex_indices']),Vector((0,0,0)))/64;far=0.;visible=0.;mx=-1.;n=0;outerreach=0.
    try:
        for a,b,d in tris:
            p,q,r=P0[a],P0[b],P0[d];area=abs((q-p).cross(r-p).z)*.5
            for i,j,k in ((1/3,1/3,1/3),(.6,.2,.2),(.2,.6,.2),(.2,.2,.6)):
                x=p*i+q*j+r*k;hit,z,_,_=ground.ray_cast(Vector((x.x,x.y,4.)),Vector((0,0,-1)),distance=9.);assert hit;h=x.z-z.z;n+=1;rad=math.hypot(x.x-c0.x,x.y-c0.y);mx=max(mx,h)
                if h>.006:visible+=area/4;outerreach=max(outerreach,rad)
                if h>.02 and rad>.82:far+=area/4
    finally:t.to_mesh_clear()
    assert n==11264 and .045<mx<.24 and far<.042 and .12<visible<.55 and outerreach<1.08
    return dict(actual_evaluated_native_root_triangle_ground_ray_samples=n,actual_native_visible_root_projected_surface_m2=visible,actual_native_far_root_above20mm_projected_m2=far,actual_native_visible_root_reach_m=outerreach,actual_native_max_root_crest_m=mx,root_source_original_143_material_users_intact=True)

def restore_native(bpy,c):
    S=c['S'];baseline=c['baseline'];dg=bpy.context.evaluated_depsgraph_get()
    # The independent complete baseline and static proof bind exact same
    # immutable master bytes. Establish *all* starting actual worlds before
    # an independent chronological traversal, then one full exact source,
    # mesh, persistent RNA, world/basis snapshot at the restored frame.
    w,rows,other,hashes=V.world(bpy,c['A'],dg);assert w==baseline['actual_all_6416_world_phase']and other==baseline['actual_6396_unchanged_world_sha256']and hashes=={k:v[2]for k,v in baseline['actual_new_full_source_and_world_row_digests'].items()};del rows
    scar=normalized_scar_fields(bpy,c,dg);assert scar==baseline['actual_initial_20_scar_world_and_geometry']
    for f in FRAMES:S.frame_set(f);bpy.context.evaluated_depsgraph_get();print('E7 exact native restore traversal',f,flush=True)
    S.frame_set(43);dg=bpy.context.evaluated_depsgraph_get();q=compare_baseline(bpy,c);assert q['actual_world_phase']==w
    assert {k:v for k,v in q.items()if k!='only_previous_accepted_nonpersisted_dormant_derived_matrix_difference_names'}=={k:v for k,v in c['ar']['actual_source_and_world_baseline'].items()if k!='only_previous_accepted_nonpersisted_dormant_derived_matrix_difference_names'}
    assert normalized_scar_fields(bpy,c,dg)==scar
    return dict(actual_complete_original_6416_world_source_and_20_scar_geometry_exact_restoration=True,actual_exact_original_chronological_frames=list(FRAMES),actual_native_restored=q)

def chain(c,mode,previous):
    # Exact immutable prior source receipts, including every separate date,
    # are individually pinned in the final restore input assembly. No partial
    # scope can stand in for a completed native readback.
    def valid(p):
        q=json.loads(p.read_bytes());assert q['complete']and q['native_sha256']==c['ar']['native_sha256']and q['source_author_sha256']==P.disk(AUTH) and q['source_E61_sha256']==P.E61;return q
    if mode=='baseline':assert previous=='-';return
    b=ROOT/'baseline/proof.json';assert b.is_file() and not b.is_symlink();q=valid(b);assert q['mode']=='baseline'and q['actual_source_baseline']['actual_all_6416_source_persistent_world_and_basis_exact']
    if mode=='static':assert P.disk(b)==previous;return
    st=ROOT/'static/proof.json';static=valid(st);assert static['mode']=='static' and static['previous_receipt_sha256']==P.disk(b)
    if mode!='restore':assert P.disk(st)==previous;return
    accepted=read(ROOT/'scope-inputs.json',previous);assert accepted['native_sha256']==c['ar']['native_sha256'] and accepted['author_sha256']==P.disk(AUTH)
    paths={x['scope']:x['sha256']for x in accepted['actual_independent_scopes']};assert set(paths)=={'baseline','static','root-ray-261'}|{f'date-{f:03d}'for f in FRAMES}
    assert paths['baseline']==P.disk(b)and paths['static']==P.disk(st)
    for f in FRAMES:
        m=f'date-{f:03d}';p=ROOT/m/'proof.json';assert P.disk(p)==paths[m];q=valid(p);assert q['mode']==m and q['previous_receipt_sha256']==paths['static'] and q['actual_native_date']['actual_6416_world_basis_parent_condition_exact']
    p=ROOT/'root-ray-261/proof.json';assert P.disk(p)==paths['root-ray-261'];q=valid(p);assert q['mode']=='root-ray-261'and q['previous_receipt_sha256']==paths['static']

if __name__=='__main__':
    import bpy
    args=sys.argv[sys.argv.index('--')+1:];assert len(args)==5;mode,mp,ap,previous,out=args;out=Path(out);assert not out.exists();c=setup(bpy,mode!='author',mp,ap)
    if mode=='author':assert out==AUTH and previous=='-';author(bpy,c)
    else:
        chain(c,mode,previous);ar=c['ar'];z=dict(mode=mode,source_E61_sha256=P.E61,native_sha256=mp,source_author_sha256=ap,previous_receipt_sha256=previous,complete=True)
        if mode=='baseline':
            b=compare_baseline(bpy,c);assert {k:v for k,v in b.items()if k!='only_previous_accepted_nonpersisted_dormant_derived_matrix_difference_names'}=={k:v for k,v in ar['actual_source_and_world_baseline'].items()if k!='only_previous_accepted_nonpersisted_dormant_derived_matrix_difference_names'};z['actual_source_baseline']=b
        elif mode=='static':
            s=source_geometry(bpy,c);assert s==ar['actual_source_geometry_and_cortex_static']and s['actual_explicit_old_material_slot_normalized_ledger_sha256']==ar['actual_unchanged_E61_original_slots_sha256'];d=inventory(bpy,c);assert d==ar['actual_original_and_new_driver_inventory'];z.update(actual_native_independent_geometry_and_cortex=s,actual_native_original_and_new_driver_inventory=d)
        elif mode.startswith('date-'):
            f=int(mode[5:]);assert f in FRAMES;z['actual_native_date']=phase(bpy,c,f)
        elif mode=='root-ray-261':z['actual_native_root_ray']=actual_root_ray(bpy,c)
        elif mode=='restore':z['actual_native_restore']=restore_native(bpy,c)
        else:raise AssertionError(mode)
        assert not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False)
        with out.open('x')as f:json.dump(z,f,sort_keys=True,indent=2);f.write('\n')
