"""Native D11 true upper leader needle sites following the actual living
continuous bole under Hook growth/wind. Conditional exact D10 accepted
parent; preserve original 8 point meshes as source, original group and all
other original source. Separate new master; native root-only execution.
"""
import sys,json,hashlib,math,collections
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;BASE=HERE.parent;sys.path.insert(0,str(BASE/'spruce-d10-canonical-stock-v1'))
import spruce_d10_native_interwhorl as D10
assert Path(D10.__file__).resolve()==BASE/'spruce-d10-canonical-stock-v1/spruce_d10_native_interwhorl.py'
D=D10.D;V=D10.V;P=D10.P;SROOT=BASE/'colorado-blue-spruce';CACHE=SROOT/'d11-mature-leader-physical-expectations-v1';PURE='8a33da221032d6b41a0f59517a527ccc52a83046f20b5ef880a45183c3b14831';ROWS='accc5c425c483faf3bd1d6575e02917cc8e3937e91a115318154d7e811b548ee';ROOT=SROOT/'native-author-guarded-d11-mature-leader-after-d10-canonical-v1';MASTER=ROOT/'Colorado-Blue-Spruce-Native-D11.blend';AUTH=ROOT/'author-proof.json';TEXT='D11 · actual mature leader needle surface seats';GROUP='D11 live existing cambium needle points';PROTO='D11 exact four-angled needle and local ageing';MAT='D11 living glaucous needle to old inner bronze';ID='D11 native source needle identity';SEN='D11 local needle senescence';AXES=list(range(24,32));NAMES=tuple(f'Native organs on {a:04d}'for a in AXES)
def H(a):return hashlib.sha256(a).hexdigest()
def js(a):return json.dumps(a,sort_keys=True,separators=(',',':')).encode()
def f32(a):return np.asarray(a,dtype='<f4').tobytes()
def disk(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,h):assert disk(p)==h;return json.loads(Path(p).read_bytes())
def attr_hash(m,name,kind):
    a=m.attributes[name];n=3 if kind=='FLOAT_VECTOR'else 1;d=np.empty(len(a.data)*n,dtype='i4'if kind=='INT'else'f4');a.data.foreach_get('vector'if n==3 else'value',d);return H(d.astype('<i4'if kind=='INT'else'<f4').tobytes())
