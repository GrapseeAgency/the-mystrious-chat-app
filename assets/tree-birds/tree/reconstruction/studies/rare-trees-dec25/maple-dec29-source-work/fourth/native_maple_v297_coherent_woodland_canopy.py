"""Fresh V297 native mature Japanese Maple diagnostic, root-only.
Author and independent reopened stock verification must be distinct runs.
No historical native recovery, no lifecycle or photorealism claim.
"""
import argparse,hashlib,json,math,sys,struct
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector,Matrix

def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return (json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def payload(dir,expected):
    a=(dir/'maple-coherent-mature-payload-v297-proof.json').read_bytes();assert H(a)==expected;P=json.loads(a);assert P['actual_old_leaf_count']==3414 and P['actual_total_leaves']==4800 and P['actual_new_fine_branchlet_count']==380 and P['actual_source_full_crown_exposure_actor_count']==4800 and not P['actual_current_source_full_crown_exposure_pending'] and P['prior_V189_full_crown_hold_unchanged'] and P['actual_terrain_faces']==276289 and P['actual_terrain_vertices']==277092 and P['actual_existing_grade_litter_exact'] and P['actual_prior_V212_payload_sha256']=='1c586018b7cd72324460a1d8057a7fbf8518347ed835d59997ec9afcb3303b25' and P['actual_prior_V231_payload_sha256']=='24732b3ffc91b67147414556448d6443766f0900b28982d29d574f096a064718' and P['actual_grass_blades']==2112 and P['actual_grass_tufts']==228 and P['actual_existing_all_V231_source_files_exact'] and P['actual_total_fine_branchlet_count']==459 and P['actual_collar_changed_vertices']==168 and P['actual_edaphic_count']==277092 and P['actual_edaphic_source_geometry_exact'] and P['actual_old_V254_leaf_geometry_exact'] and P['actual_old_V254_habitat_exact'] and P['actual_original_V260_payload_sha256']=='2a2e8f9acdd39327196e4007f3d924dd267d58e77a87cad8fcc307016052deaa' and P['actual_original_V260_leaf_geometry_exact'] and P['actual_original_V260_wood_positions_exact'] and P['actual_original_V260_habitat_exact'] and P['actual_new_V281_source_actors']==234 and P['actual_new_V2911_source_actors']==120;files=P['source_files']
    for k,v in files.items():
        b=(dir/k).read_bytes();assert len(b)==v['bytes'] and H(b)==v['sha256'],k
    return P
def array(dir,n,d):return np.fromfile(dir/n,d)
def build(dir,key,name,materials):
    v=array(dir,key+'-vertices.f32','<f4');loops=array(dir,key+'-loops.i32','<i4');start=array(dir,key+'-polygon-start.i32','<i4');total=array(dir,key+'-polygon-total.i32','<i4')
    assert len(v)%3==0 and len(start)==len(total) and len(loops)==int(total.sum())
    mesh=bpy.data.meshes.new(name+' exact V297');mesh.vertices.add(len(v)//3);mesh.vertices.foreach_set('co',v);mesh.loops.add(len(loops));mesh.loops.foreach_set('vertex_index',loops);mesh.polygons.add(len(start));mesh.polygons.foreach_set('loop_start',start);mesh.polygons.foreach_set('loop_total',total);mesh.update(calc_edges=True)
    obj=bpy.data.objects.new(name,mesh);bpy.context.scene.collection.objects.link(obj)
    for m in materials:mesh.materials.append(m)
    return obj
def attr(mesh,name,d,domain,values,field='value'):
    a=mesh.attributes.new(name,d,domain);a.data.foreach_set(field,values);return a
def mat(name,color,roughness=.65):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*color,1);b.inputs['Roughness'].default_value=roughness;return m
def nodes(m):
    n=m.node_tree.nodes;return n,m.node_tree.links,n.get('Principled BSDF')
def attribute(n,name):
    a=n.new('ShaderNodeAttribute');a.attribute_name=name;return a.outputs['Fac']
def bark():
    # Subtle anisotropic cork grain in metric coordinates, dark patches rather
    # than smooth grey paint. Age and true measured local radius vary the grade.
    m=mat('Acer brown-grey living bark',(.12,.087,.055),.83);n,l,b=nodes(m)
    age=attribute(n,'actual_cambial_age');sub=n.new('ShaderNodeMapRange');l.new(age,sub.inputs['Value']);sub.inputs['From Min'].default_value=2;sub.inputs['From Max'].default_value=25;sub.inputs['To Min'].default_value=.08;sub.inputs['To Max'].default_value=.67
    coords=n.new('ShaderNodeTexCoord');vec=n.new('ShaderNodeVectorMath');vec.operation='MULTIPLY';vec.inputs[1].default_value=(95,95,19);l.new(coords.outputs['Object'],vec.inputs[0]);noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=1;noise.inputs['Detail'].default_value=4;l.new(vec.outputs[0],noise.inputs['Vector'])
    ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.24;ramp.color_ramp.elements[0].color=(.042,.026,.014,1);ramp.color_ramp.elements[1].position=.78;ramp.color_ramp.elements[1].color=(.25,.20,.14,1);l.new(noise.outputs['Fac'],ramp.inputs[0])
    mix=n.new('ShaderNodeMixRGB');l.new(sub.outputs['Result'],mix.inputs[0]);mix.inputs[1].default_value=(.095,.08,.037,1);l.new(ramp.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],b.inputs['Base Color'])
    radius=attribute(n,'actual_radius');relief=n.new('ShaderNodeMapRange');l.new(radius,relief.inputs['Value']);relief.inputs['From Min'].default_value=.002;relief.inputs['From Max'].default_value=.15;relief.inputs['To Min'].default_value=.00008;relief.inputs['To Max'].default_value=.0013;coarse=n.new('ShaderNodeMapRange');l.new(radius,coarse.inputs['Value']);coarse.inputs['From Min'].default_value=.002;coarse.inputs['From Max'].default_value=.15;coarse.inputs['To Min'].default_value=.48;coarse.inputs['To Max'].default_value=.88;l.new(coarse.outputs['Result'],b.inputs['Roughness']);bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.22;l.new(relief.outputs['Result'],bump.inputs['Distance']);l.new(noise.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs[0],b.inputs['Normal']);return m
