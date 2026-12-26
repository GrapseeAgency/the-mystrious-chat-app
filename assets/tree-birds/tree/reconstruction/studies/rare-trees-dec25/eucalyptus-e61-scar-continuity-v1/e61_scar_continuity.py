"""E6.1 additive scar continuity: the 20 true retained wood scars remain native-evaluable.
The original render-hidden age driver is untouched. Replace only each identical dormant
viewport-hide driver with an exact Boolean geometry-empty/pass-through switch, preserving
visual visibility and root/branch organs, while evaluated object matrices always follow
the actual parent. Never enable legacy non-simple drivers. Native execution root only.
"""
import sys,json,hashlib,math,collections,re
from pathlib import Path
import numpy as np
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;BASE=HERE.parent;sys.path.insert(0,str(BASE/'e6-saved-source-composable-v1'))
import e6_saved_source_composable as C
R=C.R;E=C.E;Compat=C.Compat
FRAMES=C.FRAMES;SCARS=tuple(f'Wood scar {i:04d} · retained shoulder'for i in range(34,377,18));assert len(SCARS)==20
NAME='E6.1 · always-evaluated scar with true dormant geometry gate';MOD='E6.1 local scar dormant geometry';TEXT='E6.1 · exact scar evaluation continuity'
OLD=C.MASTER;ROOT=BASE/'rainbow-eucalyptus/native-e61-scar-continuity';MASTER=ROOT/'Rainbow-Eucalyptus-Native-E6-1.blend';AUTH=ROOT/'author-proof.json'
BASELINE=C.ROOT/'baseline/proof.json';STATIC=C.ROOT/'static/proof.json';DATES=BASE/'rainbow-eucalyptus/native-e6-per-date-reopen-v1';DIAG=BASE/'rainbow-eucalyptus/native-e6-restore-discrepancy-v2'
FIN='42d1f94329d0473aab284733c8873b1d474471a53df40b7ec8b75ead51851000';INI='2e17c32c3f494cd1712fead28efcca29ba0134399a2fbdcb946fd299d71af116'
BAS='28d833370d28f68ce0492bf5a5fd01054f848f7b5b1f3a0c700bd9a303bc964d';STA='f79eb9c055cfef746a17f3a61eab34c40737f090a7b51e3bf763edc399ff80c6'
def H(b):return hashlib.sha256(b).hexdigest()
def js(q):return C.js(q)
def disk(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,h):
    assert disk(p)==h;return json.loads(p.read_bytes())
def authority():
    b=read(BASELINE,BAS);s=read(STATIC,STA);i=read(DIAG/'initial/proof.json',INI);f=read(DIAG/'final/proof.json',FIN)
    assert b['complete']and s['complete']and i['diagnostic_complete']and f['diagnostic_complete']and not i['actual_native_acceptance']and not f['actual_native_acceptance']
    rows=i['actual_persisted_source_and_evaluated_world_nested_differences'];assert set(rows)==set(SCARS)and i['actual_changed_row_count']==20
    assert i['actual_aggregate_equality']==dict(same_age_frame43_world_basis_proof=False,source_excluding_only_derived_matrix_local_sha256=True,source_persistent_transform_RNA_and_basis_sha256=True)
    diff=[x for row in rows.values()for a in row['actual_nested_differences'].values()for x in a]
    assert len(diff)==238 and all(x['field'][0]=='actual_evaluated_world'and math.isfinite(x['initial'])and math.isfinite(x['final'])for x in diff)
    hold=json.loads((DATES/'restore/Root-Actual-Final-Restore-Held.json').read_bytes());assert hold['actual_restore_exit']==17 and not hold['actual_restore_proof_present']
    out={};h=STA
    for j in FRAMES:
        m=f'f{j:03d}';p=DATES/m/'proof.json';n=hold['actual_passed_date_receipts'][m];q=read(p,n)
        assert q['complete']and q['native_sha256']==C.MASTER_SHA and q['previous_receipt_sha256']==h and q['actual_root_peel_lifecycle_observations'][0]['frame']==j
        out[j]=dict(sha256=n,receipt=q);h=n
    assert h=='840775a9fc888d8b727d05b53676442c2301eea9251456ca6eafeac9b6665f14'
    return b,s,out
