"""Root-only no-save topology-switch runtime pilot for reconstructed Silk.
Exact actual native parent supported-emergence stock necessary. Apply exact
separate root3 crest to the existing root only in memory, construct two helper
absolute-key geometries, and test whether a single original root GN modifier
selects actual 143/199/247 geometry by scene frame while helpers hidden.
Source collision/hidden-skin seals exact. This pilot NEVER saves/modifies
historical native file and never claims full-tree crown/terrain approval.
"""
from pathlib import Path
import hashlib,json,sys
import numpy as np
import bpy
from mathutils import Matrix
sys.path.insert(0,str(Path(__file__).resolve().parent))
import reconstruct_archived_prior_wood_key_coordinates_v1 as source
import verify_recovered_root_upper_continuous_world_merge_v1 as original
from verify_reauthored_v1_native_editable_stock_v1 import coords
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'actual-recovered-lateral-roundness-source-study'))
from recovered_exact_lateral_curved_sections_v1 import read_source,candidate,topology,hasharray
SEAL="49b3a9aa57142dd78d03f233baa4162ccebfda697cf6539f001070c0e2938e8d"
HIDDEN="c5843f6facf212f9a285b238f9131eaffe2fc2c7b93a3dd14ce8c3478103efc6"
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def geometry(mesh):
    return coords(mesh.vertices,'co',3),[tuple(p.vertices)for p in mesh.polygons]
def set_shape_keys(ob,dates,arrays,frames):
    assert len(dates)==len(arrays)==len(frames)
    k=ob.shape_key_add(name='Persistent reconstructed socket seed',from_mix=False)
    keys=ob.data.shape_keys;keys.use_relative=False
    k.interpolation='KEY_LINEAR';k.data.foreach_set('co',arrays[0].reshape(-1))
    for i,(d,v)in enumerate(zip(dates[1:],arrays[1:]),1):
        k=ob.shape_key_add(name=f'Reconstructed socket continuity | {int(d):03d}',from_mix=False)
        k.interpolation='KEY_LINEAR';k.data.foreach_set('co',v.reshape(-1));assert np.array_equal(coords(k.data,'co',3),v)
    actual=np.array([x.frame for x in keys.key_blocks],dtype='f8')
    assert np.all(np.diff(actual)>0)
    for d,f in zip(dates,actual):
        keys.eval_time=float(f);keys.keyframe_insert(data_path='eval_time',frame=int(d))
    fc=keys.animation_data.action.fcurves.find('eval_time')
    for x in fc.keyframe_points:x.interpolation='LINEAR'
    assert np.array_equal(coords(fc.keyframe_points,'co',2)[:,0],dates)
def helper(scene,o,name,faces,arrays,dates,oldfaces,mat,smooth):
    mesh=bpy.data.meshes.new(name+' geometry')
    mesh.from_pydata(arrays[0].tolist(),[],faces);mesh.update()
    for m in o.data.materials:mesh.materials.append(m)
    original_index={tuple(f):i for i,f in enumerate(oldfaces)}
    for p in mesh.polygons:
        i=original_index.get(tuple(p.vertices))
        p.material_index=mat if i is None else o.data.polygons[i].material_index
        p.use_smooth=smooth if i is None else o.data.polygons[i].use_smooth
    assert geometry(mesh)[1]==[tuple(f)for f in faces]
    h=bpy.data.objects.new(name,mesh);scene.collection.objects.link(h)
    h.matrix_world=Matrix.Identity(4)
    set_shape_keys(h,dates,arrays,[k.frame for k in o.data.shape_keys.key_blocks])
    h.hide_render=True;h.hide_set(True)
    assert h.hide_render and h.hide_get()
    return h
def group(o,a,b):
    g=bpy.data.node_groups.new('Actual reconstructed root socket staged topology pilot','GeometryNodeTree')
    g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    N=g.nodes;L=g.links
    inn=N.new('NodeGroupInput');out=N.new('NodeGroupOutput');time=N.new('GeometryNodeInputSceneTime')
    def read(ob):
        n=N.new('GeometryNodeObjectInfo');n.transform_space='ORIGINAL';n.inputs['Object'].default_value=ob;n.inputs['As Instance'].default_value=False
        return n.outputs['Geometry']
    def less(frame):
        n=N.new('ShaderNodeMath');n.operation='LESS_THAN';L.new(time.outputs['Frame'],n.inputs[0]);n.inputs[1].default_value=frame
        return n.outputs[0]
    def switch(choose,yes,no):
        n=N.new('GeometryNodeSwitch');n.input_type='GEOMETRY'
        L.new(choose,n.inputs['Switch']);L.new(yes,n.inputs['True']);L.new(no,n.inputs['False'])
        return n.outputs['Output']
    grown=switch(less(245),read(a),read(b))
    final=switch(less(220),inn.outputs['Geometry'],grown)
    L.new(final,out.inputs['Geometry'])
    m=o.modifiers.new('Actual hidden staged lateral root source pilot','NODES');m.node_group=g
    return m