def coords(m):return f32([tuple(v.co)for v in m.vertices])
def setup(bpy,cp,mp,ap,new):
    accepted=read(CACHE/'d10-canonical-accepted-inputs.json',cp);assert accepted['actual_D10_mature_geometry_and_earlier_source_retained']and accepted['source_D11_pure_sha256']==PURE
    oldp=accepted['source_D10_native_sha256'];olda=accepted['source_D10_author_sha256'];assert disk(D10.MASTER)==oldp and disk(D10.AUTH)==olda;prior=read(D10.AUTH,olda)
    bp=D10.ROOT/'baseline-raw/proof.json';assert disk(bp)==prior['actual_independent_full_raw_D9_baseline_sha256']==accepted['actual_exact_D10_independent_original_raw_baseline_sha256']=='fb997766209479bddab3c33424a757bd60d0cb52e886ffff4aab33247c9eb5ff';assert json.loads(bp.read_bytes())['actual_exact_full_raw_D9_ledger_with_roster']==prior['actual_original_D9_full_normalized_scene']
    D10.bind_material_diagnostic('f3378429df37124cc13662e6a135c1c2ce9dc81671ea96b825db1e81a28aa541',oldp,olda)
    for r in accepted['actual_exact_D10_independent_scope_receipts']:
        q=read(D10.VERIFY_ROOT/r['scope']/'proof.json',r['sha256']);assert q['complete']and q['native_sha256']==oldp and q['author_sha256']==olda and q['actual_material_canonical_diagnostic_sha256']==accepted['actual_exact_D10_material_canonical_diagnostic_sha256']=='f3378429df37124cc13662e6a135c1c2ce9dc81671ea96b825db1e81a28aa541'
        if r['scope']=='verify-source':assert q['actual_all_old_D9_source_normalized_exact'] and q['actual_all_new_native_twig_meshes_and_driver_source_exact'] and q['actual_old_source_roster_and_full_parent_clock_exact']
    assert prior['actual_orig_D9_roots_2379_needle_sites_3110_axes_5488_adult_sprays_remain_exact']
    q=read(CACHE/'source-proof.json',PURE);rows=read(CACHE/'upper-leader-physical-needle-rows.json',ROWS);assert len(rows)==1298 and q['actual_all_original_438_direct_upper_leader_biological_sites_preserved']
    by={k:[a for a in rows if a['axis']==k]for k in AXES};old={r['axis']:r for r in q['actual_native_original_upper_rows_and_new_physical_spacing']};assert sum(len([a for a in r if a['original_site_index']is not None])for r in by.values())==438
    x=D10.source(bpy,True);D10.verify_taper(x,prior['actual_new_taper_keys']);D10.verify_twigs(bpy,x,prior)
    K=x['trunk'].data.shape_keys;assert H(f32([tuple(v.co)for v in K.key_blocks['Mature radial cambium'].data]))==q['source_actual_D9_mature_bole_key_sha256'];assert x['S'].frame_current==43
    assert V.timing_ledger(bpy)==prior['actual_exact_original_timing']
    if new:
        assert Path(bpy.data.filepath)==MASTER and disk(MASTER)==mp;ar=read(AUTH,ap);assert ar['native_sha256']==mp and ar['native_bytes']==MASTER.stat().st_size and ar['source_D10_native_sha256']==oldp and ar['source_D10_acceptance_pin']==cp
        embed=json.loads(bpy.data.texts[TEXT].as_string());assert embed['actual_author_ledger_sha256']==H(js({k:v for k,v in ar.items()if k not in ('native_sha256','native_bytes')}))
    else:assert Path(bpy.data.filepath)==D10.MASTER and mp==oldp and ap==olda;ar=None
    return dict(x=x,prior=prior,q=q,rows=by,old=old,cp=cp,oldp=oldp,olda=olda,ar=ar)

def old_carrier(m,axis,proof):
    assert len(m.vertices)==proof['old_actual_site_count']and len(m.edges)==len(m.polygons)==0
    expected={'position':proof['exact_original_direct_source_position_sha256'],'organ_rotation':proof['exact_original_direct_rotation_sha256'],'organ_birth':proof['exact_original_direct_birth_sha256'],'organ_retire':proof['exact_original_direct_retire_sha256'],'organ_length':proof['exact_original_direct_length_sha256']}
    assert H(coords(m))==expected['position'] and attr_hash(m,'organ_rotation','FLOAT_VECTOR')==expected['organ_rotation']
    for n in ('organ_birth','organ_retire','organ_length'):assert attr_hash(m,n,'FLOAT')==expected[n]
    return D.inherited_mesh_hash(m)
def new_mesh(bpy,x,axis,rows,oldmesh):
    # The new raw point position is lineage-only; actual evaluated position
    # is sampled from the true stored 3 source vertex IDs via native GN. Use
    # existing raw original points for the 438 old IDs and a finite actual
    # native source-rest mount for each new physical station.
    orig=[r for r in rows if r['original_site_index']is not None];assert [r['original_site_index']for r in orig]==list(range(len(orig)));assert rows[:len(orig)]==orig
    # New points' raw source coordinates use the neighbouring existing local
    # stations' center line; exact evaluated surface is the barycentric field.
    oldpos=np.asarray([tuple(v.co)for v in oldmesh.vertices],'f8');ts=np.asarray([r['actual_source_axis_fraction']for r in orig]);positions=[]
    for r in rows:
        i=r['original_site_index'];t=r['actual_source_axis_fraction']
        if i is not None:p=oldpos[i];assert f32(p)==f32(r['actual_original_native_source_position_local_m'])
        else:p=np.asarray([np.interp(t,ts,oldpos[:,j])for j in range(3)])
        positions.append(p.tolist())
    m=bpy.data.meshes.new('D11 living upper leader stations %02d'%axis);m.from_pydata(positions,[],[]);m.update();assert len(m.vertices)==len(rows)
    for n,k,kind in [('organ_birth','actual_original_birth_year','FLOAT'),('organ_retire','actual_local_new_multiyear_retirement_year','FLOAT'),('organ_length','actual_species_needle_length_m','FLOAT'),('tone_seed','actual_tone','FLOAT'),('organ_rotation','actual_needle_rotation_euler','FLOAT_VECTOR'),('D11 peg offset','actual_needle_base_short_peg_offset_m','FLOAT_VECTOR')]:V.attrs(m,n,[r[k]for r in rows],kind)
    for j in range(3):
        V.attrs(m,'D11 wood i%d'%j,[r['actual_source_native_trunk_triangle_indices'][j]for r in rows],'INT');V.attrs(m,'D11 weight%d'%j,[r['actual_source_triangle_barycentric'][j]for r in rows],'FLOAT')
    V.attrs(m,ID,list(range(len(rows))),'INT');m['D11 exact original stations']=len(orig);m['D11 actual living source stations']=len(rows);return m

