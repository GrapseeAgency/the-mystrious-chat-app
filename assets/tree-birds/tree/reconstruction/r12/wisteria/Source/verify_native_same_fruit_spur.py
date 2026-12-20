"""Native read-only five-stage Wisteria fruit comparison. No authoring, save, render, or camera changes."""
import bpy,sys,math,re,json,hashlib,struct
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
M='89393149a79ca64866d43ec2093e9635107fb79ef039792d911e3398063335a5'
INV='9d6e35b61b430a01c363cb6376bf4b12951a14ee859182b540b676980d051004'
N='A · arm0.side0.shoot0__n2__pod__9'; STEM='A · arm0.side0.shoot0'; LOC=STEM+'__n2__'
REPORTED=(810,904,978,994,1005)
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def exact_hash(values):return hashlib.sha256(b''.join(struct.pack('<3f',*a) for a in values)).hexdigest()
def serial(v):
    if isinstance(v,(bool,int,float,str)):return v
    try:
        return [serial(x) for x in v]
    except TypeError:return str(getattr(v,'name',type(v).__name__))
def provider(o):
    a=o.animation_data.action if o.animation_data else None
    return a.fcurves if a else []
def authored(o):
    tracks=[]
    for f in provider(o):
        tracks.append({'path':f.data_path,'index':f.array_index,'keys':[[*k.co,k.interpolation] for k in f.keyframe_points]})
    return tracks
