"""Reopen the native study. Check the moving blade's original controls and
protected contact rows, and distinguish the render path from the edit cage."""
import bpy,numpy as np,json,hashlib
from pathlib import Path
from collections import Counter
from mathutils import Vector
from mathutils.kdtree import KDTree
D=bpy.data;S=bpy.context.scene
assert S.name.startswith('Clasp')
sha=hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest()
oall=[o for o in S.objects if o.modifiers.get('Clasp · Veins held, lamina rounded')]
assert len(oall)==566
assert all(o.modifiers[-1].show_render and not o.modifiers[-1].show_viewport and o.modifiers[-1].type=='NODES'for o in oall)
select=[]
for label in ('arm0','arm1','arm2','arm3','arm4','arm5'):
 pool=sorted([o for o in oall if label in o.name and 'A ·' in o.name],key=lambda o:o.name)
 for k in (.14,.46,.81):
  select.append(pool[int(k*len(pool))])
# These leaves use their own shape actions and parent matrices. Keep each
# ancestor and remove other scene objects in this unsaved inspection only.
hold=set(select)
for obj in select:
    parent=obj.parent
    while parent is not None:
        hold.add(parent)
        parent=parent.parent
D.batch_remove(ids=[o for o in D.objects if o not in hold]);D.orphans_purge(do_recursive=True)
ages=[125,430,492,525,539,560,575,595,673,706,726,774,815,828,855,886,900,915,927,945,978,1020,1055,1084]
def mcoords(m):
 x=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',x.ravel())
 return x
def attrs(m):
 p=m.attributes['Mizue · blade']
 a=np.empty((len(p.data),3),'f')
 p.data.foreach_get('vector',a.ravel());return a
def pick(m):
 slots={a for a,x in enumerate(m.materials)if x and x.name.startswith(('06 · ','06B · '))}
 return set(q for f in m.polygons if f.material_index in slots for q in f.vertices)
def tree(x):
 z=KDTree(len(x))
 for i,v in enumerate(x):z.insert(v,i)
 z.balance();return z
stats=[]; total=Counter()
def sample(o,dep):
 mesh=o.evaluated_get(dep).data
 p,b=mcoords(mesh),attrs(mesh)
 select=sorted(pick(mesh))
 return p,b,select,len(mesh.polygons)
for f in ages:
 S.frame_set(f)
 visible=[o for o in select if not o.hide_render]
 dep=bpy.context.evaluated_depsgraph_get()
 before={o:sample(o,dep)for o in visible}
 for o in visible:o.modifiers[-1].show_viewport=True
 try:
    bpy.context.view_layer.update()
    dep=bpy.context.evaluated_depsgraph_get()
    for o in visible:
        p,uv,blade,n=before[o]
        held=set(blade)
        stock=set(range(len(p)))-held
        pin={i for i in held if abs(float(uv[i,1]))<.0021 or uv[i,0]<.011}
        assert pin and stock and len(p)>100
        r,b,blade2,m=sample(o,dep)
        next_stock=sorted(set(range(len(r)))-set(blade2))
        assert len(next_stock)==len(stock) and m>n
        A=tree(r[next_stock]);B=tree(r[blade2])
        e=sorted(A.find(p[i])[2]for i in stock)
        pdelta=sorted(B.find(p[i])[2]for i in pin)
        edge={i for i in held if abs(float(uv[i,1]))>.89 and .01<uv[i,0]<.94}
        deform=sorted(B.find(p[i])[2]for i in edge)
        assert e[-1]<2e-6,(o.name,f,len(stock),e[-1])
        assert pdelta[-1]<.00012,(o.name,f,len(pin),pdelta[-1])
        total.update(stalk_vertices=len(stock),pinned_blade_stations=len(pin),freed_edge_stations=len(edge))
        stats.append({'o':o.name,'frame':f,'stalk':len(stock),'blade_vertices':[len(blade),len(blade2)],'faces':[n,m],
        'largest_stalk_change_mm':e[-1]*1000,'largest_pinned_change_mm':pdelta[-1]*1000,
        'edge_motion_mm':[deform[0]*1000,float(np.median(deform))*1000,deform[-1]*1000]})
 finally:
    for o in visible:o.modifiers[-1].show_viewport=False
    bpy.context.view_layer.update()
 print('LEAF',f,len(visible),flush=True)
assert len(stats)>90
q={'master_sha256':sha,'modified_objects':len(oall),'sampled_objects':len(select),'frame_dates':ages,
    'visible_leaf_poses':len(stats),'labelled_stations':dict(total),'poses':stats,
    'scope':'Temporarily enables the published render modifier in viewport for numeric readback. Local closest vertex checks on original stalk and held lamina stations, only where a leaf is visible. Edge motion is to the nearest subdivision vertex, not a collision distance. Base and animation identity are tested separately.'}
Path('lamina-readback.json').write_text(json.dumps(q,indent=2))
print('LAMINA',len(stats),total,max(x['largest_stalk_change_mm']for x in stats),max(x['largest_pinned_change_mm']for x in stats),flush=True)
