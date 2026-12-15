"""Read-back in a fresh window. No file save; no changes to authored animation."""
import numpy as np,sys,bpy,json,hashlib,math
from pathlib import Path
D=Path(sys.argv[sys.argv.index('--')+1])
B=json.loads((D/'unfurl.json').read_text())
old=json.loads((D/'continuity.json').read_text())
assert old['matched'] and old["input_SHA256"]==json.loads((D/"silk.json").read_text())["input_SHA256"]
assert old['output_SHA256']==hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
assert len(old['unchanged']['packed'])==7 and not bpy.data.libraries
out={'master':old['output_SHA256'],'donors':{},'checks':{}}
lib=next(sc for sc in bpy.data.scenes if sc.name.startswith('03'))
def read(v,key):
 a=v.attributes[key].data;y=np.empty(len(a)*3,'f');a.foreach_get('vector',y);return y.reshape(-1,3).astype('d')
def points(v):
 a=np.empty(len(v)*3,'f');v.foreach_get('co',a);return a.reshape(-1,3).astype('d')
distance=lambda x:np.linalg.norm(x,axis=-1)
for i,o in enumerate([lib.objects['Stipule '+k+' • paired protection']for k in 'AB']):
    base=bpy.data.meshes[o['Parent profile']]
    R,H=o['Surface grid'];J=R*H
    X=points(o.data.vertices)
    old=points(base.vertices);assert len(old)==165
    density=read(o.data,'Velvet root');a=np.flatnonzero(density[:,0]>0)
    assert (R,H)==(43,31) and len(a)==o['Hairs'] and np.array_equal(a,2*J+5*np.arange(len(a)))
    c=density[a,0].astype(int)-1
    h=density[a,1][:,None];w=density[a,2][:,None]
    pos=np.where(h+w<1.,(1.-h-w)*X[c]+h*X[c+H]+w*X[c+1],
        (h+w-1.)*X[c+H+1]+(1.-h)*X[c+1]+(1.-w)*X[c+H])
    route=(X[a]+X[a+1])*.5
    offset=distance(pos-route)*1000
    assert max(abs(offset-.041))<.000016
    skin=distance(X[:J]-X[J:2*J])*1000
    assert np.max(abs(skin-.11))<.000007
    height=distance(X[a+4]-route)*1000
    # Outer shell and lining must form a two-sided closed skin. Fibres are open.
    from collections import Counter
    count=Counter()
    for f in o.data.polygons:
        if f.material_index:continue
        row=f.vertices[:]
        count.update((row[k-1],row[k])for k in range(len(row)))
    assert all(v==1 and count[(q,p)]==1 for (p,q),v in count.items())
    assert len(count)==4*2664
    # A root position interpolated on the author's diagonal is not itself
    # proof of contact with Blender's triangulation. Check the actual triangles.
    from mathutils.bvhtree import BVHTree
    o.data.calc_loop_triangles()
    shell_tri=[];ribbon=[];owner=[]
    for tri in o.data.loop_triangles:
        u=tuple(tri.vertices)
        if min(u)<2*J:
            assert max(u)<2*J
            shell_tri.append(u)
        else:
            assert (min(u)-2*J)//5==(max(u)-2*J)//5
            ribbon.append(u);owner.append((min(u)-2*J)//5)
    assert len(shell_tri)==5328 and len(ribbon)==3*len(a)
    # Work in millimetres to avoid tiny-triangle precision loss.
    coords=(1000*X).tolist()
    skin_bvh=BVHTree.FromPolygons(coords,shell_tri,all_triangles=True)
    nap_bvh=BVHTree.FromPolygons(coords,ribbon,all_triangles=True)
    hits=skin_bvh.overlap(nap_bvh)
    crossed=set(owner[tri_id] for _,tri_id in hits)
    uncrossed=sorted(set(range(len(a)))-crossed)
    print('Skin / fibre intersections',o.name,len(crossed),'of',len(a),flush=True)
    assert len(crossed)>0
    assert len(o.modifiers)==0 and len(X)==2*J+len(a)*5 and np.isfinite(X).all()
    base_row=distance(old[:11]-X[:31:3])*1000;assert np.max(base_row)<.00001
    out['donors'][o.name]=dict(source=base.name,closed_shell_quads=len(count)//4,shell_grid=[R,H],skin_thickness_mm=np.percentile(skin,[0,50,100]).tolist(),
        hairs=len(a),observed_skin_crossings=len(crossed),fibres_without_observed_crossing=uncrossed,root_depth_mm=np.percentile(offset,[0,50,100]).tolist(),
        first_row_drift_mm=float(np.max(base_row)),shaft_mm=np.percentile(height,[0,50,100]).tolist())
    print('Lining',o.name,len(a),max(offset),max(base_row),flush=True)
for i in range(16):
    o=lib.objects['Blade %02d • lamina and veins'%i]
    assert o.modifiers[-2].name=='Velvet • growing edge' and o.modifiers[-1].name=='Axil • vascular contact'
    assert o.modifiers[0].levels==o.modifiers[0].render_levels==2
    assert o.modifiers[0].show_viewport and o.modifiers[0].show_render
    assert all(link.is_valid for link in o.modifiers[-1].node_group.links)
    assert len(o.data.shape_keys.key_blocks)>1
for scene in [sc for sc in bpy.data.scenes if sc.name[:2]in ('01','04')]:
    bpy.context.window.scene=scene
    tag=scene.name[:2];q=[]
    obj=next(o for o in scene.objects if o.name.endswith('Nursery flush'))
    angles=read(obj.data,'Velvet response')
    A=np.zeros_like(angles)
    for k,v in B['angles_degrees'][tag].items():A[int(k)]=np.radians(v)
    assert np.max(abs(A-angles))<.000001
    edits=read(obj.data,'Unfurl response')
    expected=np.zeros_like(edits)
    # Get the evaluated transform in each scene separately. Reading the
    # original ID after switching from 01 can leave an unevaluated 04 matrix.
    rot=np.asarray(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world)[:3,:3]
    assert np.max(abs(rot.T@rot-np.eye(3)))<1e-5,rot
    for k,v in B['opening_degrees'][tag].items():expected[int(k),0]=np.radians(v)
    for k,pulse in B['flight_apex_mm'][tag].items():
        expected[int(k),1:]=(rot.T@np.array([*pulse,0.]))[:2]*.001
    assert np.max(abs(expected-edits))<.000001,(tag,rot.tolist(),float(np.max(abs(expected-edits))))
    # Object Info can produce anonymous Geometry Sets whose transient names
    # do not equal the source mesh name. Check the live graph connections,
    # then pair the non-blade instances by the emitted world-space origin.
    tree=obj.modifiers[-1].node_group
    join=tree.nodes['Young blades and stipules']
    relatives={k.from_node.name for k in join.inputs['Geometry'].links}
    assert len(relatives)==3 and {'Pair 0','Pair 1'}<=relatives, relatives
    for i in [0,1]:
        info=tree.nodes['Pair '+str(i)].inputs['Instance'].links[0].from_node
        donor=info.inputs['Object'].default_value
        assert donor==lib.objects['Stipule '+('AB'[i])+' • paired protection']
    for fr in [1145,1250,1276,1326,1467,1509,1588,1610,1644]:
        scene.frame_set(fr);dg=bpy.context.evaluated_depsgraph_get()
        mesh_ids=[str(B['organs']['Stipule '+part+' • paired protection']['vertices'])for part in 'AB']
        assert len(set(mesh_ids))==2
        centres={k:[] for k in mesh_ids};meshes={}
        for it in dg.object_instances:
            if not it.is_instance or it.parent.name!=obj.name or it.object.name.startswith('Blade '):continue
            c=str(len(it.object.data.vertices))if it.object.type=='MESH'else it.object.type
            assert c in centres,(tag,fr,c)
            centres[c].append(np.array(it.matrix_world.translation))
            meshes[c]=meshes.get(c,0)+1
        gap=0.
        left,right=[centres[k] for k in mesh_ids]
        count=len(left)
        assert count==len(right)
        while left:
            pt=left.pop()
            errors=distance(np.asarray(right)-pt)
            m=int(np.argmin(errors));gap=max(gap,float(errors[m])*1000.)
            right.pop(m)
        print('Bases',tag,fr,count,meshes,gap,flush=True)
        assert gap<.001
        if fr==1326:assert not count
        if fr in (1145,1509):assert count>0
        q.append(dict(frame=fr,pairs=count,mesh_instances_by_vertex_count=meshes,max_pair_base_distance_mm=gap))
    out['checks'][tag]=q
    print('Pairs',tag,[(row['frame'],row['pairs'])for row in q],flush=True)
(D/'stipules.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')




