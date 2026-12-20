"""Exact Wisteria R10 scene anatomy sampler, one warm green date, no render/save."""
import bpy,sys,re,json,hashlib,collections,struct
from pathlib import Path
from mathutils.bvhtree import BVHTree
NATIVE='89393149a79ca64866d43ec2093e9635107fb79ef039792d911e3398063335a5'
SCENE='Ochiba • Japanese wisteria'; DATE=832
LEAVES=re.compile(r'^(A · (arm[0-5](?:\.[A-Za-z0-9]+)*))__n(\d+)__leaf__9$')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def samp_hash(v):return hashlib.sha256(b''.join(struct.pack('<3f',*a) for a in v)).hexdigest()
def native_mesh(e):
    m=e.to_mesh()
    assert m is not None
    try:
        v=[v.co.copy() for v in m.vertices]
        p=[(x.material_index,tuple(x.vertices)) for x in m.polygons]
        vm=[s.name if s else None for s in m.materials]
        return v,p,vm
    finally:e.to_mesh_clear()
def plainmaterial(m):
    return {'name':m.name,'use_nodes':bool(m.use_nodes),
            'viewport_linear_rgba':list(m.diffuse_color),
            'shader_nodes':[
              {'name':n.name,'type':n.type,'shader_outputs_linked':sum(o.is_linked for o in n.outputs),
               'attribute':getattr(n,'attribute_name',None),
               'roughness_linked':bool(n.inputs.get('Roughness') and n.inputs['Roughness'].is_linked),
               'base_color_linked':bool(n.inputs.get('Base Color') and n.inputs['Base Color'].is_linked)}
              for n in m.node_tree.nodes if n.type in ('BSDF_PRINCIPLED','BSDF_TRANSLUCENT','MIX_SHADER','ATTRIBUTE','OUTPUT_MATERIAL')
            ] if m.use_nodes else []}
def authored_tracks(o):
    a=o.animation_data.action if o.animation_data else None
    if a is None:return []
    return [{'property':c.data_path,'index':c.array_index,
      'samples':[[float(k.co[0]),float(k.co[1]),k.interpolation] for k in c.keyframe_points] if c.data_path in ('hide_render','hide_viewport','scale') else len(c.keyframe_points)}
      for c in a.fcurves if c.data_path in ('hide_render','hide_viewport','scale','location','rotation_euler','rotation_quaternion')]
def is_up(o,e,graph,layer):
    return o.name in graph and not e.hide_render and not e.hide_viewport and o.visible_get(view_layer=layer)
def candidates(s,dg,graph,layer):
    b=collections.defaultdict(list); total=0
    for o in s.objects:
        m=LEAVES.fullmatch(o.name)
        if not m or o.type!='MESH' or o.parent is None or not o.parent.name.startswith('Shoulder '):continue
        total+=1
        owner=s.objects.get(m.group(1)); e=o.evaluated_get(dg)
        if owner and owner.type=='MESH' and is_up(o,e,graph,layer) and is_up(owner,owner.evaluated_get(dg),graph,layer):
            b[m.group(2).split('.')[0]].append((o,owner))
    assert set(b)=={f'arm{k}' for k in range(6)}
    # Stable sorting and range index sample, not size/count cherry-picking.
    pick=[]
    for key,pairs in sorted(b.items()):
        pairs.sort(key=lambda a:a[0].name); distinct=[]
        for j in (len(pairs)//4, len(pairs)*3//4):
            preferred=pairs[j]
            if preferred[1].name in distinct:
                preferred=next((pairs[l] for l in sorted(range(len(pairs)),key=lambda l:abs(l-j)) if pairs[l][1].name not in distinct),preferred)
            distinct.append(preferred[1].name);pick.append(preferred)
    return total,{k:len(z) for k,z in b.items()},pick
def evidence(s,dg,graph,layer,obj,own):
    e=obj.evaluated_get(dg);h=own.evaluated_get(dg)
    v,p,mat=native_mesh(e); bv,bp,_=native_mesh(h)
    assert all((v,p,bv,bp))
    W=[e.matrix_world@a for a in v];wood=[h.matrix_world@a for a in bv]
    tree=BVHTree.FromPolygons(wood,[a[1] for a in bp])
    bare=sorted(tree.find_nearest(w)[3]*1000 for w in W)
    wb=e.matrix_world.translation
    rec=tree.find_nearest(wb)
    return {'leaf':obj.name,'locally_indexed_owning_wood':own.name,'tree_parent':obj.parent.name,'actual_evaluated_leaf_and_owner_visible':True,
        'data_mesh':obj.data.name,'native_source_vertices':len(obj.data.vertices),'native_evaluated_vertices':len(v),'native_evaluated_polygons':len(p),
        'leaf_object_rgba':[float(x) for x in e.color],
        'local_geometry_sha256':samp_hash(v),'same_wood_evaluated_world_geometry_sha256':samp_hash(wood),
        'object_transform':[[float(x) for x in row] for row in e.matrix_world],
        'mesh_vertex_minimum_fifth_and_median_distance_to_same_wood_mm':[bare[0],bare[4],bare[len(bare)//2]],
        'object_origin_to_same_wood_mm':rec[3]*1000,
        'mesh_material_slots':mat,'linked_materials':[plainmaterial(s.material) for s in e.material_slots if s.material],
        'modifiers':[{'name':m.name,'type':m.type,'render':bool(m.show_render),'viewport':bool(m.show_viewport)} for m in e.modifiers],
        'controls':authored_tracks(obj), 'vertices':[list(x) for x in v],'faces':p}
def main():
    out=Path(sys.argv[sys.argv.index('--')+1]);p=Path(bpy.data.filepath)
    assert not out.exists() and bpy.app.version==(4,3,2) and p.stat().st_size==104719949 and sha(p)==NATIVE
    s=bpy.data.scenes[SCENE];bpy.context.window.scene=s
    assert any(m.name=='Pods' and m.frame==DATE for m in s.timeline_markers)
    cameras=sorted((o.name,o.data.name)for o in s.objects if o.type=='CAMERA')
    s.frame_set(DATE);dg=bpy.context.evaluated_depsgraph_get();layer=bpy.context.view_layer
    graph={a.original.name for a in dg.objects}
    total,count,pick=candidates(s,dg,graph,layer)
    native=[]
    for obj,owner in pick:
        rec=evidence(s,dg,graph,layer,obj,owner)
        native.append(rec)
        print('WISTERIA_MATURE_ATTACHED_LEAF',obj.name,owner.name,rec['native_evaluated_vertices'],
              rec['native_evaluated_polygons'],rec['mesh_material_slots'],rec['mesh_vertex_minimum_fifth_and_median_distance_to_same_wood_mm'][:2],flush=True)
    assert len(native)==12 and sha(p)==NATIVE and cameras==sorted((o.name,o.data.name)for o in s.objects if o.type=='CAMERA')
    with out.open('x') as f:
        json.dump({'source_master_sha256':NATIVE,'blender':'4.3.2','scene':SCENE,'mature_green_native_frame':DATE,
                  'scene_camera_untouched':len(cameras),'authored_canopy_leaf_candidates':total,
                  'evaluated_both_leaf_and_owning_wood_counts':count,'sample_method':'two stable name-rank quartiles per original shoulder, with two distinct woody owners when available',
                  'master_saved':False,'rendered':False,'samples':native},f,ensure_ascii=False,allow_nan=False)
    print('WISTERIA_MATURE_LEAF_NATIVE_EXTRACTED',len(native),sha(out),flush=True)
if __name__=='__main__':main()
