"""Independent root-coordinated read-only stock for fresh E5 replay native.
Never saves or renders. Static mode literal key/image/material source readback;
date mode actual selected dependency graph + terrain rays and local curl.
Native candidate (not historical master recovery, not optical acceptance).
"""
import argparse,hashlib,json,math,sys
from pathlib import Path
import numpy as np
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path(__file__).resolve().parent))
from native_rebuild_from_exact_replay_source_v42 import load,points,H,sha,saved

def smooth(q):q=min(1.,max(0.,float(q)));return q*q*(3.-2.*q)
def image_bytes(p):
    a=np.empty(len(p.pixels),dtype='f4');p.pixels.foreach_get(a);return np.rint(np.clip(a,0.,1.)*255.).astype('u1').tobytes()
def keys(o):return o.data.shape_keys.key_blocks
def mat_sig(m):
    assert m.use_nodes
    return sorted(((n.bl_idname,n.label,getattr(getattr(n,'image',None),'name',None),getattr(n,'interpolation',None))for n in m.node_tree.nodes),key=repr)
def assert_wheels(K,o):
    a=o.data.shape_keys.animation_data;assert a and all(f.driver.is_simple_expression and f.driver.is_valid for f in a.drivers)
    for x in K[1:]:
        f=[q for q in a.drivers if q.data_path==x.path_from_id('value')];assert len(f)==1
        assert len(f[0].driver.variables)==1 and f[0].driver.variables[0].targets[0].id.name.startswith('Clock · plant age apart from local weather')
    return len(a.drivers)

def old_geometry(bpy,S,D,q,blobs,u,root,relief):
    B=q['blueprint'];r4,late,rolls=blobs;trunk=D.objects['Wood continuous bole · shared annual rings'];K=keys(trunk);assert len(K)==15 and all(K[i].relative_key==K[i-1]for i in (2,3,4,5));assert [points(k)for k in K[:6]]==[saved(B['thin']),saved(B['full']),saved(B['root_full']),r4,late,root];assert_wheels(K[:6],trunk)
    rows=np.frombuffer(relief,'<f4').reshape(9,22913,3);assert [points(k)for k in K[6:]]==[x.tobytes()for x in rows] and all(k.relative_key==K[5]for k in K[6:])
    for k in K[6:]:
        f=[v for v in trunk.data.shape_keys.animation_data.drivers if v.data_path==k.path_from_id('value')];assert len(f)==1 and len(f[0].driver.variables)==2
        assert {v.targets[0].data_path for v in f[0].driver.variables}=={'["Years"]','["Day"]'} and all(v.targets[0].id.name.startswith('Clock · plant age apart from local weather')for v in f[0].driver.variables)
    assert len(trunk.data.polygons)==len(B['faces'])and all(tuple(f.vertices)==tuple(a)for f,a in zip(trunk.data.polygons,B['faces']));assert len(trunk.modifiers)==26
    row=[];sz=902*12;offsets=np.frombuffer((u.clearance/'paired-host-normal-correction.f32').read_bytes(),'<f4').reshape(48,451,3)
    for i,r in enumerate(B['ribbons']):
        o=D.objects[f'Actual loose bark ribbon E {i:03d}'];K=keys(o);assert len(K)==5 and K[2].relative_key==K[1]and K[3].relative_key==K[2] and K[4].relative_key==K[3]
        raw=rolls[i*sz:(i+1)*sz];offset=offsets[i]
        target=(np.frombuffer(raw,'<f4').reshape(902,3).astype('f8')+np.concatenate((offset,offset),axis=0).astype('f8')).astype('<f4').tobytes()
        assert [points(x)for x in K]==[saved(r['thin']),saved(r['full']),saved(r['curl']),raw,target];assert_wheels(K,o)
        assert len(o.data.polygons)==len(r['faces'])and all(tuple(f.vertices)==tuple(v)for f,v in zip(o.data.polygons,r['faces']));assert [p.name for p in o.data.materials]==['Replayed dry old outer physical paper rind','Replayed pale fibrous real paper underside','Replayed oxidized thin torn edge'];assert all(v.material_index==(int(j%2==0)if j<800 else 2)for j,v in enumerate(o.data.polygons));assert abs(o['strip_clock_offset']-r['phase']*365.)<1e-8;row.append(dict(index=i,new_exact_curl_sha256=H(points(K[-2])),actual_paired_clearance_target_sha256=H(points(K[-1]))))
    assert S['source_rebuild_native_candidate_only'] and not S['historical_E9_native_recovered'] and not bpy.utils.blend_paths(absolute=False,packed=False)
    return dict(actual_literal_six_bole_key_rows_sha256=[H(points(k))for k in keys(trunk)[:6]],actual_literal_nine_geometric_cortex_day_keys_sha256=[H(points(k))for k in keys(trunk)[6:]],actual_all_48_original_and_new_paper_shapes_material_faces_clocks_exact=row,actual_wood_source_topology_and_26_hooks_exact=True)
