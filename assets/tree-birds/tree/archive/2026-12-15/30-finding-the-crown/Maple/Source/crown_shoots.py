"""A short native elongation correction. The old identities and exact owner graph stay live."""
from first_green_utils import *
from seats import Nodes
NS='Maple | Finding the Crown · '
SRC='finding_crown_native_origin';DST='finding_crown_attached_origin';LENGTH='finding_crown_live_reach'
TAG='finding_crown_owner_slot'
SIGNALS=((SRC,'FLOAT_VECTOR'),(DST,'FLOAT_VECTOR'),(LENGTH,'FLOAT'))

def create(label,y=3500):
    g,i,o=group(NS+label,[('Original geometry','Geometry')],[('The same wood with its own growth time','Geometry')],-1870,y)
    g.is_modifier=True;k=Nodes(g);k.point()
    return k,i.outputs[0],o

def self_world(k):
    ob=k.node('GeometryNodeSelfObject','The original organ or field').outputs['Self Object']
    return k.info(ob,'ORIGINAL','Original world placement unchanged')
def local_to_world(k,v,info,label):
    u=k.v('MULTIPLY',v,info['Scale'],label+' current native scale')
    return k.add(k.rotate(u,info['Rotation'],label+' native orientation'),info['Location'],label+' original translation')
def unworld(k,v,info):
    r=k.node('FunctionNodeInvertRotation','Use the original local axes');k.put(r,'Rotation',info['Rotation'])
    return k.v('DIVIDE',k.rotate(v,r.outputs['Rotation'],'Same local movement'),info['Scale'],'Same exact source scale')
def fields(k,source,index):
    return [k.sample(source,index,k.att(name,kind),kind,'Read the saved shared branch '+name)for name,kind in SIGNALS]
def in_range(k,t,start,end):
    return k.m('MULTIPLY',k.m('GREATER_THAN',t,start-1e-3,'After its first native frame'),
               k.m('LESS_THAN',t,end,'Until inherited motion is reached'),'No alteration after this growth phase')

def wood(ob,parent,d):
    k,geo,out=create('Native branch '+d['id'][:7])
    world=self_world(k)
    src=local_to_world(k,k.ring(geo,0,'Same four sectors at the living base'),world,'Native shoot base')
    if parent:
        ref=k.info(parent,'ORIGINAL','The exact already-existing parent axis')['Geometry']
        p,q,u=fields(k,ref,0)
        dst=k.add(q,k.mul(k.sub(src,p,'Keep the original parent-side seat'),u,'Follow the actual growing parent'), 'Same anchored branch after the small parent move')
    else:dst=src
    t=k.clock()
    reach=k.ramp(t,d['birth'],d['birth']+d['days'],d['initial_fraction'],1.,'Develop from the same small base')if d['days']else 1.
    position=local_to_world(k,k.p,world,'Each of the original pieces of wood')
    stretch=k.mul(k.sub(position,src,'Wood relative to the fixed original base'),k.m('SUBTRACT',reach,1.,'Only the short remaining elongation'),'Reach along the established original direction')
    local=unworld(k,k.add(k.sub(dst,src,'Follow the same parent root'),stretch,'Motion within the same native wood'),world)
    n=k.node('GeometryNodeSetPosition','The first growth before the original track resumes')
    k.put(n,'Geometry',geo);k.put(n,'Selection',in_range(k,t,d['begin'],d['finish']));k.put(n,'Offset',local)
    out0=n.outputs['Geometry']
    for sig,v in zip(SIGNALS,(src,dst,reach)):out0=k.st(out0,sig[0],v,sig[1])
    k.put(out,0,out0)
    m=ob.modifiers.new(NS+'Short elongation from the actual parent','NODES');m.node_group=k.g

def catalogue(S,selection):
    k,u,out=create('Exact leaf-to-wood catalogue in the same scene',5150)
    c=D.collections.new(NS+'Native attachment data only');S.collection.children.link(c)
    c.hide_render=True
    J=obj(c,NS+'Same branch motion for each original leaf record',[(0.,0.,0.)]* (len(selection)+1),[],[])
    J.hide_render=True;J.hide_set(True)
    A=k.node('GeometryNodeInputIndex','Stable original branch catalogue slot').outputs['Index']
    def stamp_where(geo,name,value,kind,I):
        q=k.node('GeometryNodeStoreNamedAttribute','Store the original motion for this one slot');q.domain='POINT';q.data_type=kind
        for a,b in (('Geometry',geo),('Selection',I),('Name',name),('Value',value)):k.put(q,a,b)
        return q.outputs['Geometry']
    for i,d in enumerate(selection,1):
        geom=k.info(D.objects[d['name']],'ORIGINAL','The real mature-lineage wood for '+d['id'][:7])['Geometry']
        v=fields(k,geom,0)
        a=k.m('SUBTRACT',A,float(i),'Matching source point slot')
        I=k.m('LESS_THAN',k.m('ABSOLUTE',a,None,'Same original owner index'),.1,'Only this original lineage owner')
        for sig,n in zip(SIGNALS,v):u=stamp_where(u,sig[0],n,sig[1],I)
    k.put(out,0,u)
    J.modifiers.new(NS+'Only attachment fields, no visible duplicate','NODES').node_group=k.g
    return J

def leaves(B,J,selection,records):
    ids={r['id']:i for i,r in enumerate(selection,1)}
    a=[ids.get(v[1],0)for v in records]
    assert len(a)==len(B.data.vertices)and max(a)>0 and B.data.attributes.get(TAG) is None
    f=B.data.attributes.new(TAG,'INT','POINT')
    f.data.foreach_set('value',np.asarray(a,'i'))
    k,g,out=create('The leaves move on their own existing shoot')
    ix=k.att(TAG,'INT');info=self_world(k)
    mesh=k.info(J,'RELATIVE','Stable branch-profile catalogue')['Geometry']
    src,dst,reach=fields(k,mesh,ix)
    p=local_to_world(k,k.p,info,'Existing leaf or bud seat')
    root=k.sub(dst,src,'The exact original leaf owner moves')
    p0=k.mul(k.sub(p,src,'Same leaf point relative to the shoot base'),k.m('SUBTRACT',reach,1.,'Follow the temporary branch elongation'),'Keep the actual leaf on its wood')
    amount=unworld(k,k.add(root,p0,'Actual native change of this leaf mount'),info)
    ok=k.m('MULTIPLY',in_range(k,k.clock(),min(d['begin']for d in selection),max(d['finish']for d in selection)),
           k.m('GREATER_THAN',ix,.5,'Only leaf or bud seats on corrected original actors'),'Leave all remaining leaf and season controls original')
    n=k.node('GeometryNodeSetPosition','Apply this exact owner correction before the original seasonal instancer')
    k.put(n,'Geometry',g);k.put(n,'Selection',ok);k.put(n,'Offset',amount)
    k.put(out,0,n.outputs['Geometry'])
    nm=NS+'Keep each original bud and blade on its own growing wood'
    m=B.modifiers.new(nm,'NODES');m.node_group=k.g
    mods=B.modifiers
    if hasattr(mods,'move'):mods.move(len(mods)-1,len(mods)-2)
    else:
        with bpy.context.temp_override(object=B,active_object=B):
            bpy.ops.object.modifier_move_to_index(modifier=m.name,index=len(mods)-2)
    assert B.modifiers[-2]==m and B.modifiers[-1].type=='NODES'
    return dict(object=B.name,point_count=len(a),registered_affected=sum(b>0 for b in a),owner_index_attribute=TAG,
                seat_modifier=m.name,old_final_instancer=B.modifiers[-1].name,ambiguous_assignments=0)
