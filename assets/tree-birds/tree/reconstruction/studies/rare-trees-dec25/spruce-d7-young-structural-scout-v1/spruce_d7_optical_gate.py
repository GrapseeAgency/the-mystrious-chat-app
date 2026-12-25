"""D5.1 spruce actual close-up authority and sightlines. No renderer, scene save, or native launch.
Stock source expected output is compared against all actual float32 geometry, topology, needle
templates/site clocks, and root ground after independently reopened exact neutral native scene.
"""
import hashlib,json,math,struct,sys,collections
from pathlib import Path
import numpy as np
MANIFEST='1cd4c25d6c8cf7fdd99fdf70427718d3a7e206ff1e06cdcdce9defea65916e98'
D2_PRIOR_RECEIPT='e159c7da058e5bafc5b9dc8baf93185332615e88eb08d4ed6a8ae3b635870775'
def H(a):return hashlib.sha256(a).hexdigest()
def disk(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def f32(x):return np.asarray(x,dtype='<f4').reshape(-1).tobytes()
def ui(x):return np.asarray(x,dtype='<u4').reshape(-1).tobytes()
def fb(f):return b''.join(ui((len(x),*x))for x in f)
def h(*a):return H(b''.join(a))
def closed(o,f):
    c=collections.Counter(tuple(sorted((x,y)))for a in f for x,y in zip(a,a[1:]+a[:1]));assert len(c)==len(o.data.edges)and all(q==2 for q in c.values())
def faces(o):return [tuple(q.vertices)for q in o.data.polygons]
def verts(o):return [tuple(q.co)for q in o.data.vertices]
def kc(k):return [tuple(q.co)for q in k.data]
def attr(o,n,v=False):return [tuple(q.vector)if v else q.value for q in o.data.attributes[n].data]
SKIN=('spruce_skin_radius_rest_m','spruce_skin_tissue_start_y','spruce_skin_axis_start_y','spruce_skin_axis_extension_y','spruce_skin_radial_start_y','spruce_skin_kind')
REST='spruce_skin_rest_position';CENTER='spruce_skin_rest_ring_center';LINK='spruce_skin_linked_birth_y'
def skin_source_digest(rows):
    return h(*(f32([q[i]for q in rows])for i in range(8)))
def actual_skin_digest(o):
    m=o.data;out=[]
    for name,v in [(x,False)for x in SKIN]+[(REST,True),(CENTER,True)]:
        a=m.attributes[name];assert a.domain=='POINT'and a.data_type==('FLOAT_VECTOR'if v else'FLOAT')and len(a.data)==len(m.vertices)
        q=np.empty(len(a.data)*(3 if v else 1),np.float32);a.data.foreach_get('vector'if v else'value',q);out.append(f32(q))
    return h(*out)
def skin_graph(bpy,mat):
    n=mat.node_tree.nodes;C=bpy.data.objects['Clock · plant age apart from local weather']
    assert mat.name.startswith('D5.1 Blue spruce')
    assert {q.attribute_name for q in n if q.type=='ATTRIBUTE'and q.attribute_type=='GEOMETRY'}==set(SKIN)|{REST}
    obj=[q for q in n if q.type=='ATTRIBUTE'and q.attribute_type=='OBJECT'];assert len(obj)==1 and obj[0].attribute_name==LINK
    tr=[q for q in n if q.bl_idname=='ShaderNodeVectorTransform'];assert len(tr)==1 and tr[0].vector_type=='VECTOR'and tr[0].convert_from=='OBJECT'and tr[0].convert_to=='WORLD'
    ds=list(mat.node_tree.animation_data.drivers);assert len(ds)==1;d=ds[0].driver
    assert d.is_simple_expression and d.is_valid and d.expression=='a'and len(d.variables)==1 and d.variables[0].targets[0].id==C and d.variables[0].targets[0].data_path=='["Years"]'
    b=[q for q in n if q.type=='BUMP'];assert len(b)==1 and b[0].inputs['Distance'].is_linked and b[0].inputs['Strength'].is_linked
    assert any(q.type=='TEX_VORONOI'and q.feature=='DISTANCE_TO_EDGE'for q in n)
def source_expected(src):
    src=Path(src);m=src/'checks/source-checkpoint.json';assert disk(m)==MANIFEST
    rows=json.loads(m.read_text())['paths'];assert len(rows)==12
    for r in rows:
        p=src/r['path'];assert p.is_file()and not p.is_symlink()and p.stat().st_size==r['bytes']and disk(p)==r['sha256']
    assert sys.version_info[:3]==(3,13,5)and np.__version__=='2.2.4';sys.dont_write_bytecode=True;sys.path.insert(0,str(src/'Source'))
    from architecture import build
    from continuity_wood import blueprint,integrated_support,branch_geometry
    from root_ground import terrain_blueprint
    from crown_modules import module,stations
    import spruce_bark_maturity as SB
    P=build('spruce');B=blueprint(P,'spruce');assert B['report']['geometry_sha256']=='65421a994fa57605676a74f84980d86cf3ec974c4e7f773517891e816e90cd5f'and len(P.axes)==3110
    trunk=h(f32(B['thin']),f32(B['full']),fb(B['faces']),ui(B['owner']),f32(B['phase']),f32(B['full']))
    bark={'trunk':skin_source_digest(SB.fields_trunk(P,B)),'supports':{},'templates':{}}
    branches={};prior={}
    for a in P.axes:
        if not integrated_support(P,a):continue
        q=branch_geometry(P,'spruce',B,a,prior.get(a.parent));prior[a.id]=q
        bark['supports'][str(a.id)]=skin_source_digest(SB.fields_support(P,a,q,a.parent in prior))
        branches[str(a.id)]=dict(parent=a.parent,sides=q['sides'],rings=q['rings'],continuation=a.parent in prior,sha256=h(f32(q['thin']),f32(q['full']),fb(q['faces']),f32(q['phase']),f32(q['world'])))
    t=terrain_blueprint(P,'spruce');terrain={k:h(f32(v[0]),fb(v[1]),ui(v[2])if len(v)>2 else b'')for k,v in t.items()}
    templates={}
    for i in (0,1):
        m=module('spruce',i);k=H(json.dumps([m.vertices,m.faces,m.material],separators=(',',':')).encode());bark['templates'][str(i)]=skin_source_digest(SB.fields_template(m));templates[str(i)]=dict(source_double_sha256=k,sha256=h(f32(m.vertices),fb(m.faces),ui(m.material)),needles=m.leaf_count,woody_axes=m.shoot_count)
    sites={}
    for b in P.axes:
        s=stations('spruce',b)
        if not s:continue
        vals=[[r[k]for r in s]for k in ('birth','retire','scale','tone')]
        sites[str(b.id)]=dict(count=len(s),sha256=h(*(f32(x)for x in vals)))
    assert sum(v['count']for v in sites.values())==5488
    rig={str(a.id):[a.parent,a.birth,a.extension,a.socket]for a in P.axes}
    return dict(scope='Pure stock source expected float32/index geometry and actual linked site receipts; native not executed.',source_manifest_sha256=MANIFEST,source_stock_geometry_sha256=B['report']['geometry_sha256'],native_expected_trunk=trunk,native_expected_bark_fields=bark,native_expected_branches=branches,native_expected_terrain=terrain,native_expected_templates=templates,native_expected_site_records=sites,source_rig_ancestry=rig,source_leader_origins={str(i):P.xyz(i)for i in P.main},branch_source=dict(axis=438,parent=4,continuation=446,birth=P.axes[438].birth,extension=P.axes[438].extension,azimuth=P.axes[438].azimuth,continuation_birth=P.axes[446].birth,root_azimuth=P.axes[32].azimuth))
def owners(o,rig,origins):
    from mathutils import Matrix,Vector
    mod=list(o.modifiers);assert all(x.type=='HOOK'for x in mod)
    out=[]
    for v in o.data.vertices:
        assert len(v.groups)==1 and abs(v.groups[0].weight-1)<1e-7
        n=o.vertex_groups[v.groups[0].group].name;assert n.startswith('Existing axis ');out.append(int(n.split()[-1]))
    assert len(mod)==len(set(out))and {m.object['native_axis_id']for m in mod}==set(out)
    for m in mod:
        i=m.vertex_group.split()[-1];assert m.object==rig[int(i)];a=Matrix.Translation(-Vector(origins[i]));assert max(abs(m.matrix_inverse[j][k]-a[j][k])for j in range(4)for k in range(4))<1e-5
    return out
def gate(bpy,E,receipt,rootproof,rootapi):
    from mathutils import Vector
    assert sys.version_info[:3]==(3,11,9) and bpy.app.version_string.startswith('4.3')
    sc=bpy.context.scene;rig={o['native_axis_id']:o for o in sc.objects if 'native_axis_id'in o};assert sorted(rig)==list(range(3110))
    assert receipt['verified']and receipt['persistent_timed_axes']==3110 and receipt['linked_distal_shoot_objects']==5488 and receipt['shared_distal_mesh_datablocks']==2 and receipt['strict_native_linked_simple_valid_channels']==32928
    d7=rootproof['source_root_new_key_data'];assert set(d7)==set(map(str,range(32,39)))
    assert receipt['structural_realism']['D7_actual_root_grade']['actual_same_original_root_axes']==7
    au=receipt['structural_realism'];report=au['static_blueprint'];assert au['actual_closed_native_mesh'] and report['geometry_sha256']==E['source_stock_geometry_sha256'] and report['internal_annual_caps']==0 and report['actual_peeling_mesh_count']==0
    local=au['local_skin_age_and_radius'];assert local['actual_bark_graph_sealed'] and local['actual_original_clock_driver_simple_valid'] and local['actual_fine_wood_meshes_checked']==2829 and local['actual_template_wood_fields']==2 and local['actual_linked_local_birth_records']==5488 and local['new_linked_dynamic_drivers']==0
    for key,(pa,birth,ext,seat)in E['source_rig_ancestry'].items():
        o=rig[int(key)];assert o['native_parent_id']==pa and abs(o['birth_year']-birth)<1e-5 and abs(o['own_growth_years']-ext)<1e-5 and abs(o['socket_fraction']-seat)<1e-6
        if pa>=0:assert o.parent==rig[pa]
    t=bpy.data.objects['Wood continuous bole · shared annual rings'];assert t['single_closed_trunk']and json.loads(t['continuous_bole_report'])==report and not t.hide_render and not t.hide_viewport and t.matrix_world.is_identity and t.parent is None
    f=faces(t);closed(t,f);k=list(t.data.shape_keys.key_blocks);assert len(k)==2
    skin_graph(bpy,t.data.materials[0]);assert actual_skin_digest(t)==E['native_expected_bark_fields']['trunk']
    th=h(f32(kc(k[0])),f32(kc(k[1])),fb(f),ui(owners(t,rig,E['source_leader_origins'])),f32(attr(t,'local_bark_phase')),f32(attr(t,'bark_rest_position',True)));assert th==E['native_expected_trunk']
    old=[o for o in sc.objects if o.get('legacy_segment_hidden')];assert len(old)==32 and all(o.hide_render and o.hide_viewport for o in old)
    by={str(o['replacement_support_id']):o for o in sc.objects if 'replacement_support_id'in o};assert set(by)==set(E['native_expected_branches']);bh={}
    for i,q in E['native_expected_branches'].items():
        o=by[i];assert o.parent==rig[int(i)]and o.parent.parent==rig[q['parent']] and o['existing_parent_support_id']==q['parent'] and o.data.materials[0]==t.data.materials[0]
        N=o['collar_sides'];assert N==q['sides'] and o['collar_rings']==q['rings'];f=faces(o);closed(o,f);k=list(o.data.shape_keys.key_blocks)
        if i in d7:
            assert not q['continuation'] and len(k)==3 and k[2].name==rootapi.D7.KEY and k[2].relative_key==k[0]
            new=d7[i];assert H(f32(kc(k[2])))==new['new_key_sha256'] and f32(kc(k[2]))==f32(new['new_key']) and f32(kc(k[2])[:N])==f32(kc(k[0])[:N])
            a=np.asarray(kc(k[0]),dtype='<f4');b=np.asarray(kc(k[2]),dtype='<f4');assert f32(a[:,:2])==f32(b[:,:2])
            dr=[z.driver for z in o.data.shape_keys.animation_data.drivers if z.data_path=='key_blocks["'+rootapi.D7.KEY+'"].value'];assert len(dr)==1 and dr[0].expression==rootapi.D7.driver_expr() and dr[0].is_simple_expression and dr[0].is_valid
        else:assert len(k)==(3 if q['continuation']else 2)
        thin=kc(k[0]);full=kc(k[1])
        if q['continuation']:
            z=kc(k[2]);assert f32(full[:N])==f32(thin[:N])and f32(z[N:])==f32(thin[N:]);full=z[:N]+full[N:]
        v=h(f32(thin),f32(full),fb(f),f32(attr(o,'local_bark_phase')),f32(attr(o,'bark_rest_position',True)));assert v==q['sha256'];assert actual_skin_digest(o)==E['native_expected_bark_fields']['supports'][i];bh[i]=v
    terrain={}
    for tag,name in [('ground','Uneven continuous terrain under and beyond real roots'),('grass','Fine curved rooted ground blades'),('litter','Individual fallen spruce needles')]:
        o=bpy.data.objects[name];terrain[tag]=h(f32(verts(o)),fb(faces(o)),ui([p.material_index for p in o.data.polygons])if tag!='ground'else b'');assert terrain[tag]==E['native_expected_terrain'][tag]
    proto=[o for o in sc.objects if 'individual_distal_organs'in o];assert len(proto)==2
    digest={o['template_geometry_sha256']:o for o in proto};ptr={}
    for variant,q in E['native_expected_templates'].items():
        o=digest[q['source_double_sha256']];assert o['individual_distal_organs']==q['needles']and o['real_connected_twig_axes']==q['woody_axes']
        assert h(f32(verts(o)),fb(faces(o)),ui([p.material_index for p in o.data.polygons]))==q['sha256'];ptr[int(variant)]=o.data.as_pointer();assert o.data.materials[0]==t.data.materials[0] and actual_skin_digest(o)==E['native_expected_bark_fields']['templates'][variant]
    site={str(o['source_axis_id']):o for o in sc.objects if 'distal_spray_sites'in o};assert set(site)==set(E['native_expected_site_records'])
    for i,q in E['native_expected_site_records'].items():
        o=site[i];assert o.parent==rig[int(i)]and len(o.data.vertices)==q['count']and not o.modifiers and o.hide_render and o.hide_viewport
        assert h(*(f32(attr(o,n))for n in ('organ_birth','organ_retire','organ_length','tone_seed')))==q['sha256']
    linked=[o for o in sc.objects if 'shared_distal_site_owner'in o];assert len(linked)==5488 and len({(o['shared_distal_site_owner'],o['shared_distal_site_index'])for o in linked})==5488
    for o in linked:
        i=o['shared_distal_site_owner'];j=o['shared_distal_site_index'];l=site[str(i)]
        assert o.parent==rig[i]and 0<=j<len(l.data.vertices)and o.data.as_pointer()==ptr[i%2]and not o.modifiers and (o.location-l.data.vertices[j].co).length<1e-6 and (Vector(o.rotation_euler)-l.data.attributes['organ_rotation'].data[j].vector).length<1e-6
        assert float(o[LINK])==float(l.data.attributes['organ_birth'].data[j].value)
        assert len(o.animation_data.drivers)==6 and all(c.driver.is_simple_expression and c.driver.is_valid for c in o.animation_data.drivers)
    assert len(set(ptr.values()))==2
    return dict(actual_D7_new_exact_local_root_grade_keys=7,actual_D7_original_root_XY_and_first_ring_exact=True,exact_native_D51_stored_geometry_and_site_records=True,exact_actual_trunk_proximal_and_template_bark_fields=True,authoritative_native_fine_wood_checks=2829,source_manifest_sha256=MANIFEST,actual_trunk_sha256=th,actual_support_aggregate_sha256=H(json.dumps(bh,sort_keys=True).encode()),actual_root_and_branch_supports=len(bh),actual_terrain_sha256=terrain,actual_linked_shoots=len(linked),actual_mesh_ids=2,native_needles_per_template=[q['needles']for q in E['native_expected_templates'].values()],actual_authority_source_stock_sha256=E['source_stock_geometry_sha256'])
def phase_at_frame(bpy,frame,expected,receipt):
    from mathutils import Vector
    sc=bpy.context.scene;assert sc.frame_current==frame;dg=bpy.context.evaluated_depsgraph_get()
    clock=bpy.data.objects['Clock · plant age apart from local weather'].evaluated_get(dg);age=float(clock['Years']);day=float(clock['Day'])
    led={o['source_axis_id']:o for o in sc.objects if 'distal_spray_sites'in o};linked=[o for o in sc.objects if 'shared_distal_site_owner'in o];assert len(linked)==5488
    active=organs=0;gap=0.
    for o in linked:
        i=o['shared_distal_site_owner'];j=o['shared_distal_site_index'];s=led[i];birth=float(s.data.attributes['organ_birth'].data[j].value);retire=float(s.data.attributes['organ_retire'].data[j].value)
        ev=o.evaluated_get(dg);on=birth<age<retire
        assert bool(ev.hide_render)==bool(ev.hide_viewport)==(not on)
        if on:
            active+=1;organs+=int(s['distal_organs_per_spray']);ref=o.parent.evaluated_get(dg).matrix_world@s.data.vertices[j].co;gap=max(gap,(ev.matrix_world.translation-ref).length)
    assert gap<1e-4
    ground=bpy.data.objects['Uneven continuous terrain under and beyond real roots'].evaluated_get(dg);tip=-1.
    for o in [o for o in sc.objects if o.get('replacement_support_id')in range(32,39)]:
        e=o.evaluated_get(dg);m=e.to_mesh()
        try:
            for v in list(m.vertices)[-int(o['collar_sides']):]:
                p=e.matrix_world@v.co;hit,z,_,_=ground.ray_cast(Vector((p.x,p.y,4.)),Vector((0,0,-1.)),distance=9.);assert hit;tip=max(tip,p.z-z.z)
        finally:e.to_mesh_clear()
    if age>=2.8-1e-5:assert tip<.006
    t=bpy.data.objects['Wood continuous bole · shared annual rings'];ev=t.evaluated_get(dg);m=ev.to_mesh()
    try:
        from mathutils import Matrix
        rig0=next(o for o in sc.objects if o.get('native_axis_id')==0)
        q=tuple(float(t.data.attributes[n].data[0].value)for n in SKIN)
        r,birth,axis,ext,radial,kind=q;assert kind==0.
        clamp=lambda v:max(0.,min(1.,v))
        smooth=lambda v:clamp(v)**2*(3-2*clamp(v))
        x=clamp(age/34.2);g=x*(.60+.40*x);scale=max(.000035,smooth((age-axis)/max(ext,1e-6)));live=r*(.018+.982*g)*scale;tissue=max(0.,age-birth)
        mat=smooth((tissue-1.6)/8.)*smooth((live-.008)/.055);bump=(1-mat)*min(.00028,.020*live)+mat*min(.003,.025*live)
        center=Vector(t.data.attributes[CENTER].data[0].vector);tr=rig0.evaluated_get(dg).matrix_world@Matrix.Translation(-Vector(expected['source_leader_origins']['0']))
        measured=(m.vertices[0].co-tr@center).length
        assert abs(measured-live)<3e-5
        witness=dict(actual_measured_bole_base_radius_m=measured,actual_model_live_radius_m=live,local_bole_tissue_age_y=tissue,mature_bark_fraction=mat,normal_bump_distance_m=bump)
        phases=receipt['structural_realism']['native_time_observations'];old=next((z for z in phases if z['frame']==frame and 'D5.1_actual_live_skin_radius_and_age'in z),None)
        if old:
            z=next(q for q in old['D5.1_actual_live_skin_radius_and_age']['actual_radius_and_age_witnesses']if q['kind']=='shared_bole'and q['axis']==0 and q['ring']==0)
            assert abs(z['measured_live_radius_m']-measured)<3e-6 and abs(z['mature_bark_fraction']-mat)<2e-6 and abs(z['bump_distance_m']-bump)<2e-7
    finally:ev.to_mesh_clear()
    return dict(bark_age_radius_witness=witness,frame=frame,age_years=age,source_day=day,actual_live_linked_sprays=active,actual_modeled_attached_needles=organs,actual_linked_site_world_error_m=gap,actual_root_tip_highest_above_grade_m=tip)
def configure(bpy,shot,expected,ref,F):
    """Actual evaluated source-only camera setup. Save forbidden. One render elsewhere."""
    from mathutils import Vector
    sc=bpy.context.scene;C=bpy.data.objects['Clock · plant age apart from local weather'];rig={o['native_axis_id']:o for o in sc.objects if 'native_axis_id'in o};wood=bpy.data.objects['Wood continuous bole · shared annual rings'];ground=bpy.data.objects['Uneven continuous terrain under and beyond real roots']
    support={o['replacement_support_id']:o for o in sc.objects if 'replacement_support_id'in o};az=expected['branch_source']['azimuth'];rootaz=expected['branch_source']['root_azimuth']
    def pose(f):
        s,dg=F.setframe(bpy,f);return dg,C.evaluated_get(dg)
    def root_points(f):
        dg,clock=pose(f);base=rig[0].evaluated_get(dg).matrix_world.translation;z=F.ground_z(ground,base.x,base.y);rv=[]
        max_tip=-1.
        for i in range(32,39):
            o=support[i];v=F.worldpts(o,dg);rv+=v
            if float(clock['Years'])>2.7:
                for p in v[-o['collar_sides']:]:max_tip=max(max_tip,p.z-F.ground_z(ground,p.x,p.y))
        reach=max(math.hypot(p.x-base.x,p.y-base.y)for p in rv);assert reach>.01 and max_tip<.006
        lower=[p for p in F.worldpts(wood,dg)if z-.06<=p.z<=z+max(.18,reach*1.04)and math.hypot(p.x-base.x,p.y-base.y)<max(.18,reach*1.45)]
        pts=rv+lower;assert lower
        for a,b in ((-1.,-1.),(-1.,1.),(1.,-1.),(1.,1.)):
            x=base.x+a*reach;y=base.y+b*reach;pts.append(Vector((x,y,F.ground_z(ground,x,y))))
        return pts,Vector((base.x,base.y,z+reach*.26)),dict(actual_root_tip_highest_above_terrain_m=max_tip,actual_root_extent_m=reach,actual_root_vertices=len(rv),actual_lower_trunk_vertices=len(lower))
    def branch(f,adult=False):
        dg,clock=pose(f);arm=support[438];v=F.worldpts(arm,dg);N=int(arm['collar_sides']);a=F.vmean(v[:N]);b=F.vmean(v[-N:]);par=rig[4].evaluated_get(dg);seat=rig[438].evaluated_get(dg).matrix_world.translation
        gap=(a-seat).length;assert gap<1e-4 and arm.parent==rig[438] and arm.parent.parent==rig[4]
        local=rig[438].location;assert (seat-par.matrix_world@local).length<1e-4
        reach=(b-seat).length;near=[p for p in F.worldpts(wood,dg)if (p-seat).length<(.50 if adult else .16)]
        pts=v+near
        if adult:
            c=support[446];assert c.parent==rig[446]and c.parent.parent==rig[438];pts+=F.worldpts(c,dg)
        assert pts and near
        return pts,seat,dict(frame=f,age_years=float(clock['Years']),actual_existing_axis=438,actual_parent=4,actual_continuation=446 if adult else None,axil_seat_error_m=gap,actual_branch_chord_m=reach,source_born=float(clock['Years'])>=4.78,source_extension_fraction=max(0.,min(1.,(float(clock['Years'])-4.78)/.57)))
    if shot in ('root-adult','root-young','bark-transition','root-adult-summer','bark-first-year'):
        frame={'root-adult':241,'root-young':43,'bark-transition':85,'root-adult-summer':423,'bark-first-year':1}[shot]
        pts,aim,obs=root_points(frame);r=obs['actual_root_extent_m'];minimum=.10 if shot=='bark-first-year'else .25
        cam,old,b=F.fit_square(bpy,pts,aim,rootaz+.92,max(minimum,2.60*r),ground,2.60*r);proof=dict(obs,**b)
    elif shot.startswith('branch-'):
        if shot=='branch-adult':dates=[423];frame=423;adult=True
        else:
            wanted={'branch-before':4.66,'branch-middle':5.065,'branch-after':5.46};assert shot in wanted;dates=[F.nearest_clock(C,'Years',t,43,85)for t in (4.66,5.065,5.46)];frame=dates[list(wanted).index(shot)];adult=False
        pts=[];observations=[]
        for f in dates:
            p,seat,o=branch(f,adult);pts+=p;observations.append(o)
        pose(frame);u=Vector((math.cos(az),math.sin(az),0.));span=.75 if adult else .28;aim=seat+u*span*.18
        for p in (seat+u*span*.50,seat-u*span*.20,seat+Vector((0,0,span*.32)),seat-Vector((0,0,span*.32))):pts.append(p)
        cam,old,b=F.fit_square(bpy,pts,aim,az+1.09,span,ground,span_hint=span);proof=dict(b,actual_native_growth_witnesses=observations,matched_camera_envelope_dates=dates,source_birth=4.78,source_extension=.57,source_continuation_birth=7.88,contact_limit='Embedded replacement shaft, not Boolean-fused union; actual optical acceptance pending.')
    elif shot=='matched-portrait':
        frame=423;pose(frame);rows=[json.loads(x)for x in Path(ref).read_text().splitlines()];assert disk(ref)==D2_PRIOR_RECEIPT and rows[1]['source_frame']==423
        q=rows[1];cam,old=F.camera_exact(bpy,q['camera_matrix'],q['ortho_scale_m'])
        proof=dict(width=432,height=832,ortho_scale_m=q['ortho_scale_m'],camera_matrix=[list(x)for x in cam.matrix_world],exact_prior_native_camera_receipt_sha256=D2_PRIOR_RECEIPT,actual_same_prior_whole_tree_framing=True)
    else:raise ValueError(shot)
    assert sc.frame_current==frame and sc.camera==cam
    proof.update(source_frame=frame,species='Colorado Blue Spruce D5.1',source_geometry_materials_clock_unchanged=True)
    return cam,old,proof
if __name__=='__main__':
    assert len(sys.argv)==2
    print(json.dumps(source_expected(Path(sys.argv[1])),indent=2,sort_keys=True))