def material_domain(bpy,S,D,u,material):
    trunk=D.objects['Wood continuous bole · shared annual rings']
    from bark_field_e5 import ATLAS_NAME,ATLAS_2
    old=[(ATLAS_NAME,u.cache/'phase-primary.raw'),(ATLAS_2,u.cache/'phase-neighbor.raw'),('Replayed actual phase-boundary mineral fibre and rind weather',u.fields/'cortex-field.raw')];im=[]
    for name,p in old:
        x=D.images[name];assert x.packed_file and x.colorspace_settings.name=='Non-Color' and tuple(x.size)==(768,3072);actual=image_bytes(x);assert H(actual)==sha(p);im.append(dict(name=name,sha256=H(actual)))
    assert len(trunk.data.materials)==1 and trunk.data.materials[0].name=='Replayed physical rainbow cortex age strata' and 'Replayed source actual local grade height'in trunk.data.attributes
    M=trunk.data.materials[0];sig=mat_sig(M);
    ramps=[n for n in M.node_tree.nodes if n.bl_idname=='ShaderNodeValToRGB' and n.label=='Ordered green blue purple copper local living cortex'];assert len(ramps)==2
    expected_palette=np.asarray([[pos,*col]for pos,col in material['actual_new_palette']],'<f4')
    for n in ramps:
        actual_palette=np.asarray([[x.position,*x.color]for x in n.color_ramp.elements],'<f4');assert np.array_equal(actual_palette,expected_palette)
    assert all(n.color_ramp.interpolation=='LINEAR'for n in ramps)
    assert sum(n[2]==ATLAS_NAME and n[3]=='Closest'for n in sig)==1 and sum(n[2]==ATLAS_2 and n[3]=='Closest'for n in sig)==1 and sum(n[2]=='Replayed actual phase-boundary mineral fibre and rind weather'and n[3]=='Linear'for n in sig)==1
    # Additional independent physical paper material evidence: original
    # 3 underside/rind/lip roles, 9 existing additive role graphs, and 3
    # actual V61 host sheets share same lawful V50 pigment but distinct
    # unchanged temporal ownership. No reliance on names truncated by Blender.
    role_sets=[(list(D.objects['Actual loose bark ribbon E 000'].data.materials),None)]
    for group,prefix,count in ((43,'V43 additional actual mature longitudinal dry peel',14),(44,'V44 actual secondary older dry peel flake',35),(45,'V45 actual broad primary old cortex lamina',12)):
        mats=list(D.objects[prefix+' 000'].data.materials);assert len(mats)==3 and all(list(D.objects[f'{prefix} {i:03d}'].data.materials)==mats for i in range(count));role_sets.append((mats,group))
    role_sets.append((list(D.objects['V61 actual host bound cortical paper shells'].data.materials),61));out=[]
    for mats,group in role_sets:
        assert len(mats)==3
        for m in mats:
            G=m.node_tree;P=G.nodes.get('Principled BSDF');rr=[n for n in G.nodes if n.bl_idname=='ShaderNodeValToRGB' and n.label=='Same actual local exposed skin clock coherent pigment'];assert len(rr)==1 and np.array_equal(np.asarray([[x.position,*x.color]for x in rr[0].color_ramp.elements],'<f4'),expected_palette) and rr[0].color_ramp.interpolation=='LINEAR';assert abs(P.inputs['Roughness'].default_value-.92)<1e-6 and abs(P.inputs['Specular IOR Level'].default_value-.10)<1e-6
            attrs={n.attribute_name for n in G.nodes if n.bl_idname=='ShaderNodeAttribute'};assert {'bark_rest_position','peel_lip','peel_phase'}<=attrs
            if group in(44,45):assert {f'V{group} paper start local day',f'V{group} paper end local day'}<=attrs
            if group==61:assert 'actual_v61_cortex_opacity'in attrs
            if group is not None:
                output=next(n for n in G.nodes if n.bl_idname=='ShaderNodeOutputMaterial'and n.is_active_output);mix=output.inputs['Surface'].links[0].from_node;assert mix.bl_idname=='ShaderNodeMixShader' and all(len(x.links)==1 for x in mix.inputs[:3]) and mix.inputs[1].links[0].from_node.bl_idname=='ShaderNodeBsdfTransparent' and mix.inputs[2].links[0].from_node==P
            drivers=G.animation_data.drivers;assert all(f.driver.is_simple_expression and f.driver.is_valid for f in drivers);expressions=sorted(f.driver.expression for f in drivers)
            expect=['d/365+1'] if group is None or group==61 else sorted(['d/365+1','d/365+1','min(1,max(0,(a-22)/.55))']);assert expressions==expect
            out.append(dict(actual_material_role=m.name,actual_source_group=group,actual_v50_literal_palette_and_physical_rind_properties_exact=True,actual_original_phase_temporal_graph_drivers_exact=True))
    return dict(actual_v50_palette_source_ramps_exact=True,actual_exact_original_and_new_source_image_rows=im,actual_source_live_cortex_graph_sha256=H(json.dumps(sig,sort_keys=True).encode()),actual_all_15_physical_paper_role_graphs=out)
