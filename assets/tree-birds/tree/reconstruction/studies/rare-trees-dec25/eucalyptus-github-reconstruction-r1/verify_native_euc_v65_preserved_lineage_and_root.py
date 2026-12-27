"""Independent actual V65 preserved original V61 source lineage, original
raw V61 shell and actual isolated young root key; no render or save."""
import hashlib,json
from pathlib import Path
import numpy as np
from verify_native_v65_preserved_old_shell_source import static as old_shell
from native_install_v62_young_root_foot import points,H
def sha(p):return H(p.read_bytes())
def static(S,D,oldstock,cache,roots,src):
    prior=json.load(open(oldstock));assert prior['actual_candidate_ready']and prior['actual_original_timedout_static_excluded'];B=json.load(open(cache/'source-expectations.json'))['blueprint'];o=D.objects['Wood continuous bole · shared annual rings'];K=o.data.shape_keys.key_blocks
    assert len(K)==16 and [H(points(k))for k in K[:15]]==prior['actual_literal_six_bole_key_rows_sha256']+prior['actual_literal_nine_geometric_cortex_day_keys_sha256']
    p=json.load(open(roots/'source-proof.json'));a=json.load(open(roots/'independent-3d-proof.json'));raw=(roots/'young-root-foot-target.f32').read_bytes();assert p['actual_candidate_ready']and a['actual_candidate_ready']and H(raw)==p['actual_target_sha256']==a['actual_target_sha256'];assert points(K[-1])==raw and K[-1].relative_key==K[3] and H(points(K[3]))==p['actual_relative_key_sha256']
    assert len(o.modifiers)==26 and len(o.data.polygons)==len(B['faces'])and all(tuple(x.vertices)==tuple(y)for x,y in zip(o.data.polygons,B['faces']))
    dr=o.data.shape_keys.animation_data.drivers;assert len(dr)==15 and all(x.driver.is_simple_expression and x.driver.is_valid for x in dr)
    fc=[x for x in dr if x.data_path==K[-1].path_from_id('value')];assert len(fc)==1;u='min(1,max(0,(a-.78)/2.02))';v='min(1,max(0,(a-4.4)/7.6))';assert fc[0].driver.expression==f'({u}*{u}*(3-2*{u}))*(1-{v}*{v}*(3-2*{v}))' and list(fc[0].driver.variables)[0].targets[0].data_path=='["Years"]'
    # Exact original 48 paper keys, plus all original/new old109 actors.
    for i,r in enumerate(B['ribbons']):
        z=D.objects[f'Actual loose bark ribbon E {i:03d}'];k=z.data.shape_keys.key_blocks;assert len(k)==5 and [points(x)for x in k[:3]]==[np.asarray(r[x],'<f4').tobytes()for x in ('thin','full','curl')];q=prior['actual_all_48_original_and_new_paper_shapes_material_faces_clocks_exact'][i];assert H(points(k[3]))==q['new_exact_curl_sha256'] and H(points(k[4]))==q['actual_paired_clearance_target_sha256'];assert len(z.data.polygons)==len(r['faces']) and all(tuple(x.vertices)==tuple(y)for x,y in zip(z.data.polygons,r['faces']))
    count=48
    for group,key in [('actual_additional_source_native_rows','actual_new_source_key_sha256'),('actual_secondary_native_source_rows','actual_secondary_exact_three_shape_keys_sha256'),('actual_broad_primary_native_source_rows','actual_broad_primary_exact_three_shape_keys_sha256')]:
        for r in prior[group]:
            z=D.objects[r['name']];k=z.data.shape_keys.key_blocks
            assert [H(points(x))for x in k]==r[key];assert all(x.driver.is_simple_expression and x.driver.is_valid for x in z.data.shape_keys.animation_data.drivers);count+=1
    assert count==109
    for r in prior['actual_exact_original_and_new_source_image_rows']:
        z=D.images[r['name']];assert z.packed_file and z.colorspace_settings.name=='Non-Color';x=np.empty(len(z.pixels),'f4');z.pixels.foreach_get(x);assert H(np.rint(np.clip(x,0.,1.)*255).astype('u1').tobytes())==r['sha256']
    result=old_shell(S,D,src)
    raw=D.objects['V61 actual host bound cortical paper shells'];old=D.node_groups['V61 actual living cortex host-bound shell field'];g=raw.modifiers[0].node_group;assert g.name=='V63 preserved V61 full index source before opacity delete'
    assert sorted((n.name,n.bl_idname)for n in g.nodes)==sorted((n.name,n.bl_idname)for n in old.nodes)
    def links(x):return {(l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier)for l in x.links}
    l0=links(old);l1=links(g);removed=l0-l1;added=l1-l0;assert len(removed)==len(added)==1
    o0=next(n for n in old.nodes if n.bl_idname=='NodeGroupOutput');o1=next(n for n in g.nodes if n.bl_idname=='NodeGroupOutput');assert o0.inputs['Geometry'].links[0].from_node.bl_idname=='GeometryNodeDeleteGeometry' and o1.inputs['Geometry'].links[0].from_node.bl_idname=='GeometryNodeStoreNamedAttribute'
    def signature(n):
        r=[]
        for s in n.inputs:
            if not hasattr(s,'default_value'):continue
            v=s.default_value
            if hasattr(v,'name'):v=(type(v).__name__,v.name)
            elif not isinstance(v,(float,int,str,bool,type(None))):v=tuple(v)
            r.append((s.identifier,v))
        return r
    assert all(signature(n)==signature(g.nodes[n.name])for n in old.nodes)
    for x in (old,g):
        assert sorted(y.driver.expression for y in x.animation_data.drivers)==['a','d']and all(y.driver.is_simple_expression and y.driver.is_valid for y in x.animation_data.drivers)
    result.update(actual_v65_original_fifteen_bole_keys_exact=True,actual_v65_young_root_literal_key_and_driver_exact=True,actual_v65_old_109_paper_source_keys_exact=True,actual_v65_old_packed_image_bytes_exact=True,actual_v65_old_raw_source_mesh_and_group_preserved=True,actual_v65_old_group_exact_staged_copy_except_single_output_edge=True)
    return result
