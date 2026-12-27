"""Independent actual V61 literal source shell topology, weights, clock
separation and evaluated native physical host positions. No render/save."""
import hashlib,json,math
from pathlib import Path
import numpy as np
def H(r):return hashlib.sha256(r).hexdigest()
def load(source):
    p=Path(source);q=json.loads((p/'source-proof.json').read_bytes());raw=(p/'new-host-bound-cortical-shell-source.json').read_bytes();assert q['actual_candidate_ready'] and H(raw)==q['actual_geometry_source_sha256'];return q,json.loads(raw)
def attr(me,n,dt='f4',d=1):
    a=me.attributes[n];v=np.empty(len(a.data)*d,dt);a.data.foreach_get('vector'if d==3 else'value',v);return v.reshape(-1,d)if d>1 else v
def xyz(m):
    v=np.empty(len(m.vertices)*3,'f4');m.vertices.foreach_get('co',v);return v.reshape(-1,3)
def sm(x):x=min(1,max(0,float(x)));return x*x*(3-2*x)
def static(S,D,source):
    p,rows=load(source);o=D.objects['V61 actual host bound cortical paper shells'];m=o.data;ids=attr(m,'V61 id','i4');loc=attr(m,'V61 local','i4');x=xyz(m);F=[];i=0
    # One literal bulk read per source field, then per-actor exact slices.
    fields={name:attr(m,name,t)for name,t in [(f'V61 {k} {j}','i4'if k in ('host','opposite')else'f4')for k in ('host','opposite','weight')for j in range(4)]+[(f'V61 interval {k}{j}','f4')for k in ('start','end','valid')for j in range(4)]+[(k,'f4')for k in ('V61 offset','V61 lift','peel_lip','peel_phase','V61 phase','V61 start','V61 end')]}
    rest=attr(m,'bark_rest_position','f4',3);assert np.array_equal(rest,x);roles=[];source_id_clock={}
    for r in rows:
        n=len(r['actual_preview_full']);v=np.arange(i,i+n);assert np.all(ids[v]==r['patch_id'])and np.array_equal(loc[v],np.arange(n))and np.array_equal(x[v],np.asarray(r['actual_preview_full'],'f4'));F.extend(tuple(i+k for k in f)for f in r['faces'])
        for j in range(4):
            assert np.array_equal(fields['V61 host '+str(j)][v],np.asarray(r['actual_host_four_vertex_indices'])[:,j]);assert np.array_equal(fields['V61 opposite '+str(j)][v],np.asarray(r['actual_opposite_four_vertex_indices'])[:,j]);assert np.array_equal(fields['V61 weight '+str(j)][v],np.asarray(r['actual_host_bilinear_weights'],'f4')[:,j])
            active=j<len(r['actual_global_nonoverlap_visibility_intervals']);a,b=r['actual_global_nonoverlap_visibility_intervals'][j]if active else(0.,0.)
            assert np.all(fields['V61 interval start'+str(j)][v]==np.float32(a))and np.all(fields['V61 interval end'+str(j)][v]==np.float32(b))and np.all(fields['V61 interval valid'+str(j)][v]==int(active))
        for name,k in [('V61 offset','actual_exterior_offset_m'),('V61 lift','actual_real_lift_max_m'),('peel_lip','actual_real_lip')]:assert np.array_equal(fields[name][v],np.asarray(r[k],'f4'))
        for name,k in [('V61 phase','phase'),('V61 start','actual_local_cohort_start_fraction'),('V61 end','actual_local_cohort_end_fraction')]:assert np.all(fields[name][v]==np.float32(r[k]))
        assert np.all(fields['peel_phase'][v]==np.float32(r['phase']));roles.extend([int(j%2==0)if j<192 else 2 for j in range(len(r['faces']))]);i+=n
    assert [p.material_index for p in m.polygons]==roles
    assert i==len(x)and len(m.polygons)==len(F)and all(tuple(p.vertices)==f for p,f in zip(m.polygons,F));g=o.modifiers[0].node_group;t=[n for n in g.nodes if n.bl_idname=='GeometryNodeObjectInfo'];assert len(t)==1 and t[0].inputs['Object'].default_value==D.objects['Wood continuous bole · shared annual rings'] and t[0].transform_space=='RELATIVE';sn=[n for n in g.nodes if n.bl_idname=='GeometryNodeSampleIndex'];assert len(sn)==8 and all(n.data_type=='FLOAT_VECTOR'and n.domain=='POINT'for n in sn)
    assert len(o.modifiers)==1 and len([n for n in g.nodes if n.bl_idname=='GeometryNodeSetPosition'])==1
    for n in sn:
        assert n.inputs['Geometry'].links[0].from_node==t[0] and len(n.inputs['Index'].links)==1
    fields_of_samples={n.inputs['Index'].links[0].from_node.inputs['Name'].default_value for n in sn};assert fields_of_samples=={f'V61 {k} {j}'for k in ('host','opposite')for j in range(4)}
    stores=[n for n in g.nodes if n.bl_idname=='GeometryNodeStoreNamedAttribute'];assert len(stores)==1 and stores[0].inputs['Name'].default_value=='actual_v61_cortex_opacity'
    dele=[n for n in g.nodes if n.bl_idname=='GeometryNodeDeleteGeometry'];assert len(dele)==1 and dele[0].domain=='POINT' and dele[0].mode=='ALL'
    drivers=g.animation_data.drivers;assert sorted(f.driver.expression for f in drivers)==['a','d'] and all(f.driver.is_simple_expression and f.driver.is_valid for f in drivers)
    return dict(actual_v611_actual_native_bulk_field_count=len(fields),actual_v611_physical_paper_material_roles_and_opacity_graph_exact=True,actual_v61_source_literal_host_fields_exact=True,actual_v61_source_clock_intervals_exact=True,actual_v61_closed_source_shell_count=len(rows),actual_v61_native_raw_vertices=len(x),actual_v61_native_raw_faces=len(F),actual_v61_evaluated_bole_host_sample_nodes=8)