def node_socket(n,name,output=False):
    q=[p for p in (n.outputs if output else n.inputs)if p.name==name and p.enabled and not getattr(p,'is_unavailable',False)];assert len(q)==1,(n.name,name);return q[0]
def install_group(bpy,oldg,trunk,proto):
    assert bpy.data.node_groups.get(GROUP)is None;g=oldg.copy();g.name=GROUP;assert g.name==GROUP
    # Same original geometry, clock and palette graph source. Redirect only
    # its old point geometry path before crown-tint and instance node. Truly
    # empty dead/unborn sites before source sampling avoids zero-scale parent
    # field evaluation, without disabling source rig or original clocks.
    I=next(n for n in g.nodes if n.bl_idname=='NodeGroupInput');T=next(n for n in g.nodes if n.bl_idname=='GeometryNodeStoreNamedAttribute'and n.inputs['Name'].default_value=='crown_tone');J=next(n for n in g.nodes if n.bl_idname=='GeometryNodeInstanceOnPoints');dst=T.inputs['Geometry'];assert len(dst.links)==1 and dst.links[0].from_node==I;origin=dst.links[0].from_socket
    info=next(n for n in g.nodes if n.bl_idname=='GeometryNodeObjectInfo');assert info.transform_space=='ORIGINAL';info.inputs['Object'].default_value=proto
    n=g.nodes.new;L=g.links.new;g.links.remove(dst.links[0]);dead=n('FunctionNodeBooleanMath');dead.operation='NOT';assert len(J.inputs['Selection'].links)==1;L(J.inputs['Selection'].links[0].from_socket,dead.inputs[0]);delete=n('GeometryNodeDeleteGeometry');delete.domain='POINT';L(origin,delete.inputs['Geometry']);L(dead.outputs[0],delete.inputs['Selection'])
    OB=n('GeometryNodeObjectInfo');OB.label='Exact evaluated same original Hook cambium';OB.transform_space='RELATIVE';OB.inputs['Object'].default_value=trunk;OB.inputs['As Instance'].default_value=False;points=n('GeometryNodeInputPosition').outputs['Position']
    def attr(name,typ):q=n('GeometryNodeInputNamedAttribute');q.data_type=typ;q.inputs['Name'].default_value=name;return q.outputs['Attribute']
    def sample(i):
        q=n('GeometryNodeSampleIndex');q.data_type='FLOAT_VECTOR';q.domain='POINT';q.clamp=False;L(OB.outputs['Geometry'],q.inputs['Geometry']);L(points,node_socket(q,'Value'));L(attr('D11 wood i%d'%i,'INT'),q.inputs['Index']);return node_socket(q,'Value',True)
    def scale(p,w):q=n('ShaderNodeVectorMath');q.operation='SCALE';L(p,q.inputs[0]);L(w,q.inputs['Scale']);return q.outputs['Vector']
    def add(a,b):q=n('ShaderNodeVectorMath');q.operation='ADD';L(a,q.inputs[0]);L(b,q.inputs[1]);return q.outputs['Vector']
    terms=[scale(sample(i),attr('D11 weight%d'%i,'FLOAT'))for i in range(3)];seat=add(add(terms[0],terms[1]),terms[2]);seat=add(seat,attr('D11 peg offset','FLOAT_VECTOR'));place=n('GeometryNodeSetPosition');place.label='Same living native source triangle + tiny real peg';L(delete.outputs['Geometry'],place.inputs['Geometry']);L(seat,place.inputs['Position'])
    retire=attr('organ_retire','FLOAT');start=n('ShaderNodeMath');start.operation='SUBTRACT';L(retire,start.inputs[0]);start.inputs[1].default_value=.55;fade=n('ShaderNodeMapRange');fade.clamp=True;fade.interpolation_type='SMOOTHERSTEP';L(I.outputs['Age'],fade.inputs['Value']);L(start.outputs[0],fade.inputs['From Min']);L(retire,fade.inputs['From Max']);fade.inputs['To Min'].default_value=0.;fade.inputs['To Max'].default_value=1.
    shade=n('GeometryNodeStoreNamedAttribute');shade.data_type='FLOAT';shade.domain='POINT';shade.inputs['Name'].default_value=SEN;L(place.outputs['Geometry'],shade.inputs['Geometry']);L(fade.outputs['Result'],shade.inputs['Value']);L(shade.outputs['Geometry'],T.inputs['Geometry']);return g