def setup(bpy,new,masterpin=None,authpin=None):
    b,s,dates=authority()
    if not new:
        S,clock,trunk,peels,A,z,az=C.inputs(bpy)
        assert disk(OLD)==C.MASTER_SHA
    else:
        assert masterpin and authpin and Path(bpy.data.filepath)==MASTER and disk(MASTER)==masterpin
        az=read(AUTH,authpin);assert az['native_sha256']==masterpin and az['native_bytes']==MASTER.stat().st_size
        z=json.loads(bpy.data.texts[C.TEXT].as_string());original=read(C.AUTHOR,C.AUTHOR_SHA);assert all(original[k]==v for k,v in z.items())
        S=bpy.context.scene;assert S.frame_current==43 and S.camera.name=='Profile · same root in the whole portrait'and len(S.objects)==6416
        clock=bpy.data.objects['Clock · plant age apart from local weather'];trunk=bpy.data.objects['Wood continuous bole · shared annual rings'];peels=[bpy.data.objects[f'Actual loose bark ribbon E {i:03d}']for i in range(48)]
        A=json.loads(C.GENOME.read_bytes())['genome_axes'];assert len(A)==1336 and len([o for o in S.objects if 'native_axis_id'in o])==1336
        Compat.bind(bpy,C.DRIVER)
        emb=json.loads(bpy.data.texts[TEXT].as_string());assert all(az[k]==v for k,v in emb.items())and az['source_E6_sha256']==C.MASTER_SHA
    assert set(o.name for o in S.objects if o.name.startswith('Wood scar '))==set(SCARS)
    return S,clock,trunk,peels,A,z,az,b,s,dates
def all_driver_rows(bpy):
    # Same exhaustive native ID inventory as the original compatibility ledger.
    ids={};owners=collections.defaultdict(list)
    def add(id):
        if not isinstance(id,bpy.types.ID)or id.as_pointer()in ids:return
        ids[id.as_pointer()]=id
        t=getattr(id,'node_tree',None)
        if t is not None:add(t)
    for p in bpy.data.bl_rna.properties:
        if p.type=='COLLECTION':
            for id in getattr(bpy.data,p.identifier):add(id)
    for o in bpy.data.objects:
        if o.type=='MESH'and o.data.shape_keys:owners[o.data.shape_keys.as_pointer()].append(o.name)
    out=[];non=[]
    for id in sorted(ids.values(),key=lambda q:(q.bl_rna.identifier,q.name_full)):
        a=getattr(id,'animation_data',None)
        if not a:continue
        for f in a.drivers:
            legacy=Compat.assert_channel(id,f);row=Compat.row(id,f,owners[id.as_pointer()]);out.append(row)
            if legacy:non.append(row)
    assert len(non)==26 and {x['owner']:x for x in non}==Compat.LEGACY
    return out
def canonical_drivers(rows,replacements=None):
    if replacements:
        for x in rows:
            if x['owner']in replacements and x['path']==replacements[x['owner']]['new_path']:
                x=dict(x,path='hide_viewport')
            yield js(x)
    else:
        for x in rows:yield js(x)
def digest_rows(rows,replacements=None):return H(b'\n'.join(sorted(canonical_drivers(rows,replacements))))
def scar_old_driver(o,clock,A):
    assert o.type=='MESH' and o.parent is not None and not len(o.modifiers) and int(o.parent['native_axis_id'])==int(o.name[10:14])
    i=int(o.parent['native_axis_id']);a=A[i];assert a['role']=='lateral scaffold'and float(a['retirement'])<80
    ds=list(o.animation_data.drivers);d=[q for q in ds if q.data_path=='hide_viewport'];r=[q for q in ds if q.data_path=='hide_render'];assert len(d)==len(r)==1
    d,r=d[0],r[0];p=Compat.row(o,d,[]);t=Compat.row(o,r,[]);assert dict(p,path='hide_render')==t
    assert d.driver.is_simple_expression and r.driver.is_simple_expression and d.driver.is_valid and r.driver.is_valid
    assert re.fullmatch(r'a<[0-9.]+',d.driver.expression)and float(d.driver.expression[2:])==float(a['retirement'])
    assert len(d.driver.variables)==1 and d.driver.variables[0].name=='a'and d.driver.variables[0].type=='SINGLE_PROP' and d.driver.variables[0].targets[0].id==clock and d.driver.variables[0].targets[0].data_path=='["Years"]'
    return p,t
def make_group(bpy):
    assert bpy.data.node_groups.get(NAME)is None
    g=bpy.data.node_groups.new(NAME,'GeometryNodeTree')
    ge=g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    state=g.interface.new_socket(name='Dormant',in_out='INPUT',socket_type='NodeSocketBool');state.default_value=True;state.force_non_field=True
    out=g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    I=g.nodes.new('NodeGroupInput');I.name='Actual wood and original birth-retirement clock';I.location=(-300,0)
    X=g.nodes.new('GeometryNodeSwitch');X.name='Dormant empty, live original wood';X.input_type='GEOMETRY';X.location=(0,0)
    O=g.nodes.new('NodeGroupOutput');O.name='Exact original surface or no geometry';O.location=(300,0);O.is_active_output=True
    g.links.new(I.outputs['Dormant'],X.inputs['Switch']);g.links.new(I.outputs['Geometry'],X.inputs['False']);g.links.new(X.outputs['Output'],O.inputs['Geometry'])
    # True branch deliberately unlinked: genuinely empty geometry while dormant.
    return g,state.identifier