def date(bpy,S,D,source,B,old_add,old_secondary,old_broad):
    p,rows=load(source);dg=bpy.context.evaluated_depsgraph_get();C=next(x for x in S.objects if x.name.startswith('Clock · plant age apart from local weather'));a=float(C['Years']);d=float(C['Day']);trunk=D.objects['Wood continuous bole · shared annual rings'].evaluated_get(dg);bm=trunk.to_mesh();V=np.asarray([tuple(trunk.matrix_world@v.co)for v in bm.vertices]);trunk.to_mesh_clear();o=D.objects['V61 actual host bound cortical paper shells'].evaluated_get(dg);m=o.to_mesh(preserve_all_data_layers=True,depsgraph=dg);old={}
    for i,r in enumerate(B['ribbons']):old[r['patch_id']]=D.objects[f'Actual loose bark ribbon E {i:03d}']
    for name,rs in [('V43 additional actual mature longitudinal dry peel',old_add),('V44 actual secondary older dry peel flake',old_secondary),('V45 actual broad primary old cortex lamina',old_broad)]:
        for i,r in enumerate(rs):old[r['patch_id']]=D.objects[f'{name} {i:03d}']
    assert len(old)==109;expected={};visible=set();alpha={}
    for r in rows:
        phase=(float(np.float32(r['phase']))+d/365.)%1.;s=float(np.float32(r['actual_local_cohort_start_fraction']));e=float(np.float32(r['actual_local_cohort_end_fraction']));v=sm((phase-s)/.065)*sm((e-phase)/.045)*sm((a-22.)/.7);gate=0.
        for aa,bb in r['actual_global_nonoverlap_visibility_intervals']:
            aa,bb=float(np.float32(aa)),float(np.float32(bb));dd=d+365. if bb>365 and d<aa else d;gate=max(gate,sm((dd-aa)/5.)*sm((bb-dd)/5.))
        v*=gate;alpha[r['patch_id']]=v
        if v<.001:continue
        visible.add(r['patch_id']);w=np.asarray(r['actual_host_bilinear_weights'],'f4').astype('f8');P=np.einsum('ijk,ij->ik',V[np.asarray(r['actual_host_four_vertex_indices'])],w);Q=np.einsum('ijk,ij->ik',V[np.asarray(r['actual_opposite_four_vertex_indices'])],w);n=P-Q;n/=np.maximum(np.linalg.norm(n,axis=1),1e-12)[:,None];delta=np.asarray(r['actual_exterior_offset_m'],'f4').astype('f8')+np.asarray(r['actual_real_lift_max_m'],'f4').astype('f8')*sm((phase-.56)/.36);expected[r['patch_id']]=P+n*delta[:,None]
    try:
        if not visible:assert len(m.vertices)==0;return dict(actual_v61_native_visible_shell_count=0,actual_v61_native_host_vertex_error_m=0.,actual_v61_native_visible_clock_conflict_count=0)
        ids=attr(m,'V61 id','i4');loc=attr(m,'V61 local','i4');actual=np.asarray([tuple(o.matrix_world@v.co)for v in m.vertices]);assert set(ids)==visible;err=[];conflict=0;obs=[]
        for r in rows:
            i=r['patch_id']
            if i not in visible:continue
            z=np.flatnonzero(ids==i);assert set(loc[z])==set(range(len(expected[i]))) and len(z)==len(expected[i]);e=float(np.max(np.linalg.norm(actual[z]-expected[i][loc[z]],axis=1)));assert e<.00004;err.append(e)
            for k in r['actual_geometric_conflicting_source_actor_ids']:
                if k in old:assert bool(old[k].hide_render),dict(new=i,old=k,day=d)
                else:assert k not in visible,dict(new=i,others=k,day=d)
                conflict+=1
            obs.append(dict(id=i,actual_visible_alpha=alpha[i],actual_host_geometry_error_m=e,actual_temporal_other_source_clock_conflicts_excluded=len(r['actual_geometric_conflicting_source_actor_ids'])))
    finally:o.to_mesh_clear()
    return dict(actual_v61_native_visible_shell_count=len(visible),actual_v61_native_host_vertex_error_m=max(err),actual_v61_native_visible_clock_conflict_count=0,actual_v61_native_checked_inactive_overlapping_actor_clocks=conflict,actual_v61_native_visible_rows=obs)
