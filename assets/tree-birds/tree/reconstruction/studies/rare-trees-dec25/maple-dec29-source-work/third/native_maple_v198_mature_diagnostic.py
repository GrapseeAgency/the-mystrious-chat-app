"""Fresh V198 native mature Japanese Maple diagnostic, root-only.
Author and independent reopened stock verification must be distinct runs.
No historical native recovery, no lifecycle or photorealism claim.
"""
import argparse,hashlib,json,math,sys
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector

def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return (json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def payload(dir,expected):
    a=(dir/'maple-coherent-mature-payload-v198-proof.json').read_bytes();assert H(a)==expected;P=json.loads(a);assert P['actual_old_adult_count']==1920 and P['prior_V189_full_crown_hold_unchanged'];files=P['source_files']
    for k,v in files.items():
        b=(dir/k).read_bytes();assert len(b)==v['bytes'] and H(b)==v['sha256'],k
    return P
def array(dir,n,d):return np.fromfile(dir/n,d)
def build(dir,key,name,materials):
    v=array(dir,key+'-vertices.f32','<f4');loops=array(dir,key+'-loops.i32','<i4');start=array(dir,key+'-polygon-start.i32','<i4');total=array(dir,key+'-polygon-total.i32','<i4')
    assert len(v)%3==0 and len(start)==len(total) and len(loops)==int(total.sum())
    mesh=bpy.data.meshes.new(name+' exact V198');mesh.vertices.add(len(v)//3);mesh.vertices.foreach_set('co',v);mesh.loops.add(len(loops));mesh.loops.foreach_set('vertex_index',loops);mesh.polygons.add(len(start));mesh.polygons.foreach_set('loop_start',start);mesh.polygons.foreach_set('loop_total',total);mesh.update(calc_edges=True)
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
    ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.7;ramp.color_ramp.elements[0].color=(.105,.21,.033,1);ramp.color_ramp.elements[1].position=1;ramp.color_ramp.elements[1].color=(.026,.095,.008,1);l.new(pig,ramp.inputs[0]);mix=n.new('ShaderNodeMixRGB');l.new(v,mix.inputs[0]);l.new(ramp.outputs[0],mix.inputs[1]);mix.inputs[2].default_value=(.21,.28,.068,1);l.new(mix.outputs[0],b.inputs['Base Color'])
    rough=n.new('ShaderNodeMath');rough.operation='MULTIPLY';rough.inputs[1].default_value=.54;l.new(scale,rough.inputs[0]);l.new(rough.outputs[0],b.inputs['Roughness'])
    bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.16;bump.inputs['Distance'].default_value=.00012;l.new(v,bump.inputs['Height']);l.new(bump.outputs[0],b.inputs['Normal']);return m
def soil():
    m=mat('Measured grade woodland mineral soil',(.12,.075,.034),.92);n,l,b=nodes(m);xyz=n.new('ShaderNodeTexCoord');q=n.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=32;q.inputs['Detail'].default_value=3;l.new(xyz.outputs['Object'],q.inputs['Vector']);r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(.042,.025,.012,1);r.color_ramp.elements[1].color=(.16,.116,.064,1);l.new(q.outputs['Fac'],r.inputs[0]);l.new(r.outputs[0],b.inputs['Base Color']);bu=n.new('ShaderNodeBump');bu.inputs['Distance'].default_value=.008;bu.inputs['Strength'].default_value=.28;l.new(q.outputs['Fac'],bu.inputs['Height']);l.new(bu.outputs[0],b.inputs['Normal']);return m
def view(obj,wood):
    scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=True;scene.render.resolution_x=640;scene.render.resolution_y=900;scene.render.resolution_percentage=100
    V=np.empty(len(obj.data.vertices)*3,'f4');obj.data.vertices.foreach_get('co',V);W=np.empty(len(wood.data.vertices)*3,'f4');wood.data.vertices.foreach_get('co',W);V=np.concatenate((V.reshape(-1,3),W.reshape(-1,3)));lo=V.min(0);hi=V.max(0);origin=(lo+hi)/2;origin[2]=hi[2]*.49;az=math.radians(36);el=math.radians(7);direction=np.array([math.cos(az)*math.cos(el),math.sin(az)*math.cos(el),math.sin(el)]);side=np.array([-math.sin(az),math.cos(az),0]);up=np.cross(direction,side)
    width=np.ptp(V@side);height=np.ptp(V@up);distance=max(width,height)*2.5;cam=bpy.data.cameras.new('Whole mature evidence fixed');ob=bpy.data.objects.new('Whole mature evidence fixed',cam);scene.collection.objects.link(ob);ob.location=origin+direction*distance;ob.rotation_euler=(Vector(origin)-ob.location).to_track_quat('-Z','Y').to_euler();cam.type='ORTHO';cam.ortho_scale=max(height,width*900/640)*1.15;cam.clip_end=1000;scene.camera=ob
    world=bpy.data.worlds.new('Neutral overcast evidence');world.use_nodes=True;world.node_tree.nodes.get('Background').inputs[0].default_value=(.72,.79,.82,1);world.node_tree.nodes.get('Background').inputs[1].default_value=.5;scene.world=world
    sun=bpy.data.lights.new('Soft side sunlight','SUN');sun.energy=2;sun.angle=.17;o=bpy.data.objects.new('Soft side sunlight',sun);scene.collection.objects.link(o);o.rotation_euler=(.52,-.47,.75);scene.view_settings.view_transform='AgX'
def verify(dir,P):
    objects={'wood':'Actual welded wood','leaf':'Actual mature green leaves','actual-terrain':'Actual source grade'}
    out={}
    for key,name in objects.items():
        o=bpy.data.objects[name];m=o.data;z={}
        for file,seq,field,d,size in [(key+'-vertices.f32',m.vertices,'co','<f4',len(m.vertices)*3),(key+'-loops.i32',m.loops,'vertex_index','<i4',len(m.loops)),(key+'-polygon-start.i32',m.polygons,'loop_start','<i4',len(m.polygons)),(key+'-polygon-total.i32',m.polygons,'loop_total','<i4',len(m.polygons))]:
            buf=np.empty(size,d);seq.foreach_get(field,buf);h=H(buf.tobytes());assert h==P['source_files'][file]['sha256'],(name,file,h);z[file]=h
        assert tuple(o.location)==(0,0,0) and tuple(o.scale)==(1,1,1) and tuple(o.rotation_euler)==(0,0,0)
        out[key]=z
    def check(name,key,domain,file,field='value',column=None):
        m=bpy.data.objects[name].data;data=m.attributes[key];assert data.domain==domain;expected=array(dir,file,'<i4' if data.data_type=='INT' else '<f4');expected=expected.reshape(-1,4)[:,column] if column is not None else expected;actual=np.empty(len(data.data),expected.dtype);data.data.foreach_get(field,actual);assert np.array_equal(actual,expected),key;return H(actual.tobytes())
    attrsec={};w='Actual welded wood';l='Actual mature green leaves'
    for a,f in [('actual_owner','wood-owner.i32'),('actual_cambial_age','wood-age.f32'),('actual_radius','wood-radius.f32')]:attrsec[a]=check(w,a,'POINT',f)
    for a,f,d in [('actual_actor','leaf-actor.i32','POINT'),('actual_face_actor','leaf-face-actor.i32','FACE'),('source_vein','leaf-real-vein-mask.f32','POINT')]:attrsec[a]=check(l,a,d,f)
    for i,a in enumerate(['inherited_chlorophyll','inherited_anthocyanin','inherited_carotenoid','inherited_roughness']):attrsec[a]=check(l,a,'POINT','leaf-inherited-model-pigment.f32',column=i)
    m=bpy.data.objects[l].data;role=np.empty(len(m.polygons),'i4');m.polygons.foreach_get('material_index',role);assert np.array_equal(role,array(dir,'leaf-role.u8','u1'))
    return dict(geometry=out,attributes=attrsec,leaf_face_material_roles=H(role.astype('u1').tobytes()))
def main(mode,dir,proof,master,receipt):
    P=payload(dir,proof)
    if mode=='author':
        assert not master.exists() and not receipt.exists();bpy.ops.wm.read_factory_settings(use_empty=True);w=build(dir,'wood','Actual welded wood',[bark()]);l=build(dir,'leaf','Actual mature green leaves',[mat('Living maple petiole',(.19,.11,.032),.58),leaf()]);g=build(dir,'actual-terrain','Actual source grade',[soil()])
        for a,f,d in [('actual_owner','wood-owner.i32','INT'),('actual_cambial_age','wood-age.f32','FLOAT'),('actual_radius','wood-radius.f32','FLOAT')]:attr(w.data,a,d,'POINT',array(dir,f,'<i4'if d=='INT'else'<f4'))
        for a,f,d,domain in [('actual_actor','leaf-actor.i32','INT','POINT'),('actual_face_actor','leaf-face-actor.i32','INT','FACE'),('source_vein','leaf-real-vein-mask.f32','FLOAT','POINT')]:attr(l.data,a,d,domain,array(dir,f,'<i4'if d=='INT'else'<f4'))
        field=array(dir,'leaf-inherited-model-pigment.f32','<f4').reshape(-1,4)
        for i,a in enumerate(['inherited_chlorophyll','inherited_anthocyanin','inherited_carotenoid','inherited_roughness']):attr(l.data,a,'FLOAT','POINT',field[:,i].copy())
        l.data.polygons.foreach_set('material_index',array(dir,'leaf-role.u8','u1').astype('i4'));w.data.polygons.foreach_set('use_smooth',np.ones(len(w.data.polygons),'?'));l.data.polygons.foreach_set('use_smooth',np.ones(len(l.data.polygons),'?'));view(l,w)
        q=verify(dir,P);bpy.context.scene['actual_source_proof_sha256']=proof;bpy.context.scene['scope']='Fresh mature diagnostic; exact source custody only; no lifecycle or optical acceptance';bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True)
    else:
        assert master.is_file() and not receipt.exists();bpy.ops.wm.open_mainfile(filepath=str(master),load_ui=False);assert bpy.context.scene['actual_source_proof_sha256']==proof;q=verify(dir,P)
    q.update(mode=mode,master_sha256=H(master.read_bytes()),source_payload_proof_sha256=proof,actual_source_leaf_count=P['actual_total_leaves'],scope='Source custody only, mature diagnostic, full lifecycle/art held');receipt.write_bytes(raw(q));print(q,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=('author','stock'));p.add_argument('dir',type=Path);p.add_argument('proof');p.add_argument('master',type=Path);p.add_argument('receipt',type=Path);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);main(a.mode,a.dir,a.proof,a.master,a.receipt)