def group_check(bpy):
    g=bpy.data.node_groups[NAME];raw=[x for x in g.interface.items_tree if x.item_type=='SOCKET'];assert len(raw)==3 and {(x.name,x.in_out,x.socket_type)for x in raw}=={('Geometry','INPUT','NodeSocketGeometry'),('Dormant','INPUT','NodeSocketBool'),('Geometry','OUTPUT','NodeSocketGeometry')};t=[next(x for x in raw if x.name==n and x.in_out==i)for n,i in [('Geometry','INPUT'),('Dormant','INPUT'),('Geometry','OUTPUT')]]
    assert t[1].force_non_field and len(g.nodes)==3 and len(g.links)==3
    I=g.nodes['Actual wood and original birth-retirement clock'];X=g.nodes['Dormant empty, live original wood'];O=g.nodes['Exact original surface or no geometry'];assert X.input_type=='GEOMETRY'and O.is_active_output and not X.inputs['True'].is_linked
    assert {(k.from_node.name,k.from_socket.identifier,k.to_node.name,k.to_socket.identifier)for k in g.links}=={(I.name,t[1].identifier,X.name,X.inputs['Switch'].identifier),(I.name,t[0].identifier,X.name,X.inputs['False'].identifier),(X.name,X.outputs['Output'].identifier,O.name,t[2].identifier)}
    return g,t[1].identifier
def change(bpy,clock,A):
    rows={}
    g,sid=make_group(bpy)
    for n in SCARS:
        o=bpy.data.objects[n];old,render=scar_old_driver(o,clock,A)
        assert o.driver_remove('hide_viewport');o.hide_viewport=False
        m=o.modifiers.new(MOD,'NODES');m.node_group=g;m.show_in_editmode=True;m[sid]=True
        path=m.path_from_id()+'["'+sid+'"]'
        f=o.driver_add(path);d=f.driver;d.type='SCRIPTED';d.expression=old['expression'];v=d.variables.new();v.name='a';v.type='SINGLE_PROP';v.targets[0].id=clock;v.targets[0].data_path='["Years"]'
        rows[n]=dict(old_driver=old,unchanged_render_driver=render,new_path=path,original_native_parent_axis=int(o.parent['native_axis_id']))
    bpy.context.scene.frame_set(43);bpy.context.view_layer.update()
    return rows
def verify_changes(bpy,clock,A,rows):
    assert set(rows)==set(SCARS);g,sid=group_check(bpy)
    for n in SCARS:
        o=bpy.data.objects[n];q=rows[n];assert int(o.parent['native_axis_id'])==q['original_native_parent_axis'] and not o.hide_viewport and len(o.modifiers)==1
        m=o.modifiers[0];assert m.name==MOD and m.node_group==g and m.show_viewport and m.show_render and m.show_in_editmode
        f=[f for f in o.animation_data.drivers if f.data_path==q['new_path']];r=[f for f in o.animation_data.drivers if f.data_path=='hide_render'];assert len(f)==len(r)==1 and not any(f.data_path=='hide_viewport'for f in o.animation_data.drivers)
        assert f[0].driver.is_valid and f[0].driver.is_simple_expression and Compat.row(o,r[0],[])==q['unchanged_render_driver']
        assert dict(Compat.row(o,f[0],[]),path='hide_viewport')==q['old_driver'] and q['new_path']==m.path_from_id()+'["'+sid+'"]'
        assert float(f[0].driver.expression[2:])==float(A[int(o.parent['native_axis_id'])]['retirement'])
    return sid
def scar_fields(bpy,A,dg,rows=None):
    S=bpy.context.scene;age=float(bpy.data.objects['Clock · plant age apart from local weather'].evaluated_get(dg)['Years']);out={}
    for n in SCARS:
        o=bpy.data.objects[n];e=o.evaluated_get(dg);par=o.parent.evaluated_get(dg);i=int(o.parent['native_axis_id']);dormant=age<float(A[i]['retirement'])
        assert bool(e.hide_render)==dormant
        if rows is not None:assert not e.hide_viewport and not o.hide_viewport
        else:assert bool(e.hide_viewport)==dormant
        expect=par.matrix_world@e.matrix_parent_inverse@e.matrix_basis
        assert R.finite(expect)and R.finite(e.matrix_world)
        gap=max(abs(x-y)for a,b in zip(expect,e.matrix_world)for x,y in zip(a,b))
        if rows is not None:assert gap<2e-5,(S.frame_current,n,gap)
        if not dormant or rows is not None:
            mesh=e.to_mesh(preserve_all_data_layers=True,depsgraph=dg)
            if mesh is None:
                assert dormant and rows is not None;count=[0,0];geo=None
            else:
              try:
                verts=C.vec(mesh.vertices);f=C.faces(mesh);material=[x.name if x else None for x in mesh.materials];idx=[x.material_index for x in mesh.polygons]
                h=hashlib.sha256();h.update(C.f32(verts));h.update(C.fh(f).encode());h.update(js(material));h.update(C.iv(idx));h.update(js([bool(q.use_smooth)for q in mesh.polygons]))
                for uv in mesh.uv_layers:
                    a=np.empty(len(uv.data)*2,dtype='f4');uv.data.foreach_get('uv',a);h.update(uv.name.encode());h.update(a.astype('<f4').tobytes())
                count=[len(verts),len(f)];geo=h.hexdigest()
                if dormant and rows is not None:assert count==[0,0],(S.frame_current,n,'dormant viewport should contain no old geometry')
                if not dormant:assert count[0]>0 and count[1]>0 and gap<2e-5
              finally:e.to_mesh_clear()
        else:count=None;geo=None
        out[n]=dict(axis=i,actual_render_hidden=dormant,actual_viewport_hidden=bool(e.hide_viewport),actual_local_basis=R.flat(e.matrix_basis),actual_world=R.flat(e.matrix_world),actual_independent_parent_product=R.flat(expect),actual_max_world_parent_product_error=gap,actual_mesh_counts=count,actual_live_mesh_digest=geo if not dormant else None,actual_dormant_mesh_empty=(count==[0,0])if rows is not None and dormant else None)
    return out
