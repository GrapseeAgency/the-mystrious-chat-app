"""D9 actual native juvenile anatomy continuation. Root-only author/reopen.
Old D8 exact editable never overwritten; preserve every original organ,
root socket, tree clock, camera and later branch, original geometry and
shape keys. Only new root curve keys and 60 direct needle orientation
copies are allowed. No render or art acceptance in this program.
"""
import sys,json,hashlib,math,collections
from pathlib import Path
import numpy as np
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;BASE=HERE.parent
# Blender --python does not put this source folder on sys.path. The
# exact reviewed sibling modules must resolve to their pinned files.
sys.path.insert(0,str(HERE))
import spruce_d9_native_needle_direction_strict as N,spruce_d9_root_continuity as R
assert Path(N.__file__).resolve()==HERE/'spruce_d9_native_needle_direction_strict.py' and Path(R.__file__).resolve()==HERE/'spruce_d9_root_continuity.py'
V=N.V;D8=V.D8;D=N.P9
assert Path(D.__file__).resolve()==HERE/'spruce_d9_needle_direction.py' and Path(V.__file__).resolve()==BASE/'spruce-d8-juvenile-anatomy-v1/spruce_d8_verify_text_fixed.py'
assert Path(D8.__file__).resolve()==BASE/'spruce-d8-juvenile-anatomy-v1/spruce_d8_geometry.py' and Path(R.R7.__file__).resolve()==BASE/'spruce-d7-root-continuity-v1/d7_root_source.py'
SROOT=BASE/'colorado-blue-spruce'
ROOTPROOF=SROOT/'d9-root-curve-expectations-source-proof.json'
NEEDLEPROOF=SROOT/'d9-direct-needle-expectations-source-proof.json'
ROOTCACHE=SROOT/'d9-root-curve-expectations/root-curve-additive.f32'
ROOTSHA='f8ddfa94b1cacbb59855c3423eb57202b5b00bbf02dc68981ecfa9f4062af692'
ROOTDATA='49afa5a665010602adfb25b0b0c8001264e478d2351565b0074db6312681a1ef'
OLDMASTER=SROOT/'native-author-guarded-d8/Colorado-Blue-Spruce-Native-D8.blend'
OLDPROOF=SROOT/'native-author-guarded-d8/author-proof.json'
OLDBASE=SROOT/'native-reopen-guarded-d8-import-fixed/native-reopen-base.json'
RAY=SROOT/'native-d8-f43-root-ray-diagnostic/ray-proof.json'
ROOT=SROOT/'native-author-guarded-d9-import-anchored';MASTER=ROOT/'Colorado-Blue-Spruce-Native-D9.blend';AUTH=ROOT/'author-proof.json'
TEXT='D9 · rooted juvenile and natural needles'
def H(x):return hashlib.sha256(x).hexdigest()
def js(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def file(p):return R.disk(p)
def f32(x):return np.asarray(x,dtype='<f4').tobytes()
def input_authority():
    assert file(OLDMASTER)==D.D8 and file(OLDPROOF)==D.AUTHOR and file(OLDBASE)==D.BASE and file(RAY)==R.ROOT_RAY
    assert file(ROOTPROOF)==ROOTSHA and file(ROOTCACHE)==ROOTDATA and file(NEEDLEPROOF)==N.PURE
    q=json.loads(ROOTPROOF.read_bytes());blob=ROOTCACHE.read_bytes();assert len(blob)==q['local_cache']['bytes']==306432 and H(blob)==q['local_cache']['sha256']==ROOTDATA
    assert q['source_D8_exact_master_sha256']==D.D8 and q['source_D8_actual_root_ray_sha256']==R.ROOT_RAY and q['source_D9_exact_direction_pure_sha256']==N.PURE
    old=json.loads(OLDPROOF.read_bytes());base=json.loads(OLDBASE.read_bytes());ray=json.loads(RAY.read_bytes())
    pure,oldblob,rows=V.sources(SROOT/'d8-native-expectations');expected=V.source_key_records(pure,oldblob)
    records={x['native_object']:x for x in q['source_new_root_shape_keys']};assert {x['root_axis']for x in records.values()}==set(range(32,39))and len(records)==7 and set(records)<=set(expected)
    rows=[]
    for name,x in records.items():
        assert x['source_original_D8_key_sha256']==[k['sha256']for k in expected[name]['keys']]
        assert x['original_basis_sha256']==expected[name]['original_basis_sha256'] and x['original_first_ring_exact']
        for j,row in enumerate(x['new_key_records']):
            assert row['index']==j and row['age']==D8.AGES[j] and row['driver_expression']==D8.expr(j) and row['bytes']==x['rings']*x['sides']*12
            raw=blob[row['offset_bytes']:row['offset_bytes']+row['bytes']];assert H(raw)==row['sha256'];rows.append((row['offset_bytes'],row['bytes']))
    a=0
    for p,n in sorted(rows):assert p==a;a+=n
    assert a==len(blob)
    return dict(pure=q,blob=blob,old=old,oldbase=base,ray=ray,oldpure=pure,oldkeys=oldblob,oldexpected=expected,records=records)
def driver_row(fc):
    d=fc.driver
    return [fc.data_path,int(fc.array_index),bool(fc.mute),d.type,d.expression,[(v.name,v.type,[(t.id.name_full if t.id else None,t.data_path,t.bone_target,t.transform_type,t.transform_space,t.rotation_mode)for t in v.targets])for v in d.variables]]
def anim(id,exclude=()):
    a=getattr(id,'animation_data',None)
    if not a:return None
    d=[driver_row(fc)for fc in a.drivers if fc.data_path not in exclude]
    ac=a.action
    curves=None if ac is None else [ac.name,[(f.data_path,int(f.array_index),str(f.extrapolation),[(list(k.co),list(k.handle_left),list(k.handle_right),k.interpolation,k.handle_left_type,k.handle_right_type)for k in f.keyframe_points])for f in ac.fcurves]]
    return [d,curves]
def scalar(v):
    if v is None or isinstance(v,(str,int,float,bool)):return v
    if hasattr(v,'bl_rna')and hasattr(v,'name_full'):return [v.bl_rna.identifier,v.name_full]
    if hasattr(v,'to_list'):return v.to_list()
    if hasattr(v,'keys'):return {str(k):scalar(v[k])for k in v.keys()}
    if hasattr(v,'__iter__'):return [scalar(x)for x in v]
    return str(type(v))
def hash_array(h,items,field,dtype='f4',width=1):
    if not len(items):return # exact zero rows; there are no native bytes to read
    a=np.empty(len(items)*width,dtype=dtype);items.foreach_get(field,a);h.update(a.tobytes())
def inherited_mesh_hash(mesh,omit_new=False):
    h=hashlib.sha256();h.update(js([mesh.name,len(mesh.vertices),len(mesh.edges),len(mesh.polygons),len(mesh.loops),[m.name_full if m else None for m in mesh.materials]]))
    hash_array(h,mesh.vertices,'co','f4',3);hash_array(h,mesh.edges,'vertices','i4',2);hash_array(h,mesh.loops,'vertex_index','i4')
    for field in ('loop_start','loop_total','material_index'):hash_array(h,mesh.polygons,field,'i4')
    hash_array(h,mesh.polygons,'use_smooth','?')
    # Original actual source Hook memberships and weights, not solely topology.
    for v in mesh.vertices:
        h.update(js([(g.group,float(g.weight))for g in v.groups]))
    fields={'FLOAT':('value','f4',1),'FLOAT_VECTOR':('vector','f4',3),'INT':('value','i4',1),'BOOLEAN':('value','?',1),'FLOAT2':('vector','f4',2),'INT8':('value','i4',1),'FLOAT_COLOR':('color','f4',4),'BYTE_COLOR':('color','f4',4),'INT32_2D':('value','i4',2)}
    # Internal topology (position, .edge_verts, corners) is hashed explicitly
    # above. UI selection state is not biological geometry; every named
    # source field, all original mesh positions, UVs, topology and material
    # indices and source shape key are independently hashed.
    for a in sorted(mesh.attributes,key=lambda z:z.name):
        if a.name=='position'or a.name.startswith('.'):continue
        assert a.data_type in fields,(mesh.name,a.name,a.data_type)
        p,d,n=fields[a.data_type];h.update(js([a.name,a.domain,a.data_type,len(a.data)]));hash_array(h,a.data,p,d,n)
    for a in mesh.uv_layers:
        h.update(a.name.encode());hash_array(h,a.data,'uv','f4',2)
    if mesh.shape_keys:
        K=mesh.shape_keys;keys=[k for k in K.key_blocks if not(omit_new and k.name.startswith('D9 rooted neck continuity '))]
        exclude=tuple(k.path_from_id('value')for k in K.key_blocks if k not in keys)
        h.update(js([K.name,K.use_relative,anim(K,exclude)]))
        for k in keys:
            h.update(js([k.name,k.relative_key.name,k.interpolation,float(k.slider_min),float(k.slider_max),bool(k.mute),k.vertex_group]));h.update(f32(V.coords(k)))
    return h.hexdigest()
def inherited_scene(bpy,c,root_records,needle_report=None):
    S=c['S'];normal={}
    if needle_report:
        for k,r in needle_report['actual_60_original_native_carrier_meshes_retained'].items():
            normal[c['carriers'][k]['obj'].name]=bpy.data.meshes[r['old_native_mesh']]
    objects=hashlib.sha256();mesh=hashlib.sha256();seen={};mats=set();groups=set();roots=set(root_records);n=0
    for o in sorted(S.objects,key=lambda x:x.name):
        dat=normal.get(o.name,o.data);d=dat.name_full if dat else None
        info=[o.name,o.type,o.parent.name_full if o.parent else None,o.parent_type,o.parent_bone,d,scalar(o.location),o.rotation_mode,scalar(o.rotation_euler),scalar(o.rotation_quaternion),scalar(o.rotation_axis_angle),scalar(o.scale),scalar(o.delta_location),scalar(o.delta_rotation_euler),scalar(o.delta_rotation_quaternion),scalar(o.delta_scale),scalar(o.matrix_parent_inverse),bool(o.hide_render),bool(o.hide_viewport),[x.name_full for x in o.users_collection],{str(k):scalar(o[k])for k in o.keys()},anim(o),[(g.name,g.index)for g in o.vertex_groups]]
        mods=[]
        for m in o.modifiers:
            try:mprop={str(k):scalar(m[k])for k in m.keys()}
            except TypeError as err:
                assert "doesn't support IDProperties" in str(err);mprop={'actual_RNA_rejects_IDProperties':m.bl_rna.identifier}
            values={k:scalar(getattr(m,k))for k in ('show_viewport','show_render','show_in_editmode','show_on_cage','node_group','object','vertex_group','matrix_inverse','falloff_type','strength')if hasattr(m,k)}
            if getattr(m,'node_group',None):groups.add(m.node_group.name_full)
            mods.append([m.name,m.type,mprop,values])
        info.append(mods)
        if dat and o.type=='MESH':
            if d not in seen:seen[d]=inherited_mesh_hash(dat,o.name in roots and needle_report is not None)
            mesh.update(js([o.name,d,seen[d]]));mats.update(m.name_full for m in dat.materials if m)
        elif dat and o.type=='CAMERA':
            info.append([dat.type,dat.lens,dat.ortho_scale,dat.sensor_fit,dat.shift_x,dat.shift_y,dat.clip_start,dat.clip_end,anim(dat)])
        elif dat and o.type=='LIGHT':info.append([dat.type,float(dat.energy),list(dat.color),anim(dat)])
        objects.update(js(info));n+=1
    material={name:V.graph_signature(bpy.data.materials[name].node_tree)if bpy.data.materials[name].use_nodes else js(list(bpy.data.materials[name].diffuse_color)).hex()for name in sorted(mats)}
    graphs={name:V.graph_signature(bpy.data.node_groups[name])for name in sorted(groups)}
    return dict(scene_object_count=n,actual_all_inherited_object_source_sha256=objects.hexdigest(),actual_all_inherited_mesh_source_sha256=mesh.hexdigest(),actual_inherited_unique_mesh_count=len(seen),actual_original_material_graphs=material,actual_original_native_modifier_groups=graphs)
def exact_old_and_new_shape_sources(bpy,c,a,new):
    old=a['old'];source=a['oldexpected'];records=a['records'];C=c['C']
    original=old['actual_original_key_records'];assert set(source)==set(original) and set(records)<=set(source)
    found={o.name for o in c['S'].objects if o.type=='MESH'and o.data.shape_keys and V.old_key_count(o)<len(o.data.shape_keys.key_blocks)}
    assert found==set(source)
    for name,q in source.items():
        o=bpy.data.objects[name];K=o.data.shape_keys.key_blocks;n=V.old_key_count(o);assert n==len(original[name])and V.knames(o)[:n]==[tuple(x)for x in original[name]]
        d8=q['keys'];extra=records[name]['new_key_records']if new and name in records else []
        assert len(K)==n+len(d8)+len(extra)and H(f32(V.coords(K[0])))==q['original_basis_sha256']
        fs={fc.data_path:fc.driver for fc in o.data.shape_keys.animation_data.drivers}
        for k,row in zip(list(K)[n:],d8+extra):
            assert k.name==row['key_name']and k.relative_key==K[0]and H(f32(V.coords(k)))==row['sha256']
            d=fs[k.path_from_id('value')];assert d.is_valid and d.is_simple_expression and d.expression==row['driver_expression']and len(d.variables)==1
            t=d.variables[0];assert t.name=='a'and t.type=='SINGLE_PROP'and t.targets[0].id==C and t.targets[0].data_path=='["Years"]'
        if name in records:
            x=records[name];g=o.data;assert int(o['replacement_support_id'])==x['root_axis']and int(o.parent['native_axis_id'])==x['root_axis']and o.parent.parent==c['rig'][0]
            assert int(o['collar_sides'])==x['sides'] and int(o['collar_rings'])==x['rings'] and H(js([tuple(f.vertices)for f in g.polygons]))==x['source_original_faces_sha256']
            assert H(f32(V.coords(K[2])))==x['source_original_D7_burial_sha256']
            j=x['distal_unchanged_from_ring']*x['sides'];s=x['sides'];z=V.coords(K[0])
            for k in list(K)[n+len(d8):]:
                v=V.coords(k);assert f32(v[:s])==f32(z[:s])and f32(v[j:])==f32(z[j:])
    V.valid_mats(bpy,old,source,C)
    return dict(actual_all_original_D8_key_source_records_exact=True,actual_original_D8_source_objects=len(source),actual_new_root_keys=sum(len(q['new_key_records'])for q in records.values())if new else 0,actual_old_root_first_socket_and_distal_shape_key_values_exact=True)
def add_root_curves(bpy,c,a):
    result={};C=c['C'];g=a['blob'];assert exact_old_and_new_shape_sources(bpy,c,a,False)['actual_all_original_D8_key_source_records_exact']
    for name,x in sorted(a['records'].items()):
        o=bpy.data.objects[name];K=o.data.shape_keys.key_blocks;old=V.knames(o);before=anim(o.data.shape_keys);N=len(K)
        for q in x['new_key_records']:
            k=o.shape_key_add(name=q['key_name'],from_mix=False);k.relative_key=K[0];p=q['offset_bytes'];n=q['bytes'];raw=g[p:p+n];assert H(raw)==q['sha256']
            k.data.foreach_set('co',np.frombuffer(raw,'<f4'));assert H(f32(V.coords(k)))==q['sha256'];V.driver(k,'value',q['driver_expression'],C)
        assert V.knames(o)[:N]==old
        exclude=[k.path_from_id('value')for k in list(K)[N:]];assert anim(o.data.shape_keys,exclude)==before
        result[name]=dict(original_key_count=N,original_key_names_and_exact_hashes=old,original_key_driver_action_sha256=H(js(before)),actual_new_keys=x['new_key_records'])
    c['S'].frame_set(43);bpy.context.view_layer.update()
    return result
def verify_root_record(bpy,c,a,result):
    assert set(result)==set(a['records'])
    for name,row in result.items():
        o=bpy.data.objects[name];K=o.data.shape_keys.key_blocks;n=row['original_key_count'];assert V.knames(o)[:n]==[tuple(x)for x in row['original_key_names_and_exact_hashes']]
        exclude=[k.path_from_id('value')for k in list(K)[n:]];assert H(js(anim(o.data.shape_keys,exclude)))==row['original_key_driver_action_sha256'] and row['actual_new_keys']==a['records'][name]['new_key_records']
    return exact_old_and_new_shape_sources(bpy,c,a,True)
def root_native_pose(bpy,c,a,receipt,frame,continuous=False):
    S=c['S'];S.frame_set(frame);dg=bpy.context.evaluated_depsgraph_get();clock=c['C'].evaluated_get(dg);age=float(clock['Years']);day=float(clock['Day'])
    ground=bpy.data.objects['Uneven continuous terrain under and beyond real roots'].evaluated_get(dg);gm=ground.matrix_world.copy();gi=gm.inverted()
    center=c['rig'][0].evaluated_get(dg).matrix_world.translation.copy()
    def grade(p):
        a0=gi@Vector((p.x,p.y,4.));d=gi.to_3x3()@Vector((0,0,-1));hit,z,_,_=ground.ray_cast(a0,d,distance=9.);assert hit
        return float((gm@z).z)
    def pair(p):return math.hypot(p.x-center.x,p.y-center.y),float(p.z-grade(p))
    def exposed(v):
        return dict(points=len(v),actual_exposed_radius_by_height_m={str(h):max((r for r,x in v if x>=h),default=0.)for h in (-.0015,0.,.003,.010)},actual_highest_crest_m=max(x for r,x in v))
    def continuous_samples(v,tri):
        out=[]
        for t in tri:
            p,q,r=[v[j]for j in t];N=max(5,min(30,math.ceil(max((p-q).length,(q-r).length,(p-r).length)/.004)))
            for j in range(N+1):
                for k in range(N+1-j):
                    z=N-j-k;out.append(pair(p*(j/N)+q*(k/N)+r*(z/N)))
        return out
    old_all=[];new_all=[];alltip=[];allrows=[];alltri=[];err=0.;socket=0.;prior=a['oldbase']['structural_realism']['D8_actual_root_grade']['actual_age_grade_observations']
    reference=next(q for q in prior if q['frame']==frame)if frame in {q['frame']for q in prior}else None
    targets={}
    for name,x in sorted(a['records'].items()):
        o=bpy.data.objects[name];K=o.data.shape_keys.key_blocks;n=receipt[name]['original_key_count'];n8=V.old_key_count(o);T=V.coords(K[0]).astype('f8');old=T.copy();new=T.copy()
        for j,k in enumerate(list(K)[1:],1):
            value=float(k.value);q=V.coords(k).astype('f8')-V.coords(k.relative_key).astype('f8')
            if j>=n:assert abs(value-D8.weight(j-n,age))<3e-6
            elif j>=n8:assert abs(value-D8.weight(j-n8,age))<3e-6
            if j<n:old+=q*value
            new+=q*value
            if age>=19.5 and j>=n:assert value==0.
        k=x['sides'];J=x['distal_unchanged_from_ring']*k
        assert np.array_equal(old[:k],new[:k])and np.array_equal(old[J:],new[J:])
        if age>=19.5:assert np.array_equal(old,new)
        e=o.evaluated_get(dg);m=e.to_mesh()
        try:
            assert len(m.vertices)==len(new)and np.isfinite(new).all()
            actual=np.asarray([tuple(v.co)for v in m.vertices],'f8');local=float(np.max(np.linalg.norm(actual-new,axis=1)));assert local<3e-5,(frame,name,local);err=max(local,err)
            p=[e.matrix_world@v.co for v in m.vertices];op=[e.matrix_world@Vector(v)for v in old]
            assert max((p[i]-op[i]).length for i in list(range(k))+list(range(J,len(p))))<3e-5
            socket=max(socket,(sum(p[:k],Vector((0,0,0)))/k-c['rig'][x['root_axis']].evaluated_get(dg).matrix_world.translation).length)
            old_all.extend(pair(v)for v in op);new_all.extend(pair(v)for v in p)
            tip=max(pair(v)[1]for v in p[-k:]);alltip.append(tip)
            if continuous:
                m.calc_loop_triangles();tri=[tuple(z.vertices)for z in m.loop_triangles];idx=[int(z.polygon_index)for z in m.loop_triangles]
                samples=continuous_samples(p,tri);alltri.extend(samples)
                targets[name]=(BVHTree.FromPolygons(p,tri,all_triangles=True,epsilon=0),idx)
            allrows.append(dict(source_axis=x['root_axis'],actual_old_socket_and_distal_exact=True,actual_root_tip_highest_m=tip,actual_local_shape_error_m=local))
        finally:e.to_mesh_clear()
    assert socket<1e-4 and alltip
    if age>=2.8-1e-5:assert max(alltip)<.006
    if reference:assert abs(max(alltip)-reference['actual_root_tip_highest_above_grade_m'])<3e-5
    out=dict(frame=frame,age_years=age,day=day,actual_original_root_count=7,actual_persistent_socket_error_m=socket,actual_max_local_shape_reconstruction_error_m=err,actual_distal_root_tip_highest_m=max(alltip),actual_old_source_vertex_statistics=exposed(old_all),actual_new_root_vertex_statistics=exposed(new_all),actual_new_root_keys_zero_when_mature=age>=19.5,actual_root_rows=allrows)
    if age>=19.5:assert abs(out['actual_old_source_vertex_statistics']['actual_highest_crest_m']-out['actual_new_root_vertex_statistics']['actual_highest_crest_m'])<3e-5
    if continuous:
        assert frame==43 and abs(age-2.8)<1e-5 and day==100.
        s=exposed(alltri)
        assert s['actual_exposed_radius_by_height_m']['0.0']<.014 and s['actual_exposed_radius_by_height_m']['0.003']<.012 and max(alltip)<-.08
        out['actual_new_continuous_triangle_samples']=s
        # Same original real optic rays. All previously visible distal
        # rod hits above 12mm from original base must not survive as roots.
        oldray=a['ray'];cam=oldray['camera'];M=Matrix(cam['matrix']);di=-M.to_3x3().col[2];di.normalize();scale=cam['ortho_scale']
        rr=[];n=0
        for q in oldray['actual_targeted_pixel_ray_rows']:
            x,y=q['pixel'];old=q['actual_scene_nearest_hit'];ori=M@Vector((((x+.5)/432-.5)*scale*432/832,(.5-(y+.5)/832)*scale,-cam['clip_start']))
            ok,p,norm,i,obj,_=S.ray_cast(dg,ori,di,distance=20.);assert ok;ob=getattr(obj,'original',obj)
            new=dict(object=ob.name,face_index=int(i),world_m=list(p),actual_radius_m=pair(p)[0],actual_height_above_grade_m=pair(p)[1])
            oldrod=old['replacement_support_id']in (32,33,34)and old['hit']['actual_radius_from_original_base_m']>.012
            if oldrod:n+=1;assert ob.name not in targets,(q['pixel'],ob.name,new)
            rr.append(dict(pixel=[x,y],previous_actual_hit=old['object'],actual_old_distal_exposed_root_hit=oldrod,new_actual_scene_hit=new))
        assert n>=5
        out.update(actual_original_matched_camera_rays=rr,actual_old_visible_root_rod_rays_no_longer_hit_exposed_root=n,actual_same_old_camera_and_terrain=True)
    return out
def author(bpy):
    a=input_authority();c=N.carrier_context(bpy,NEEDLEPROOF,True);assert not MASTER.exists()and not AUTH.exists()and not bpy.data.texts.get(TEXT)
    inherited=inherited_scene(bpy,c,a['records'])
    roots=add_root_curves(bpy,c,a);needle=N.change_directions(bpy,c)
    assert inherited_scene(bpy,c,a['records'],needle)==inherited
    static=verify_root_record(bpy,c,a,roots);N.compare_carriers(bpy,c,needle['actual_60_original_native_carrier_meshes_retained'])
    q=dict(scope='D9 actual additive root-neck and direct needle direction native candidate; no artistic acceptance.',source_D8_sha256=D.D8,source_D8_author_sha256=D.AUTHOR,source_D8_base_sha256=D.BASE,source_D8_actual_root_ray_sha256=R.ROOT_RAY,source_D9_root_pure_sha256=ROOTSHA,source_D9_root_curve_sha256=ROOTDATA,source_D9_needle_pure_sha256=N.PURE,source_D9_needle_data_sha256=N.CACHE,actual_exact_normalized_original_scene_source=inherited,actual_all_D8_original_shape_sources=static,actual_new_root_native_shape_records=roots,actual_new_needle_native_records=needle,actual_all_original_D8_appearance_except_documented_near_root_and_needle_direction=True)
    assert not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False)
    bpy.data.texts.new(TEXT).write(json.dumps(q,sort_keys=True));bpy.context.preferences.filepaths.save_version=0
    assert bpy.ops.wm.save_as_mainfile(filepath=str(MASTER),compress=True,check_existing=False)=={'FINISHED'};q.update(native_sha256=file(MASTER),native_bytes=MASTER.stat().st_size)
    with AUTH.open('x')as f:json.dump(q,f,sort_keys=True,indent=2);f.write('\n')
