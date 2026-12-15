"""Camera-independent observation of the complete summer crown at live GN points.
The two last sockets are exported in memory, on copies. Never save this session.
Syntax: blender -b INPUT -P orient.py -- TEMP_DIR [FRAME ...]
"""
import bpy,numpy as np,json,sys,hashlib,os,zipfile,io
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:]
out=Path(args[0]);out.mkdir(exist_ok=True,parents=True)
s=next(k for k in bpy.data.scenes if k.name.startswith('01'));bpy.context.window.scene=s
sha=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
subjects=[s.objects['Leaf • living calendar'],s.objects['Field / Soft terminal leaves']]
def trace(m):
    temp=m.copy();temp.name='Summer / '+m.name;temp.hide_render=True
    s.collection.objects.link(temp)
    md=next(q for q in temp.modifiers if q.type=='NODES' and q.node_group.nodes.get('Rooted to the branch'))
    md.node_group=md.node_group.copy();t=md.node_group
    o=t.nodes['Rooted to the branch'];entry=o.inputs[0].links[0].from_socket
    for n,i,ty in [('silkStation','Selection','FLOAT'),('silkEuler','Rotation','FLOAT_VECTOR'),('silkSize','Scale','FLOAT_VECTOR'),('silkForm','Instance Index','FLOAT'),('silkFalling','Detach','FLOAT')]:
        sig=o.inputs[i].links[0].from_socket if i!='Detach' else t.nodes[i].outputs[0]
        v=t.nodes.new('GeometryNodeStoreNamedAttribute');v.data_type=ty;v.domain='POINT'
        v.inputs['Name'].default_value=n;t.links.new(entry,v.inputs['Geometry']);t.links.new(sig,v.inputs['Value']);entry=v.outputs[0]
    t.links.new(entry,next(n for n in t.nodes if n.type=='GROUP_OUTPUT').inputs[0]);return temp
T=[trace(m) for m in subjects]
def ar(v,f='co'):
    a=np.empty(len(v)*3,'f');v.foreach_get(f,a);return a.reshape(-1,3)
def fetch(temp,dg):
    d=temp.evaluated_get(dg);tab=d.data
    q={'base':ar(tab.vertices)}
    for h in ('silkStation','silkEuler','silkSize','silkForm','silkFalling','saved path','size','end','form','born','retire','axis','start'):
        a=tab.attributes.get(h)
        if a is None:continue
        if a.data_type=='FLOAT_VECTOR':q[h]=ar(a.data,'vector')
        elif a.data_type in ('INT','FLOAT'):
            v=np.empty(len(a.data),'f' if a.data_type=='FLOAT' else 'i');a.data.foreach_get('value',v);q[h]=v
    return q,np.array(d.matrix_world)
for fr in map(int,args[1:] or [9721]):
    s.frame_set(fr);dg=bpy.context.evaluated_depsgraph_get()
    data,M=zip(*(fetch(o,dg)for o in T))
    relative=np.linalg.inv(M[0])@M[1]
    if np.max(abs(relative-np.eye(4)))>1.e-7:
        from mathutils import Euler,Matrix
        # In case the terminal carrier is in a separate rigid local
        # space, transform those observations into the scaffold's axes.
        assert np.max(abs(relative[:3,:3].T@relative[:3,:3]-np.eye(3)))<1.e-6
        assert abs(np.linalg.det(relative[:3,:3])-1)<1.e-6
        R=Matrix(relative[:3,:3])
        data[1]['base']=data[1]['base']@relative[:3,:3].T+relative[:3,3]
        data[1]['silkEuler']=np.asarray([tuple((R@Euler(i).to_matrix()).to_euler()) for i in data[1]['silkEuler']])
    q={k:np.concatenate([r[k]for r in data])for k in data[0]if k in data[1]}
    if 'saved path' not in q:
        q['saved path']=np.r_[data[0]['saved path'],np.ones(len(data[1]['base']))]
    q.update(matrix=M[0],sha256=sha,firstCount=len(data[0]['base']),frame=fr)
    assert q['firstCount']==23643
    donors=[]
    for j in range(16):
        leaf=bpy.data.objects['Blade %02d • lamina and veins'%j].evaluated_get(dg).data
        if j==0:
            leaf.calc_loop_triangles();raw=np.empty(len(leaf.loop_triangles)*3,'i')
            leaf.loop_triangles.foreach_get('vertices',raw);A=raw.reshape(-1,3)
            kind=np.empty(len(leaf.vertices),'f');leaf.attributes['Axil tissue'].data.foreach_get('value',kind)
            I,J=np.unique(A[np.max(kind[A],1)<.5],return_inverse=True)
            q['tri']=J.reshape(-1,3)
        donors.append(ar(leaf.vertices)[I])
    q['skin']=np.array(donors)
    assert q['skin'].shape==(16,1225,3)
    if fr==9721:
        assert np.sum(q['silkStation']>.5)==45624
    # On the midsummer state compare the GN point transforms to
    # Blender's emitted world matrices. These are independent passes.
    if fr==9721 and s['Edition'].startswith('Silk'):
        from mathutils import Euler
        seek=[10577,10582,10584]
        ob=subjects[0];w=[]
        for inst in dg.object_instances:
            if inst.is_instance and inst.parent.name==ob.name and inst.object.name.startswith('Blade '):
                w.append(np.array(inst.matrix_world))
        seen=np.flatnonzero(data[0]['silkStation']>.5);assert len(w)==len(seen)
        target=np.unique(np.r_[seek,seen[::357]])
        for i in target:
            mat=np.eye(4);mat[:3,3]=q['base'][i];mat[:3,:3]=np.array(Euler(q['silkEuler'][i]).to_matrix())*q['silkSize'][i]
            assert np.max(abs(w[np.searchsorted(seen,i)]-M[0]@mat))<5.e-6
        q['matricesChecked']=len(target)
    # Stage archives in memory, then verify the same bytes from disk.
    packet=io.BytesIO();np.savez(packet,**q);block=packet.getvalue()
    file=out/('frame-%s.npz'%fr)
    with file.open('wb')as h:
        h.write(block);h.flush();os.fsync(h.fileno())
    assert file.read_bytes()==block
    with zipfile.ZipFile(file)as z:assert z.testzip()is None
    del packet,block
    print('CROWN',s['Edition'],fr,len(q['base']),np.sum(q['silkStation']>.5),round(float(q['silkFalling'][10577]),4),flush=True)

