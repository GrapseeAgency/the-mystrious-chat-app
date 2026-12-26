"""Maple V16 future native shader extension, no native invocation here.
Attach ONLY to verified real 64 replacement donor sockets; old actual
cortex material and every original old attribute remain untouched.
Uniform FACE clock avoids interpolating frame zero of old boundary verts
into the annual graft. Per-point metric/tissue influence remains gradual."""
import json,math,hashlib
from pathlib import Path
import numpy as np
CHART='Maple V11 living metric axial and circular chart'
HEIGHT='Maple V9 rest height above actual grade'
RADIUS='Maple V9 adult local radius'
AGE='Maple V9 original birth'
SPEC=((CHART,'Maple V16 annual grown metric chart','Vector'),(HEIGHT,'Maple V16 annual grown grade height','Fac'),(RADIUS,'Maple V16 annual grown local radius','Fac'),(AGE,'Maple V16 annual grown juvenile birth','Fac'))
TISSUE='Maple V16 annual new tissue fraction'
BIRTH='Maple V16 annual living birth on face'
FULL='Maple V16 annual living full on face'
LABEL='Acer palmatum V16 · living annual cortex'
SOURCE='Acer palmatum V11 · living shallow longitudinal cortex'
def mathnode(t,op,a,b=None,c=None):
    n=t.nodes.new('ShaderNodeMath');n.operation=op;n.label='V16 physical annual tissue '+op.lower()
    for k,x in enumerate((a,b,c)):
        if x is not None:
            if isinstance(x,(float,int)):n.inputs[k].default_value=x
            else:t.links.new(x,n.inputs[k])
    return n.outputs[0]
def attr(t,n,typ):
    s=t.nodes.new('ShaderNodeAttribute');s.attribute_type='GEOMETRY';s.attribute_name=n;s.label=n
    return s.outputs[typ]
def vec(t,op,a,b):
    n=t.nodes.new('ShaderNodeVectorMath');n.operation=op;t.links.new(a,n.inputs[0])
    t.links.new(b,n.inputs['Scale']if op=='SCALE'else n.inputs[1]);return n.outputs[0]
def future_material(bpy,source):
    assert source.name==SOURCE and source.use_nodes and bpy.data.materials.get(LABEL)is None
    oldt=source.node_tree;oldattrs={}
    for name,target,typ in SPEC:
        nodes=[n for n in oldt.nodes if n.bl_idname=='ShaderNodeAttribute'and n.attribute_name==name]
        assert len(nodes)==1;oldattrs[name]=(nodes[0].name,[(q.to_node.name,q.to_socket.identifier)for q in nodes[0].outputs[typ].links]);assert oldattrs[name][1]
    mat=source.copy();mat.name=LABEL;t=mat.node_tree;assert t!=oldt and mat.name==LABEL
    # Capture original copied consumer identities before adding annual nodes,
    # so ONLY the copied old graph's four chart/age/radius/grade feeds change.
    old_consumers={}
    for name,target,typ in SPEC:
        n=t.nodes[oldattrs[name][0]];socket=n.outputs[typ];edges=list(socket.links);assert [(x.to_node.name,x.to_socket.identifier)for x in edges]==oldattrs[name][1]
        old_consumers[name]=(socket,[(x.to_socket,x)for x in edges])
    tm=t.nodes.new('ShaderNodeValue');tm.label='V16 existing scene frame (restricted native simple driver)';f=tm.outputs[0].driver_add('default_value');f.driver.type='SCRIPTED';f.driver.expression='frame';assert f.driver.is_simple_expression
    a=attr(t,BIRTH,'Fac');b=attr(t,FULL,'Fac');d=mathnode(t,'MAXIMUM',1.,mathnode(t,'SUBTRACT',b,a));x=mathnode(t,'DIVIDE',mathnode(t,'SUBTRACT',tm.outputs[0],a),d);x=mathnode(t,'MINIMUM',1.,mathnode(t,'MAXIMUM',0.,x));x2=mathnode(t,'MULTIPLY',x,x);x3=mathnode(t,'MULTIPLY',x2,x)
    # Identical pure calendar quintic g(x)=x³(6x²−15x+10); no elastic
    # easing or old tissue recolor. FACE clock is constant throughout.
    sm=mathnode(t,'MULTIPLY',x3,mathnode(t,'ADD',mathnode(t,'MULTIPLY',x,mathnode(t,'SUBTRACT',mathnode(t,'MULTIPLY',6.,x),15.)),10.))
    tissue=attr(t,TISSUE,'Fac');factor=mathnode(t,'MULTIPLY',sm,tissue)
    new_feeds={}
    for name,target,typ in SPEC:
        old,edges=old_consumers[name];new=attr(t,target,typ)
        if typ=='Vector':final=vec(t,'ADD',old,vec(t,'SCALE',vec(t,'SUBTRACT',new,old),factor))
        else:final=mathnode(t,'ADD',old,mathnode(t,'MULTIPLY',mathnode(t,'SUBTRACT',new,old),factor))
        for dest,link in edges:
            t.links.remove(link);t.links.new(final,dest)
        new_feeds[name]=dict(rewired_only_actual_original_consumers=oldattrs[name][1],new_annual_field=target)
    # The actual old graph object was never edited. Verify the exact old
    # consumer edge endpoints remain present in the original source.
    for name,typ in ((x[0],x[2])for x in SPEC):
        n=oldt.nodes[oldattrs[name][0]];assert [(x.to_node.name,x.to_socket.identifier)for x in n.outputs[typ].links]==oldattrs[name][1]
    return mat,new_feeds