def leaf():
    m=mat('Acer actual summer blade',(.055,.13,.021),.52);n,l,b=nodes(m);pig=attribute(n,'inherited_chlorophyll');v=attribute(n,'source_vein');scale=attribute(n,'inherited_roughness')
    ramp=n.new('ShaderNodeValToRGB');scale_pig=n.new('ShaderNodeMapRange');l.new(pig,scale_pig.inputs['Value']);scale_pig.inputs['From Min'].default_value=.96;scale_pig.inputs['From Max'].default_value=1.04;ramp.color_ramp.elements[0].position=0;ramp.color_ramp.elements[0].color=(.10,.24,.027,1);ramp.color_ramp.elements[1].position=1;ramp.color_ramp.elements[1].color=(.028,.118,.010,1);l.new(scale_pig.outputs['Result'],ramp.inputs[0]);mix=n.new('ShaderNodeMixRGB');l.new(v,mix.inputs[0]);l.new(ramp.outputs[0],mix.inputs[1]);mix.inputs[2].default_value=(.21,.28,.068,1);l.new(mix.outputs[0],b.inputs['Base Color'])
    rough=n.new('ShaderNodeMath');rough.operation='MULTIPLY';rough.inputs[1].default_value=.54;l.new(scale,rough.inputs[0]);l.new(rough.outputs[0],b.inputs['Roughness'])
    bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.16;bump.inputs['Distance'].default_value=.00012;l.new(v,bump.inputs['Height']);l.new(bump.outputs[0],b.inputs['Normal']);tr=n.new('ShaderNodeBsdfTranslucent');l.new(mix.outputs[0],tr.inputs['Color']);out=n.get('Material Output');mshade=n.new('ShaderNodeMixShader');mshade.inputs[0].default_value=.18;l.new(b.outputs['BSDF'],mshade.inputs[1]);l.new(tr.outputs[0],mshade.inputs[2]);l.new(mshade.outputs[0],out.inputs['Surface']);return m
