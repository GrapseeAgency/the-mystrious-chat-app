"""Native field construction: attachments follow literal independently
reconstructed wood vertex IDs. Not a native evaluation receipt."""
import math
import numpy as np
from mathutils import Vector
def attr(me,name,kind,domain,values):
    a=me.attributes.new(name,kind,domain);a.data.foreach_set('vector' if kind=='FLOAT_VECTOR' else 'value',np.asarray(values,dtype='f4' if kind in ('FLOAT','FLOAT_VECTOR') else 'i4').ravel());return a
def field(g,n,kind):
    x=g.nodes.new('GeometryNodeInputNamedAttribute');x.data_type=kind;x.inputs['Name'].default_value=n;return x.outputs['Attribute']
def link(g,x,y):
    if isinstance(x,(int,float,tuple,list)):y.default_value=x
    else:g.links.new(x,y)
def mathnode(g,op,a,b=0):
    n=g.nodes.new('ShaderNodeMath');n.operation=op;link(g,a,n.inputs[0]);link(g,b,n.inputs[1]);return n.outputs[0]
def vector(g,op,a,b):
    n=g.nodes.new('ShaderNodeVectorMath');n.operation=op;link(g,a,n.inputs[0]);link(g,b,n.inputs['Scale'] if op=='SCALE' else n.inputs[1]);return n.outputs[0]
def subtract(g,a,b):return mathnode(g,'SUBTRACT',a,b)
def multiply(g,a,b):return mathnode(g,'MULTIPLY',a,b)
def smooth(g,a):
    m=mathnode(g,'MAXIMUM',0,mathnode(g,'MINIMUM',1,a));return multiply(g,multiply(g,m,m),subtract(g,3,multiply(g,2,m)))
def quotient(g,a,b):return mathnode(g,'DIVIDE',a,b)
def window(g,a,b,d):return smooth(g,quotient(g,subtract(g,a,b),d))
def clock_driver(socket,clock,k):
    fc=socket.driver_add('default_value');d=fc.driver;d.type='SCRIPTED';v=d.variables.new();v.name='x';v.type='SINGLE_PROP';v.targets[0].id=clock;v.targets[0].data_path='["'+k+'"]';d.expression='x';assert d.is_simple_expression
def graph(bpy,ob,clock,with_day=True):
    g=bpy.data.node_groups.new(ob.name+' fields','GeometryNodeTree');g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry');inp=g.nodes.new('NodeGroupInput');out=g.nodes.new('NodeGroupOutput')
    m=ob.modifiers.new('Native exact source field evaluation','NODES');m.node_group=g
    a=g.nodes.new('ShaderNodeValue');clock_driver(a.outputs[0],clock,'Years')
    d=None
    if with_day:d=g.nodes.new('ShaderNodeValue');clock_driver(d.outputs[0],clock,'Day')
    return g,inp.outputs['Geometry'],out.inputs['Geometry'],a.outputs[0],d.outputs[0] if d else None
def delete(g,geom,selection,domain):
    d=g.nodes.new('GeometryNodeDeleteGeometry');d.domain=domain;d.mode='ALL';link(g,geom,d.inputs['Geometry']);link(g,selection,d.inputs['Selection']);return d.outputs['Geometry']
def get_pos(g,raw,idx):
    o=g.nodes.new('GeometryNodeObjectInfo');o.transform_space='ORIGINAL';o.inputs['Object'].default_value=raw
    p=g.nodes.new('GeometryNodeInputPosition')
    n=g.nodes.new('GeometryNodeSampleIndex');n.data_type='FLOAT_VECTOR';n.domain='POINT';n.clamp=False
    link(g,o.outputs['Geometry'],n.inputs['Geometry']);link(g,p.outputs['Position'],n.inputs['Value']);link(g,idx,n.inputs['Index']);return n.outputs['Value']
def geometry(bpy,scene,name,v,f,mat):
    me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update();ob=bpy.data.objects.new(name,me);scene.collection.objects.link(ob)
    me.materials.append(mat)
    return ob