def new_proto(bpy,old):
    assert len(old.data.vertices)==24 and len(old.data.polygons)==22 and len(old.data.materials)==1 and len(old.users_collection)==1 and bpy.data.objects.get(PROTO)is None and bpy.data.materials.get(MAT)is None
    p=old.copy();p.name=PROTO;p.data=old.data.copy();p.data.name='D11 same exact single needle mesh';old.users_collection[0].objects.link(p);p.hide_render=True;p.hide_set(True)
    mat=old.data.materials[0].copy();mat.name=MAT;p.data.materials[0]=mat;g=mat.node_tree;b=next(n for n in g.nodes if n.type=='BSDF_PRINCIPLED');s=b.inputs['Base Color'];assert len(s.links)==1;old_color=s.links[0].from_socket;g.links.remove(s.links[0]);attr=g.nodes.new('ShaderNodeAttribute');attr.attribute_name=SEN;mix=g.nodes.new('ShaderNodeMixRGB');mix.blend_type='MIX';g.links.new(attr.outputs['Fac'],mix.inputs[0]);g.links.new(old_color,mix.inputs[1]);mix.inputs[2].default_value=(.191,.118,.046,1);g.links.new(mix.outputs[0],s)
    assert coords(p.data)==coords(old.data)and [tuple(x.vertices)for x in p.data.polygons]==[tuple(x.vertices)for x in old.data.polygons];return p

def normalized_old_source(bpy,c,records,proto):
    # Actual original data and group retained verbatim in the new native.
    # For strict exact old D10 original source hash compare, temporarily
    # restore only the 8 declared pointer bindings and unlink the one *new*
    # material prototype, then restore native new actual source unchanged.
    x=c['x'];oldusers=list(proto.users_collection);assert len(oldusers)==1;restore=[]
    try:
        for row in records:
            o=bpy.data.objects[row['object']];g=o.modifiers[0];restore.append((o,o.data,g,g.node_group));o.data=bpy.data.meshes[row['old_mesh']];g.node_group=bpy.data.node_groups[row['old_group']]
        oldusers[0].objects.unlink(proto);bpy.context.view_layer.update();q=D10.normalized_scene(bpy,x);assert q==c['prior']['actual_original_D9_full_normalized_scene'];assert D10.verify_twigs(bpy,x,c['prior']);D10.verify_taper(x,c['prior']['actual_new_taper_keys']);assert V.timing_ledger(bpy)==c['prior']['actual_exact_original_timing']
    finally:
        if proto.name not in oldusers[0].objects:oldusers[0].objects.link(proto)
        for o,d,g,n in restore:o.data=d;g.node_group=n
        bpy.context.view_layer.update()
    return q

