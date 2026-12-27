"""Native V17 donor geometry, all existing actual actor IDs and old
independent persistent host clocks unchanged. Source-only author code."""
import json,hashlib,math
from pathlib import Path
import numpy as np
from native_maple_v14_leaf_fields import *
def H(b):return hashlib.sha256(b).hexdigest()
def load(source):
    p=Path(source);q=json.loads((p/'source-proof.json').read_bytes());assert q['actual_candidate_ready'];r=(p/'leaf-actor-records.json').read_bytes();assert H(r)==q['actual_records_sha256'];a=[]
    for name,dt,dim in [('leaf-vertices.f32','<f4',3),('leaf-faces.u32','<u4',3),('leaf-face-roles.u8','u1',1),('leaf-vein-mask.f32','<f4',1)]:
        b=(p/name).read_bytes();assert H(b)==q['actual_'+name+'_sha256'];a.append(np.frombuffer(b,dt).reshape(-1,dim))
    return q,json.loads(r),a
def material_pair(bpy):
    def make(name,rough,tip=False):
        m=bpy.data.materials.new(name);m.use_nodes=True;g=m.node_tree;p=g.nodes.get('Principled BSDF');p.inputs['Roughness'].default_value=rough;p.inputs['Subsurface Weight'].default_value=.065 if not tip else .02;p.inputs['Specular IOR Level'].default_value=.18
        a=g.nodes.new('ShaderNodeAttribute');a.attribute_name='maple_autumn_clock';r=g.nodes.new('ShaderNodeValToRGB');r.label='Actual local Acer living seasonal lamina pigment'
        r.color_ramp.elements[0].color=(.072,.174,.026,1)if not tip else(.081,.105,.033,1);r.color_ramp.elements[1].color=(.335,.055,.020,1)if not tip else(.20,.067,.026,1);r.color_ramp.elements.new(.52).color=(.40,.205,.038,1);g.links.new(a.outputs['Fac'],r.inputs[0])
        v=g.nodes.new('ShaderNodeAttribute');v.attribute_name='actual_palmate_radial_vein_mask';mul=g.nodes.new('ShaderNodeMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=.26;g.links.new(v.outputs['Fac'],mul.inputs[0]);m0=g.nodes.new('ShaderNodeMixRGB');m0.blend_type='MULTIPLY';m0.inputs[2].default_value=(1.35,1.22,.84,1);g.links.new(mul.outputs[0],m0.inputs[0]);g.links.new(r.outputs[0],m0.inputs[1]);g.links.new(m0.outputs[0],p.inputs['Base Color']);return m
    return make('Acer physical curved serrate lamina and true radial veins',.65),make('Acer physical tapered rounded living petiole',.72,True)
def mesh(bpy,S,name,V,F,role,mats):
    me=bpy.data.meshes.new(name);me.vertices.add(len(V));me.vertices.foreach_set('co',V.ravel());me.loops.add(3*len(F));me.loops.foreach_set('vertex_index',F.astype('i4').ravel());me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(0,3*len(F),3,dtype='i4'));me.polygons.foreach_set('loop_total',np.full(len(F),3,'i4'))
    for m in mats:me.materials.append(m)
    me.polygons.foreach_set('material_index',role.astype('i4').ravel());me.polygons.foreach_set('use_smooth',np.ones(len(F),dtype=bool));me.update(calc_edges=True);o=bpy.data.objects.new(name,me);S.collection.objects.link(o);return o
