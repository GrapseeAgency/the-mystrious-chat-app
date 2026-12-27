"""Actual source-only habitat material patch. No additional geometry,
no moving particles or terrain. Original 920 source actors and burial
clock exact; materials follow actual local source grade and old actor
organic/mineral field, not independent decorative scatter."""
import hashlib,json
from pathlib import Path
import numpy as np
from native_maple_v14_leaf_fields import mathnode,multiply,subtract,quotient,window,link,attr
def H(x):return hashlib.sha256(x).hexdigest()
def J(x):return(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def values(m,n,t='f4',d=1):
    q=np.empty(len(m.attributes[n].data)*d,t);m.attributes[n].data.foreach_get('vector'if d==3 else'value',q);return q.reshape(-1,d)if d>1 else q
def mix(g,f,a,b,blend='MIX'):
    q=g.nodes.new('ShaderNodeMixRGB');q.blend_type=blend
    for i,v in enumerate((f,a,b)):link(g,v,q.inputs[i])
    return q.outputs[0]
def material_attribute(g,name,typ='Fac'):
    a=g.nodes.new('ShaderNodeAttribute');a.attribute_name=name;a.attribute_type='GEOMETRY';return a.outputs[typ]
def install(bpy,S,D,oldsource,newsource):
    oldsource,newsource=map(Path,(oldsource,newsource));p=json.load(open(newsource/'source-proof.json'));raw=(oldsource/'actual-seedling-microhabitat-source.json').read_bytes();r=(newsource/'actual-existing-actor-coherent-loam-material-source.json').read_bytes();f=(newsource/'actual-source-local-coherent-loam-field.raw').read_bytes();assert p['actual_candidate_ready']and H(raw)==p['actual_parent_microhabitat_geometry_sha256']and H(r)==p['actual_particle_material_source_sha256']and H(f)==p['actual_packed_local_field_source_sha256'];old=json.loads(raw);R=json.loads(r)
    ob=D.objects['V175 actual physical seeded loam grain litter moss microhabitat'];m=ob.data;ids=values(m,'v175_loam_id','i4');loc=values(m,'v175_loam_local','i4');V=np.empty(len(m.vertices)*3,'f4');m.vertices.foreach_get('co',V);V=V.reshape(-1,3);faces=[];i=j=0;C=[];rough=[];context=[]
    clocks={k:values(m,'v175_loam_'+k)for k in ('start','end','depth')};oldmats=list(m.materials)
    for a,b in zip(old,R):
        assert a['id']==b['id'];v=np.asarray(a['actual_vertices'],'f4');n=len(v);sl=slice(i,i+n);assert np.array_equal(V[sl],v) and np.array_equal(loc[sl],np.arange(n))and np.all(ids[sl]==a['id'])
        for k,t in ('start','actual_burial_start_age'),('end','actual_burial_end_age'),('depth','actual_burial_depth_m'):assert np.all(clocks[k][sl]==np.float32(a[t]))
        assert H(J({q:a[q]for q in ('actual_vertices','actual_faces','actual_burial_start_age','actual_burial_end_age','actual_burial_depth_m')}))==b['actual_original_geometry_and_burial_clock_sha256']
        ff=a['actual_faces'];faces.extend(tuple(i+q for q in x)for x in ff);mat=oldmats[m.polygons[j].material_index];P=mat.node_tree.nodes.get('Principled BSDF');assert np.array_equal(np.asarray(P.inputs['Base Color'].default_value[:3],'f4'),np.asarray(a['actual_material_rgb'],'f4'));assert all(m.polygons[k].material_index==m.polygons[j].material_index for k in range(j,j+len(ff)))
        i+=n;j+=len(ff);C.extend([b['actual_new_coherent_rgb']]*n);rough.extend([b['actual_roughness']]*n);context.extend([[b['actual_local_damp'],b['actual_local_organic'],b['actual_local_mineral']]]*n)
    assert i==len(V)and len(faces)==len(m.polygons)and all(tuple(x.vertices)==z for x,z in zip(m.polygons,faces))
    attr(m,'V177 actual coherent source grain RGB','FLOAT_VECTOR','POINT',C);attr(m,'V177 actual coherent source grain roughness','FLOAT','POINT',rough);attr(m,'V177 actual source substrate context','FLOAT_VECTOR','POINT',context)
    mat=D.materials.new('V177 coherent damp embedded mineral and leaf fragments');mat.use_nodes=True;g=mat.node_tree;P=g.nodes.get('Principled BSDF');link(g,material_attribute(g,'V177 actual coherent source grain RGB','Vector'),P.inputs['Base Color']);link(g,material_attribute(g,'V177 actual coherent source grain roughness'),P.inputs['Roughness']);P.inputs['Specular IOR Level'].default_value=.10
    for k,x in enumerate(oldmats):x.use_fake_user=True;m.materials[k]=mat
    soil=D.objects['Triangulated actual independent source grade'];oldmat=soil.data.materials[0];oldmat.use_fake_user=True;m0=oldmat.copy();m0.name='V177 actual coherent damp shaded loam substrate';g=m0.node_tree;P=g.nodes.get('Principled BSDF');base=P.inputs['Base Color'].links[0].from_socket
    im=D.images.new('V177 actual local coherent source loam field',width=256,height=256,alpha=True,float_buffer=False);im.colorspace_settings.name='Non-Color';im.alpha_mode='CHANNEL_PACKED';im.pixels.foreach_set(np.frombuffer(f,'u1').astype('f4')/255.);im.pack();assert im.packed_file
    geo=g.nodes.new('ShaderNodeNewGeometry');sep=g.nodes.new('ShaderNodeSeparateXYZ');link(g,geo.outputs['Position'],sep.inputs[0]);x,y=sep.outputs['X'],sep.outputs['Y'];uv=g.nodes.new('ShaderNodeCombineXYZ');link(g,mathnode(g,'ADD',quotient(g,x,.48),.5),uv.inputs['X']);link(g,mathnode(g,'ADD',quotient(g,y,.48),.5),uv.inputs['Y']);imn=g.nodes.new('ShaderNodeTexImage');imn.image=im;imn.interpolation='Linear';imn.extension='CLIP';link(g,uv.outputs[0],imn.inputs['Vector'])
    c=g.nodes.new('ShaderNodeSeparateColor');c.mode='RGB';link(g,imn.outputs['Color'],c.inputs[0]);damp,organic,mineral=c.outputs['Red'],c.outputs['Green'],c.outputs['Blue']
    rad=mathnode(g,'SQRT',mathnode(g,'ADD',multiply(g,x,x),multiply(g,y,y)));gate=subtract(g,1.,window(g,rad,.18,.06));local=mix(g,damp,(.096,.066,.038,1),(.050,.036,.022,1));local=mix(g,1.,local,subtract(g,1.,multiply(g,.18,organic)),'MULTIPLY')
    color=mix(g,multiply(g,.58,gate),base,local);link(g,color,P.inputs['Base Color']);link(g,subtract(g,.89,multiply(g,.09,multiply(g,damp,gate))),P.inputs['Roughness']);soil.data.materials[0]=m0
    fact={'scope':'V177 same actual grade/920 existing physical actors, new local coherent material only; original materials archived, no native/visual claim.','actual_source_proof_sha256':H((newsource/'source-proof.json').read_bytes()),'actual_old_actor_raw_geometry_and_clock_exact':True,'actual_old_actor_polygon_roles_exact':True,'actual_old_original_grade_mesh_unchanged':True,'actual_new_packed_local_coherent_field_sha256':H(f),'actual_old_materials_preserved':len(oldmats)+1,'actual_no_new_actor_geometry':True}
    D.texts.new('V177 actual coherent source loam receipt').write(json.dumps(fact,sort_keys=True));return fact
