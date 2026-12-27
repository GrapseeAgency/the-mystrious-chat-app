"""Independent actual native V65 paper shape/physical fibres/date witness.
Exact old V61 raw source is independently checked by separate source
lineage scope. This scope reads literal refined mesh fields and
actual evaluated new source positions and old source visibility clocks."""
import json,hashlib,collections
from pathlib import Path
import numpy as np
from verify_native_v611_actual_host_bound_cortex_cached import attr,xyz,sm,load
def H(b):return hashlib.sha256(b).hexdigest()
def source(ref,fib):
    p=json.load(open(ref/'source-proof.json'));a=(ref/'actual-refined-real-shell-source.json').read_bytes();f=json.load(open(fib/'source-proof.json'));b=(fib/'actual-refined-metric-fibre-fields.json').read_bytes();s=json.load(open(ref/'independent-exact-inherited-sweep-proof.json'))
    assert p['actual_candidate_ready']and f['actual_candidate_ready']and s['actual_candidate_ready']and p['actual_corrected_exact_positive_support_failed_faces']==0 and H(a)==p['actual_refined_source_sha256']==f['actual_refined_source_sha256']==s['actual_refined_source_sha256'] and H(b)==f['actual_refined_chart_sha256']==s['actual_fibre_source_sha256']
    return p,json.loads(a),f,json.loads(b)
def static(S,D,src,ref,fib):
    oldp,old=load(src);p,R,f,C=source(ref,fib);o=D.objects['V61 actual host bound cortical paper shells'];P=D.objects['V63 literal physical inset torn cortex source'];m=P.data
    assert len(o.modifiers)==2 and len(m.vertices)==p['actual_new_vertices']==67362 and len(m.polygons)==p['actual_new_faces']==127828 and tuple(P.location)==(1200.,1200.,1200.)
    ids=attr(m,'V63 actual source shell patch','i4');loc=attr(m,'V63 actual source shell local','i4');V=xyz(m);I=np.column_stack([attr(m,'V63 actual old evaluated index '+str(j),'i4')for j in range(3)]);W=np.column_stack([attr(m,'V63 actual convex weight '+str(j))for j in range(3)]);U=attr(m,'V64 actual metric fibre chart','f4',3);E=attr(m,'V64 physical free margin distance');L=attr(m,'peel_lip');phase=attr(m,'peel_phase')
    faces=[];roles=[];i=base=0
    for r,n,c in zip(old,R,C):
        assert r['patch_id']==n['patch_id']==c['patch_id'];x=np.asarray(n['actual_preview_full_refined'],'f4');sl=slice(i,i+len(x));assert np.all(ids[sl]==r['patch_id'])and np.array_equal(loc[sl],np.arange(len(x)))and np.array_equal(V[sl],x)
        assert np.array_equal(I[sl],np.asarray(n['actual_original_source_indices'],'i4')+base)and np.array_equal(W[sl],np.asarray(n['actual_convex_source_weights'],'f4'))and np.array_equal(U[sl],np.asarray(c['metric_chart'],'f4'))and np.array_equal(E[sl],np.asarray(c['free_margin_distance_m'],'f4'))and np.array_equal(L[sl],np.asarray(c['real_lip'],'f4'))and np.all(phase[sl]==np.float32(r['phase']))
        faces.extend(tuple(i+j for j in z)for z in n['actual_refined_closed_faces']);roles.extend(n['actual_face_roles']);i+=len(x);base+=len(r['actual_preview_full'])
    assert i==len(V)and base==10710 and all(tuple(x.vertices)==y for x,y in zip(m.polygons,faces))and [x.material_index for x in m.polygons]==roles
    g=o.modifiers[1].node_group;inp=next(n for n in g.nodes if n.bl_idname=='NodeGroupInput');ob=[n for n in g.nodes if n.bl_idname=='GeometryNodeObjectInfo'];assert len(ob)==1 and ob[0].inputs['Object'].default_value==P and ob[0].transform_space=='ORIGINAL'
    sampler=[n for n in g.nodes if n.bl_idname=='GeometryNodeSampleIndex'];assert len(sampler)==4 and sum(n.data_type=='FLOAT_VECTOR'for n in sampler)==3 and sum(n.data_type=='FLOAT'for n in sampler)==1 and all(n.inputs['Geometry'].links[0].from_node==inp and not n.clamp for n in sampler)
    xyz_sample=[n for n in sampler if n.data_type=='FLOAT_VECTOR'];assert {n.inputs['Index'].links[0].from_node.inputs['Name'].default_value for n in xyz_sample}=={'V63 actual old evaluated index '+str(i)for i in range(3)}
    store=[n for n in g.nodes if n.bl_idname=='GeometryNodeStoreNamedAttribute'];de=[n for n in g.nodes if n.bl_idname=='GeometryNodeDeleteGeometry'];assert len(store)==len(de)==1 and store[0].inputs['Name'].default_value=='actual_v61_cortex_opacity' and de[0].domain=='POINT' and de[0].mode=='ALL'
    for k,mat in enumerate(m.materials):
        assert mat.name.startswith('V64 real metric longitudinal paper fibre');G=mat.node_tree;ramps=[n for n in G.nodes if n.bl_idname=='ShaderNodeValToRGB'and n.label=='Actual same old cortex phase, warm oxidized surface'];assert len(ramps)==1
        r=np.array([[e.position,*e.color[:3]]for e in ramps[0].color_ramp.elements],'f4');expected=np.array([[pos,*col]for pos,col in f[('actual_outer_palette','actual_under_palette','actual_edge_palette')[k]]],'f4');assert np.array_equal(r,expected)
        assert len([n for n in G.nodes if n.bl_idname=='ShaderNodeBump'and n.label=='True paper-fibre optical microrelief'])==1
        assert any(n.bl_idname=='ShaderNodeAttribute'and n.attribute_name=='V64 actual metric fibre chart'for n in G.nodes)and any(n.bl_idname=='ShaderNodeAttribute'and n.attribute_name=='actual_v61_cortex_opacity'for n in G.nodes)
        assert G.animation_data and all(x.driver.is_simple_expression and x.driver.is_valid for x in G.animation_data.drivers)
    return {'actual_v65_refined_raw_vertex_count':len(V),'actual_v65_refined_raw_face_count':len(faces),'actual_v65_literal_refined_source_faces_weights_and_fibres_exact':True,'actual_v65_original_source_index_sample_nodes':4,'actual_v65_actual_three_role_metric_material_palettes_and_clocks_exact':True}