def leaf_mesh(bpy,scene,clock,raw,rows,material):
    V=[];F=[];props={k:[]for k in ('host','id','birth','duration','retire','offset','fallstart','drift','rel','local')}
    for x in rows:
        seat=np.asarray(x['original_persistent_source_seat']);tip=np.asarray(x['petiole_tip']);blade=np.asarray(x['blade']);delta=tip-seat;direc=delta/np.linalg.norm(delta);side=np.cross(direc,np.array([0.,0.,1.]))
        if np.linalg.norm(side)<.01:side=np.cross(direc,[1.,0.,0.])
        side=side/np.linalg.norm(side)*.00055
        i=len(V);samples=[seat,seat+side,tip+side,tip-side]+list(blade)
        # Physical flat petiole ribbon and cambered palmate lamina source.
        V.extend([tuple(p-seat)for p in samples]);F.extend([(i,i+1,i+2,i+3)]+[(i+4,i+4+j,i+5+j)for j in range(1,len(blade)-1)])
        count=len(samples);props['local'].extend(range(count))
        for k,val in dict(host=x['host_mesh_index'],id=x['id'],birth=x['source_birth_age'],duration=.06 if x.get('juvenile_cohort') else .24,retire=x.get('source_retirement_age',100.),offset=x['day_offset'],fallstart=295.+5.*math.sin(x['id']*.713),drift=(.12*math.sin(x['id']*1.37),.10*math.cos(x['id']*.91),0.)).items():props[k].extend([val]*count)
    ob=geometry(bpy,scene,'Independent maple palmate leaf cohorts',V,F,material);me=ob.data
    for k,val in props.items():
        if k=='rel':continue
        attr(me,'leaf_'+k,'INT' if k in ('host','id','local') else 'FLOAT_VECTOR' if k=='drift' else 'FLOAT','POINT',val)
    g,geom,out,age,day=graph(bpy,ob,clock)
    get=lambda k,t='FLOAT':field(g,'leaf_'+k,t)
    d=mathnode(g,'ADD',day,get('offset'));y=window(g,age,get('birth'),get('duration'));opening=multiply(g,y,window(g,d,78.,36.));fall=window(g,d,get('fallstart'),4.5);life=multiply(g,multiply(g,subtract(g,1,window(g,d,343.,17.)),y),subtract(g,1,window(g,age,get('retire'),.4)))
    seat=get_pos(g,raw,get('host','INT'));p=g.nodes.new('GeometryNodeInputPosition').outputs[0]
    shifted=vector(g,'ADD',seat,get('drift','FLOAT_VECTOR'));sep=g.nodes.new('ShaderNodeSeparateXYZ');link(g,shifted,sep.inputs[0]);x,y2=sep.outputs['X'],sep.outputs['Y']
    r=mathnode(g,'SQRT',mathnode(g,'ADD',multiply(g,x,x),multiply(g,y2,y2)));s=window(g,r,0.,.42)
    z=mathnode(g,'ADD',-.014,multiply(g,s,mathnode(g,'ADD',multiply(g,.025,multiply(g,mathnode(g,'SINE',mathnode(g,'ADD',multiply(g,1.47,x),multiply(g,.78,y2))),mathnode(g,'COSINE',multiply(g,.9,y2)))),multiply(g,.009,mathnode(g,'SINE',subtract(g,multiply(g,4.4,x),multiply(g,2.3,y2)))))))
    landing=g.nodes.new('ShaderNodeCombineXYZ');link(g,x,landing.inputs[0]);link(g,y2,landing.inputs[1]);link(g,z,landing.inputs[2])
    pos=vector(g,'ADD',vector(g,'ADD',seat,vector(g,'SCALE',p,opening)),vector(g,'SCALE',vector(g,'SUBTRACT',landing.outputs[0],seat),fall))
    sp=g.nodes.new('GeometryNodeSetPosition');link(g,geom,sp.inputs['Geometry']);link(g,pos,sp.inputs['Position'])
    c=g.nodes.new('GeometryNodeStoreNamedAttribute');c.data_type='FLOAT';c.domain='POINT';c.inputs['Name'].default_value='maple_autumn_clock';link(g,sp.outputs[0],c.inputs['Geometry']);link(g,window(g,d,242.,44.),c.inputs['Value'])
    selected=mathnode(g,'MAXIMUM',mathnode(g,'LESS_THAN',life,.015),mathnode(g,'LESS_THAN',opening,.05));link(g,delete(g,c.outputs[0],selected,'POINT'),out)
    return ob