def soil():
    # Actual source metric edaphic fields control the realistic damp humus /
    # moss / exposed mineral mix; small-scale noise only supplies soil grain.
    m=mat('Measured grade woodland mineral soil',(.12,.075,.034),.92);n,l,b=nodes(m);wet=attribute(n,'terrain_actual_moisture');org=attribute(n,'terrain_actual_organic_cover');moss=attribute(n,'terrain_actual_moss_cover');mineral=attribute(n,'terrain_actual_mineral_exposure');slope=attribute(n,'terrain_actual_slope')
    xyz=n.new('ShaderNodeTexCoord');grain=n.new('ShaderNodeTexNoise');grain.inputs['Scale'].default_value=38;grain.inputs['Detail'].default_value=3;l.new(xyz.outputs['Object'],grain.inputs['Vector'])
    hum=n.new('ShaderNodeValToRGB');hum.color_ramp.elements[0].color=(.19,.135,.076,1);hum.color_ramp.elements[1].color=(.043,.028,.013,1);l.new(org,hum.inputs[0]);fine=n.new('ShaderNodeValToRGB');fine.color_ramp.elements[0].color=(.45,.37,.24,1);fine.color_ramp.elements[1].color=(.91,.87,.72,1);l.new(grain.outputs['Fac'],fine.inputs[0]);m0=n.new('ShaderNodeMixRGB');m0.blend_type='MULTIPLY';m0.inputs[0].default_value=.7;l.new(hum.outputs[0],m0.inputs[1]);l.new(fine.outputs[0],m0.inputs[2])
    mossr=n.new('ShaderNodeValToRGB');mossr.color_ramp.elements[0].position=.08;mossr.color_ramp.elements[0].color=(.075,.081,.026,1);mossr.color_ramp.elements[1].position=.72;mossr.color_ramp.elements[1].color=(.12,.19,.046,1);l.new(wet,mossr.inputs[0]);mf=n.new('ShaderNodeMath');mf.operation='MULTIPLY';l.new(moss,mf.inputs[0]);mf.inputs[1].default_value=.85;mx=n.new('ShaderNodeMixRGB');l.new(mf.outputs[0],mx.inputs[0]);l.new(m0.outputs[0],mx.inputs[1]);l.new(mossr.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],b.inputs['Base Color'])
    r=n.new('ShaderNodeMapRange');l.new(wet,r.inputs['Value']);r.inputs['From Min'].default_value=.22;r.inputs['From Max'].default_value=.81;r.inputs['To Min'].default_value=.95;r.inputs['To Max'].default_value=.68;l.new(r.outputs['Result'],b.inputs['Roughness']);rel=n.new('ShaderNodeMapRange');l.new(mineral,rel.inputs['Value']);rel.inputs['From Min'].default_value=.13;rel.inputs['From Max'].default_value=.91;rel.inputs['To Min'].default_value=.002;rel.inputs['To Max'].default_value=.009;bu=n.new('ShaderNodeBump');l.new(rel.outputs['Result'],bu.inputs['Distance']);bu.inputs['Strength'].default_value=.31;l.new(grain.outputs['Fac'],bu.inputs['Height']);l.new(bu.outputs[0],b.inputs['Normal']);return m

def dry_litter():
    m=mat('Acer previous-year physical dry litter',(.13,.065,.025),.88);n,l,b=nodes(m);d=attribute(n,'actual_local_dry_variation');r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.3;r.color_ramp.elements[0].color=(.060,.032,.012,1);r.color_ramp.elements[1].position=1;r.color_ramp.elements[1].color=(.27,.139,.047,1);l.new(d,r.inputs[0]);l.new(r.outputs[0],b.inputs['Base Color']);return m
def grass_material():
    m=mat('Woodland actual sedge blade',(.12,.21,.055),.72);n,l,b=nodes(m);h=attribute(n,'grass_height');moist=attribute(n,'grass_moisture');variation=attribute(n,'grass_variation');r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(.067,.055,.015,1);r.color_ramp.elements[0].position=.02;r.color_ramp.elements[1].color=(.16,.24,.053,1);r.color_ramp.elements[1].position=.90;e=r.color_ramp.elements.new(.34);e.color=(.052,.135,.027,1);e=r.color_ramp.elements.new(.67);e.color=(.078,.184,.035,1);l.new(h,r.inputs[0]);mix=n.new('ShaderNodeMixRGB');mix.blend_type='MIX';l.new(moist,mix.inputs[0]);mix.inputs[1].default_value=(.12,.132,.034,1);l.new(r.outputs[0],mix.inputs[2]);shade=n.new('ShaderNodeMath');shade.operation='MULTIPLY_ADD';l.new(variation,shade.inputs[0]);shade.inputs[1].default_value=.22;shade.inputs[2].default_value=.86;m0=n.new('ShaderNodeMixRGB');m0.blend_type='MULTIPLY';m0.inputs[0].default_value=.8;l.new(mix.outputs[0],m0.inputs[1]);l.new(shade.outputs[0],m0.inputs[2]);l.new(m0.outputs[0],b.inputs['Base Color']);b.inputs['Specular IOR Level'].default_value=.19;tr=n.new('ShaderNodeBsdfTranslucent');l.new(m0.outputs[0],tr.inputs['Color']);mx=n.new('ShaderNodeMixShader');mx.inputs[0].default_value=.12;l.new(b.outputs['BSDF'],mx.inputs[1]);l.new(tr.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],n.get('Material Output').inputs['Surface']);return m