def full_source(bpy,trunk,peels,A,oldbaseline,rows=None):
    q=R.snapshot(bpy,trunk,{o.name for o in peels},A);before=oldbaseline['actual_6416_initial_row_digests'];assert set(q['rows'])==set(before)
    assert q['raw']['all_original_mesh_source_data_ledger_sha256']==oldbaseline['initial_full_author_ledger']['all_original_mesh_source_data_ledger_sha256']
    assert q['source_persistent_transform_RNA_and_basis_sha256']==oldbaseline['source_persistent_transform_RNA_and_basis_sha256']
    if rows is None:
        assert q['raw']==oldbaseline['initial_full_author_ledger']and C.rows_digest(q)==before
    else:
        assert q['raw']['timeline']==oldbaseline['initial_full_author_ledger']['timeline'] and q['raw']['camera']==oldbaseline['initial_full_author_ledger']['camera']and q['raw']['objects']==6416 and q['raw']['mesh_objects']==oldbaseline['initial_full_author_ledger']['mesh_objects'] and q['raw']['unique_meshes']==oldbaseline['initial_full_author_ledger']['unique_meshes']
        newgroups=q['raw']['actual_original_native_modifier_group_sha256'];oldgroups=oldbaseline['initial_full_author_ledger']['actual_original_native_modifier_group_sha256'];assert set(newgroups)==set(oldgroups)|{NAME}and all(newgroups[k]==v for k,v in oldgroups.items())
        for n in sorted(q['rows']):
            a={k:v for k,v in q['rows'][n].items()if k!='matrix'}
            if n in rows:
                info=rows[n];assert a['hide_viewport']==False and a['hide_render']==True and len(a['modifier_sources'])==1
                a['hide_viewport']=True;a['modifier_sources']=[]
                removed=[d for d in a['drivers']if d['path']==info['new_path']];assert len(removed)==1
                newdrv=removed[0];normalized=dict(newdrv,path='hide_viewport')
                orig=[d for d in a['drivers']if d['path']!='hide_render'and d['path']!=info['new_path']];assert not orig
                render=[d for d in a['drivers']if d['path']=='hide_render'];assert len(render)==1
                # Blender driver channel order is source-significant in original row;
                # match exactly one of the two source orders, not unordered omission.
                options=[dict(a,drivers=[render[0],normalized]),dict(a,drivers=[normalized,render[0]])]
                matches=[x for x in options if H(js(x))==before[n][0]];assert len(matches)==1
                a=matches[0]
            assert H(js(a))==before[n][0]and H(js(q['transforms'][n]))==before[n][1],(n,'unexpected changed source row')
        # Original prior exact source state except exactly the 20 declared visibility channels and single shared geometry group.
    return q
def world(bpy,A,dg):
    phase,w=R.evaluated(bpy,A,dg,True)
    unchanged=H(b'\n'.join(js([n,w[n]])for n in sorted(w)if n not in SCARS))
    rowhash={n:H(js(w[n]))for n in sorted(w)}
    assert len(rowhash)==6416
    return phase,w,unchanged,rowhash

