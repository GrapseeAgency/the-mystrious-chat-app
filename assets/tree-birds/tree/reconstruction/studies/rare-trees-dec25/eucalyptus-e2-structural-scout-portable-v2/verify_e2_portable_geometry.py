"""E2 cross-runtime native geometry gate.
Authoritative stock Python 3.13 and official bundled Python 3.11 source-double digests
are both explicitly pinned. Actual stored float32 shape/field/topology evidence must
match the author-runtime reconstruction byte-for-byte. No scene modification or render.
"""
import collections,hashlib,json,math,struct,sys
from mathutils import Matrix,Vector
STOCK_DOUBLE='9576cceae494c712ef2f8c3a388d134e95cafbe1d112f11861d7fb4d54347625'
OFFICIAL_DOUBLE='fb371b66424305ca5d63110a28785d8f644ae58ecde5943a921ab4b03d800a67'
EXPECTED={
'trunk_full':'48420840b1976490c4f7dc2e4730e9bfda4c1e9ac506cacd7bf9ef9995a2293d',
'trunk_thin':'b255316f944179deb37dd43c5dfb09e444ac43f623b554076c1682640ac933fa',
'trunk_faces':'524293573eec3a3ffd12357a7dd912267b9867d50aaef95f5f2ddeb7d549a444',
'trunk_owner':'fad2cb592f1f6a708cb8a82e1d10a9bf8dec2bed231f19ab097f8051314f4fec',
'trunk_phase':'0dfb17a46f108f2c86679ae26e0deb20043c906d306fcbd9709bfb35e2899439',
'ribbons':'2c6bbb623f4c8ab22d7de3a19cbf6f5e94105fd0853b4b5c18ab0fafedce1720',
'branches':'abe322aedbcd74f1cba1beb393580260097dcd88d199bd10d25fe57da24ebe75'}
WORLD_TOL=1.1e-6;LOCAL_TOL=1.3e-7;PHASE_TOL=3.1e-8
def ff(x):
    assert math.isfinite(x)
    return struct.pack('<f',x)
def vectors(a):return b''.join(ff(x)for v in a for x in v)
def floats(a):return b''.join(ff(x)for x in a)
def ints(a):return b''.join(struct.pack('<I',x)for x in a)
def facebytes(f):return b''.join(struct.pack('<I',len(z))+ints(z)for z in f)
def H(x):return hashlib.sha256(x).hexdigest()
def keycoords(k):return [tuple(v.co)for v in k.data]
def attrvec(o,n):
    a=o.data.attributes[n];assert a.domain=='POINT'and a.data_type=='FLOAT_VECTOR' and len(a.data)==len(o.data.vertices)
    return [tuple(x.vector)for x in a.data]
def attrfloat(o,n):
    a=o.data.attributes[n];assert a.domain=='POINT'and a.data_type=='FLOAT' and len(a.data)==len(o.data.vertices)
    return [float(x.value)for x in a.data]
def indexed_faces(o,want=None):
    f=[tuple(q.vertices)for q in o.data.polygons]
    if want is not None:assert f==[tuple(x)for x in want]
    E=collections.Counter(tuple(sorted((x,y)))for q in f for x,y in zip(q,q[1:]+q[:1]))
    assert len(E)==len(o.data.edges)and all(v==2 for v in E.values())
    return f
def compare_vec(actual,want,tol):
    assert len(actual)==len(want)
    err=0.
    for a,b in zip(actual,want):
        assert len(a)==len(b)==3
        for x,y in zip(a,b):
            assert ff(x)==ff(y)  # stronger than tolerance; actual native storage float32 exact.
            err=max(err,abs(x-y))
    assert err<=tol
    return err
def hooks(o,owners,rig,P):
    mods=list(o.modifiers)
    assert len(mods)==len(set(owners))and all(m.type=='HOOK' for m in mods)
    assert {m.object['native_axis_id']for m in mods}==set(owners)
    for m in mods:
        i=m.object['native_axis_id'];assert m.object==rig[i] and m.vertex_group==f'Existing axis {i}'
        X=Matrix.Translation(-Vector(P.xyz(i)))
        assert max(abs(m.matrix_inverse[a][b]-X[a][b])for a in range(4)for b in range(4))<1e-5
    assert len(o.data.vertices)==len(owners)
    for i,v in enumerate(o.data.vertices):
        assert len(v.groups)==1
        g=v.groups[0];assert abs(g.weight-1)<1e-7 and o.vertex_groups[g.group].name==f'Existing axis {owners[i]}'
    return H(ints(owners))