def compare_new(bpy,c,records,proto,g):
    assert len(records)==8 and tuple(a['object']for a in records)==NAMES;assert D10.group_signature(g)==records[0]['new_group_sha256'];ob=[n for n in g.nodes if n.bl_idname=='GeometryNodeObjectInfo'];assert len(ob)==2 and sum(n.inputs['Object'].default_value==c['x']['trunk']and n.transform_space=='RELATIVE'for n in ob)==1 and sum(n.inputs['Object'].default_value==proto and n.transform_space=='ORIGINAL'for n in ob)==1
    assert len([n for n in g.nodes if n.bl_idname=='GeometryNodeSampleIndex'])==3 and len([n for n in g.nodes if n.bl_idname=='GeometryNodeDeleteGeometry'])==1
    for axis,r in zip(AXES,records):
        o=bpy.data.objects[r['object']];old=bpy.data.meshes[r['old_mesh']];assert old.use_fake_user and old_carrier(old,axis,c['old'][axis])==r['old_mesh_exact_sha256'];m=o.data;assert m.name==r['new_mesh']and D.inherited_mesh_hash(m)==r['new_mesh_exact_sha256']and o.parent.name==r['exact_original_parent']and len(o.modifiers)==1 and o.modifiers[0].node_group==g and json.loads(js(D.anim(o)))==r['exact_original_native_object_drivers']
        rows=c['rows'][axis];assert len(m.vertices)==len(rows)and m['D11 exact original stations']==c['old'][axis]['old_actual_site_count']
        for n,k,ty in [('organ_birth','actual_original_birth_year','FLOAT'),('organ_retire','actual_local_new_multiyear_retirement_year','FLOAT'),('organ_length','actual_species_needle_length_m','FLOAT'),('tone_seed','actual_tone','FLOAT'),('organ_rotation','actual_needle_rotation_euler','FLOAT_VECTOR'),('D11 peg offset','actual_needle_base_short_peg_offset_m','FLOAT_VECTOR')]:assert attr_hash(m,n,ty)==H(f32([p[k]for p in rows]))
        for j in range(3):assert attr_hash(m,'D11 wood i%d'%j,'INT')==H(np.asarray([p['actual_source_native_trunk_triangle_indices'][j]for p in rows],dtype='<i4').tobytes())and attr_hash(m,'D11 weight%d'%j,'FLOAT')==H(f32([p['actual_source_triangle_barycentric'][j]for p in rows]))
    return True