def view(obj,wood):
    scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=False;scene.render.resolution_x=640;scene.render.resolution_y=900;scene.render.resolution_percentage=100
    V=np.empty(len(obj.data.vertices)*3,'f4');obj.data.vertices.foreach_get('co',V);W=np.empty(len(wood.data.vertices)*3,'f4');wood.data.vertices.foreach_get('co',W);V=np.concatenate((V.reshape(-1,3),W.reshape(-1,3)));lo=V.min(0);hi=V.max(0);origin=(lo+hi)/2;origin[2]=hi[2]*.49;az=math.radians(36);el=math.radians(7);direction=np.array([math.cos(az)*math.cos(el),math.sin(az)*math.cos(el),math.sin(el)]);side=np.array([-math.sin(az),math.cos(az),0]);up=np.cross(direction,side)
    width=np.ptp(V@side);height=np.ptp(V@up);distance=max(width,height)*2.5;cam=bpy.data.cameras.new('Whole mature evidence fixed');ob=bpy.data.objects.new('Whole mature evidence fixed',cam);scene.collection.objects.link(ob);ob.location=origin+direction*distance;ob.rotation_euler=(Vector(origin)-ob.location).to_track_quat('-Z','Y').to_euler();cam.type='ORTHO';cam.ortho_scale=max(height,width*832/432)*1.15;cam.clip_end=1000;scene.camera=ob
    prior=Path('/workspace/scratch/95c7f6fd97aa/maple-dec29-v1981-fresh-mature-diagnostic-v1/actual-stock.json')
    receipt=Path('/workspace/scratch/95c7f6fd97aa/maple-dec29-v1981-fresh-mature-diagnostic-v1/stock-seal.json');r=json.loads(receipt.read_bytes());assert H(receipt.read_bytes())=='3ed2f005277f2a0f169134928e34a19cb6711ae744101fee6b9d377f58d7b4dc' and H(prior.read_bytes())==r['stock_receipt_sha256'];previous=json.loads(prior.read_bytes())['scene_custody'];ob.matrix_world=Matrix(previous['camera_matrix']);cam.ortho_scale=previous['ortho_scale'];bpy.context.view_layer.update()
    assert np.max(np.abs(np.asarray(ob.matrix_world)-np.asarray(previous['camera_matrix'])))<1e-6 and abs(float(cam.ortho_scale)-previous['ortho_scale'])<1e-6
    ray=Path('/workspace/scratch/95c7f6fd97aa/maple-dec29-source-work/fourth/maple-v2441-actual-camera-grade-ray-proof.json').read_bytes();assert H(ray)=='5f7d8434196543a99c6e15f2b609ece4ec3ed320d7676e3f2022902d5738cbe8';R=json.loads(ray);assert np.array_equal(np.asarray(ob.matrix_world),np.asarray(R['actual_old_camera_matrix'])) and cam.ortho_scale==R['actual_ortho_scale'];oldm=np.asarray(ob.matrix_world).copy();ob.location=Vector(tuple(R['actual_new_camera_matrix'][i][3]for i in range(3)));bpy.context.view_layer.update();newm=np.asarray(ob.matrix_world);assert np.array_equal(newm[:3,:3],oldm[:3,:3]) and np.max(np.abs(newm-np.asarray(R['actual_new_camera_matrix'])))<8e-6 and cam.clip_end==1000 and cam.clip_start<=.100001

    world=bpy.data.worlds.new('Neutral overcast evidence');world.use_nodes=True;world.node_tree.nodes.get('Background').inputs[0].default_value=(.72,.79,.82,1);world.node_tree.nodes.get('Background').inputs[1].default_value=.5;scene.world=world
    sun=bpy.data.lights.new('Soft side sunlight','SUN');sun.energy=2;sun.angle=.17;o=bpy.data.objects.new('Soft side sunlight',sun);scene.collection.objects.link(o);o.rotation_euler=(.52,-.47,.75);scene.view_settings.view_transform='AgX'