def independent(bpy,mode,masterpin,authpin,previous,out):
    assert Path(bpy.data.filepath)==MASTER and file(MASTER)==masterpin and file(AUTH)==authpin and not out.exists()
    q=json.loads(AUTH.read_bytes());assert q['native_sha256']==masterpin and q['native_bytes']==MASTER.stat().st_size
    emb=json.loads(bpy.data.texts[TEXT].as_string());assert all(q[k]==v for k,v in emb.items())
    oldtext='D8 · living juvenile cambium, needles and mature source contin'
    raw=bpy.data.texts[oldtext].as_string().encode();assert len(raw)==46773 and H(raw)=='f511ff4987e0dc8fc9409d69cf072e711b8ecb6102cce2a8c1f80bd32557cb88'
    a=input_authority();c=N.carrier_context(bpy,NEEDLEPROOF,False)
    root=q['actual_new_root_native_shape_records'];needle=q['actual_new_needle_native_records']
    if mode=='verify-source':
        assert previous=='-'
        assert inherited_scene(bpy,c,a['records'],needle)==q['actual_exact_normalized_original_scene_source']
        static=verify_root_record(bpy,c,a,root);assert static==q['actual_all_D8_original_shape_sources']
        N.compare_carriers(bpy,c,needle['actual_60_original_native_carrier_meshes_retained']);assert N.linked_source(bpy,c)==needle['actual_exact_original_5488_linked_native_source_sha256']
        result=dict(actual_inherited_source=q['actual_exact_normalized_original_scene_source'],actual_exact_all_original_D8_shape_sources=static,actual_same_60_carrier_sites_and_5488_later_sprays=True)
    else:
        p=ROOT/'verify-source/proof.json';assert file(p)==previous;w=json.loads(p.read_bytes());assert w['complete']and w['mode']=='verify-source'and w['native_sha256']==masterpin and w['author_sha256']==authpin
        if mode=='verify-root':
            # Full actual continuous triangle/ray proof in a separate
            # unchanged75s scope so it is not competing with age traversal.
            print('D9 actual matched f43 root continuous face and ray proof',flush=True)
            obs=root_native_pose(bpy,c,a,root,43,True)
            result=dict(actual_f43_native_continuous_root=obs,actual_all_seven_roots_continuous_face_correction=True)
        elif mode=='verify-root-lifecycle':
            obs=[]
            for f in (1,43,85,135,241,423,593):
                print('D9 actual root chronology pose',f,flush=True);obs.append(root_native_pose(bpy,c,a,root,f,False))
            c['S'].frame_set(43);bpy.context.view_layer.update()
            result=dict(actual_native_root_growth_and_season_observations=obs,actual_old_mature_root_geometry_preserved=True)
        elif mode=='verify-needle':result=N.lifecycle(bpy,c,needle)
        else:raise ValueError(mode)
    assert c['S'].frame_current==43 and V.timing_ledger(bpy)==c['oldauthor']['actual_preserved_timing_parent_camera_sha256'] and file(OLDMASTER)==D.D8 and file(MASTER)==masterpin and not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False)
    result.update(complete=True,mode=mode,native_sha256=masterpin,author_sha256=authpin,source_D8_sha256=D.D8,source_D9_root_proof_sha256=ROOTSHA,source_D9_needle_proof_sha256=N.PURE,previous_source_receipt_sha256=previous)
    with out.open('x')as f:json.dump(result,f,sort_keys=True,indent=2);f.write('\n')
if __name__=='__main__':
    import bpy
    mode,mp,ap,prev,out=sys.argv[sys.argv.index('--')+1:];out=Path(out)
    if mode=='author':assert mp==D.D8 and ap==D.AUTHOR and prev=='-'and out==AUTH;author(bpy)
    else:
        assert mode in ('verify-source','verify-root','verify-root-lifecycle','verify-needle')and out==ROOT/mode/'proof.json';independent(bpy,mode,mp,ap,prev,out)