def static_native(bpy,S,clock,trunk,peels,A,oldz,oldstatic):
    # The prior E6 strict geometry/material/cache checks are kept independently;
    # only object driver catalog is separately proven by exact path substitution.
    oldproof=json.loads(C.OLD.read_bytes());expected=json.loads(C.EXPECTED.read_bytes())
    scene,c,t,p,Q,grade,root,curl,roles,aa,bb,proof=C.context(bpy,oldproof,C.CACHE,C.LOCAL,expected)
    assert scene==S and c==clock and t==trunk and p==peels
    assert C.f32(C.vec(t.data.shape_keys.key_blocks[2].data))==C.f32(root) and C.f32([tuple(v.vector)for v in t.data.attributes['bark_rest_position'].data])==C.f32(root)
    assert H(C.f32(C.vec(t.data.shape_keys.key_blocks[2].data)))==oldz['actual_new_root_shape_sha256']==oldstatic['actual_new_root_shape_sha256']
    assert [C.imagehash(bpy.data.images[n])for n in C.M.IMG_NAMES]==oldz['actual_new_packed_phase_image_sha256']==oldstatic['actual_packed_phase_image_sha256']
    assert [C.imagehash(bpy.data.images[n])for n in ('E5 living cork · first local exposed phase and torn margins','E5 neighbouring exposure phase · natural weather and overlap')]==C.E.E5_PHASE
    for n in (oldz['old_living_material_retained'],oldz['old_rind_material_retained'],oldz['old_ground_material_retained']):assert bpy.data.materials[n].use_fake_user
    assert C.material_users(S,oldz['new_living_material'])==oldz['actual_living_bark_material_users']
    for n,h in oldz['new_grade_field_hashes_by_mesh'].items():
        m=bpy.data.meshes[n];g=m.attributes['E6 actual rest height above local soil'];a=np.empty(len(g.data),dtype='f4');g.data.foreach_get('value',a);assert H(a.astype('<f4').tobytes())==h
    tree=t.data.materials[0].node_tree;assert len([n for n in tree.nodes if n.type=='TEX_IMAGE'])==2 and sum(n.type=='MATH'and n.operation=='ARCTAN2'for n in tree.nodes)==2
    assert len([n for n in tree.nodes if n.type=='TEX_NOISE'])>=4 and any(n.type=='TEX_VORONOI'for n in tree.nodes)and any(n.type=='BUMP'for n in tree.nodes)
    assert all(q.driver.is_simple_expression and q.driver.is_valid for q in tree.animation_data.drivers)
    for i,o in enumerate(peels):
        k=o.data.shape_keys.key_blocks[2];assert C.f32(C.vec(k.data))==C.f32(curl[i])and H(C.f32(C.vec(k.data)))==oldz['actual_new_48_curl_sha256'][i]
        assert [q.name for q in o.data.materials]==oldz['new_layer_materials']and [q.material_index for q in o.data.polygons]==roles[i]
        assert all(q.driver.is_valid and q.driver.is_simple_expression for m in o.data.materials for q in m.node_tree.animation_data.drivers)
    ground=bpy.data.objects['Uneven continuous terrain under and beyond real roots'];assert ground.data.materials[0].name==oldz['new_ground_material']
    return dict(actual_exact_E6_root_key_sha256=oldz['actual_new_root_shape_sha256'],actual_exact_E6_48_peel_key_sha256=oldz['actual_new_48_curl_sha256'],actual_exact_E6_new_packed_images_sha256=oldz['actual_new_packed_phase_image_sha256'],actual_all_prior_E6_grade_material_and_layer_fields_exact=True)
def world_from_snapshot(q):
    rows=q['world'];return H(b'\n'.join(js([n,rows[n]])for n in sorted(rows)if n not in SCARS)),{n:H(js(v))for n,v in rows.items()}
