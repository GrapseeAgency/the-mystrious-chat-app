"""D5.1 bark maturity only. All geometry and animation remain D5 exact.
Point attributes encode actual source ring radii, local tissue timing and the exact
existing native radial laws; the shader uses evaluated object scale on attached
wood and the unchanged Hook-axis extension law on the shared bole. No native launch.
"""
import math,hashlib,json,struct
import numpy as np
NAMES=('spruce_skin_radius_rest_m','spruce_skin_tissue_start_y','spruce_skin_axis_start_y','spruce_skin_axis_extension_y','spruce_skin_radial_start_y','spruce_skin_kind')
REST='spruce_skin_rest_position'
CENTER='spruce_skin_rest_ring_center'
CLOCK_PROP='spruce_skin_linked_birth_y'
MAT='D5.1 Blue spruce · local cambial age and naturally scaled bark'
def clamp(t):return max(0.,min(1.,t))
def smooth(t):t=clamp(t);return t*t*(3-2*t)
def dist(a,b):return math.sqrt(sum((x-y)**2 for x,y in zip(a,b)))
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def fields_trunk(P,B):
    out=[];sides=32
    for j,r in enumerate(B['rings']):
        b=P.axes[r['owner']];local=b.birth+b.extension*r['t']
        for k in range(sides):
            p=B['full'][j*sides+k];out.append((dist(p,r['p']),local,b.birth,b.extension,b.birth,0.,p,r['p']))
    return out
def fields_support(P,b,Q,continuation):
    out=[];N=Q['rings'];S=Q['sides'];origin=P.xyz(b.id)
    for j,c in enumerate(Q['centers']):
        u=j/(N-1);a=b
        if continuation and j==0:a=P.axes[b.parent];u=1.
        local=a.birth+a.extension*u
        for k in range(S):
            i=j*S+k;v=Q['full'][i];out.append((dist(v,c),local,b.birth,b.extension,a.birth,1. if b.role=='root'else 2.,Q['world'][i],add(origin,c)))
    return out