def main(base,master,master_sha,stock_sha,out):
    assert Path(bpy.data.filepath).resolve()==master and source.sha(master)==master_sha
    assert not out.exists()
    D=Path(__file__).resolve().parent
    p=D/'ACTUAL-SILK-ROOT3-ALL-WOOD-HALFDATE-SEAL-v1.json';q=D/'actual-silk-complete-socket-hidden-switch-proof-v1.json'
    assert sha(p)==SEAL and sha(q)==HIDDEN
    seal=json.loads(p.read_bytes());hidden=json.loads(q.read_bytes())
    assert seal['actual_full_active_socket_host_and_other_old_wood_halfdate_pass'] and seal['active_halfdates_checked']==1241 and hidden['actual_both_full_changed_skin_hidden_switches_pass']
    stock=master.parent.parent/'actual-rebuilt-supported-emergence-silk-stock-v3/actual-rebuilt-supported-emergence-stock-receipt.json'
    assert source.sha(stock)==stock_sha
    s=json.loads(stock.read_bytes());assert s['species']=='silk'and s['master_sha256']==master_sha and s['actual_supported_emergence_stock_pass'] and s['actual_native_20um_visible_and_forced_matrix_predicate_exact']and not s['original_native_binary_recovered']
    au=json.loads(master.with_suffix('.author.json').read_bytes());assert au['sha256']==master_sha
    o=bpy.data.objects[au['stable_axis_history'][3]['native_object']]
    assert o.parent is None and not o.modifiers and not o.constraints and np.array_equal(np.asarray(o.matrix_world,dtype='f8'),np.eye(4))
    e=original.binding(base,'silk');d,raw=e['original'][3];host=e['lo'][3].reshape(-1,143,3)
    keys=o.data.shape_keys.key_blocks;assert len(keys)==len(d)
    for k,v,w in zip(keys,raw,host):
        assert np.array_equal(coords(k.data,'co',3),v.reshape(-1,3))
        k.data.foreach_set('co',w.reshape(-1))
        assert np.array_equal(coords(k.data,'co',3),w)
    assert np.array_equal(coords(o.data.vertices,'co',3),host[0])
    folder=base/'structural-realism';doc,x=read_source(folder,'silk',3,'separate_crest_and_cap_source')
    old=np.concatenate((host,x),1);new=np.concatenate((host,candidate(x)),1)
    assert hasharray(host)==seal['exact_original_host_143_archive_sha256'] and hasharray(old)==seal['exact_original_complete_199_archive_sha256'] and hasharray(new)==seal['new_complete_247_archive_sha256']
    _,oldfaces=geometry(o.data);socket=int(doc['actual_original_removed_face_index'])
    assert set(oldfaces[socket])==set(doc['actual_original_shared_socket_quad_boundary_ids'])
    mat=o.data.polygons[socket].material_index;smooth=o.data.polygons[socket].use_smooth
    scene=bpy.context.scene;h1=helper(scene,o,'Root3 buried original welded eight-sided pilot',doc['actual_native_exact_root_helper_face_lists'],old,d,oldfaces,mat,smooth)
    h2=helper(scene,o,'Root3 buried rounded sixteen-sided pilot',topology(doc),new,d,oldfaces,mat,smooth)
    group(o,h1,h2);rows=[]
    for f in (219.5,220.,220.5,244.5,245.,245.5,474.,738.,840.):
        scene.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update()
        eval_o=o.evaluated_get(bpy.context.evaluated_depsgraph_get());mesh=eval_o.to_mesh()
        try:
            xyz,faces=geometry(mesh)
            if f<220:array,target=host,oldfaces
            elif f<245:array,target=old,doc['actual_native_exact_root_helper_face_lists']
            else:array,target=new,topology(doc)
            expect=e['sample'](d,array,f)
            assert xyz.shape==expect.shape and faces==[tuple(v)for v in target]
            err=float(np.max(np.abs(xyz.astype('f8')-expect)))
            assert err<5.e-7,(f,err)
            assert h1.hide_render and h1.hide_get() and h2.hide_render and h2.hide_get()
            rows.append(dict(frame=f,actual_evaluated_original_root_vertex_count=len(xyz),actual_evaluated_original_root_face_count=len(faces),actual_native_source_coordinate_max_residual_m=err,actual_helper_direct_visibility_disabled=True))
        finally:eval_o.to_mesh_clear()
    assert source.sha(master)==master_sha
    report=dict(scope='Actual no-save native root modifier topology-swap runtime pilot ONLY; exact reconstructed supported source and in-memory root3 crest, independent source collision/hidden checks. No whole-tree modified file and no render claim.',species='silk',native_parent_sha256=master_sha,native_parent_stock_sha256=stock_sha,actual_root3_source_geometry_sha256=hasharray(host),actual_all_wood_halfdate_seal_sha256=SEAL,actual_hidden_switch_skin_proof_sha256=HIDDEN,actual_focal_native_runtime_rows=rows,actual_original_root_modifier_selects_exclusive_native_geometry=True,actual_native_file_saved=False)
    out.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':
    p,s,r,o,permit=sys.argv[sys.argv.index('--')+1:]
    assert permit=='ROOT_COORDINATED_SILK_NATIVE_TOPOLOGY_SWITCH_EVALUATED_SUPPORT_PILOT_V2_ONLY'
    main(Path(__file__).resolve().parents[2],Path(p).resolve(),s,r,Path(o).resolve())