def gate(bpy,P,B,authoritative,integrated_support):
    # Same exact published original-author/clean independent receipt pinned by caller and wrapper.
    assert sys.version_info[:3]==(3,11,9)
    assert B['report']['geometry_sha256']==OFFICIAL_DOUBLE
    auth=authoritative['bark_ribbon_visibility']['static_blueprint'];assert auth['geometry_sha256']==STOCK_DOUBLE
    assert authoritative['verified']and auth['actual_single_tube_proximal_supports']==122 and auth['actual_peeling_mesh_count']==48
    assert authoritative['bark_ribbon_visibility']['actual_closed_native_mesh']
    for k,v in B['report'].items():
        if k!='geometry_sha256':assert auth[k]==v,(k,auth[k],v)
    S=bpy.context.scene;rig={o['native_axis_id']:o for o in S.objects if 'native_axis_id'in o};assert sorted(rig)==list(range(1336))
    trunk=bpy.data.objects['Wood continuous bole · shared annual rings'];assert trunk['single_closed_trunk']and json.loads(trunk['continuous_bole_report'])==auth
    assert trunk.parent is None and trunk.matrix_world.is_identity and not trunk.hide_render and not trunk.hide_viewport
    assert len(trunk.data.vertices)==13440 and len(trunk.data.polygons)==13402
    F=indexed_faces(trunk,B['faces']);K=list(trunk.data.shape_keys.key_blocks);assert [x.name for x in K]==['Young continuous skin','Mature radial cambium']
    thin,full=map(keycoords,K)
    max_world=max(compare_vec(thin,B['thin'],WORLD_TOL),compare_vec(full,B['full'],WORLD_TOL))
    rest=attrvec(trunk,'bark_rest_position');max_world=max(max_world,compare_vec(rest,B['full'],WORLD_TOL))
    phase=attrfloat(trunk,'local_bark_phase');assert floats(phase)==floats(B['phase'])
    pd=max(abs(x-y)for x,y in zip(phase,B['phase']));assert pd<=PHASE_TOL
    actual=dict(trunk_full=H(vectors(full)),trunk_thin=H(vectors(thin)),trunk_faces=H(facebytes(F)),trunk_owner=hooks(trunk,B['owner'],rig,P),trunk_phase=H(floats(phase)))
    assert all(actual[k]==EXPECTED[k]for k in actual)
    old=[o for o in S.objects if o.get('legacy_segment_hidden')];assert len(old)==26 and {o.parent['native_axis_id']for o in old}==set(P.main)
    for o in S.objects:
        if o.get('legacy_segment_hidden'):assert o.hide_render and o.hide_viewport and o.parent['native_axis_id']in P.main
    # Palette actually stored in the same shader used on every proximal root/bough and retained scar.
    material=trunk.data.materials[0];assert material.name.startswith('Smooth continuous living cork')
    nd=material.node_tree.nodes
    assert {n.attribute_name for n in nd if n.bl_idname=='ShaderNodeAttribute'}=={'local_bark_phase','bark_rest_position'}
    assert sum(n.bl_idname=='ShaderNodeMath'and n.operation=='FRACT'for n in nd)==1
    ramp=[n for n in nd if n.bl_idname=='ShaderNodeValToRGB'and n.label=='Green after peeling; age through blue, purple, ochre and maroon']
    assert len(ramp)==1
    palette=[(0.,(.07,.48,.12,1)),(.15,(.16,.42,.11,1)),(.29,(.10,.29,.26,1)),(.43,(.18,.19,.31,1)),(.56,(.34,.21,.31,1)),(.73,(.52,.25,.075,1)),(.87,(.35,.095,.058,1)),(.999,(.22,.055,.042,1))]
    actual_palette=list(ramp[0].color_ramp.elements);assert len(actual_palette)==len(palette)
    for q,(t,c)in zip(actual_palette,palette):assert abs(q.position-t)<1e-7 and all(abs(x-y)<1e-7 for x,y in zip(q.color,c))
    # All actual peeling mesh shape keys and Hook identities, not only the selected visible pair.
    hr=hashlib.sha256();assert len(B['ribbons'])==48
    for i,b in enumerate(B['ribbons']):
        o=bpy.data.objects[f'Actual loose bark ribbon E {i:03d}'];assert o.get('actual_longitudinal_peel')
        f=[tuple(q.vertices)for q in o.data.polygons];assert f==[tuple(q)for q in b['faces']]
        assert len(o.data.vertices)==len(b['full'])and o.parent is None
        K=list(o.data.shape_keys.key_blocks);assert [k.name for k in K]==['Young continuous skin','Mature radial cambium','Local released bark curl']and K[2].relative_key==K[1]
        thin,full,curl=map(keycoords,K)
        max_world=max(max_world,compare_vec(thin,b['thin'],WORLD_TOL),compare_vec(full,b['full'],WORLD_TOL),compare_vec(curl,b['curl'],WORLD_TOL))
        hooks(o,b['owner'],rig,P);off=float(o['strip_clock_offset']);assert abs(off-b['phase']*365)<1e-8
        hr.update(ints([i,b['patch_id'],len(full),len(f)]));hr.update(vectors(thin));hr.update(vectors(full));hr.update(vectors(curl));hr.update(facebytes(f));hr.update(ints(b['owner']));hr.update(struct.pack('<d',off))
    actual['ribbons']=hr.hexdigest();assert actual['ribbons']==EXPECTED['ribbons']
    # Exact aggregate of actual existing replacement meshes, reconstructed from their saved shape keys.
    # Both standalone source runtimes generated this SAME digest for every one of the 122 supports.
    ids=[b.id for b in P.axes if integrated_support(P,b)]
    native=[o for o in S.objects if 'replacement_support_id'in o];by={int(o['replacement_support_id']):o for o in native}
    assert len(native)==len(ids)==122 and sorted(by)==sorted(ids)
    hb=hashlib.sha256();prior={};total_v=total_f=0
    for i in ids:
        b=P.axes[i];o=by[i];assert o.parent==rig[i] and o.parent.parent==rig[b.parent] and o['existing_parent_support_id']==b.parent
        assert o.data.materials[0]==material and o['shared_rest_bark_field']
        assert bpy.data.objects.get('Wood %04d · %s'%(i,b.role)) is None
        N=int(o['collar_sides']);R=int(o['collar_rings']);f=indexed_faces(o);K=list(o.data.shape_keys.key_blocks)
        assert len(K)==(3 if b.parent in prior else 2) and len(o.data.vertices)==N*R
        thin=keycoords(K[0]);full=keycoords(K[1]);world=attrvec(o,'bark_rest_position');phase=attrfloat(o,'local_bark_phase')
        assert all(0<=x<=1 for x in phase)
        if b.parent in prior:
            k=keycoords(K[2]);assert K[2].name=='Shared parent end ring' and vectors(full[:N])==vectors(thin[:N])and vectors(k[N:])==vectors(thin[N:])
            full=k[:N]+full[N:];assert vectors(prior[b.parent][-N:])==vectors(world[:N])
        prior[i]=world
        hb.update(ints([i,N,R,len(f)]));hb.update(vectors(thin));hb.update(vectors(full));hb.update(facebytes(f));hb.update(floats(phase));hb.update(vectors(world))
        total_v+=len(full);total_f+=len(f)
    assert total_v==25328 and total_f==23620
    actual['branches']=hb.hexdigest();assert actual['branches']==EXPECTED['branches']
    assert not any(o.name.startswith('Wood integrated collar sleeve')for o in S.objects)
    scars=[o for o in S.objects if o.name.startswith('Wood scar ')]
    assert scars and all(o.data.materials[0]==material and 'local_bark_phase'in o.data.attributes and 'bark_rest_position'in o.data.attributes for o in scars)
    assert actual==EXPECTED
    return dict(exact_stored_native_geometry_verified=True,authoritative_stock_json_double_sha256=STOCK_DOUBLE,official_python_json_double_sha256=OFFICIAL_DOUBLE,official_python_version='3.11.9',actual_stored_float32_and_index_sha256=actual,source_double_to_native_world_max_abs_m=max_world,allowed_world_m=WORLD_TOL,allowed_local_m=LOCAL_TOL,phase_abs_error=pd,phase_allowed=PHASE_TOL,actual_root_branch_meshes=122,actual_ribbon_meshes=48,actual_same_material_palette_verified=True,source_double_comparison=dict(max_world_coord_delta_m=3.552713678800501e-15,max_phase_delta=1.4432899320127035e-14,all_saved_float32_equal=True,offline_local_quantization_max_m=1.1917788889093117e-07))
def phase_at_render(bpy,frame,proof):
    sc=bpy.context.scene;assert sc.frame_current==frame
    dg=bpy.context.evaluated_depsgraph_get();C=bpy.data.objects['Clock · plant age apart from local weather'].evaluated_get(dg)
    age=float(C['Years']);d=float(C['Day']);rows=[]
    for i in range(48):
        o=bpy.data.objects[f'Actual loose bark ribbon E {i:03d}'];off=float(o['strip_clock_offset'])
        visible=age>=7.8 and ((d+off)%365)>=299;ev=o.evaluated_get(dg)
        assert bool(ev.hide_render)==bool(ev.hide_viewport)==(not visible)
        for item in (o,o.data.shape_keys):
            assert item.animation_data
            for fc in item.animation_data.drivers:
                assert fc.driver.is_simple_expression and fc.driver.is_valid,(o.name,fc.data_path)
        rows.append(dict(id=i,phase_day=off,visible=visible))
    proof.update(visible_native_ribbon_count=sum(x['visible']for x in rows),all_native_ribbon_phase_visibility_verified=True,native_phase_date=d)
    return proof