def verify(dir,P):
    objects={'wood':'Actual welded wood','leaf':'Actual mature green leaves','actual-terrain':'Actual source grade','litter':'Actual previous-year physically seated litter','grass':'Actual rooted woodland grass blades'}
    out={}
    for key,name in objects.items():
        o=bpy.data.objects[name];m=o.data;z={}
        for file,seq,field,d,size in [(key+'-vertices.f32',m.vertices,'co','<f4',len(m.vertices)*3),(key+'-loops.i32',m.loops,'vertex_index','<i4',len(m.loops)),(key+'-polygon-start.i32',m.polygons,'loop_start','<i4',len(m.polygons)),(key+'-polygon-total.i32',m.polygons,'loop_total','<i4',len(m.polygons))]:
            buf=np.empty(size,d);seq.foreach_get(field,buf);h=H(buf.tobytes());assert h==P['source_files'][file]['sha256'],(name,file,h);z[file]=h
        assert tuple(o.location)==(0,0,0) and tuple(o.scale)==(1,1,1) and tuple(o.rotation_euler)==(0,0,0)
        out[key]=z
    def check(name,key,domain,file,field='value',column=None,width=4):
        m=bpy.data.objects[name].data;data=m.attributes[key];assert data.domain==domain;expected=array(dir,file,'<i4' if data.data_type=='INT' else '<f4');expected=expected.reshape(-1,width)[:,column] if column is not None else expected;actual=np.empty(len(data.data),expected.dtype);data.data.foreach_get(field,actual);assert np.array_equal(actual,expected),key;return H(actual.tobytes())
    attrsec={};w='Actual welded wood';l='Actual mature green leaves'
    for a,f in [('actual_owner','wood-owner.i32'),('actual_cambial_age','wood-age.f32'),('actual_radius','wood-radius.f32')]:attrsec[a]=check(w,a,'POINT',f)
    for a,f,d in [('actual_actor','leaf-actor.i32','POINT'),('actual_face_actor','leaf-face-actor.i32','FACE'),('source_vein','leaf-real-vein-mask.f32','POINT')]:attrsec[a]=check(l,a,d,f)
    for i,a in enumerate(['inherited_chlorophyll','inherited_anthocyanin','inherited_carotenoid','inherited_roughness']):attrsec[a]=check(l,a,'POINT','leaf-inherited-model-pigment.f32',column=i)
    m=bpy.data.objects[l].data;role=np.empty(len(m.polygons),'i4');m.polygons.foreach_get('material_index',role);assert np.array_equal(role,array(dir,'leaf-role.u8','u1'))
    m0=bpy.data.objects['Actual previous-year physically seated litter'].data;attrsec['actual_litter_actor']=check('Actual previous-year physically seated litter','actual_litter_actor','POINT','litter-actor.i32');attrsec['actual_local_dry_variation']=check('Actual previous-year physically seated litter','actual_local_dry_variation','POINT','litter-dry.f32');r0=np.empty(len(m0.polygons),'i4');m0.polygons.foreach_get('material_index',r0);assert np.array_equal(r0,array(dir,'litter-role.u8','u1'))
    g='Actual rooted woodland grass blades'
    for a,f in [('grass_actor','grass-actor.i32'),('grass_height','grass-height.f32'),('grass_moisture','grass-moisture.f32'),('grass_variation','grass-variation.f32')]:attrsec[a]=check(g,a,'POINT',f)
    for i,a in enumerate(('moisture','organic_cover','moss_cover','mineral_exposure','slope')):attrsec['terrain_actual_'+a]=check('Actual source grade','terrain_actual_'+a,'POINT','terrain-edaphic-fields.f32',column=i,width=5)
    return dict(geometry=out,attributes=attrsec,leaf_face_material_roles=H(role.astype('u1').tobytes()),litter_face_material_roles=H(r0.astype('u1').tobytes()))
