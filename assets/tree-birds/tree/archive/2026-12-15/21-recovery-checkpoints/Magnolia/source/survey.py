"""Inspect native input donors, position carriers and node routes. No writes to the project."""
import bpy,numpy as np,json,sys,hashlib
from pathlib import Path
D=Path(sys.argv[sys.argv.index('--')+1])
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='5a0fa9bf6ef389ee4bd4d2323db2114c53cbaf6e935ce3870b04fba9f6e8e312'
s,bank,p=(next(sc for sc in bpy.data.scenes if sc.name.startswith(q)) for q in ('01','03','04'))
def arr(a,field='co'):
 q=np.empty(len(a)*3,'f');a.foreach_get(field,q);return q.reshape(-1,3)
def read(a):
 if a.data_type=='FLOAT_VECTOR':return arr(a.data,'vector')
 if a.data_type not in ('FLOAT','INT','BOOLEAN'):return None
 r=np.empty(len(a.data),{'FLOAT':'f','INT':'i','BOOLEAN':'?'}[a.data_type]);a.data.foreach_get('value',r);return r
def graph(g):
 return {node.name:dict(type=node.bl_idname,op=str(getattr(node,'operation','')),inputs={str(k)+' '+i.name:([l.from_node.name+'.'+l.from_socket.name for l in i.links]if i.links else str(getattr(i,'default_value','')))for k,i in enumerate(node.inputs)if i.enabled and not i.is_unavailable})for node in g.nodes}
v=bank.objects['Blade 11 • lamina and veins']
scans={}
for ob in bank.objects:
 if ob.type=='MESH'and(ob.name.startswith(('Blade ','Stipule ','Unfurl','Bud ')) or 'casing' in ob.name):
    scans[ob.name]=dict(modifiers=[(k.type,k.name,getattr(getattr(k,'node_group',None),'name',None))for k in ob.modifiers],materials=[a.name for a in ob.data.materials],attrs={k.name:(k.domain,k.data_type)for k in ob.data.attributes},n=len(ob.data.vertices))
g={x.name:graph(x)for x in bpy.data.node_groups if any(e in x.name for e in ['Axil','ein','Unfurl','Velvet','Leaf','Blade','Bud','Flower','Scale'])}
for k in v.data.materials:
 if k.use_nodes:g[k.name]=graph(k.node_tree)
(D/'routes.json').write_text(json.dumps(g,ensure_ascii=False))
(D/'objects.json').write_text(json.dumps(scans,ensure_ascii=False))
H={}
for fr in [1319,1285,1294,1434,1457]:
 bpy.context.window.scene=s;s.frame_set(fr);dg=bpy.context.evaluated_depsgraph_get()
 for no in range(16):
    name='Blade %02d • lamina and veins'%no
    m=bank.objects[name].evaluated_get(dg).data;code='%s_%02d_'%(fr,no)
    H[code+'xyz']=arr(m.vertices);H[code+'N']=arr(m.vertices,'normal')
    if fr==1319 and no==11:
        print('ATTRIBUTES',len(m.vertices),[(q.name,q.domain,q.data_type)for q in m.attributes],flush=True)
        m.calc_loop_triangles();tri=np.empty(len(m.loop_triangles)*3,'i');m.loop_triangles.foreach_get('vertices',tri)
        H['tri']=tri.reshape(-1,3)
        for attr in m.attributes:
          a=read(attr)
          if a is not None:H[attr.name]=a
        print('MATERIALS', [x.name for x in m.materials])
        for m0 in m.materials:
            if m0 and m0.use_nodes:g[m0.name]=graph(m0.node_tree)
        (D/'routes.json').write_text(json.dumps(g,ensure_ascii=False))
 print('POSE',fr,flush=True)
np.savez(D/'leaf.npz',**H)

