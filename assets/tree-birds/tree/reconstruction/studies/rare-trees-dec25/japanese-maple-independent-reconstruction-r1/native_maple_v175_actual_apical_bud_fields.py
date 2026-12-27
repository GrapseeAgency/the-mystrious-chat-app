"""Source-only actual pointed maple leader bud on exact evaluated cap rings;
physical bud scales and one true live growth-front actor. No author launch."""
import json,hashlib
from pathlib import Path
import numpy as np
from native_maple_v14_leaf_fields import *
def H(b):return hashlib.sha256(b).hexdigest()
def norm(g,v):
    n=g.nodes.new('ShaderNodeVectorMath');n.operation='NORMALIZE';link(g,v,n.inputs[0]);return n.outputs[0]
def length(g,v):
    n=g.nodes.new('ShaderNodeVectorMath');n.operation='LENGTH';link(g,v,n.inputs[0]);return n.outputs['Value']
def mat(bpy,name,scale=False):
    m=bpy.data.materials.new(name);m.use_nodes=True;g=m.node_tree;p=g.nodes.get('Principled BSDF');p.inputs['Roughness'].default_value=.69 if not scale else .77;p.inputs['Specular IOR Level'].default_value=.16
    a=g.nodes.new('ShaderNodeAttribute');a.attribute_name='maple_actual_bud_season';r=g.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(.098,.145,.031,1)if not scale else(.123,.121,.040,1);r.color_ramp.elements[1].color=(.19,.063,.035,1)if not scale else(.154,.068,.034,1);g.links.new(a.outputs['Fac'],r.inputs[0]);g.links.new(r.outputs[0],p.inputs['Base Color']);return m
def install(bpy,S,clock,raw,source):
    p=Path(source);r=(p/'source-proof.json').read_bytes();q=json.loads(r);b=(p/'actual-apical-bud-donor-source.json').read_bytes();assert q['actual_candidate_ready'] and H(b)==q['actual_apical_bud_source_sha256'];plan=json.loads(b);v=np.asarray(plan['normalized_vertices']);f=plan['normalized_faces'];roles=plan['face_material_roles'];A=plan['actors'];V=[];F=[];M=[];props={k:[]for k in ('id','local','h0','h1','h2','h3','start','end')}
    for a in A:
        offset=len(V);V.extend(v.tolist());F.extend(tuple(offset+j for j in x)for x in f);M.extend(roles);count=len(v);props['local'].extend(range(count));props['id'].extend([a['id']]*count)
        for j,h in enumerate(a['actual_old_4_opposite_source_cap_indices']):props['h'+str(j)].extend([h]*count)
        props['start'].extend([a['actual_start_year_exclusive']]*count);props['end'].extend([a['actual_end_year_inclusive']]*count)
    o=geometry(bpy,S,'V175 real terminal pointed apical buds on visible exact cap',V,F,mat(bpy,'Actual young Acer apical bud cortex'));o.data.materials.append(mat(bpy,'Actual overlapping Acer terminal bud scale',True))
    for j,f0 in enumerate(o.data.polygons):f0.material_index=M[j];f0.use_smooth=True
    for k,v0 in props.items():attr(o.data,'bud_'+k,'FLOAT'if k in ('start','end')else'INT','POINT',v0)
    g,geo,output,age,day=graph(bpy,o,clock);p0,p1,p2,p3=[get_pos(g,raw,field(g,'bud_h'+str(j),'INT'))for j in range(4)]
    c=vector(g,'SCALE',vector(g,'ADD',vector(g,'ADD',p0,p2),vector(g,'ADD',p1,p3)),.25);rx=vector(g,'SUBTRACT',p0,p2);ry=vector(g,'SUBTRACT',p1,p3);x=norm(g,rx);y=norm(g,ry);z=norm(g,vector(g,'CROSS_PRODUCT',x,y));young=subtract(g,1,window(g,age,.85,3.85));radius=multiply(g,mathnode(g,'ADD',.43,multiply(g,.17,young)),mathnode(g,'MINIMUM',length(g,rx),length(g,ry)));ln=mathnode(g,'ADD',mathnode(g,'ADD',.0015,multiply(g,.0025,window(g,age,.55,4.15))),multiply(g,.0008,young))
    local=g.nodes.new('GeometryNodeInputPosition');sep=g.nodes.new('ShaderNodeSeparateXYZ');link(g,local.outputs[0],sep.inputs[0]);u=vector(g,'SCALE',x,multiply(g,sep.outputs['X'],radius));v0=vector(g,'SCALE',y,multiply(g,sep.outputs['Y'],radius));w=vector(g,'SCALE',z,multiply(g,sep.outputs['Z'],ln));pos=vector(g,'ADD',c,vector(g,'ADD',vector(g,'ADD',u,v0),w));n=g.nodes.new('GeometryNodeSetPosition');link(g,geo,n.inputs['Geometry']);link(g,pos,n.inputs['Position'])
    autumn=window(g,day,250.,70.);bud=g.nodes.new('GeometryNodeStoreNamedAttribute');bud.data_type='FLOAT';bud.domain='POINT';bud.inputs['Name'].default_value='maple_actual_bud_season';link(g,n.outputs[0],bud.inputs['Geometry']);link(g,autumn,bud.inputs['Value']);start=field(g,'bud_start','FLOAT');end=field(g,'bud_end','FLOAT');dead=mathnode(g,'MAXIMUM',subtract(g,1,mathnode(g,'GREATER_THAN',age,start)),mathnode(g,'GREATER_THAN',age,end));link(g,delete(g,bud.outputs[0],dead,'POINT'),output)
    S['actual_v175_apical_bud_source_receipt_sha256']=H(r);return o