def scene_custody():
    S=bpy.context.scene;bpy.context.view_layer.update()
    def val(v):
        if isinstance(v,(str,bool,int,float)):return v
        try:return [float(x)for x in v]
        except (TypeError,ValueError):return None
    materials={}
    for name in ('Acer brown-grey living bark','Acer actual summer blade','Living maple petiole','Measured grade woodland mineral soil','Acer previous-year physical dry litter','Acer dry previous-year petiole','Woodland actual sedge blade'):
        m=bpy.data.materials[name];N=m.node_tree.nodes
        nodes=[]
        for n in sorted(N,key=lambda n:n.name):
            row=dict(name=n.name,type=n.bl_idname,inputs=[(x.identifier,val(x.default_value))for x in n.inputs if hasattr(x,'default_value')])
            for k in ('attribute_name','operation','blend_type','noise_dimensions','interpolation_type','clamp'):
                if hasattr(n,k):row[k]=val(getattr(n,k))
            if hasattr(n,'color_ramp'):row['color_ramp']=[(float(e.position),list(e.color))for e in n.color_ramp.elements]
            nodes.append(row)
        materials[name]=dict(nodes=nodes,links=sorted((x.from_node.name,x.from_socket.identifier,x.to_node.name,x.to_socket.identifier)for x in m.node_tree.links))
    assert not bpy.data.libraries and not bpy.data.actions and all(i.type=='RENDER_RESULT' for i in bpy.data.images)
    assert not bpy.context.preferences.filepaths.use_scripts_auto_execute
    assert all(not o.animation_data and not o.modifiers and not o.constraints for o in bpy.data.objects)
    assert len(bpy.data.objects)==7 and S.camera and S.camera.data.type=='ORTHO'
    graph=dict(materials=materials,object_material_slots={o.name:[x.material.name for x in o.material_slots]for o in bpy.data.objects if o.type=='MESH'},camera_matrix=[list(r)for r in S.camera.matrix_world],ortho_scale=float(S.camera.data.ortho_scale),clip=[float(S.camera.data.clip_start),float(S.camera.data.clip_end)],light_matrix=[list(r)for r in bpy.data.objects['Soft side sunlight'].matrix_world],light_energy=float(bpy.data.lights['Soft side sunlight'].energy),light_angle=float(bpy.data.lights['Soft side sunlight'].angle),world_color=list(S.world.node_tree.nodes.get('Background').inputs[0].default_value),world_strength=float(S.world.node_tree.nodes.get('Background').inputs[1].default_value))
    return dict(scene_graph_sha256=H(raw(graph)),camera_matrix=graph['camera_matrix'],ortho_scale=graph['ortho_scale'],object_material_slots=graph['object_material_slots'])