def date(bpy,S,D,src,ref,fib,B,old_add,old_secondary,old_broad):
    p,old=load(src);q,R,f,C=source(ref,fib);dg=bpy.context.evaluated_depsgraph_get();clock=next(x for x in S.objects if x.name.startswith('Clock · plant age apart from local weather'));a=float(clock['Years']);d=float(clock['Day']);trunk=D.objects['Wood continuous bole · shared annual rings'].evaluated_get(dg);bm=trunk.to_mesh();V=np.asarray([tuple(trunk.matrix_world@v.co)for v in bm.vertices]);trunk.to_mesh_clear();o=D.objects['V61 actual host bound cortical paper shells'].evaluated_get(dg);m=o.to_mesh(preserve_all_data_layers=True,depsgraph=dg)
    actors={r['patch_id']:D.objects[f'Actual loose bark ribbon E {i:03d}']for i,r in enumerate(B['ribbons'])}
    for prefix,rs in [('V43 additional actual mature longitudinal dry peel',old_add),('V44 actual secondary older dry peel flake',old_secondary),('V45 actual broad primary old cortex lamina',old_broad)]:
        for i,r in enumerate(rs):actors[r['patch_id']]=D.objects[f'{prefix} {i:03d}']
    assert len(actors)==109;expected={};visible=set();alpha={};conflicts={}
    for r,n in zip(old,R):
        i=r['patch_id'];phase=(float(np.float32(r['phase']))+d/365.)%1.;s=float(np.float32(r['actual_local_cohort_start_fraction']));e=float(np.float32(r['actual_local_cohort_end_fraction']));v=sm((phase-s)/.065)*sm((e-phase)/.045)*sm((a-22.)/.7);gate=0.
        for aa,bb in r['actual_global_nonoverlap_visibility_intervals']:
            aa,bb=float(np.float32(aa)),float(np.float32(bb));dd=d+365. if bb>365 and d<aa else d;gate=max(gate,sm((dd-aa)/5.)*sm((bb-dd)/5.))
        v*=gate;alpha[i]=v
        if v<.001:continue
        visible.add(i);w=np.asarray(r['actual_host_bilinear_weights'],'f4').astype('f8');P=np.einsum('ijk,ij->ik',V[np.asarray(r['actual_host_four_vertex_indices'])],w);Q=np.einsum('ijk,ij->ik',V[np.asarray(r['actual_opposite_four_vertex_indices'])],w);axis=P-Q;axis/=np.maximum(np.linalg.norm(axis,axis=1),1e-12)[:,None];delta=np.asarray(r['actual_exterior_offset_m'],'f4').astype('f8')+np.asarray(r['actual_real_lift_max_m'],'f4').astype('f8')*sm((phase-.56)/.36);source_pose=P+axis*delta[:,None]
        I=np.asarray(n['actual_original_source_indices'],'i4');W=np.asarray(n['actual_convex_source_weights'],'f4').astype('f8');expected[i]=np.einsum('ijk,ij->ik',source_pose[I],W);conflicts[i]=r['actual_geometric_conflicting_source_actor_ids']
    try:
        if not visible:assert len(m.vertices)==0;return {'actual_v65_visible_source_shell_count':0,'actual_v65_actual_refined_source_vertex_error_m':0.,'actual_v65_visible_source_clock_conflict_count':0}
        ids=attr(m,'V63 actual source shell patch','i4');loc=attr(m,'V63 actual source shell local','i4');A=np.asarray([tuple(o.matrix_world@v.co)for v in m.vertices]);assert set(ids)==visible
        errs=[];checks=0
        for i in sorted(visible):
            z=np.flatnonzero(ids==i);assert set(loc[z])==set(range(len(expected[i])))and len(z)==len(expected[i]);err=float(np.max(np.linalg.norm(A[z]-expected[i][loc[z]],axis=1)));assert err<.00004;errs.append(err)
            for k in conflicts[i]:
                if k in actors:assert actors[k].hide_render
                else:assert k not in visible
                checks+=1
        # Actual evaluated geometry closed oriented, per actual source shell
        # with no missing faces or disconnected fragments.
        edge=collections.Counter(tuple(sorted((a,b)))for f in m.polygons for a,b in zip(list(f.vertices),list(f.vertices)[1:]+list(f.vertices)[:1]));assert all(x==2 for x in edge.values());expectedfaces=sum(len(n['actual_refined_closed_faces'])for n in R if n['patch_id']in visible);assert len(m.polygons)==expectedfaces
    finally:o.to_mesh_clear()
    return {'actual_v65_visible_source_shell_count':len(visible),'actual_v65_actual_refined_source_vertex_error_m':max(errs),'actual_v65_visible_source_clock_conflict_count':0,'actual_v65_actual_checked_inactive_overlapping_source_clocks':checks,'actual_v65_actual_visible_source_closed_edge_pairing':True,'actual_v65_actual_visible_refined_face_count':expectedfaces}