def author(bpy,args):
    S,clock,t,p,A,z,az,b,s,dates=args
    assert C.Compat.catalog(bpy,True)==z['actual_original_and_new_complete_driver_native_proof']
    original=all_driver_rows(bpy);assert len(original)==17762
    old=full_source(bpy,t,p,A,b);oldworld,oldrows=world_from_snapshot(old)
    before=scar_fields(bpy,A,bpy.context.evaluated_depsgraph_get());assert all(x['actual_render_hidden']for x in before.values())
    replacements=change(bpy,clock,A);verify_changes(bpy,clock,A,replacements)
    new=all_driver_rows(bpy);assert len(new)==len(original)and digest_rows(new,replacements)==digest_rows(original)
    q=full_source(bpy,t,p,A,b,replacements);nw,nrows=world_from_snapshot(q);assert nw==oldworld and all(oldrows[n]==nrows[n]for n in oldrows if n not in SCARS)
    after=scar_fields(bpy,A,bpy.context.evaluated_depsgraph_get(),replacements);assert all(after[n]['actual_render_hidden']==before[n]['actual_render_hidden'] and after[n]['actual_local_basis']==before[n]['actual_local_basis']for n in SCARS)
    assert q['phase']['actual_live_world_and_basis_sha256']==old['phase']['actual_live_world_and_basis_sha256'] and q['phase']['actual_all_6416_evaluated_world_and_basis_finite']
    data=dict(scope='E6.1 exact biological wood-scar evaluator continuity, not new bark art. Existing E6 held immutable.',source_E6_sha256=C.MASTER_SHA,source_E6_author_sha256=C.AUTHOR_SHA,source_E6_final_diagnostic_sha256=FIN,source_E6_initial_diagnostic_sha256=INI,source_E6_baseline_sha256=BAS,source_E6_static_sha256=STA,actual_exact_old_17762_driver_inventory_sha256=digest_rows(original),actual_new_inventory_after_only_20_exact_path_substitutions_sha256=digest_rows(new,replacements),actual_old_26_non_simple_legacy_rows_remain_dual_hidden=True,actual_scar_exact_driver_replacements=replacements,actual_single_new_node_group_digest=C.group_digest(bpy.data.node_groups[NAME]),actual_original_mesh_source_ledger_exact_sha256=q['raw']['all_original_mesh_source_data_ledger_sha256'],actual_all_6416_persistent_transform_exact_sha256=q['source_persistent_transform_RNA_and_basis_sha256'],actual_all_6396_other_worlds_unchanged_at_author_f43_sha256=nw,actual_original_live_world_unchanged_at_author_f43_sha256=q['phase']['actual_live_world_and_basis_sha256'],actual_new_all_6416_world_phase_at_author_f43=q['phase'],actual_new_all_6416_world_row_digest_at_author_f43_sha256=H(js(nrows)),actual_new_initial_scar_evaluated_state=after,actual_no_old_geometry_or_render_visibility_changed=True,source_legacy_native_original_preserved=True)
    assert not MASTER.exists()and not AUTH.exists()and bpy.data.texts.get(TEXT)is None and S.frame_current==43 and not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False)
    bpy.data.texts.new(TEXT).write(json.dumps(data,sort_keys=True));bpy.context.preferences.filepaths.save_version=0;assert bpy.ops.wm.save_as_mainfile(filepath=str(MASTER),compress=True,check_existing=False)=={'FINISHED'}
    data.update(native_sha256=disk(MASTER),native_bytes=MASTER.stat().st_size)
    with AUTH.open('x')as f:json.dump(data,f,sort_keys=True,indent=2);f.write('\n')
def baseline(bpy,args):
    S,clock,t,p,A,z,az,b,s,dates=args;rep=az['actual_scar_exact_driver_replacements'];verify_changes(bpy,clock,A,rep)
    assert C.group_digest(bpy.data.node_groups[NAME])==az['actual_single_new_node_group_digest']
    dr=all_driver_rows(bpy);assert len(dr)==17762 and digest_rows(dr,rep)==az['actual_exact_old_17762_driver_inventory_sha256']==az['actual_new_inventory_after_only_20_exact_path_substitutions_sha256']
    q=full_source(bpy,t,p,A,b,rep);nw,nrows=world_from_snapshot(q)
    assert nw==az['actual_all_6396_other_worlds_unchanged_at_author_f43_sha256']and q['phase']==az['actual_new_all_6416_world_phase_at_author_f43']and H(js(nrows))==az['actual_new_all_6416_world_row_digest_at_author_f43_sha256']
    obs=scar_fields(bpy,A,bpy.context.evaluated_depsgraph_get(),rep);assert obs==az['actual_new_initial_scar_evaluated_state']
    return dict(actual_new_full_source_and_world_row_digests=C.rows_digest(q),actual_new_full_raw_ledger=q['raw'],actual_all_6416_world_phase=q['phase'],actual_source_excluding_only_derived_matrix_local_sha256=q['source_excluding_only_derived_matrix_local_sha256'],actual_persistent_transform_sha256=q['source_persistent_transform_RNA_and_basis_sha256'],actual_6396_unchanged_world_sha256=nw,actual_initial_20_scar_world_and_geometry=obs,actual_all_17762_driver_original_except_exact_20_path_substitutions=True)
def physical(bpy,S,clock,t,p,dg):
    from mathutils import Vector
    f=S.frame_current;oldproof=json.loads(C.OLD.read_bytes());old={q['frame']:q for q in oldproof['bark_ribbon_visibility']['native_time_observations']};Q=json.loads(C.CACHE.read_bytes())
    c=clock.evaluated_get(dg);age=float(c['Years']);day=float(c['Day']);visible=[]
    for i,o in enumerate(p):
        d=(day+float(o['strip_clock_offset']))%365;ev=o.evaluated_get(dg);assert bool(ev.hide_render)==bool(ev.hide_viewport)==(age<7.8 or d<299)
        if not ev.hide_render:visible.append(i)
    if f in old:assert age==old[f]['age']and day==old[f]['day']and len(visible)==old[f]['visible_ribbons']
    ground=bpy.data.objects['Uneven continuous terrain under and beyond real roots'].evaluated_get(dg);e=t.evaluated_get(dg);m=e.to_mesh();a=-1.;b=-1.
    try:
        for k in Q['blueprint']['root_outer_ring']:
            pos=e.matrix_world@m.vertices[k].co;hit,z0,_,_=ground.ray_cast(Vector((pos.x,pos.y,4.)),Vector((0,0,-1)),distance=9.);assert hit;a=max(a,pos.z-z0.z)
        assert a<.006
        if age>=27.49:
            for k in sum(Q['blueprint']['root_new_loops'][:-1],[]):
                pos=e.matrix_world@m.vertices[k].co;hit,z0,_,_=ground.ray_cast(Vector((pos.x,pos.y,4.)),Vector((0,0,-1)),distance=9.);assert hit;b=max(b,pos.z-z0.z)
            assert b>.05
    finally:e.to_mesh_clear()
    return dict(frame=f,age_years=age,local_day=day,actual_visible_peel_ids=visible,actual_root_tip_highest_above_grade_m=a,actual_mature_root_crest_m=b,exact_dormant_legacy_state=Compat.phase(bpy,dg))