def attribute(mesh,name,domain,width,values):
    assert mesh.attributes.get(name)is None
    values=np.asarray(values,'<f4');count=len(mesh.vertices)if domain=='POINT'else len(mesh.polygons);assert values.shape==((count,3)if width==3 else(count,))
    d=mesh.attributes.new(name,'FLOAT_VECTOR'if width==3 else'FLOAT',domain);assert d.domain==domain
    prop='vector'if width==3 else'value';d.data.foreach_set(prop,values.reshape(-1));actual=np.empty(values.size,'f4');d.data.foreach_get(prop,actual)
    assert actual.tobytes()==values.tobytes();return hashlib.sha256(actual.tobytes()).hexdigest()
def attach_exact_annual_fields(mesh,topology_recipe,topology_cache,face_recipe,face_cache):
    # Caller has independently verified actual source topology and old field
    # prefix. Every new field exact cached bytes, same dynamic shape clock.
    rows={z['name']:(z,topology_cache) for z in topology_recipe['local_source_caches']};assert not set(rows)&{z['name']for z in face_recipe['local_source_caches']};rows.update({z['name']:(z,face_cache)for z in face_recipe['local_source_caches']});out={}
    W=((TISSUE,'POINT',1,'annual-tissue-chart-blend.f32'),(BIRTH,'FACE',1,'annual-face-birth.f32'),(FULL,'FACE',1,'annual-face-full.f32'),(SPEC[0][1],'POINT',3,'annual-future-metric-chart.f32'),(SPEC[1][1],'POINT',1,'annual-future-grade.f32'),(SPEC[2][1],'POINT',1,'annual-future-radius.f32'),(SPEC[3][1],'POINT',1,'annual-future-birth.f32'))
    for name,dom,width,file in W:
        r,cache=rows[file];p=cache/file;raw=p.read_bytes();assert len(raw)==r['bytes']and hashlib.sha256(raw).hexdigest()==r['sha256'];v=np.frombuffer(raw,'<f4').reshape(-1,3)if width==3 else np.frombuffer(raw,'<f4');out[name]=attribute(mesh,name,dom,width,v);assert out[name]==r['sha256']
    return out