def near(vs, tree):
    minima=sorted(tree.find_nearest(v)[3]*1000 for v in vs)
    return {'minimum_mm':minima[0],'fifth_smallest_mm':minima[min(len(minima)-1,4)],'median_mm':minima[len(minima)//2]}
def principal(vs):
    c=sum(vs,Vector())/len(vs); q=[v-c for v in vs]
    a=max(q,key=lambda x:x.length).normalized()
    for _ in range(14):
        b=sum((r*r.dot(a) for r in q),Vector())
        if b.length<1e-8:break
        a=b.normalized()
    pts=[v.dot(a) for v in q]; return a,max(pts)-min(pts),min(pts),max(pts)
def mesh(o):
    m=o.to_mesh()
    try:
        return ([v.co.copy() for v in m.vertices],[tuple(p.vertices) for p in m.polygons],
            [int(p.material_index) for p in m.polygons], [x.name if x else None for x in m.materials])
    finally:o.to_mesh_clear()
def mat(m):
    result={'name':m.name,'viewport_rgba':[float(v) for v in m.diffuse_color], 'nodes':[]}
    if not m.use_nodes:return result
    result['node_tree_action']=authored(m.node_tree)
    result['native_material_action']=authored(m)
    result['material_drivers']=[d.data_path for d in (m.animation_data.drivers if m.animation_data else [])]
    result['node_tree_drivers']=[d.data_path for d in (m.node_tree.animation_data.drivers if m.node_tree.animation_data else [])]
    for n in sorted(m.node_tree.nodes,key=lambda x:x.name):
        node={'name':n.name,'type':n.type,'inputs':{}}
        for i in n.inputs:
            if hasattr(i,'default_value') and (i.name in ('Base Color','Roughness','Strength','Color1','Color2','Factor','Fac','Scale','A','B') or n.type=='GROUP'):
                node['inputs'][i.name]={'linked':bool(i.is_linked),'value':serial(i.default_value)}
        if hasattr(n,'color_ramp'):
            node['palette']=[(e.position, list(e.color)) for e in n.color_ramp.elements]
        if n.type=='RGB':node['rgb']=list(n.outputs[0].default_value)
        if hasattr(n,'attribute_name'):node['attribute']=n.attribute_name
        result['nodes'].append(node)
    return result
def state(o,dg,graph,layer,instances,wood=None):
    e=o.evaluated_get(dg)
    ev=(not e.hide_render and not e.hide_viewport and o.name in graph and o.visible_get(view_layer=layer))
    h={'native_type':o.type,'actual_evaluated_visible':False,'direct_visible_flags':ev,'graph_present':o.name in graph,
       'native_instance_mesh_count':len(instances),
       'native_instance_mesh_names':sorted(instances),
       'hide_render':bool(e.hide_render),'hide_viewport':bool(e.hide_viewport),'world_origin':list(e.matrix_world.translation),
       'evaluated_scale':list(e.matrix_world.to_scale()),'object_rgba':list(e.color),
       'modifier_states':[{k:serial(getattr(m,k)) for k in ('name','type','show_viewport','show_render')} for m in e.modifiers]}
    if ev and o.type in ('MESH','CURVE'):
        v,p,mi,slots=mesh(e)
        if not v:
            h.update({'visible_flags_but_empty_direct_geometry':True,'native_geometry_vertices':0,
                      'actual_evaluated_visible':bool(instances)})
            return h
        h['actual_evaluated_visible']=True
        w=[e.matrix_world@a for a in v]; a,ln,lo,hi=principal(w)
        edges=set(tuple(sorted((a,b))) for poly in p for a,b in zip(poly,poly[1:]+poly[:1]))
        comp={}
        for i,j in edges:comp.setdefault(i,set()).add(j);comp.setdefault(j,set()).add(i)
        sizes=[]; visited=set()
        for i in range(len(w)):
            if i in visited:continue
            todo=[i];visited.add(i);size=0
            while todo:
                u=todo.pop();size+=1
                for j in comp.get(u,()):
                    if j not in visited:todo.append(j);visited.add(j)
            sizes.append(size)
        h.update({'native_geometry_vertices':len(w),'faces':len(p),'geometry_components_size':sorted(sizes,reverse=True),
          'local_geometry_coordinate_sha256':exact_hash(v),'world_geometry_coordinate_sha256':exact_hash(w),
          'native_pca_length_m':ln,'native_bbox_mm':[1000*(max(a[i] for a in w)-min(a[i] for a in w)) for i in range(3)],
          'material_face_counts':{k:mi.count(k) for k in set(mi)},'native_material_names':slots,
          'native_materials':[mat(s.material) for s in e.material_slots if s.material],
          'same_shoot_exact_bark_clearance_mm':near(w,wood) if wood else None})
    if instances:h['actual_evaluated_visible']=True
    return h
def main():
    i,dst=map(Path,sys.argv[sys.argv.index('--')+1:]);p=Path(bpy.data.filepath)
    assert bpy.app.version==(4,3,2) and sha(p)==M and sha(i)==INV
    met=json.loads(i.read_text())['scene']
    expect=next(x for x in met['fruit_like_candidate_inventory'] if x['name']==N)
    assert expect['parent']=='Shoulder 0 · support pivot' and len(expect['visibility_key_values']['hide_render'])==3
    s=bpy.data.scenes[met['name']];bpy.context.window.scene=s
    pod=s.objects[N]; support=s.objects[STEM]
    assert pod.type==support.type=='MESH' and pod.data.name==expect['mesh'] and pod.parent.name==expect['parent']
    axis=s.objects[pod['Grain · floral axis']]
    assert axis.name==LOC+'raceme__9'
    props=[x for x in pod.keys() if x.startswith('Grain')]
    assert pod['Grain · ripe']>810 and pod['Grain · ripe']<904 and pod['Grain · open']==975 and pod['Grain · transfer']==993
    children=set(pod.children_recursive)
    related={o for o in s.objects if o.type in ('MESH','CURVE','EMPTY') and
             (o.name.startswith(LOC) or o in children or
             any(isinstance(o[k],str) and o[k] in (N,axis.name) for k in o.keys()))}
    related.update((pod,axis))
    associated_leaves=sorted((o for o in s.objects if re.match(r'^'+re.escape(STEM)+r'__n\d+__leaf__',o.name)),key=lambda o:o.name)
    assert len(associated_leaves)>0
    original_cameras=sorted([(o.name,o.data.name) for o in s.objects if o.type=='CAMERA'])
    stage=[]
    exact_visibility={}
    for f in REPORTED:
        s.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); layer=bpy.context.view_layer
        graph={e.original.name for e in dg.objects}
        e=support.evaluated_get(dg)
        assert support.name in graph and not e.hide_render and not e.hide_viewport
        vv,ff,_,_=mesh(e);wv=[e.matrix_world@v for v in vv]; tree=BVHTree.FromPolygons(wv,ff)
        tracked={o.name for o in related}
        inst={n:[] for n in tracked}
        for ii in dg.object_instances:
            if not ii.is_instance or ii.parent is None:continue
            parent=ii.parent.original.name
            if parent not in tracked:continue
            source=ii.instance_object
            if source and source.type=='MESH' and len(source.data.vertices)>0:
                inst[parent].append(source.original.name)
        fruit={o.name:state(o,dg,graph,layer,inst[o.name],tree) for o in sorted(related,key=lambda o:o.name)}
        # The native leaf family at these same spur stations is a useful discriminant;
        # actual visibility includes viewport flags and evaluated depsgraph membership.
        leaf={o.name:{'graph_present':o.name in graph,'hide_render':bool(o.evaluated_get(dg).hide_render),
                   'hide_viewport':bool(o.evaluated_get(dg).hide_viewport)}
              for o in associated_leaves}
        exact_visibility[f]=fruit[N]['actual_evaluated_visible']
        stage.append({'frame':f,'camera_binding_read_only':s.camera.name,'native_same_shoot_vertices_sha256':exact_hash(wv),
            'objects':fruit,'same_shoot_leaf_flags':leaf})
        q=fruit[N]
        print('WISTERIA_NATIVE_FRUIT_DATE',f,q['actual_evaluated_visible'],q.get('native_geometry_vertices'),q.get('native_pca_length_m'),
            q.get('same_shoot_exact_bark_clearance_mm'),sorted(x for x,o in fruit.items() if o['actual_evaluated_visible']),flush=True)
    assert sha(p)==M and sorted([(o.name,o.data.name) for o in s.objects if o.type=='CAMERA'])==original_cameras
    with dst.open('x') as f:json.dump({'source_sha256':M,'inventory_sha256':INV,'scene':s.name,'native_original_pod':N,
       'pod_original_mesh':pod.data.name,'original_same_shoot':support.name,'native_flower_axis':axis.name,
       'native_ripe_open_transfer_metadata':{k:serial(pod[k]) for k in props},'pod_original_animation':authored(pod),
       'actual_pod_presence_by_frame':exact_visibility,'camera_objects_preserved':len(original_cameras),'camera_edited':False,
       'master_saved':False,'rendered':False,'frames':stage,
       'scope':'One original attached canopy fruit and a selected same-shoot leaf family; actual geometry proof, not a render or whole-crop count.'},f,indent=2,ensure_ascii=False,allow_nan=False)
    print('WISTERIA_FRUIT_NATIVE_COMPARED',len(stage),sha(dst),flush=True)
if __name__=='__main__':main()