def verify_previous_date_measure(q,w,old):
    observed=old['actual_root_peel_lifecycle_observations'][0]
    assert q=={k:v for k,v in observed.items()if k!='actual_world_transform_authority'}
    assert {k:v for k,v in w.items()if k!='actual_world_and_evaluated_basis_sha256'}=={k:v for k,v in observed['actual_world_transform_authority'].items()if k!='actual_world_and_evaluated_basis_sha256'}
def date(bpy,args,f,reference=None):
    S,clock,t,p,A,z,az,b,s,dates=args;assert f in FRAMES
    for j in FRAMES[:FRAMES.index(f)+1]:
        S.frame_set(j);dg=bpy.context.evaluated_depsgraph_get();print('E6.1 exact chronology',j,flush=True)
    assert S.frame_current==f;rep=az['actual_scar_exact_driver_replacements']if reference is not None else None
    w,allrows,other,rowhash=world(bpy,A,dg);scar=scar_fields(bpy,A,dg,rep);pstate=physical(bpy,S,clock,t,p,dg)
    expected=dates[f]['receipt'];verify_previous_date_measure(pstate,w,expected)
    if reference is None:
        assert w==expected['actual_root_peel_lifecycle_observations'][0]['actual_world_transform_authority']
    else:
        assert reference['frame']==f and reference['source_E6_sha256']==C.MASTER_SHA and reference['actual_old_accepted_date_receipt_sha256']==dates[f]['sha256']
        assert reference['actual_6396_other_world_basis_parent_condition_sha256']==other and reference['actual_root_peel_lifecycle_physical']==pstate
        assert all(reference['actual_all_6416_world_row_hashes'][n]==rowhash[n]for n in rowhash if n not in SCARS)
        assert all(reference['actual_scar_physical_and_visible_geometry'][n]['actual_local_basis']==scar[n]['actual_local_basis']and reference['actual_scar_physical_and_visible_geometry'][n]['actual_render_hidden']==scar[n]['actual_render_hidden'] and reference['actual_scar_physical_and_visible_geometry'][n]['actual_live_mesh_digest']==scar[n]['actual_live_mesh_digest']for n in SCARS)
        for n in SCARS:
            prev=reference['actual_scar_physical_and_visible_geometry'][n];new=scar[n]
            if not new['actual_render_hidden']:
                assert prev['actual_world']==new['actual_world']and prev['actual_mesh_counts']==new['actual_mesh_counts']
            else:assert new['actual_dormant_mesh_empty']
            assert new['actual_max_world_parent_product_error']<2e-5 and not new['actual_viewport_hidden']
    return dict(frame=f,chronological_frames_traversed=list(FRAMES[:FRAMES.index(f)+1]),actual_old_accepted_date_receipt_sha256=dates[f]['sha256'],actual_root_peel_lifecycle_physical=pstate,actual_complete_all_6416_world_and_basis_phase=w,actual_all_6416_world_row_hashes=rowhash,actual_6396_other_world_basis_parent_condition_sha256=other,actual_scar_physical_and_visible_geometry=scar,actual_all_scars_rooted_through_ages_and_exact_render_chronology=(reference is not None),actual_unchanged_other_6396_world_against_exact_actual_old=(reference is not None))
