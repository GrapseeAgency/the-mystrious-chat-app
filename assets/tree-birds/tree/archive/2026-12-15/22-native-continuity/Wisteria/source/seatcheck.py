"""Physical intersection checks at the node and its own shoot.
Last test in a dedicated process. Never save the partially retained scene.
"""
import bpy,numpy as np,math,hashlib,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=bpy.data;s=bpy.context.scene
filehash=hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest();tag=s.name.lower().split()[0];later=tag=='grain'
assert tag in ('fuyume','grain')
buds=sorted([o for o in s.objects if o.name.startswith('Axillary bud • ')or'Mizue • leaf'in o],key=lambda o:o.name)
assert len(buds)==101
a={};b={};names={}
for o in buds:
    young='Mizue • leaf'in o
    leaf=D.objects[o['Mizue • leaf']] if young else D.objects[o.name.replace('Axillary bud','Unfurling pinna')]
    if later:assert o['Fuyume • leaf']==leaf.name
    if young:
        if 'On lateral'not in leaf:continue
        a[o]=D.objects['Training lateral • %02d'%leaf['On lateral']]
    else:b[o]=o.parent
    names[o]=leaf
assert len(a)==53 and len(b)==24
focus={next(o for o in a if names[o].name=='Leaf • young lateral 01.03'):'70',D.objects['Axillary bud • 13.02']:'72'}
keep=set(a)|set(b)|set(a.values())|set(b.values())|{names[o]for o in focus}
cams={o.name[:2]:o for o in s.objects if o.type=='CAMERA' and o.name[:2]in ('70','71','72','73')}
if later:keep|=set(cams.values())
assert not any(o.parent and o.parent not in keep for o in keep)
D.batch_remove(ids=[o for o in D.objects if o not in keep]);D.orphans_purge(do_recursive=True)
for o in keep:
 for sd in o.modifiers:
    if sd.type=='SUBSURF'and sd.show_render:
        sd.show_viewport=True;sd.levels=sd.render_levels
def surface(o):
    q=o.evaluated_get(dep);m=q.data;T=np.asarray(q.matrix_world)
    verts=np.empty(3*len(m.vertices),'f')
    m.vertices.foreach_get('co',verts)
    v=verts.reshape(-1,3).astype(float)@T[:3,:3].T+T[:3,3]
    m.calc_loop_triangles()
    tri=np.empty(3*len(m.loop_triangles),'i')
    m.loop_triangles.foreach_get('vertices',tri)
    t=tri.reshape(-1,3)
    return BVHTree.FromPolygons(v.tolist(),t.tolist(),all_triangles=True),v,t,m
def nearest(cane,nodes):
    return min(d for p in nodes if (d:=cane.find_nearest(Vector(p))[3])is not None)
def optics(c,o,world,f):
    tree,v,t,m=world
    mat=np.empty(len(m.loop_triangles),'i')
    mat[:]=[poly.material_index for poly in m.loop_triangles]
    mtx=np.array(c.calc_matrix_camera(dep,x=c['Width'],y=c['Height'])@c.matrix_world.inverted())
    p=np.concatenate((v,np.ones((len(v),1))),axis=1)@mtx.T
    xy=(.5+.5*p[:,:2]/p[:,3,None]);frac=np.minimum(xy.min(0),1-xy.max(0))
    trace=t[(mat==4)|(mat==3)]
    targets=v[trace].mean(1)
    iris=np.array(c.matrix_world.translation)
    seen=0
    for point in targets:
        pt,_,idx,d=tree.ray_cast(Vector(iris),Vector(point-iris).normalized())
        if idx is not None and np.linalg.norm(point-np.asarray(pt))<.000002:seen+=1
    return {'frame':f,'view':c.name,'normalized_box':np.round([xy.min(0),xy.max(0)],5).tolist(),
     'minimum_normalized_edge_clearance':float(frac.min()),'visible_bundle_face_samples_against_own_surface':seen,'bundle_triangle_centres':len(targets)}
result={'master_sha256':filehash,'scope':'Reopened mesh at render-level subdivision on 53 nursery branch nodes and 24 later runner nodes. The remaining 24 juvenile main-axis sites are covered separately by the pivot test, not this triangle test. A positive pair count means surfaces intersect, not that their union is watertight. No pairs can include an organ buried entirely in the parent, e.g. before the bud grows through its bark. The optical ray test uses each bud against its own surface only; foliage or another branch can still obscure it. No scene saved during this pass.'}
for label,group,frames in [('nursery',a,[75,90,103,117,119,120,122,131,151,166,173,178,179,181,183,186,194,211,232,249,280,318,341,370,390]),
 ('runners',b,[470,527,570,579,580,582,590,600,624,650,666,672,677,682,700,728,801,911,918,930,955,978,1022,1031,1043,1084])]:
    missed={};hits=0;samples=0;views=[];macro=[];by_frame={};covered=set()
    for f in frames:
        s.frame_set(f);dep=bpy.context.evaluated_depsgraph_get()
        wood={o:surface(o)[0]for o in set(group.values())if not o.hide_render}
        n=0
        for o,base in group.items():
            if o.hide_render:continue
            assert base in wood
            covered.add(o.name)
            site=surface(o);pairs=len(site[0].overlap(wood[base]))
            samples+=1;n+=1
            if not pairs:missed.setdefault(f,{})[o.name]=float(nearest(wood[base],site[1])*1000.)
            else:hits+=1
            if o in focus:
                leaf=names[o]
                x={'frame':f,'node':o.name,'node_wood_pairs':pairs,'leaf_visible':not leaf.hide_render}
                if not leaf.hide_render:
                    w=surface(leaf);x['with_own_leaf_pairs']=len(w[0].overlap(site[0]))
                    x['leaf_pivot_distance_mm']=float(np.linalg.norm(np.array(leaf.matrix_world.translation)-np.array(o.matrix_world.translation))*1000)
                macro.append(x)
                if later:
                    c=cams[focus[o]]
                    if c['Window'][0]<=f<=c['Window'][1]:views.append(optics(c,o,site,f))
        by_frame[f]=n
    result[label]={'nodes':len(group),'nodes_sampled':len(covered),'visible_poses':samples,'crossing':hits,'unconfirmed':samples-hits,'not_crossing_nearest_vertex_mm':missed,'macro':macro,'optics':views,'sampled_visible_by_frame':by_frame}
    print('PITH',label,len(covered),samples,hits,flush=True)
Path(tag+'-seats.json').write_text(json.dumps(result,indent=2,ensure_ascii=False))