def leaf_mesh(bpy,scene,clock,raw,rows,source,attachment):
    q,records,data=load(source);V,F,role,vein=data;assert [x['id']for x in records]==[x['id']for x in rows] and len(V)==525548 and len(F)==868852
    attach=json.loads(Path(attachment).read_bytes());assert attach['actual_candidate_ready'];corrected={r['id']:r for r in attach['actual_two_first_opposite_source_attachment_rows']};assert set(corrected)=={1920,1921};extra={k:np.empty(len(V),dtype='i4'if k=='host_alt'else'f4')for k in ('host_alt','attach_station','edge_start','edge_end','leader_birth','leader_extension','corrected')};faces=F.copy();props={k:np.empty(len(V),dtype='i4'if k in ('host','id','local')else'f4')for k in ('host','id','birth','duration','retire','offset','fallstart','local')};drift=np.empty((len(V),3),'f4')
    for x,r in zip(rows,records):
        assert x['host_mesh_index']==r['actual_original_host_vertex'];a,b=r['actual_vertex_offset'],r['actual_vertex_count'];c,d=r['actual_face_offset'],r['actual_face_count'];faces[c:c+d]+=a;props['local'][a:a+b]=np.arange(b,dtype='i4')
        for k,val in dict(host=x['host_mesh_index'],id=x['id'],birth=x['source_birth_age'],duration=.06 if x.get('juvenile_cohort')else .24,retire=x.get('source_retirement_age',100.),offset=x['day_offset'],fallstart=295.+5.*math.sin(x['id']*.713)).items():props[k][a:a+b]=val
        drift[a:a+b]=(.12*math.sin(x['id']*1.37),.10*math.cos(x['id']*.91),0.)
        if x['id']in corrected:
            w=corrected[x['id']];assert w['actual_old_original_host_index']==x['host_mesh_index'];m=dict(host_alt=w['actual_same_side_living_edge_end_index'],attach_station=w['actual_source_axial_station'],edge_start=w['actual_source_edge_start_fraction'],edge_end=w['actual_source_edge_end_fraction'],leader_birth=w['actual_leader_birth'],leader_extension=w['actual_leader_extension'],corrected=1.)
        else:m=dict(host_alt=x['host_mesh_index'],attach_station=0.,edge_start=0.,edge_end=1.,leader_birth=0.,leader_extension=1.,corrected=0.)
        for k,val in m.items():extra[k][a:a+b]=val
    ob=mesh(bpy,scene,'Independent maple actual serrated physical palmate leaf cohorts',V,faces,role,material_pair(bpy));me=ob.data
    for k,val in props.items():attr(me,'leaf_'+k,'INT'if k in ('host','id','local')else'FLOAT','POINT',val)
    for k,val in extra.items():attr(me,'leaf_'+k,'INT'if k=='host_alt'else'FLOAT','POINT',val)
    attr(me,'leaf_drift','FLOAT_VECTOR','POINT',drift);attr(me,'actual_palmate_radial_vein_mask','FLOAT','POINT',vein)
    g,geom,out,age,day=graph(bpy,ob,clock);get=lambda k,t='FLOAT':field(g,'leaf_'+k,t)
    d=mathnode(g,'ADD',day,get('offset'));y=window(g,age,get('birth'),get('duration'));opening=multiply(g,y,window(g,d,78.,36.));fall=window(g,d,get('fallstart'),4.5);life=multiply(g,multiply(g,subtract(g,1,window(g,d,343.,17.)),y),subtract(g,1,window(g,age,get('retire'),.4)))
    seat0=get_pos(g,raw,get('host','INT'));seat1=get_pos(g,raw,get('host_alt','INT'));u=window(g,age,get('leader_birth'),get('leader_extension'));v=mathnode(g,'MINIMUM',u,get('edge_end'));fraction=mathnode(g,'MAXIMUM',0,mathnode(g,'MINIMUM',1,quotient(g,subtract(g,get('attach_station'),get('edge_start')),mathnode(g,'MAXIMUM',1e-8,subtract(g,v,get('edge_start'))))));seat=vector(g,'ADD',seat0,vector(g,'SCALE',vector(g,'SUBTRACT',seat1,seat0),multiply(g,fraction,get('corrected'))));p=g.nodes.new('GeometryNodeInputPosition').outputs[0];shifted=vector(g,'ADD',seat,get('drift','FLOAT_VECTOR'));sep=g.nodes.new('ShaderNodeSeparateXYZ');link(g,shifted,sep.inputs[0]);x,y2=sep.outputs['X'],sep.outputs['Y'];r=mathnode(g,'SQRT',mathnode(g,'ADD',multiply(g,x,x),multiply(g,y2,y2)));s=window(g,r,0.,.42)
    z=mathnode(g,'ADD',-.014,multiply(g,s,mathnode(g,'ADD',multiply(g,.025,multiply(g,mathnode(g,'SINE',mathnode(g,'ADD',multiply(g,1.47,x),multiply(g,.78,y2))),mathnode(g,'COSINE',multiply(g,.9,y2)))),multiply(g,.009,mathnode(g,'SINE',subtract(g,multiply(g,4.4,x),multiply(g,2.3,y2)))))))
    landing=g.nodes.new('ShaderNodeCombineXYZ');link(g,x,landing.inputs[0]);link(g,y2,landing.inputs[1]);link(g,z,landing.inputs[2]);pos=vector(g,'ADD',vector(g,'ADD',seat,vector(g,'SCALE',p,opening)),vector(g,'SCALE',vector(g,'SUBTRACT',landing.outputs[0],seat),fall));sp=g.nodes.new('GeometryNodeSetPosition');link(g,geom,sp.inputs['Geometry']);link(g,pos,sp.inputs['Position'])
    c=g.nodes.new('GeometryNodeStoreNamedAttribute');c.data_type='FLOAT';c.domain='POINT';c.inputs['Name'].default_value='maple_autumn_clock';link(g,sp.outputs[0],c.inputs[0]);link(g,window(g,d,242.,44.),c.inputs['Value']);selected=mathnode(g,'MAXIMUM',mathnode(g,'LESS_THAN',life,.015),mathnode(g,'LESS_THAN',opening,.05));link(g,delete(g,c.outputs[0],selected,'POINT'),out)
    ob['actual_v17_literal_leaf_source_sha256']=H((Path(source)/'source-proof.json').read_bytes());ob['actual_v173_first_node_attachment_source_sha256']=H(Path(attachment).read_bytes());return ob