def restore(bpy,args,baseline_receipt,date_receipts):
    S,clock,t,p,A,z,az,b,s,dates=args;rep=az['actual_scar_exact_driver_replacements'];verify_changes(bpy,clock,A,rep)
    init,rows,other,rowhash=world(bpy,A,bpy.context.evaluated_depsgraph_get());assert init==baseline_receipt['actual_all_6416_world_phase']
    assert len(date_receipts)==len(FRAMES) and all(q['frame']==f and q['actual_all_scars_rooted_through_ages_and_exact_render_chronology']and q['actual_unchanged_other_6396_world_against_exact_actual_old']for f,q in zip(FRAMES,date_receipts))
    for f in FRAMES:
        S.frame_set(f);bpy.context.evaluated_depsgraph_get();print('E6.1 final chronological replay',f,flush=True)
    S.frame_set(43);bpy.context.evaluated_depsgraph_get()
    q=full_source(bpy,t,p,A,b,rep);assert q['phase']==init==baseline_receipt['actual_all_6416_world_phase']and q['source_excluding_only_derived_matrix_local_sha256']==baseline_receipt['actual_source_excluding_only_derived_matrix_local_sha256']and q['source_persistent_transform_RNA_and_basis_sha256']==baseline_receipt['actual_persistent_transform_sha256']
    newrows=C.rows_digest(q);oldrows=baseline_receipt['actual_new_full_source_and_world_row_digests'];assert set(newrows)==set(oldrows)and len(newrows)==6416
    known=set(json.loads(C.RESTORE.read_bytes())['actual_changed_object_names']);assert len(known)==100
    diff=[]
    for n in sorted(newrows):
        a,b0=oldrows[n],newrows[n];assert a[:3]==b0[:3],(n,'actual full world/source/persistent/parent restore difference')
        if a[3]==b0[3]and a[4]and b0[4]:continue
        assert n in known and not q['world'][n]['actual_source_live'],(n,'uncatalogued nonpersisted derived matrix_local issue')
        diff.append(n)
    assert {k:v for k,v in q['raw'].items()if k!='same_scene_object_and_action_ledger_sha256'}=={k:v for k,v in baseline_receipt['actual_new_full_raw_ledger'].items()if k!='same_scene_object_and_action_ledger_sha256'}
    scar=scar_fields(bpy,A,bpy.context.evaluated_depsgraph_get(),rep);assert scar==baseline_receipt['actual_initial_20_scar_world_and_geometry']
    return dict(actual_all_6416_world_and_basis_parent_condition_exact_after_chronology=True,actual_20_scar_world_geometry_exact_after_restore=True,actual_full_source_persistent_mesh_group_and_action_values_exact=True,actual_known_nonpersisted_derived_matrix_local_rows=diff,actual_prior_all_nine_date_proofs_retained=True,actual_full_6416_restored_row_digests_sha256=H(js(newrows)),actual_initial_and_restored_world_phase=init,actual_chronological_frames=list(FRAMES))
if __name__=='__main__':
    import bpy
    mode,masterpin,authpin,priorpin,*last=sys.argv[sys.argv.index('--')+1:];assert len(last)==1
    out=Path(last[0]);assert not out.exists() and mode in ('author','baseline','static','restore')+tuple(f'reference-{f:03d}'for f in FRAMES)+tuple(f'date-{f:03d}'for f in FRAMES)
    new=mode not in ('author',) and not mode.startswith('reference-');args=setup(bpy,new,masterpin if new else None,authpin if new else None)
    if mode=='author':
        assert out==AUTH and masterpin==C.MASTER_SHA and authpin==C.AUTHOR_SHA and priorpin=='-';author(bpy,args);raise SystemExit(0)
    if mode=='baseline':
        assert priorpin=='-';q=baseline(bpy,args)
    elif mode=='static':
        p=ROOT/'baseline/proof.json';r=read(p,priorpin);assert r['complete']and r['mode']=='baseline'and r['native_sha256']==masterpin
        q=static_native(bpy,*args[:6],args[8]);q['actual_exact_prior_driver_ledger_and_geometry_group_reference']=priorpin
    elif mode.startswith('reference-'):
        assert masterpin==C.MASTER_SHA and authpin==C.AUTHOR_SHA;f=int(mode[-3:]);assert priorpin==args[-1][f]['sha256'];q=date(bpy,args,f)
    elif mode.startswith('date-'):
        f=int(mode[-3:]);r=read(ROOT/f'reference-{f:03d}/proof.json',priorpin);assert r['complete']and r['mode']==f'reference-{f:03d}'and r['native_sha256']==C.MASTER_SHA;q=date(bpy,args,f,r)
        q['source_actual_E6_reference_sha256']=priorpin
    else:
        a=read(ROOT/'acceptance-inputs.json',priorpin);b0=read(ROOT/'baseline/proof.json',a['baseline_sha256']);st=read(ROOT/'static/proof.json',a['static_sha256']);assert b0['complete']and st['complete']and b0['native_sha256']==st['native_sha256']==masterpin
        assert set(a['date_receipts'])==set(str(f)for f in FRAMES)
        rs=[]
        for f in FRAMES:
            z=read(ROOT/f'date-{f:03d}/proof.json',a['date_receipts'][str(f)]);assert z['native_sha256']==masterpin and z['source_author_sha256']==authpin and z['complete']and z['mode']==f'date-{f:03d}';rs.append(z)
        q=restore(bpy,args,b0,rs)
    assert out==ROOT/mode/'proof.json'and not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False)and disk(OLD)==C.MASTER_SHA and disk(MASTER if new else OLD)==masterpin
    q.update(complete=True,mode=mode,source_E6_sha256=C.MASTER_SHA,source_E6_diagnostic_sha256=INI,native_sha256=masterpin,source_author_sha256=authpin,previous_receipt_sha256=priorpin)
    with out.open('x')as f:json.dump(q,f,sort_keys=True,indent=2);f.write('\n')