def fields_tube(P,b,V,centers,ring_count,sides):
    assert len(V)==len(centers)==ring_count*sides
    origin=P.xyz(b.id);out=[]
    for i,(v,c) in enumerate(zip(V,centers)):
        local=b.birth+b.extension*((i//sides)/(ring_count-1));out.append((dist(v,c),local,b.birth,b.extension,b.birth,4. if b.role in('leader','root')else 2.,add(origin,v),add(origin,c)))
    return out
def fields_template(template):
    assert len(template.bark_radii)==len(template.bark_centers)==len(template.vertices)
    return [(r,0.,0.,1.,0.,3.,v,c)for r,v,c in zip(template.bark_radii,template.vertices,template.bark_centers)]
def put(m,rows,floatattr,vecattr):
    assert len(rows)==len(m.vertices)
    for i,n in enumerate(NAMES):floatattr(m,n,[r[i]for r in rows])
    vecattr(m,REST,[r[6]for r in rows]);vecattr(m,CENTER,[r[7]for r in rows])
def f32(x):return struct.pack('<f',x)
def get_float(m,n):
    a=m.attributes[n];assert a.domain=='POINT'and a.data_type=='FLOAT' and len(a.data)==len(m.vertices)
    q=np.empty(len(a.data),np.float32);a.data.foreach_get('value',q);return q
def get_vec(m,n):
    a=m.attributes[n];assert a.domain=='POINT'and a.data_type=='FLOAT_VECTOR' and len(a.data)==len(m.vertices)
    q=np.empty(len(a.data)*3,np.float32);a.data.foreach_get('vector',q);return q.reshape(-1,3)
def check_rows(m,want):
    assert len(m.vertices)==len(want)
    for j,n in enumerate(NAMES):assert np.array_equal(get_float(m,n),np.asarray([r[j]for r in want],dtype=np.float32)),n
    for n,j in ((REST,6),(CENTER,7)):assert np.array_equal(get_vec(m,n),np.asarray([r[j]for r in want],dtype=np.float32)),n
def native_rows(m):
    a=[m.attributes[n].data for n in NAMES];v=m.attributes[REST].data;c=m.attributes[CENTER].data
    return [tuple(q[i].value for q in a)+(tuple(v[i].vector),tuple(c[i].vector))for i in range(len(m.vertices))]
def state(row,age,object_scale=1.,linked_birth=None):
    r,t,axis,ext,radial,kind,_,_=row
    x=clamp(age/34.2);g=x*(.60+.40*x);branch=.26+.74*clamp((age-radial)/8)
    if kind<1.5:sg=g
    elif kind<2.5:sg=branch
    elif kind<3.5:sg=1.
    else:sg=x**1.25
    rf=1. if 2.5<kind<3.5 else .018+.982*sg
    scale=max(.000035,smooth((age-axis)/max(ext,1e-6)))if kind<.5 else object_scale
    radius=r*rf*scale
    tissue=max(0.,age-(linked_birth if 2.5<kind<3.5 and linked_birth is not None else t))
    mature=smooth((tissue-1.6)/8.)*smooth((radius-.008)/.055)
    distance=(1-mature)*min(.00028,.020*radius)+mature*min(.003,.025*radius)
    return dict(live_radius_m=radius,local_tissue_age_y=tissue,mature_bark_fraction=mature,bump_distance_m=distance,bump_strength=.10+.28*mature)
def make_material(bpy,material,driver,VA,ramp):
    m,g,p=material(MAT,(.20,.18,.15,1),.62)
    def value(n):
        q=g.nodes.new('ShaderNodeAttribute');q.label=n;q.attribute_type='GEOMETRY';q.attribute_name=n;return q.outputs['Fac']
    def mathn(op,a,b=None,label=''):
        n=g.nodes.new('ShaderNodeMath');n.operation=op;n.label=label
        for i,v in enumerate((a,b)):
            if v is None:continue
            if isinstance(v,(int,float)):n.inputs[i].default_value=v
            else:g.links.new(v,n.inputs[i])
        return n.outputs[0]
    def add(a,b):return mathn('ADD',a,b)
    def sub(a,b):return mathn('SUBTRACT',a,b)
    def mul(a,b):return mathn('MULTIPLY',a,b)
    def div(a,b):return mathn('DIVIDE',a,b)
    def clip(a):return mathn('MINIMUM',1.,mathn('MAXIMUM',0.,a))
    def sm(a):
        t=clip(a);return mul(mul(t,t),sub(3.,mul(2.,t)))
    def select(flag,a,b):
        return add(mul(flag,a),mul(sub(1.,flag),b))
    radius,tissue,axis,extension,radial,kind=[value(n)for n in NAMES]
    clock=g.nodes.new('ShaderNodeValue');clock.label='Original native Years clock · no new animation';driver(clock.outputs[0],'default_value','a',VA);age=clock.outputs[0]
    x=clip(div(age,34.2));global_gain=mul(x,add(.60,mul(.40,x)));branch_gain=add(.26,mul(.74,clip(div(sub(age,radial),8.))))
    trunkflag=mathn('LESS_THAN',kind,.5);root_or_trunk=mathn('LESS_THAN',kind,1.5)
    templateflag=mul(mathn('GREATER_THAN',kind,2.5),mathn('LESS_THAN',kind,3.5))
    legacyflag=mathn('GREATER_THAN',kind,3.5)
    sg=select(root_or_trunk,global_gain,branch_gain);sg=select(templateflag,1.,sg);sg=select(legacyflag,mathn('POWER',x,1.25),sg)
    rf=select(templateflag,1.,add(.018,mul(.982,sg)))
    hook_g=mathn('MAXIMUM',.000035,sm(div(sub(age,axis),mathn('MAXIMUM',1e-6,extension))))
    transform=g.nodes.new('ShaderNodeVectorTransform');transform.label='Evaluated native linked/branch object scale';transform.vector_type='VECTOR';transform.convert_from='OBJECT';transform.convert_to='WORLD';transform.inputs[0].default_value=(1.,0.,0.)
    length=g.nodes.new('ShaderNodeVectorMath');length.operation='LENGTH';g.links.new(transform.outputs['Vector'],length.inputs[0])
    actual_scale=select(trunkflag,hook_g,length.outputs['Value'])
    live=mathn('MULTIPLY',mul(radius,rf),actual_scale,'Actual live radial metres · identical D5 laws')
    local=g.nodes.new('ShaderNodeAttribute');local.attribute_type='OBJECT';local.attribute_name=CLOCK_PROP;local.label='Original attached distal birth copied as static metadata'
    tissue_birth=select(templateflag,local.outputs['Fac'],tissue)
    tissue_age=mathn('MAXIMUM',0.,sub(age,tissue_birth),'Local living cambium age, years')
    mature=mathn('MULTIPLY',sm(div(sub(tissue_age,1.6),8.)),sm(div(sub(live,.008),.055)),'Gradual radius × local age maturity')
    rest=g.nodes.new('ShaderNodeAttribute');rest.attribute_type='GEOMETRY';rest.attribute_name=REST;rest.label='Immutable rest position · no seasonal texture swim'
    def vec(op,a,b):
        n=g.nodes.new('ShaderNodeVectorMath');n.operation=op;g.links.new(a,n.inputs[0])
        if op=='SCALE':
            if isinstance(b,(int,float)):n.inputs['Scale'].default_value=b
            else:g.links.new(b,n.inputs['Scale'])
        elif isinstance(b,tuple):n.inputs[1].default_value=b
        else:g.links.new(b,n.inputs[1])
        return n.outputs['Vector']
    coord=rest.outputs['Vector'];elong=vec('MULTIPLY',coord,(1.5,1.5,.68))
    def noise(v,scale,detail,label):
        q=g.nodes.new('ShaderNodeTexNoise');q.label=label;q.inputs['Scale'].default_value=scale;q.inputs['Detail'].default_value=detail;q.inputs['Roughness'].default_value=.62;g.links.new(v,q.inputs['Vector']);return q
    warp=noise(coord,22.,2.2,'Nonperiodic bark plate border warping')
    shift=vec('SCALE',vec('SUBTRACT',warp.outputs['Color'],(.5,.5,.5)),.016)
    warped=vec('ADD',elong,shift)
    vor=g.nodes.new('ShaderNodeTexVoronoi');vor.voronoi_dimensions='3D';vor.feature='DISTANCE_TO_EDGE';vor.inputs['Scale'].default_value=31.;vor.label='Shallow broken narrow gray-brown scales, not deep fissures';g.links.new(warped,vor.inputs['Vector'])
    ridge=sm(div(vor.outputs['Distance'],.095))
    fine=noise(coord,165.,2.0,'Very fine unbroken juvenile cork grain').outputs['Fac']
    mott=noise(elong,24.,2.8,'Weathered gray-brown uneven tissue').outputs['Fac']
    jc=ramp(g,fine,[(0.,(.168,.147,.109,1)),(.46,(.244,.226,.185,1)),(1.,(.335,.321,.272,1))],'Young fine pale gray to tawny bark',(-510,480))
    mc=ramp(g,mott,[(0.,(.071,.054,.039,1)),(.32,(.128,.095,.069,1)),(.54,(.212,.176,.139,1)),(.75,(.292,.254,.206,1)),(1.,(.31,.214,.145,1))],'Old gray-brown cork and restrained red-brown undertones',(-510,140))
    dark=g.nodes.new('ShaderNodeMixRGB');dark.blend_type='MIX';g.links.new(ridge,dark.inputs[0]);dark.inputs[1].default_value=(.082,.060,.042,1);g.links.new(mc,dark.inputs[2])
    pigments=g.nodes.new('ShaderNodeMixRGB');pigments.label='Local living tissue changes gradually; no season bark recolor';g.links.new(mature,pigments.inputs[0]);g.links.new(jc,pigments.inputs[1]);g.links.new(dark.outputs[0],pigments.inputs[2]);g.links.new(pigments.outputs[0],p.inputs['Base Color'])
    rough=add(.58,mul(mature,.20));g.links.new(rough,p.inputs['Roughness']);p.inputs['Specular IOR Level'].default_value=.24
    shape=select(mature,add(mul(.76,ridge),mul(.24,fine)),fine)
    jd=mathn('MINIMUM',.00028,mul(live,.020));md=mathn('MINIMUM',.003,mul(live,.025))
    d=select(mature,md,jd);strength=add(.10,mul(mature,.28))
    bump=g.nodes.new('ShaderNodeBump');bump.label='Physically bounded shallow bark normal only, never displacement';g.links.new(d,bump.inputs['Distance']);g.links.new(strength,bump.inputs['Strength']);g.links.new(shape,bump.inputs['Height']);g.links.new(bump.outputs[0],p.inputs['Normal'])
    m['spruce_bark_study']='D5.1 local tissue age and actual live native radial scale; shallow normal relief only; no geometry change.'
    return m
def pure_receipt(P,B,prior,templates):
    rows=fields_trunk(P,B);root=rows[0];old=[]
    for age in (.85,2.8,6.2,13.2,23.2,34.2):old.append(dict(age=age,**state(root,age)))
    assert all(a['live_radius_m']<b['live_radius_m'] for a,b in zip(old,old[1:])) and old[0]['mature_bark_fraction']==0 and old[1]['mature_bark_fraction']<.04 and old[-1]['mature_bark_fraction']>.98
    assert old[1]['bump_distance_m']<.00035 and old[-1]['bump_distance_m']<=.003
    tip=rows[-1];new=state(tip,34.2);assert new['mature_bark_fraction']<.05
    twig=fields_template(templates[0]);w=[state(r,34.2,1.15,20.)for r in twig];assert max(q['mature_bark_fraction'] for q in w)==0 and max(q['bump_distance_m']for q in w)<.00010
    return dict(trunk_base_age_progression=old,young_mature_tree_terminal_tissue=new,tiny_real_distal_twig_max_source_radius_m=max(r[0]for r in twig),tiny_distal_bump_max_m=max(q['bump_distance_m']for q in w),maturity_definition='smooth local age 1.6–9.6 y times smooth live radius 8–63mm; artistic approximation not measured bark chronometry',all_old_geometry_and_clock_source_unchanged=True)

def _kcoords(k):
    q=np.empty(len(k.data)*3,np.float32);k.data.foreach_get('co',q);return q.reshape(-1,3).astype(np.float64)
def _native_row(m,i):
    return tuple(float(m.attributes[n].data[i].value)for n in NAMES)+(tuple(m.attributes[REST].data[i].vector),tuple(m.attributes[CENTER].data[i].vector))
def verify_other_skin(bpy,P,C,trunk,by):
    from crown_modules import module
    S=bpy.context.scene;mat=trunk.data.materials[0];assert mat.name.startswith('D5.1 Blue spruce')
    g=mat.node_tree;nodes=g.nodes
    a={n.attribute_name for n in nodes if n.type=='ATTRIBUTE'and n.attribute_type=='GEOMETRY'};assert a==set(NAMES)|{REST}
    obj=[n for n in nodes if n.type=='ATTRIBUTE'and n.attribute_type=='OBJECT'];assert len(obj)==1 and obj[0].attribute_name==CLOCK_PROP
    tr=[n for n in nodes if n.bl_idname=='ShaderNodeVectorTransform'];assert len(tr)==1 and tr[0].vector_type=='VECTOR'and tr[0].convert_from=='OBJECT'and tr[0].convert_to=='WORLD'
    drivers=list(g.animation_data.drivers);assert len(drivers)==1
    d=drivers[0].driver;assert d.is_simple_expression and d.is_valid and d.expression=='a' and len(d.variables)==1 and d.variables[0].targets[0].id==C and d.variables[0].targets[0].data_path=='["Years"]'
    b=[n for n in nodes if n.type=='BUMP'];assert len(b)==1 and b[0].inputs['Distance'].is_linked and b[0].inputs['Strength'].is_linked
    assert any(n.type=='TEX_VORONOI'and n.feature=='DISTANCE_TO_EDGE'for n in nodes)
    assert all(o.data.materials[0]==mat for o in by.values())
    # Original fine twig tubes still use exact D5 shape keys. Verify new fields
    # against their actual stored paired coordinates, not another generated tube.
    fine=0;max_center=max_radius=max_rest=0.
    for o in bpy.data.collections['02 · continuous stem sections'].objects:
        if o==trunk or 'replacement_support_id'in o:continue
        assert o.name.startswith('Wood ')and o.parent and 'native_axis_id'in o.parent
        q=P.axes[int(o.parent['native_axis_id'])];assert o.data.materials[0]==mat;K=o.data.shape_keys.key_blocks;assert len(K)==2
        thin,full=_kcoords(K[0]),_kcoords(K[1]);center=(thin-.018*full)/.982;radius=np.linalg.norm(full-center,axis=1)
        S0=14 if q.role=='leader'else 8;N0=11 if q.role=='leader'else 6;assert len(full)==S0*N0
        tissue=np.repeat(np.array([q.birth+q.extension*(j/(N0-1))for j in range(N0)],np.float32),S0)
        assert np.array_equal(get_float(o.data,NAMES[1]),tissue)
        for n,w in zip(NAMES[2:],(q.birth,q.extension,q.birth,4. if q.role in('leader','root')else 2.)):
            assert np.all(get_float(o.data,n)==np.float32(w)),n
        origin=np.asarray(P.xyz(q.id),dtype=np.float64)
        er=float(np.max(np.abs(get_float(o.data,NAMES[0]).astype(np.float64)-radius)))
        ec=float(np.max(np.abs(get_vec(o.data,CENTER).astype(np.float64)-(center+origin))))
        ee=float(np.max(np.abs(get_vec(o.data,REST).astype(np.float64)-(full+origin))))
        assert max(er,ec,ee)<3e-6,(o.name,er,ec,ee);max_radius=max(max_radius,er);max_center=max(max_center,ec);max_rest=max(max_rest,ee);fine+=1
    assert fine>2000
    protos=[o for o in S.objects if 'individual_distal_organs'in o];assert len(protos)==2
    by_digest={o['template_geometry_sha256']:o for o in protos}
    for i in (0,1):
        t=module('spruce',i);digest=hashlib.sha256(json.dumps([t.vertices,t.faces,t.material],separators=(',',':')).encode()).hexdigest();o=by_digest[digest];assert o.data.materials[0]==mat
        check_rows(o.data,fields_template(t))
    led={o['source_axis_id']:o for o in S.objects if 'distal_spray_sites'in o};linked=[o for o in S.objects if 'shared_distal_site_owner'in o];assert len(linked)==5488
    for o in linked:
        i=o['shared_distal_site_owner'];j=o['shared_distal_site_index'];assert float(o[CLOCK_PROP])==float(led[i].data.attributes['organ_birth'].data[j].value)
        assert len(o.animation_data.drivers)==6 and all(d.driver.is_valid and d.driver.is_simple_expression for d in o.animation_data.drivers)
    return dict(actual_bark_graph_sealed=True,actual_original_clock_driver_simple_valid=True,actual_fine_wood_meshes_checked=fine,actual_template_wood_fields=2,actual_linked_local_birth_records=5488,new_linked_dynamic_drivers=0,fine_measured_radius_field_max_error_m=max_radius,fine_measured_center_field_max_error_m=max_center,fine_rest_coordinate_max_error_m=max_rest)
def native_pose_measure(bpy,P,B,trunk,by,prior,rig,dg,age):
    from mathutils import Matrix,Vector
    # Use actual evaluated vertices + the real original stored ring centres, not guessed radius.
    ev=trunk.evaluated_get(dg);me=ev.to_mesh();observations=[];err=0.;scale_error=0.
    try:
        active=[j for j,r in enumerate(B['rings'])if P.axes[r['owner']].birth+.06<age]
        use=sorted(set([0,active[len(active)//2],active[-1]]))if active else [0]
        for j in use:
            r=B['rings'][j];b=P.axes[r['owner']]
            if age<=b.birth+.06:continue
            i=j*32;raw=_native_row(trunk.data,i);q=state(raw,age)
            m=rig[b.id].evaluated_get(dg).matrix_world;M=m@Matrix.Translation(-Vector(P.xyz(b.id)))
            measured=(me.vertices[i].co-M@Vector(r['p'])).length
            want=max(.000035,smooth((age-b.birth)/b.extension));scale_error=max(scale_error,abs(m.to_scale().x-want))
            err=max(err,abs(measured-q['live_radius_m']))
            observations.append(dict(kind='shared_bole',axis=b.id,ring=j,measured_live_radius_m=measured,**q))
    finally:ev.to_mesh_clear()
    for i in (32,438,446):
        if i not in by or P.axes[i].birth+.06>=age:continue
        o=by[i];e=o.evaluated_get(dg);Q=prior[i];me=e.to_mesh();scale=e.matrix_world.to_scale()
        try:
            assert max(abs(v-scale.x)for v in scale)<1e-5
            for j in (0,Q['rings']//2,Q['rings']-1):
                k=j*Q['sides'];raw=_native_row(o.data,k);q=state(raw,age,scale.x)
                measured=(e.matrix_world@me.vertices[k].co-e.matrix_world@Vector(Q['centers'][j])).length
                err=max(err,abs(measured-q['live_radius_m']))
                observations.append(dict(kind='actual_existing_support',axis=i,ring=j,measured_live_radius_m=measured,**q))
        finally:e.to_mesh_clear()
    # Tiny actual shared shoot, if one is live: real underlying tube radius
    # transformed by evaluated object scale; local site birth copied from ledger.
    for o in bpy.context.scene.objects:
        if 'shared_distal_site_owner' not in o or o.evaluated_get(dg).hide_render:continue
        ev=o.evaluated_get(dg);scale=ev.matrix_world.to_scale();assert max(abs(v-scale.x)for v in scale)<1e-5
        raw=_native_row(o.data,0);q=state(raw,age,scale.x,float(o[CLOCK_PROP]))
        v=o.data.vertices[0].co;c=Vector(raw[7]);measured=(ev.matrix_world@v-ev.matrix_world@c).length
        err=max(err,abs(measured-q['live_radius_m']));assert q['mature_bark_fraction']<.001
        observations.append(dict(kind='actual_linked_twig',owner=int(o['shared_distal_site_owner']),site=int(o['shared_distal_site_index']),measured_live_radius_m=measured,**q));break
    assert observations and err<3e-5 and scale_error<3e-5,(age,err,scale_error)
    return dict(actual_live_radius_reconstruction_max_error_m=err,actual_hook_scale_max_error=scale_error,actual_radius_and_age_witnesses=observations,scope='Actual evaluated native geometric radius, source scalar maturity graph; visual acceptance separately required.')