def author(bpy,c):
    x=c['x'];S=x['S'];assert not MASTER.exists()and not AUTH.exists()and bpy.data.texts.get(TEXT)is None;assert disk(D10.MASTER)==c['oldp'] and disk(D10.AUTH)==c['olda'];print('D11 actual immutable D10 pre-author all-source proof independently bound, now modify only eight carrier meshes',flush=True);o=[bpy.data.objects[n]for n in NAMES];oldg=o[0].modifiers[0].node_group;assert all(len(q.modifiers)==1 and q.modifiers[0].node_group==oldg for q in o);op=next(n.inputs['Object'].default_value for n in oldg.nodes if n.bl_idname=='GeometryNodeObjectInfo');proto=new_proto(bpy,op);g=install_group(bpy,oldg,x['trunk'],proto);records=[]
    for axis,b in zip(AXES,o):
        m=b.data;oldhash=old_carrier(m,axis,c['old'][axis]);m.use_fake_user=True;d0=json.loads(js(D.anim(b)));p=b.parent.name;new=new_mesh(bpy,x,axis,c['rows'][axis],m);b.data=new;b.modifiers[0].node_group=g;assert json.loads(js(D.anim(b)))==d0 and b.parent.name==p
        records.append(dict(object=b.name,old_mesh=m.name,old_mesh_exact_sha256=oldhash,old_group=oldg.name,new_mesh=new.name,new_mesh_exact_sha256=D.inherited_mesh_hash(new),new_group_sha256=D10.group_signature(g),exact_original_parent=p,exact_original_native_object_drivers=d0))
    S.frame_set(43);bpy.context.view_layer.update();assert compare_new(bpy,c,records,proto,g);print('D11 actual 8 carrier author complete, exhaustive normalized full old-source digest',flush=True);old=normalized_old_source(bpy,c,records,proto);assert compare_new(bpy,c,records,proto,g)
    z=dict(scope='D11 actual native 8 existing upper annual leader carriers re-seated on true current cambium under native wind, same original 438 source identities +860 new actual same-year needles. Entire earlier D10 source and all other5488 adult sprays remain exact. No linked lifetime or final visual acceptance claim.',source_D10_native_sha256=c['oldp'],source_D10_author_sha256=c['olda'],source_D10_acceptance_pin=c['cp'],source_D11_pure_sha256=PURE,actual_original_full_D10_normalized_source_exact=old,actual_8_new_point_source_carriers=records,actual_new_geometry_group=g.name,actual_new_needle_prototype=proto.name,actual_unchanged_original_single_needle_prototype_mesh=op.data.name,actual_new_needle_geometry_and_material_exact_sha256=D.inherited_mesh_hash(proto.data),actual_new_native_needle_material_graph=D10.material_signature(proto.data.materials[0]),actual_exact_original_D10_timing=V.timing_ledger(bpy),actual_native_source_1298_real_physical_stations=True,actual_artistic_acceptance=False)
    assert not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False);bpy.data.texts.new(TEXT).write(json.dumps(dict(source_D10_native_sha256=c['oldp'],source_D11_pure_sha256=PURE,actual_author_ledger_sha256=H(js(z))),sort_keys=True));bpy.context.preferences.filepaths.save_version=0;assert bpy.ops.wm.save_as_mainfile(filepath=str(MASTER),compress=True,check_existing=False)=={'FINISHED'};z.update(native_sha256=disk(MASTER),native_bytes=MASTER.stat().st_size)
    with AUTH.open('x')as f:json.dump(z,f,sort_keys=True,indent=2);f.write('\n')

def prove_pose(bpy,c,a,f):
    x=c['x'];S=x['S'];S.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();clock=x['C'].evaluated_get(dg);age=float(clock['Years']);day=float(clock['Day']);w,F=D10.world_trunk(bpy,x);tree=BVHTree.FromPolygons(w.tolist(),F,all_triangles=False,epsilon=0.);g=bpy.data.node_groups[a['actual_new_geometry_group']];before=D10.group_signature(g);gg=g.copy();gg.name='D11 transient actual individual needle proof';out=next(n for n in gg.nodes if n.type=='GROUP_OUTPUT');s=out.inputs['Geometry'];orig=s.links[0].from_socket;gg.links.remove(s.links[0]);real=gg.nodes.new('GeometryNodeRealizeInstances');gg.links.new(orig,real.inputs['Geometry']);gg.links.new(real.outputs['Geometry'],s);records=[];total=0;maxerror=0.
    try:
        for axis,r in zip(AXES,a['actual_8_new_point_source_carriers']):
            o=bpy.data.objects[r['object']];mod=o.modifiers[0];assert mod.node_group==g;mod.node_group=gg
        bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
        for axis,r in zip(AXES,a['actual_8_new_point_source_carriers']):
            rows=c['rows'][axis];o=bpy.data.objects[r['object']];ev=o.evaluated_get(dg);m=ev.to_mesh(preserve_all_data_layers=True,depsgraph=dg);ids=[i for i,q in enumerate(rows)if float(np.float32(q['actual_original_birth_year']))<age<float(np.float32(q['actual_local_new_multiyear_retirement_year']))]
            try:
                assert len(m.vertices)==24*len(ids)and len(m.polygons)==22*len(ids),(axis,f,len(m.vertices),len(ids))
                if not ids:continue
                tag=m.attributes[ID];assert len(tag.data)==len(m.vertices);by=collections.defaultdict(list)
                for v,t in zip(m.vertices,tag.data):by[t.value].append(ev.matrix_world@v.co)
                assert set(by)==set(ids);er=0.;nearmax=0.;inside=0;lengthmax=0.
                for i,verts in by.items():
                    assert len(verts)==24;q=rows[i];tri=q['actual_source_native_trunk_triangle_indices'];b=np.asarray(q['actual_source_triangle_barycentric'],'f4');target=Vector(np.sum(w[tri]*b[:,None],axis=0));offset=ev.matrix_world.to_3x3()@Vector(q['actual_needle_base_short_peg_offset_m']);root=sum(verts[:4],Vector((0,0,0)))/4;tip=sum(verts[-4:],Vector((0,0,0)))/4;err=(root-target-offset).length;er=max(er,err);length=(tip-root).length;lengthmax=max(lengthmax,length);assert err<8e-6 and length<.031,(axis,f,i,err,length);p,n,_,dist=tree.find_nearest(root);assert p is not None and dist<.0012;nearmax=max(nearmax,dist);inside+=int((root-p).dot(n)<0.)
                total+=len(ids);maxerror=max(maxerror,er);records.append(dict(axis=axis,actual_native_needles=len(ids),actual_max_true_sampled_surface_peg_error_m=er,actual_max_native_nearest_bole_distance_m=nearmax,actual_native_inside_bole_peg_count=inside,actual_max_native_needle_length_m=lengthmax))
            finally:ev.to_mesh_clear()
    finally:
        for r in a['actual_8_new_point_source_carriers']:bpy.data.objects[r['object']].modifiers[0].node_group=g
        bpy.data.node_groups.remove(gg);bpy.context.view_layer.update()
    assert D10.group_signature(g)==before
    if age<23.2:assert total==0
    if age>34.19:assert total==964
    return dict(frame=f,age_years=age,local_day=day,actual_native_needle_individual_geometry_count=total,actual_native_real_surface_seat_max_error_m=maxerror,actual_native_source_ray_diagnostic_rows=records)

