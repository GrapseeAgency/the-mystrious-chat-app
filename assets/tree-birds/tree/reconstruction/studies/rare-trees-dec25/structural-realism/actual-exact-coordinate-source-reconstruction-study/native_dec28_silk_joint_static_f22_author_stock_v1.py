"""Distinct joint f22 static source candidate; original prior green native and held geometries untouched.
Prior V1 actual attempt held on an unevaluated hidden zero-size actor.
V2 explicitly validates and temporarily unmutes visibility for that actor
to evaluate its collapsed underlying geometry, then restores exact gates.
No source geometry/action change or tolerance relaxation.
No historical master read or claim, no render, no full lifecycle scene.
Fresh author and independent stock use same source target, never save stock.
"""
from pathlib import Path
import ast,hashlib,importlib.util,json,math,random,sys
from math import sin,cos,pi
import numpy as np
import bpy
from mathutils import Vector as V,Quaternion,Matrix,Euler
D=Path(__file__).resolve().parent;R=D.parent.parent
SRC_DIR=D/'dec28-silk-joint-static-f22-native-input-v1'
SRC_REC=SRC_DIR/'joint-static-f22-native-source-receipt.json'
SRC_ARR=SRC_DIR/'joint-static-f22-native-source-input.npz'
REC_SHA='c8d67829a797c86174ce01bd9222e8e9678776fcb7e8d024d6a0b8dcb68e23b0'
ARR_SHA='5d41fffca08acdc118761f4ae747320341ce267917cb9bef465219e48452242f'
ROOT_NAME='000 • exact early rooted Silk host'
GROUND_NAME='Exact original Silk planted loam'
AFFINE_NAME='Positive original young height field'
def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def ah(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def require(p,h):
    assert p.is_file()and not p.is_symlink()and sha(p)==h,(str(p),h);return p
def inputs():
    require(SRC_REC,REC_SHA);require(SRC_ARR,ARR_SHA);J=json.loads(SRC_REC.read_bytes());assert J['source_companion_leaf_sample_contact_pass']and J['old_nonroot_wood_active_through_f22']==0
    for p,h in J['source_inputs'].items():require(R/p,h)
    for p,h in J['candidate_proofs'].items():require(D/p,h)
    assert J['source_static_f22'] and J['frames']==[22.]
    with np.load(SRC_ARR,allow_pickle=False)as a:
        Z={k:a[k]for k in a.files}
    assert set(Z)==set(J['source_arrays'])
    for k,v in Z.items():assert list(v.shape)==J['source_arrays'][k]['shape']and ah(v)==J['source_arrays'][k]['sha256']
    assert len(J['actual_root0_actors'])==5 and Z['sample_frames'].tolist()==J['frames']
    return J,Z
def coords(rows):
    x=np.empty(len(rows)*3,dtype='f4');rows.foreach_get('co',x);return x.reshape(-1,3)
def face_rows(flat,off):return [flat[a:b].tolist()for a,b in zip(off[:-1],off[1:])]
def mesh(name,v,f):
    m=bpy.data.meshes.new(name);m.from_pydata(v.tolist(),[],f);m.update();assert len(m.vertices)==len(v)and len(m.polygons)==len(f)
    return m
def link(name,m):
    o=bpy.data.objects.new(name,m);bpy.context.scene.collection.objects.link(o);return o
def points(fc,arr,interpolation='LINEAR'):
    a=np.ascontiguousarray(arr,dtype='f4');fc.keyframe_points.add(len(a));fc.keyframe_points.foreach_set('co',a.reshape(-1))
    for k in fc.keyframe_points:k.interpolation=interpolation
    fc.update()
def fcread(fc,interpolation='LINEAR'):
    assert all(k.interpolation==interpolation for k in fc.keyframe_points)
    a=np.empty(len(fc.keyframe_points)*2,dtype='f4');fc.keyframe_points.foreach_get('co',a);return a.reshape(-1,2)
def action(owner,name):
    owner.animation_data_create();a=bpy.data.actions.new(name);owner.animation_data.action=a;return a
def shape_series(o,poses,frames):
    assert len(poses)==len(frames)
    for i,v in enumerate(poses):
        b=o.shape_key_add(name=f'Source specimen f{float(frames[i]):g}',from_mix=False)
        if i==0:o.data.shape_keys.use_relative=False
        b.data.foreach_set('co',np.asarray(v,dtype='f4').reshape(-1));b.interpolation='KEY_LINEAR'
    k=o.data.shape_keys;k.use_relative=False;ts=np.array([x.frame for x in k.key_blocks],dtype='f4');assert np.all(np.diff(ts)>0)
    a=action(k,o.name+' | selected pose shape clock');fc=a.fcurves.new('eval_time');points(fc,np.column_stack((frames,ts)))
def source_defs(path,names,ns):
    t=ast.parse(path.read_bytes());body=[n for n in t.body if isinstance(n,(ast.ClassDef,ast.FunctionDef))and n.name in names];assert set(n.name for n in body)==set(names)
    exec(compile(ast.Module(body=body,type_ignores=[]),str(path),'exec'),ns)
def original_materials(src):
    n={'D':bpy.data,'A':True};source_defs(src,('scalar_mat','substrate'),n)
    # Read exact old author material assignments, including original root bark.
    T=ast.parse(src.read_bytes());names={'bark','sand','greens'}
    a=[q for q in T.body if isinstance(q,ast.Assign)and any(isinstance(t,ast.Name)and t.id in names for t in q.targets)]
    assert len(a)==3
    exec(compile(ast.Module(body=a,type_ignores=[]),str(src),'exec'),n)
    return n['bark'],n['sand'],n['greens']
def green_cortex(root,bark,greens,J,Z):
    # New early-only material; old source mature bark is unchanged on disk.
    m=bark.copy();m.name='Early living Albizia cortex • exact source field';root.data.materials.clear();root.data.materials.append(m)
    t=m.node_tree;nodes=t.nodes;l=t.links;p=nodes.get('Principled BSDF');old=p.inputs['Base Color'].links[0].from_socket
    bumps=[n for n in nodes if n.type=='BUMP'];assert len(bumps)==1
    bump=bumps[0];bump.inputs['Distance'].default_value=J['source_living_microrelief_cap_m']
    # The 13 exact material masks are immutable point attributes.
    # Linear partition of unity between source dates; no hidden animation
    # texture or change to the corrected root geometry.
    frames=Z['sample_frames'];sumout=None
    for i,values in enumerate(Z['living_cortex_weights']):
        name=f'Living source mask {i:02d}';a=root.data.attributes.new(name,'FLOAT','POINT');a.data.foreach_set('value',values)
        n=nodes.new('ShaderNodeAttribute');n.name=name;n.attribute_name=name
        v=nodes.new('ShaderNodeValue');v.name=f'Living source clock {i:02d}'
        vs=v.outputs[0]
        for j,f in enumerate(frames):vs.default_value=float(i==j);vs.keyframe_insert('default_value',frame=float(f))
        mul=nodes.new('ShaderNodeMath');mul.operation='MULTIPLY';l.new(n.outputs['Fac'],mul.inputs[0]);l.new(vs,mul.inputs[1])
        if sumout is None:sumout=mul.outputs[0]
        else:
            add=nodes.new('ShaderNodeMath');add.operation='ADD';l.new(sumout,add.inputs[0]);l.new(mul.outputs[0],add.inputs[1]);sumout=add.outputs[0]
    assert t.animation_data and t.animation_data.action
    for fc in t.animation_data.action.fcurves:
        for k in fc.keyframe_points:k.interpolation='LINEAR'
        fc.update()
    mix=nodes.new('ShaderNodeMixRGB');mix.name='Original brown root to living green cortex';mix.blend_type='MIX'
    l.new(sumout,mix.inputs[0]);l.new(old,mix.inputs[1]);mix.inputs[2].default_value=greens[3].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value;l.new(mix.outputs[0],p.inputs['Base Color'])
    return m
def verify_green(root,J,Z):
    m=root.data.materials[0];assert m.name=='Early living Albizia cortex • exact source field';t=m.node_tree;n=t.nodes
    bump=[q for q in n if q.type=='BUMP'];assert len(bump)==1 and abs(bump[0].inputs['Distance'].default_value-J['source_living_microrelief_cap_m'])<1e-10
    mix=n['Original brown root to living green cortex'];assert mix.blend_type=='MIX' and all(mix.inputs[j].is_linked for j in (0,1)) and np.allclose(mix.inputs[2].default_value,(.100,.138,.032,1.),rtol=0,atol=1e-7)
    a=t.animation_data.action;assert len(a.fcurves)==len(Z['sample_frames'])
    for i,values in enumerate(Z['living_cortex_weights']):
        name=f'Living source mask {i:02d}';attr=root.data.attributes[name];assert attr.domain=='POINT' and attr.data_type=='FLOAT' and n[name].attribute_name==name
        x=np.empty(len(values),dtype='f4');attr.data.foreach_get('value',x);assert np.array_equal(x,values)
        path=n[f'Living source clock {i:02d}'].outputs[0].path_from_id('default_value');fc=a.fcurves.find(path,index=0)
        assert fc and np.array_equal(fcread(fc),np.column_stack((Z['sample_frames'],np.arange(len(Z['sample_frames']))==i)).astype('f4'))
    return dict(actual_source_green_fields_sha256=ah(Z['living_cortex_weights']),actual_early_bump_distance_m=float(bump[0].inputs['Distance'].default_value))
def legacy_native(src,spec,variant):
    ns=dict(V=V,Z=V((0,0,1)),Q=spec,H=spec['habit'],A=True,W=2*pi,Quaternion=Quaternion,sin=sin,cos=cos,pi=pi,random=random)
    source_defs(src,('G','leaf_shape'),ns);g,r=ns['leaf_shape'](variant,True,0);v=np.asarray(g.p,dtype='f4')
    sy=min(1.10,.27/max(.001,float(v[:,1].max())));v[:,0]*=1.10;v[:,1]*=sy
    return v,[list(x)for x in g.f],g.m,r
def build_camera(J):
    p=require(R/'persian-silk-tree/v3-1-fruit-binding-source/existing_axis_recipe.py','0999c0eec3a67692f1c2524d82e8e902e8b95a735484e32b2dd68ec3cfb2ea81')
    spec=importlib.util.spec_from_file_location('exact_old_source_camera_recipe',p);L=importlib.util.module_from_spec(spec);spec.loader.exec_module(L)
    assert len(L.axes)==461 and [r['frame']for r in J['original_camera_source_key_rows']]==L.wind
    data=bpy.data.cameras.new(J['original_camera_name']);data.type='ORTHO';data.clip_start=.004;data.clip_end=450
    C=link(J['original_camera_name'],data);bpy.context.scene.camera=C;proof=[]
    for row in J['original_camera_source_key_rows']:
        f=row['frame'];pts=[ar.point(1.,L.age(f),f)for ar in L.axes if not ar.root and ar.e(L.age(f))>.05]
        hi=max(v.z for v in pts);lo=min(0.,min(v.x for v in pts));mx=max(0.,max(v.x for v in pts))
        aim=V(((lo+mx)*.46,0.,hi*.51));eye=aim+V((-.07,-1,.16)).normalized()*20
        C.location=eye;C.rotation_euler=(aim-C.location).to_track_quat('-Z','Y').to_euler()
        data.ortho_scale=max(1.17,(hi+(.38 if hi<2 else 1.2))*1.13,(mx-lo+.34)*1.12*920/540)
        error=max(abs(hi-row['max_tip_z_m']),abs(mx-lo-row['actual_x_span_m']),abs(float(data.ortho_scale)-row['ortho_scale_m']))
        assert error<2e-5,(f,error)
        C.keyframe_insert('location',frame=f);C.keyframe_insert('rotation_euler',frame=f);data.keyframe_insert('ortho_scale',frame=f)
        proof.append(dict(frame=f,source_camera_stat_max_error_m=error))
    return proof
def camera_signature(C):
    rows=[]
    for name,owner in [('object',C),('data',C.data)]:
        for fc in owner.animation_data.action.fcurves:
            k=fc.keyframe_points;v=np.empty(len(k)*2,dtype='f4');k.foreach_get('co',v)
            left=np.empty_like(v);right=np.empty_like(v);k.foreach_get('handle_left',left);k.foreach_get('handle_right',right)
            rows.append(dict(owner=name,path=fc.data_path,index=fc.array_index,co=ah(v),left=ah(left),right=ah(right),interpolation=[x.interpolation for x in k]))
    assert len(rows)==7
    return rows
def lighting():
    def area(n,xyz,to,color,energy,size):
        l=bpy.data.lights.new(n,'AREA');l.energy=energy;l.color=color;l.shape='DISK';l.size=size
        o=link(n,l);o.location=xyz;o.rotation_euler=(V(to)-o.location).to_track_quat('-Z','Y').to_euler()
    area('Soft high side sunlit sky',(-7,-8,14),(0,0,3),(1,.86,.70),1760,8)
    area('Cool open sky opposite',(8,6,9),(0,0,4),(.66,.81,1),1340,9)
    l=bpy.data.lights.new('Low warm sun grazing the collar','SUN');l.energy=1.35;l.angle=.19;l.color=(1,.88,.74);o=link(l.name,l);o.rotation_euler=(.62,-.48,-.43)
    S=bpy.context.scene;S.world=bpy.data.worlds.new('Diffuse sky • background plate');S.world.use_nodes=True;N=S.world.node_tree.nodes.get('Background');N.inputs[0].default_value=(.36,.43,.50,1);N.inputs[1].default_value=.46
def build(J,Z):
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.frame_start=22;S.frame_end=22;S.render.fps=24
    S.render.resolution_x=384;S.render.resolution_y=682;S.render.resolution_percentage=100
    src=require(R/'author_native_tree.py','7fa6aea85a77d03c1e3a31a2ee1fb62489fa7381c3a58ddd4e65281a4c747837')
    spec=json.loads(require(R/'persian-silk-tree/specimen.json','33ab9d24ab8fcbfc092c5dd90f73427e82f6cca03d02cd85b7dd24c75d473b67').read_bytes())
    old=json.loads(require(R/'persian-silk-tree/v4-structural-clean-native-source/persian-silk-tree-native-v4-living-junctions.author.json','0a3e26294e3e515e4f386295730d66b7a4dd160e7cdacc31755472db6c856dbe').read_bytes())
    bark,sand,greens=original_materials(src);lighting();camera_proof=build_camera(J)
    frames=Z['sample_frames'];root=link(ROOT_NAME,mesh(ROOT_NAME,Z['root_world_positions'][0],face_rows(Z['root_faces_flat'],Z['root_face_offsets'])));root.data.materials.append(bark)
    for p in root.data.polygons:p.use_smooth=True
    green_cortex(root,bark,greens,J,Z)
    ground=link(GROUND_NAME,mesh(GROUND_NAME,Z['ground_basis'],face_rows(Z['ground_faces_flat'],Z['ground_face_offsets'])));ground.data.materials.append(sand)
    ground.shape_key_add(name='Exact original planted loam');k=ground.shape_key_add(name='Original relative pressure');k.data.foreach_set('co',Z['ground_pressure'].reshape(-1));a=action(ground.data.shape_keys,'Selected original actual pressure samples');fc=a.fcurves.new(k.path_from_id('value'));points(fc,np.column_stack((frames,Z['ground_pressure_samples'])))
    gp=require(D/'actual-silk-young-vertical-growth-field-v1.json','0292e27ec3a0583055c4a11907e1b8beba7ede6e9cbbfaa7342840f8c05588a2');g=json.loads(gp.read_bytes());clock=np.asarray(g['actual_positive_monotone_growth_clock'],dtype='f4');plane=np.float32(g['actual_fixed_initial_original_ground_plane_m']);assert ah(clock)==g['actual_growth_clock_sha256']
    group=link(AFFINE_NAME,None);a=action(group,'Original positive young growth clock');points(a.fcurves.new('scale',index=2),clock);points(a.fcurves.new('location',index=2),np.column_stack((clock[:,0],plane*(1-clock[:,1]))))
    native_donors={};old_donor_witness={}
    for i,row in enumerate(J['actual_root0_actors']):
        name=row['actor']['name'];variant=row['source_variant'];tag=f'actor_{i:04d}'
        if i==0:
            m=mesh('V2 first true pinnate source donor',Z['first_local_positions'][0],Z['first_triangles'].tolist());m.materials.append(greens[2]);o=link(name,m)
        elif i==1:
            m=mesh('V4 actual one-pair juvenile donor',Z['second_local_positions'][0],Z['second_triangles'].tolist());m.materials.append(greens[2]);o=link(name,m)
        elif i in (2,3):
            key='third' if i==2 else 'fourth';m=mesh(f'V3 actual juvenile {key} source donor',Z[key+'_local_positions'][0],Z[key+'_triangles'].tolist())
            for ma in greens:m.materials.append(ma)
            m.polygons.foreach_set('material_index',Z[key+'_material_indices']);o=link(name,m)
        else:
            if variant not in native_donors:
                v,f,mats,traits=legacy_native(src,spec,variant);tt=f'legacy_donor_{variant}';assert traits==old['real_leaf_traits'][variant]and f==face_rows(Z[tt+'_faces_flat'],Z[tt+'_face_offsets'])
                err=float(np.max(np.abs(v.astype('f8')-Z[tt+'_positions'].astype('f8'))));assert err<2e-6
                m=mesh(f'Original source re-evaluated leaf donor {variant}',v,f)
                for ma in greens:m.materials.append(ma)
                m.polygons.foreach_set('material_index',np.asarray(mats,dtype='i4'));native_donors[variant]=m
                old_donor_witness[str(variant)]=dict(native_fresh_geometry_sha256=ah(v),source_adapter_max_coordinate_error_m=err,source_scalar_traits=traits)
            o=link(name,native_donors[variant])
        o.parent=group;o.matrix_parent_inverse=Matrix.Identity(4);a=action(o,name+' | original source action replay')
        for path,key in [('location','location'),('rotation_euler','rotation'),('scale','scale')]:
            for j in range(3):points(a.fcurves.new(path,index=j),np.column_stack((Z['action_frames'],Z[tag+'_'+key][:,j])))
        for path in ('hide_render','hide_viewport'):points(a.fcurves.new(path,index=0),Z[tag+'_gate'],'CONSTANT')
        o['Original material station']=row['actor']['station'];o['Original actor source first']=row['actor']['first']
    S['Source scope']='Distinct static f22 only; original source actions retained but no animation or full lifecycle claim.'
    S['Original source camera']='Original recipe re-evaluated from exact old 461-axis source; no historical matrix byte certificate.'
    T=bpy.data.texts.new('Source composition provenance');T.write(json.dumps(dict(source_receipt_sha256=REC_SHA,source_array_sha256=ARR_SHA,scope=J['scope']),ensure_ascii=False))
    return camera_proof,old_donor_witness
def verify(J,Z,old_witness=None):
    S=bpy.context.scene;assert (S.frame_start,S.frame_end,S.render.fps)==(22,22,24)
    root=bpy.data.objects[ROOT_NAME];ground=bpy.data.objects[GROUND_NAME];group=bpy.data.objects[AFFINE_NAME]
    assert S.camera.name==J['original_camera_name'] and S.camera.data.type=='ORTHO'
    assert root.data.shape_keys is None and [list(p.vertices)for p in root.data.polygons]==face_rows(Z['root_faces_flat'],Z['root_face_offsets'])
    assert [list(p.vertices)for p in ground.data.polygons]==face_rows(Z['ground_faces_flat'],Z['ground_face_offsets'])
    gp=json.loads(require(D/'actual-silk-young-vertical-growth-field-v1.json','0292e27ec3a0583055c4a11907e1b8beba7ede6e9cbbfaa7342840f8c05588a2').read_bytes());clock=np.asarray(gp['actual_positive_monotone_growth_clock'],dtype='f4');plane=np.float32(gp['actual_fixed_initial_original_ground_plane_m']);gaction=group.animation_data.action
    assert len(gaction.fcurves)==2 and np.array_equal(fcread(gaction.fcurves.find('scale',index=2)),clock) and np.array_equal(fcread(gaction.fcurves.find('location',index=2)),np.column_stack((clock[:,0],plane*(1-clock[:,1]))))
    assert np.array_equal(coords(root.data.vertices),Z['root_world_positions'][0])
    assert np.array_equal(coords(ground.data.shape_keys.key_blocks[0].data),Z['ground_basis'])and np.array_equal(coords(ground.data.shape_keys.key_blocks[1].data),Z['ground_pressure'])
    for i,row in enumerate(J['actual_root0_actors']):
        o=bpy.data.objects[row['actor']['name']];assert o.parent==group and np.array_equal(np.asarray(o.matrix_parent_inverse,dtype='f8'),np.eye(4));tag=f'actor_{i:04d}'
        a=o.animation_data.action
        for path,key in [('location','location'),('rotation_euler','rotation'),('scale','scale')]:
            for j in range(3):assert np.array_equal(fcread(a.fcurves.find(path,index=j)),np.column_stack((Z['action_frames'],Z[tag+'_'+key][:,j])))
        for p in ('hide_render','hide_viewport'):assert np.array_equal(fcread(a.fcurves.find(p,index=0),'CONSTANT'),Z[tag+'_gate'])
        if i<4:
            key=('first','second','third','fourth')[i];assert o.data.shape_keys is None and [list(p.vertices)for p in o.data.polygons]==Z[key+'_triangles'].tolist() and np.array_equal(coords(o.data.vertices),Z[key+'_local_positions'][0])
            if i in (2,3):
                mi=np.empty(len(o.data.polygons),dtype='i4');o.data.polygons.foreach_get('material_index',mi);assert np.array_equal(mi,Z[key+'_material_indices'])
        elif old_witness is not None:
            assert ah(coords(o.data.vertices))==old_witness[str(row['source_variant'])]['native_fresh_geometry_sha256']
            q=f'legacy_donor_{row["source_variant"]}';assert [list(p.vertices)for p in o.data.polygons]==face_rows(Z[q+'_faces_flat'],Z[q+'_face_offsets'])
    green=verify_green(root,J,Z);rows=[]
    for i,f in enumerate(Z['sample_frames']):
        f=float(f);S.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
        def world(o,graph=None):
            e=o.evaluated_get(dg if graph is None else graph);m=e.to_mesh()
            try:
                c=coords(m.vertices).astype('f8');A=np.asarray(e.matrix_world,dtype='f8');return c@A[:3,:3].T+A[:3,3]
            finally:e.to_mesh_clear()
        r=world(root);p=world(bpy.data.objects[J['actual_root0_actors'][0]['actor']['name']])
        re=float(np.max(np.abs(r-Z['root_world_positions'][i])));pe=float(np.max(np.abs(p-Z['first_world_positions'][i])));assert re<5e-7 and pe<5e-7,(f,re,pe)
        actual_g=float(group.scale.z);assert abs(actual_g-float(Z['growth_samples'][i]))<2e-7
        gp=float(ground.data.shape_keys.key_blocks[1].value);assert abs(gp-float(Z['ground_pressure_samples'][i]))<2e-7
        companions=[]
        for j,row in enumerate(J['actual_root0_actors'][1:],1):
            o=bpy.data.objects[row['actor']['name']];tag=f'actor_{j:04d}';F=Z['action_frames'];vals={k:np.asarray([np.interp(f,F,Z[tag+'_'+k][:,n])for n in range(3)])for k in ('location','rotation','scale')}
            if j<4:want=Z[('first','second','third','fourth')[j]+'_world_positions'][i].astype('f8')
            else:
                v=Z[f'legacy_donor_{row["source_variant"]}_positions'].astype('f8');M=np.asarray(Euler(vals['rotation'],'XYZ').to_matrix(),dtype='f8');want=(v*vals['scale'])@M.T+vals['location'];plane=J['fixed_ground_plane_m'];want[:,2]=plane+(want[:,2]-plane)*actual_g
            # An original hide_viewport=True actor is not evaluated by the
            # depsgraph; reading its raw untransformed mesh would be invalid.
            # The original gate and exact keyframes remain authoritative.
            gate=Z[tag+'_gate'];hidden=bool(gate[np.clip(np.searchsorted(gate[:,0],f,side='right')-1,0,len(gate)-1),1])
            a=o.animation_data.action;gcurves=[a.fcurves.find(p,index=0)for p in ('hide_render','hide_viewport')]
            assert all(not fc.mute and bool(fc.evaluate(f)>.5)==hidden for fc in gcurves)
            assert bool(o.hide_render)==hidden and bool(o.hide_viewport)==hidden,(f,o.name,hidden,o.hide_render,o.hide_viewport)
            restored=True
            if hidden:
                assert np.array_equal(vals['scale'],np.zeros(3)),(f,o.name,vals['scale'])
                # Validation-only temporary override of two gate FCurves.
                # No keys, transform curves or saved actor visibility edited.
                try:
                    for fc in gcurves:fc.mute=True
                    o.hide_render=False;o.hide_viewport=False
                    S.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update()
                    assert not o.hide_render and not o.hide_viewport
                    fresh=bpy.context.evaluated_depsgraph_get()
                    evaluated=world(o,fresh)
                finally:
                    for fc in gcurves:fc.mute=False
                    o.hide_render=True;o.hide_viewport=True
                    S.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update()
                    restored=bool(o.hide_render and o.hide_viewport and all(not fc.mute and bool(fc.evaluate(f)>.5) and np.array_equal(fcread(fc,'CONSTANT'),gate)for fc in gcurves))
                    assert restored,(f,o.name,'original gate restoration failed')
            else:
                evaluated=world(o,bpy.context.evaluated_depsgraph_get())
            error=float(np.max(np.abs(evaluated-want)));assert error<3e-6,(f,o.name,error,hidden)
            companions.append(dict(actor=o.name,source_adapter_world_error_m=error,source_gate_hidden=hidden,source_hidden_zero_scale=bool(hidden and np.array_equal(vals['scale'],np.zeros(3))),transient_visibility_override_for_evaluation=hidden,original_gate_restored=restored))
        rows.append(dict(frame=f,green_source=green,root_source_world_error_m=re,first_pinnate_source_world_error_m=pe,companion_source_world_samples=companions,camera_matrix_world=[list(x)for x in S.camera.matrix_world],camera_ortho_scale=float(S.camera.data.ortho_scale)))
    assert all(o.type not in ('MESH',)or not o.modifiers for o in S.objects) and len([o for o in S.objects if o.type=='MESH'])==7
    # Same original-source camera as the independently stocked previous
    # green specimen; never replace the original portrait for this author.
    oldpath=D/'dec28-silk-early-green-one-pair-native-v1/early-source-specimen-stock-receipt.json'
    prev=json.loads(require(oldpath,'30c0cd3d04f7910b82a8a49c76605c3a64a7c9aa697edfe9798d4c8ea18e178d').read_bytes())
    prior=next(x for x in prev['actual_sampled_native_world_rows']if x['frame']==22.)
    assert rows[0]['camera_matrix_world']==prior['camera_matrix_world']and rows[0]['camera_ortho_scale']==prior['camera_ortho_scale']
    S.frame_set(22);return rows
def main(mode,out,mastersha,authorsha,permit):
    assert mode in ('author','stock')and permit=='ROOT_COORDINATED_DEC28_SILK_JOINT_STATIC_F22_V1_'+mode.upper()+'_ONLY'
    J,Z=inputs();master=out/'Persian-Silk-Joint-Static-f22-v1.blend';ar=out/'early-source-specimen-author-receipt.json';stock=out/'early-source-specimen-stock-receipt.json'
    assert bpy.app.version[:3]==(4,3,2)
    if mode=='author':
        assert not master.exists()and not ar.exists()and mastersha=='0'*64 and authorsha=='0'*64
        camera,old=build(J,Z);rows=verify(J,Z,old)
        bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True,relative_remap=False)
        rec=dict(scope='Distinct newly authored editable STATIC f22 only. Actual source belowgrade joint rooted host and four new juvenile donor shapes, source old carrier clocks and original-source camera. No interpolation or full early lifecycle; no historical .blend recovery, native action byte identity to old scene, full lifecycle, app or final art claim.',source_receipt_sha256=REC_SHA,source_archive_sha256=ARR_SHA,actual_fresh_native_author_pass=True,source_visibility_verifier_revision='V2 hidden-zero-size fresh depsgraph evaluation; original visibility FCurves restored and exact',actual_native_master_sha256=sha(master),actual_native_master_bytes=master.stat().st_size,source_camera_key_stat_witness=camera,fresh_source_camera_action_signature=camera_signature(bpy.context.scene.camera),old_donor_witness=old,actual_sampled_native_world_rows=rows)
        ar.write_text(json.dumps(rec,indent=2)+'\n')
    else:
        assert Path(bpy.data.filepath).resolve()==master and sha(master)==mastersha and sha(ar)==authorsha and not stock.exists()
        prior=json.loads(ar.read_bytes());assert prior['actual_native_master_sha256']==mastersha and prior['source_receipt_sha256']==REC_SHA
        rows=verify(J,Z,prior['old_donor_witness']);assert rows==prior['actual_sampled_native_world_rows'] and camera_signature(bpy.context.scene.camera)==prior['fresh_source_camera_action_signature']
        assert sha(master)==mastersha and sha(ar)==authorsha
        stock.write_text(json.dumps(dict(scope='Independent fresh stock reopen of bounded early specimen, no save and no render. No historical native/full lifecycle/photoreal acceptance.',actual_fresh_native_stock_pass=True,actual_native_master_sha256=mastersha,actual_native_author_receipt_sha256=authorsha,source_receipt_sha256=REC_SHA,actual_sampled_native_world_rows=rows),indent=2)+'\n')
if __name__=='__main__':
    mode,opath,mastersha,authorsha,permit=sys.argv[sys.argv.index('--')+1:];main(mode,Path(opath).resolve(),mastersha,authorsha,permit)
