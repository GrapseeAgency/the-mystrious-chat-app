"""Read-only real GN petiole-contact diagnostic for the exact current Maple.
Use a temporary single-point geometry probe at the native leaf prototype's
actual indexed petiole root. All real GN phase, scale, position and rotation
operations remain exact; no sudden full 1.8M-vertex realization, no render or
save, no actual source geometry or camera modification. Native root only.
"""
import sys,json,hashlib,math
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;BASE=HERE.parent;SROOT=BASE/'japanese-maple';CACHE=SROOT/'adult-leaf-source-seat-evidence-verified-v1';SOURCE='32180123ce81470958adbe442de90957b90e15e79e56a93280c9bb5f172287e8';DAT='86982f20978521c62ba4484b7898bc12abc962c82361852333440665b3ce607b';V11='e80fac8c82ca68e5a26c05452dd0ce3ab4ff1e6881b419b1c66c23a8264deb54';STOCK='b8cbaca95a32075f175aeda15a3da69cf49b31cd80e9d9ed91801a64f84c6f20';V12PURE='c714f385d76b10d0dde1c8fe58ffbd1eef3bbb7f609f0360911f4ec47dea730b';NAME='Maple diagnostic exact source point index';ROOT=SROOT/'native-adult-leaf-seat-witness-v1'
def H(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def js(q):return json.dumps(q,sort_keys=True,separators=(',',':')).encode()
def hashb(b):return hashlib.sha256(b).hexdigest()
def graph_signature(g):
    def val(q):
        if q is None or isinstance(q,(int,float,str,bool)):return q
        if hasattr(q,'name_full')and hasattr(q,'bl_rna'):return [q.bl_rna.identifier,q.name_full]
        if hasattr(q,'__iter__'):return [val(x)for x in q]
        return str(type(q))
    fields=('operation','input_type','data_type','transform_space','clamp','interpolation_type','domain','mode')
    return hashb(js([[(n.name,n.bl_idname,[(k,val(getattr(n,k)))for k in fields if hasattr(n,k)],[(s.identifier,val(s.default_value))for s in n.inputs if hasattr(s,'default_value')])for n in g.nodes],sorted((l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier)for l in g.links)]))
def action_ledger(o):
    K=o.data.shape_keys;h=hashlib.sha256()
    for k in K.key_blocks:
        a=np.empty(len(k.data)*3,dtype='f4');k.data.foreach_get('co',a);h.update(k.name.encode());h.update(a.tobytes())
    if K.animation_data and K.animation_data.action:
        for f in K.animation_data.action.fcurves:
            h.update(f.data_path.encode());h.update(js([(list(q.handle_left),list(q.co),list(q.handle_right),q.interpolation,q.handle_left_type,q.handle_right_type)for q in f.keyframe_points]))
    for a in o.data.attributes:
        if a.domain=='POINT'and a.data_type=='FLOAT':
            v=np.empty(len(a.data),dtype='f4');a.data.foreach_get('value',v);h.update(a.name.encode());h.update(v.tobytes())
    return h.hexdigest()
def cam_ledger(S):return hashb(js([[(o.name,list(map(list,o.matrix_world)),o.data.type,o.data.lens,o.data.ortho_scale)for o in S.objects if o.type=='CAMERA'],[(m.name,m.frame,m.camera.name if m.camera else None)for m in S.timeline_markers],S.camera.name,S.frame_current]))
def source(bpy,mode,masterpin,receiptpin):
    assert H(CACHE/'source-proof.json')==SOURCE and H(CACHE/'all-source-seat-distance-records.json')==DAT and H(SROOT/'v12-adult-phenology-source-proof.json')==V12PURE
    proof=json.loads((CACHE/'source-proof.json').read_bytes());rows=json.loads((CACHE/'all-source-seat-distance-records.json').read_bytes());assert len(rows)==3306 and sum(not q['actual_leaf_early']for q in rows)==3304 and proof['source_V11_native_sha256']==V11
    old=SROOT/'native-author-guarded-structural-v11';op=old/'reopen-proof.json';assert H(op)==STOCK and H(old/'Japanese-Maple-Structural-V11.blend')==V11
    S=bpy.context.scene;assert S.frame_current==484 and bpy.data.objects.get('Maple V11 · organic living fork and roots');wood=bpy.data.objects['Maple V11 · organic living fork and roots']
    if mode=='old':
        assert masterpin==V11 and receiptpin==STOCK and Path(bpy.data.filepath)==old/'Japanese-Maple-Structural-V11.blend'and H(bpy.data.filepath)==V11;leaf=next(o for o in S.objects if o.name.startswith('Opposite leaf pairs · authored mounts'));frame=480
    else:
        root=SROOT/'native-author-guarded-adult-year-v12';master=root/'Japanese-Maple-Adult-Year-V12.blend';author=root/'author-proof.json';source=root/'verify-source/proof.json';phase=root/'verify-year-810-880/proof.json'
        assert Path(bpy.data.filepath)==master and H(master)==masterpin and H(author)==receiptpin
        a=json.loads(author.read_bytes());q=json.loads(source.read_bytes());r=json.loads(phase.read_bytes());assert a['native_sha256']==q['native_sha256']==r['native_sha256']==masterpin and q['exact_author_sha256']==r['exact_author_sha256']==receiptpin and q['scope']=='verify-source'and r['scope']=='verify-year'and q['independent_reopen']and r['independent_reopen']and a['source_V11_sha256']==V11 and a['source_pure_SHA256']==V12PURE
        assert next(x for x in r['actual_clock_and_organic_seat_dates']if x['frame']==845)['actual_native_new_leaf_instances']>=3304;leaf=bpy.data.objects[a['leaf']['new_leaf']];frame=845
    assert len(leaf.data.vertices)==3306 and len(leaf.modifiers)==1 and wood.matrix_world.is_identity and len(wood.data.vertices)==53505
    return S,wood,leaf,frame,rows,proof

def read_petiole_points(bpy,S,leaf,proof):
    mod=leaf.modifiers[0];g=mod.node_group;old_info=next(n for n in g.nodes if n.bl_idname=='GeometryNodeObjectInfo');proto=old_info.inputs['Object'].default_value;assert len(proto.data.vertices)==proof['actual_native_prototype_dimensions'][0]==564
    root_idx=proof['actual_original_prototype_nearest_origin_vertex'];v=proto.data.vertices[root_idx].co.copy();assert (v-Vector(proof['actual_native_prototype_nearest_origin_unit_position'])).length<1e-9
    before=graph_signature(g);before_action=action_ledger(leaf);before_cam=cam_ledger(S);assert leaf.data.attributes.get(NAME)is None
    attr=None;tmp=None;mesh=None;gg=None
    try:
        attr=leaf.data.attributes.new(NAME,'INT','POINT');attr.data.foreach_set('value',list(range(3306)));leaf.data.update()
        mesh=bpy.data.meshes.new('Maple transient exact petiole point');mesh.from_pydata([tuple(v)],[],[]);mesh.update();tmp=proto.copy();tmp.name='Maple transient original-matrix single petiole point';tmp.data=mesh;proto.users_collection[0].objects.link(tmp);tmp.hide_render=True;tmp.hide_set(True)
        assert max(abs(a-b)for x,y in zip(tmp.matrix_world,proto.matrix_world)for a,b in zip(x,y))<1e-7
        gg=g.copy();gg.name='Maple transient true GN root point diagnostic';info=next(n for n in gg.nodes if n.bl_idname=='GeometryNodeObjectInfo');assert info.name==old_info.name;info.inputs['Object'].default_value=tmp
        out=next(n for n in gg.nodes if n.type=='GROUP_OUTPUT');dst=out.inputs['Geometry'];assert len(dst.links)==1;orig=dst.links[0].from_socket;gg.links.remove(dst.links[0]);real=gg.nodes.new('GeometryNodeRealizeInstances');gg.links.new(orig,real.inputs['Geometry']);gg.links.new(real.outputs['Geometry'],dst);mod.node_group=gg
        leaf.update_tag();bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();e=leaf.evaluated_get(dg);m=e.to_mesh(preserve_all_data_layers=True,depsgraph=dg)
        try:
            a=m.attributes[NAME];assert a.domain=='POINT'and len(a.data)==len(m.vertices)==3304 and not len(m.polygons)
            points={q.value:(e.matrix_world@p.co).copy()for p,q in zip(m.vertices,a.data)};assert len(points)==3304 and all(0<=i<3306 for i in points)
        finally:e.to_mesh_clear()
    finally:
        mod.node_group=g
        if attr:leaf.data.attributes.remove(attr)
        if gg:bpy.data.node_groups.remove(gg)
        if tmp:bpy.data.objects.remove(tmp,do_unlink=True)
        if mesh:bpy.data.meshes.remove(mesh)
        leaf.update_tag();bpy.context.view_layer.update()
    assert before==graph_signature(g)and action_ledger(leaf)==before_action and cam_ledger(S)==before_cam and leaf.data.attributes.get(NAME)is None
    return points,dict(actual_original_GN_graph_sha256=before,actual_original_leaf_pose_and_action_sha256=before_action,actual_same_source_prototype_real_root_index=root_idx,actual_original_leaf_group_and_attributes_restored=True,actual_exact_source_GN_transform_used_no_approximate_synthetic_probe=True)

def run(bpy,mode,mp,ap,out):
    assert not out.exists();S,wood,leaf,frame,rows,proof=source(bpy,mode,mp,ap);initial=S.frame_current;initial_cam=cam_ledger(S);S.frame_set(frame);bpy.context.view_layer.update();points,h=read_petiole_points(bpy,S,leaf,proof);assert set(points)=={q['leaf_index']for q in rows if not q['actual_leaf_early']}
    dg=bpy.context.evaluated_depsgraph_get();e=wood.evaluated_get(dg);m=e.to_mesh();m.calc_loop_triangles();V=[e.matrix_world@v.co for v in m.vertices];F=[tuple(x.vertices)for x in m.loop_triangles];assert len(V)==53505 and len(m.polygons)==49971;T=BVHTree.FromPolygons(V,F,all_triangles=True,epsilon=0.);actual=[]
    try:
        for q in rows:
            i=q['leaf_index']
            if i not in points:continue
            source=q['actual_source_triangle_vertex_ids'];p0=points[i];target=sum((V[k]*float(b)for k,b in zip(source,q['actual_source_barycentric'])),Vector((0,0,0)));near,n,f,d=T.find_nearest(p0);assert near is not None
            dist=float((p0-target).length);assert math.isfinite(dist)and math.isfinite(d) and d<=dist+2e-6
            actual.append(dict(leaf_index=i,actual_current_real_petiole_root_position_m=list(p0),actual_same_source_wood_triangle_indices=source,actual_current_corresponding_wood_surface_m=list(target),actual_corresponding_wood_surface_gap_m=dist,actual_nearest_real_closed_wood_surface_gap_m=float(d),actual_nearest_evaluated_face_triangle=int(f),actual_source_rest_surface_gap_m=q['actual_nearest_closed_wood_surface_distance_m'],actual_current_root_to_nearest_surface_m=list(near)))
    finally:e.to_mesh_clear()
    assert len(actual)==3304;stats={}
    for k in ('actual_corresponding_wood_surface_gap_m','actual_nearest_real_closed_wood_surface_gap_m'):
        v=np.asarray([q[k]for q in actual],'f8');stats[k]=dict(percentiles_m={str(a):float(np.percentile(v,a))for a in (0,10,25,50,75,90,95,99,100)},counts_above_m={str(a):int(np.sum(v>a))for a in (.001,.003,.006,.01,.015,.02,.03)})
    S.frame_set(initial);bpy.context.view_layer.update();assert cam_ledger(S)==initial_cam and H(bpy.data.filepath)==mp and not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False)
    z=dict(scope='Read-only actual native petiole root and corresponding real wood triangle under same actual GN annual/absolute time. Diagnostic only, not art or relaxed acceptance.',mode=mode,actual_frame=frame,native_sha256=mp,source_receipt_sha256=ap,source_rest_triangle_correspondence_sha256=DAT,actual_all_3304_mature_petiole_points=3304,actual_same_native_leaf_group_and_prototype_transform=h,actual_gap_statistics=stats,actual_worst20=sorted(actual,key=lambda x:x['actual_corresponding_wood_surface_gap_m'],reverse=True)[:20],all_actual_point_geometry_rows=actual,diagnostic_complete=True,actual_native_model_restored_unchanged=True)
    with out.open('x')as f:json.dump(z,f,sort_keys=True,indent=2,allow_nan=False);f.write('\n')
if __name__=='__main__':
    import bpy
    mode,mp,ap,out=sys.argv[sys.argv.index('--')+1:];assert mode in ('old','new');out=Path(out);assert out==ROOT/mode/'proof.json';run(bpy,mode,mp,ap,out)