def verify(bpy,c,mode,out):
    a=c['ar'];x=c['x'];g=bpy.data.node_groups[a['actual_new_geometry_group']];p=bpy.data.objects[a['actual_new_needle_prototype']];assert D.inherited_mesh_hash(p.data)==a['actual_new_needle_geometry_and_material_exact_sha256']and D10.material_exact(p.data.materials[0],a['actual_new_native_needle_material_graph']);records=a['actual_8_new_point_source_carriers'];assert compare_new(bpy,c,records,p,g)
    if mode=='verify-source':q=normalized_old_source(bpy,c,records,p);assert q==a['actual_original_full_D10_normalized_source_exact'];z=dict(actual_original_full_D10_normalized_source_and_all_native_timing_exact=True,actual_new_8_physical_native_carriers_and_material_exact=True)
    else:
        r=ROOT/'verify-source/proof.json';v=json.loads(r.read_bytes());assert v['complete']and v['native_sha256']==a['native_sha256'] and v['actual_original_full_D10_normalized_source_and_all_native_timing_exact'];z=dict(actual_native_true_needle_surface_pose=prove_pose(bpy,c,a,int(mode.split('-')[-1])))
    x['S'].frame_set(43);bpy.context.view_layer.update();assert V.timing_ledger(bpy)==a['actual_exact_original_D10_timing']and not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False)
    z.update(mode=mode,complete=True,native_sha256=a['native_sha256'],source_author_sha256=disk(AUTH),source_D10_native_sha256=c['oldp'],source_D10_acceptance_pin=c['cp'])
    with out.open('x')as f:json.dump(z,f,sort_keys=True,indent=2);f.write('\n')
if __name__=='__main__':
    import bpy
    print('D11 exact native opened, complete accepted D10 pins and source authority',flush=True)
    mode,cp,mp,ap,out=sys.argv[sys.argv.index('--')+1:];out=Path(out);assert not out.exists()and mode in ('author','verify-source','pose-043','pose-241','pose-423','pose-593');c=setup(bpy,cp,mp,ap,mode!='author')
    if mode=='author':assert out==AUTH;author(bpy,c)
    else:verify(bpy,c,mode,out)