def main(mode,dir,proof,master,receipt,author=None,stock=None,render_dir=None):
    P=payload(dir,proof)
    if mode=='author':
        assert not master.exists() and not receipt.exists();bpy.ops.wm.read_factory_settings(use_empty=True);w=build(dir,'wood','Actual welded wood',[bark()]);l=build(dir,'leaf','Actual mature green leaves',[mat('Living maple petiole',(.19,.11,.032),.58),leaf()]);g=build(dir,'actual-terrain','Actual source grade',[soil()]);lt=build(dir,'litter','Actual previous-year physically seated litter',[mat('Acer dry previous-year petiole',(.09,.04,.013),.86),dry_litter()]);attr(lt.data,'actual_litter_actor','INT','POINT',array(dir,'litter-actor.i32','<i4'));attr(lt.data,'actual_local_dry_variation','FLOAT','POINT',array(dir,'litter-dry.f32','<f4'));lt.data.polygons.foreach_set('material_index',array(dir,'litter-role.u8','u1').astype('i4'));lt.data.polygons.foreach_set('use_smooth',np.ones(len(lt.data.polygons),'?'))
        field0=array(dir,'terrain-edaphic-fields.f32','<f4').reshape(-1,5);
        for i,a in enumerate(('moisture','organic_cover','moss_cover','mineral_exposure','slope')):attr(g.data,'terrain_actual_'+a,'FLOAT','POINT',field0[:,i].copy())
        g0=build(dir,'grass','Actual rooted woodland grass blades',[grass_material()]);
        for a,f,d in [('grass_actor','grass-actor.i32','INT'),('grass_height','grass-height.f32','FLOAT'),('grass_moisture','grass-moisture.f32','FLOAT'),('grass_variation','grass-variation.f32','FLOAT')]:attr(g0.data,a,d,'POINT',array(dir,f,'<i4'if d=='INT'else'<f4'))
        g0.data.polygons.foreach_set('use_smooth',np.ones(len(g0.data.polygons),'?'))
        for a,f,d in [('actual_owner','wood-owner.i32','INT'),('actual_cambial_age','wood-age.f32','FLOAT'),('actual_radius','wood-radius.f32','FLOAT')]:attr(w.data,a,d,'POINT',array(dir,f,'<i4'if d=='INT'else'<f4'))
        for a,f,d,domain in [('actual_actor','leaf-actor.i32','INT','POINT'),('actual_face_actor','leaf-face-actor.i32','INT','FACE'),('source_vein','leaf-real-vein-mask.f32','FLOAT','POINT')]:attr(l.data,a,d,domain,array(dir,f,'<i4'if d=='INT'else'<f4'))
        field=array(dir,'leaf-inherited-model-pigment.f32','<f4').reshape(-1,4)
        for i,a in enumerate(['inherited_chlorophyll','inherited_anthocyanin','inherited_carotenoid','inherited_roughness']):attr(l.data,a,'FLOAT','POINT',field[:,i].copy())
        l.data.polygons.foreach_set('material_index',array(dir,'leaf-role.u8','u1').astype('i4'));w.data.polygons.foreach_set('use_smooth',np.ones(len(w.data.polygons),'?'));l.data.polygons.foreach_set('use_smooth',np.ones(len(l.data.polygons),'?'));view(l,w)
        q=verify(dir,P);q['scene_custody']=scene_custody();bpy.context.scene['actual_source_proof_sha256']=proof;bpy.context.scene['scope']='Fresh mature diagnostic; exact source custody only; no lifecycle or optical acceptance';bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True)
    elif mode=='render':
        assert render_dir and render_dir.is_dir() and not(render_dir/'actual.png').exists() and author and stock
        m=H(master.read_bytes());a=json.loads(author.read_bytes());t=json.loads(stock.read_bytes());assert a['mode']=='author'and t['mode']=='stock'and a['master_sha256']==t['master_sha256']==m and a['source_payload_proof_sha256']==t['source_payload_proof_sha256']==proof and all(a[k]==t[k] for k in ('geometry','attributes','leaf_face_material_roles','litter_face_material_roles','scene_custody'))
        bpy.ops.wm.open_mainfile(filepath=str(master),load_ui=False);assert bpy.context.scene['actual_source_proof_sha256']==proof
        q=verify(dir,P);q['scene_custody']=scene_custody();assert all(q[k]==a[k] for k in q)
        S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=8;S.cycles.seed=291;S.cycles.use_denoising=False;S.render.resolution_x=432;S.render.resolution_y=832;S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.color_depth='8';S.render.film_transparent=False;S.camera.data.dof.use_dof=False
        dst=render_dir/'actual.png';S.render.filepath=str(dst);bpy.ops.render.render(write_still=True)
        assert H(master.read_bytes())==m
        b=dst.read_bytes();assert b[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',b[16:24])==(432,832) and b[24:26]==b'\x08\x02'
        q.update(actual_native_render_completed=True,actual_image_sha256=H(b),actual_image_bytes=len(b),actual_samples=8,actual_denoising=False,actual_size=[432,832],actual_author_receipt_sha256=H(author.read_bytes()),actual_stock_receipt_sha256=H(stock.read_bytes()),art_accepted=False,continuous_lifecycle_qualified=False)
    else:
        assert master.is_file() and not receipt.exists();bpy.ops.wm.open_mainfile(filepath=str(master),load_ui=False);assert bpy.context.scene['actual_source_proof_sha256']==proof;q=verify(dir,P);q['scene_custody']=scene_custody()
    q.update(mode=mode,master_sha256=H(master.read_bytes()),source_payload_proof_sha256=proof,actual_source_leaf_count=P['actual_total_leaves'],scope='Source custody only, mature diagnostic, full lifecycle/art held');receipt.write_bytes(raw(q));print(q,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=('author','stock','render'));p.add_argument('dir',type=Path);p.add_argument('proof');p.add_argument('master',type=Path);p.add_argument('receipt',type=Path);p.add_argument('--author',type=Path);p.add_argument('--stock',type=Path);p.add_argument('--render-dir',type=Path);p.add_argument('--permit',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);assert a.permit=='ROOT_MAPLE_V297_'+a.mode.upper()+'_CHILD_ONLY';main(a.mode,a.dir,a.proof,a.master,a.receipt,a.author,a.stock,a.render_dir)
