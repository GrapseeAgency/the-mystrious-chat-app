"""Actual read-only earlier Maple matched native source/geometry contact.
Same real original petiole vertex and source GN wind placement, true existing
source host axis only. Original and new dates separate, no render or save.
Actual measured contact receipt survives a held artistic/source gate.
"""
import sys,json,hashlib,math,importlib.util
from pathlib import Path
import numpy as np
from mathutils import Vector
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;BASE=HERE.parent;sys.path.insert(0,str(HERE))
import maple_persistent_growth_native as G
NAME='Maple V14 transient original leaf point index';DATES=(140,250,280,312,345)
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
            a=m.attributes[NAME];assert a.domain=='POINT'and len(a.data)==len(m.vertices) and 0<len(m.vertices)<=3306 and not len(m.polygons)
            points={q.value:(e.matrix_world@p.co).copy()for p,q in zip(m.vertices,a.data)};assert len(points)==len(m.vertices)and all(0<=i<3306 for i in points)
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

def sample(bpy,c,frame):
    S=c['S'];leaf=c['leaf'];wood=c['wood'];initial=cam_ledger(S);proof=G.read(G.SROOT/'adult-leaf-source-seat-evidence-verified-v1/source-proof.json','32180123ce81470958adbe442de90957b90e15e79e56a93280c9bb5f172287e8');ident_path=G.CACHE/'actual-leaf-host-and-transport-witness.json';assert H(ident_path)==c['src']['local_actual_leaf_identity_and_support_witness']['sha256'];ident=json.loads(ident_path.read_bytes())['actual_all_existing_leaf_host_identities'];assert len(ident)==3306
    S.frame_set(frame);bpy.context.view_layer.update();points,probe=read_petiole_points(bpy,S,leaf,proof);dg=bpy.context.evaluated_depsgraph_get();e=wood.evaluated_get(dg);m=e.to_mesh();assert len(m.vertices)==53505 and len(m.polygons)==49971;m.calc_loop_triangles()
    try:
        V=np.asarray([tuple(e.matrix_world@v.co)for v in m.vertices],'f8');F=np.asarray([tuple(t.vertices)for t in m.loop_triangles],'i4');cn=c['cn'];L=cn['actual_1040_original_axis_layout'];owner=np.full(len(V),-1,'i4');arcs=[]
        for k,(off,n,sides)in enumerate(L):
            owner[off:off+n*sides]=k;ring=V[off:off+n*sides].reshape(n,sides,3).mean(1);arcs.append(float(np.linalg.norm(np.diff(ring,axis=0),axis=1).sum()))
        moved=set(cn['actual_109_to_transport_axis_indices']);sets={i:[]for i in moved}
        for j,f in enumerate(F):
            for i in set(owner[f]):
                if i in sets:sets[i].append(j)
        sets={i:np.asarray(x,'i4')for i,x in sets.items()};assert all(len(x)>0 for x in sets.values())
        p=BASE/'maple-adult-leaf-seat-evidence-v1/leaf_source_surface_diagnostic.py';assert H(p)=='d64ed42bc6bc805c3cf5ddc175195ec6501e6c0ee241ecfb9ec61da3dc4089f5';u=importlib.util.spec_from_file_location('maple_true_old_native_triangle_distance',p);M=importlib.util.module_from_spec(u);u.loader.exec_module(M);rows=[]
        for idx,t in sorted(points.items()):
            axis=ident[idx]['axis']
            if axis not in moved:continue
            q=np.asarray(t,'f8');zone=F[sets[axis]];k,closest,dist,bary=M.closest_tri(q,V[zone]);assert math.isfinite(dist)and np.isfinite(closest).all();rows.append(dict(index=idx,exact_original_source_host_axis=axis,actual_native_petiole_root_position_m=q.tolist(),actual_same_host_nearest_evaluated_triangle_vertices=zone[k].tolist(),actual_real_same_host_native_surface_gap_m=float(dist),actual_same_host_nearest_point_m=closest.tolist(),actual_same_host_barycentric=bary.tolist()))
        if frame in (250,280,312,345):assert len(rows)>0
    finally:e.to_mesh_clear()
    S.frame_set(484);bpy.context.view_layer.update();assert initial==cam_ledger(S)and not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False)
    return dict(actual_source_frame=frame,actual_native_all_visible_original_leaf_root_indices=sorted(points),actual_native_all_1040_evaluated_axis_arclengths_m=arcs,actual_35_corrected_axes_arclengths_m={str(k):arcs[k]for k in c['src']['original35_axis_corrections']},actual_affected_leaf_same_host_geometry_rows=rows,actual_probe_restored_original_graph_geometry_and_camera=probe)

def main(bpy,mode,frame,cp,mp,ap,refpin,out):
    frame=int(frame);assert frame in DATES and mode in ('reference','candidate');new=mode=='candidate';out=Path(out);assert not out.exists();c=G.setup(bpy,cp,new,mp,ap);z=sample(bpy,c,frame)
    result=dict(scope='Actual native same-tree early growth petiole and woody arc measurement under real native wind. A source contact hold is preserved explicitly, not visual acceptance.',mode=mode,native_sha256=mp,source_author_sha256=ap,source_V12_full_acceptance_sha256=cp,actual_native_witness=z,actual_readonly_diagnostic_complete=True)
    if new:
        ref=G.ROOT/f'reference-{frame:03d}'/'proof.json';assert H(ref)==refpin;r=json.loads(ref.read_bytes());assert r['mode']=='reference'and r['native_sha256']==G.V12 and r['source_author_sha256']==G.A12 and r['actual_readonly_diagnostic_complete'];old=r['actual_native_witness'];assert old['actual_source_frame']==frame and z['actual_native_all_visible_original_leaf_root_indices']==old['actual_native_all_visible_original_leaf_root_indices'];lookup={p['index']:p for p in old['actual_affected_leaf_same_host_geometry_rows']};rows=z['actual_affected_leaf_same_host_geometry_rows'];assert set(lookup)=={p['index']for p in rows}
        inc=[];mx=0.;oldmx=0.;bad=[]
        for row in rows:
            a=lookup[row['index']];assert row['exact_original_source_host_axis']==a['exact_original_source_host_axis'];d=row['actual_real_same_host_native_surface_gap_m'];d0=a['actual_real_same_host_native_surface_gap_m'];inc.append(d-d0);mx=max(mx,d);oldmx=max(oldmx,d0)
            if d-d0>.0005 or d>.006:bad.append(dict(leaf_index=row['index'],source_axis=row['exact_original_source_host_axis'],old_actual_native_same_host_gap_m=d0,new_actual_native_same_host_gap_m=d,actual_gap_increase_m=d-d0))
        result.update(actual_exact_old_native_matching_reference_sha256=refpin,actual_same_native_visible_leaf_instance_identity_exact=True,actual_native_old_max_same_host_leaf_gap_m=oldmx,actual_native_new_max_same_host_leaf_gap_m=mx,actual_max_new_gap_increase_m=max(inc,default=0.),actual_native_same_host_contact_violations=bad,actual_native_same_host_contact_gate_passed=not bad)
    else:assert refpin=='-'
    assert H(bpy.data.filepath)==mp
    with out.open('x')as f:json.dump(result,f,sort_keys=True,indent=2,allow_nan=False);f.write('\n')
if __name__=='__main__':
    import bpy
    main(bpy,*sys.argv[sys.argv.index('--')+1:])
