"""Independent literal native R51 shapes, direct edge binding and actual
native evaluated physical wood coordinates. Original R1 roots checked in
separate stock; all source body/branch donors preserved."""
import hashlib,json
from pathlib import Path
import numpy as np
def H(r):return hashlib.sha256(r).hexdigest()
def points(k):
    a=np.empty(len(k.data)*3,'<f4');k.data.foreach_get('co',a);return a.tobytes()
def load(source):
    p=Path(source);q=json.loads((p/'source-proof.json').read_bytes());raw=(p/'bounded-native-relative-keys.f32').read_bytes();assert q['actual_candidate_ready'] and H(raw)==q['actual_native_relative_key_source_sha256'];return q,raw
def delta(q,raw,i,a):
    r=next(x for x in q['actual_source_object_rows']if x['axis']==i);v=r['actual_source_keys'];ages=np.asarray([z['age']for z in v]);first=v[0];base0=v[-1];base=np.frombuffer(raw[base0['offset']:base0['offset']+base0['bytes']],'<f4').astype('f8').reshape(-1,3)
    if a>=ages[-1]:return np.zeros_like(base)
    j=min(len(v)-2,max(0,int(np.searchsorted(ages,a,'right')-1)));u=np.clip((a-ages[j])/(ages[j+1]-ages[j]),0,1);b0=v[j];b1=v[j+1]
    x=np.frombuffer(raw[b0['offset']:b0['offset']+b0['bytes']],'<f4').astype('f8').reshape(-1,3);y=np.frombuffer(raw[b1['offset']:b1['offset']+b1['bytes']],'<f4').astype('f8').reshape(-1,3);return x*(1-u)+y*u-base
def source_delta(source,i,age):
    q,raw=load(source);return delta(q,raw,i,age)
def static(bpy,S,D,source,expected,socket):
    q,raw=load(source);rows=[];orig=0
    for r in q['actual_source_object_rows']:
        i=r['axis'];B=expected['blueprint']if i==-1 else expected['branches'][str(i)];o=D.objects['Wood continuous bole · shared annual rings'if i==-1 else f'Wood seamless proximal support {i:04d}'];K=o.data.shape_keys.key_blocks;basis=points(K[0]);assert H(basis)==r['actual_native_basis_sha256'];assert basis==np.asarray(B['thin'],'<f4').tobytes()
        f=np.asarray(B['full'],'<f4');t=np.asarray(B['thin'],'<f4');assert all(tuple(x.vertices)==tuple(y)for x,y in zip(o.data.polygons,B['faces'])) and len(o.data.polygons)==len(B['faces'])
        if i>=0 and 'Shared parent end ring'in K:
            s=B['sides'];a=f.copy();a[:s]=t[:s];b=t.copy();b[:s]=f[:s];assert points(K[1])==a.tobytes() and points(K['Shared parent end ring'])==b.tobytes();orig+=3
        else:assert points(K[1])==f.tobytes();orig+=2
        src=r['actual_source_keys'];packed=b''.join(raw[x['offset']:x['offset']+x['bytes']]for x in src);assert all(H(raw[x['offset']:x['offset']+x['bytes']])==x['sha256']for x in src)
        md=o.modifiers[0];g=md.node_group;assert md.name=='R54 editable packed native cambial correction before existing h' and g.name=='R54 literal source wood age binary interpolation · shared and ' and g==D.node_groups['R54 literal source wood age binary interpolation · shared and '];spec={x.name:x.identifier for x in g.interface.items_tree if x.item_type=='SOCKET'and x.in_out=='INPUT'};p=md[spec['Source']];assert p.name==f'R54 literal wood age source {i:04d}' and int(md[spec['Vertex count']])==len(o.data.vertices) and int(md[spec['Key count']])==len(src) and p.hide_render
        b=np.empty(len(p.data.vertices)*3,'f4');p.data.vertices.foreach_get('co',b);assert b.tobytes()==packed;v=np.empty(len(p.data.vertices),'f4');p.data.attributes['R54 literal source age'].data.foreach_get('value',v);assert np.array_equal(v,np.repeat(np.asarray([x['age']for x in src],'f4'),len(o.data.vertices)));a=np.empty(len(o.data.vertices)*3,'f4');o.data.attributes['R54 literal original thin basis'].data.foreach_get('vector',a);assert a.tobytes()==basis
        assert len([n for n in g.nodes if n.bl_idname=='GeometryNodeSampleIndex'])==12 and not any(k.name.startswith('R53 living cambium actual key')for k in K);fc=o.animation_data.drivers.find(md.path_from_id()+'["'+spec['Years']+'"]');assert fc and fc.driver.expression=='a' and fc.driver.is_simple_expression and fc.driver.is_valid
        rows.append(dict(axis=i,actual_literal_packed_native_source_key_count=len(src),actual_native_packed_target_coordinates_exact=True,actual_native_raw_packed_sha256=H(packed)))
    total=0
    for o in [x for x in S.objects if 'd6_actual_juvenile_surface_owner'in x]:
        i=int(o['d6_actual_juvenile_surface_owner']);wood=D.objects['Wood continuous bole · shared annual rings'if i<7 else f'Wood seamless proximal support {i:04d}'];g=o.modifiers[0].node_group
        ob=[n for n in g.nodes if n.bl_idname=='GeometryNodeObjectInfo' and n.label=='Actual evaluated living wood in this needle owner space'];assert len(ob)==1 and ob[0].inputs['Object'].default_value==wood and ob[0].transform_space=='RELATIVE'
        all_samples=[n for n in g.nodes if n.bl_idname=='GeometryNodeSampleIndex'];sn=[n for n in all_samples if n.inputs['Geometry'].links and n.inputs['Geometry'].links[0].from_node==ob[0]];assert len(sn)==2 and all(n.data_type=='FLOAT_VECTOR' and n.domain=='POINT' for n in sn);added=[n for n in all_samples if n not in sn];assert len(added)==1 and added[0].inputs['Geometry'].links[0].from_node.inputs['Object'].default_value==D.objects['R55 literal physical young needle shape offsets'] and added[0].data_type=='FLOAT_VECTOR' and added[0].domain=='POINT';total+=len(o.data.vertices)
    assert total==1570
    sr=json.loads((Path(socket)/'derived-only-proof.json').read_bytes());assert H((Path(socket)/'derived-only-proof.json').read_bytes())=='2b096c324d5b3908c87614195fcea97e637052d270abd2abea11645801a28cec';rig={int(x['native_axis_id']):x for x in D.objects if 'native_axis_id'in x};socket_rows=[]
    for r in sr['actual_source_root_socket_rows']:
        i=r['axis'];o=rig[i];a=r['actual_original_root_socket_xyz'][2];b=r['actual_early_target_root_socket_z'];u='min(1,max(0,(a-5)/14.5))';v='min(1,max(0,(a-1.1)/1.7))';expr=f'{a:.17g}+({b-a:.17g}+.0025*({v})*({v})*(3-2*({v})))*(1-({u})*({u})*(3-2*({u})))'
        fc=o.animation_data.drivers.find('location',index=2);assert fc is not None and fc.driver.expression==expr and fc.driver.is_simple_expression and fc.driver.is_valid
        assert float(o['R53 original root socket z'])==a and float(o['R53 actual young root socket target z'])==b and float(o['R53 established young root crest target z'])==b+.0025
        socket_rows.append(dict(axis=i,actual_native_root_socket_driver_exact=expr))
    assert len(socket_rows)==7
    return dict(actual_7_root_socket_source_driver_rows=socket_rows,actual_r54_native_literal_packed_source_keys=rows,actual_r54_original_parent_donor_keys_retained=orig,actual_all_1570_true_evaluated_needle_edge_bindings=total)
def date(bpy,S,D,source,expected,socket):
    from mathutils import Matrix,Vector
    from architecture import build
    P=build('spruce');q,raw=load(source);dg=bpy.context.evaluated_depsgraph_get();C=next(x for x in S.objects if x.name.startswith('Clock · plant age apart from local weather'));age=float(C.evaluated_get(dg)['Years']);g=np.clip(age/34.2,0,1);g*=.6+.4*g;rig={int(x['native_axis_id']):x for x in D.objects if 'native_axis_id'in x};errs=[]
    for r in q['actual_source_object_rows']:
        i=r['axis']
        if i in range(32,39):continue # independently actual R1+R51 root coordinate stock
        if i>=0 and not P.axes[i].birth<age<P.axes[i].retirement:continue # inactive literal donors checked static
        B=expected['blueprint']if i==-1 else expected['branches'][str(i)];T=np.asarray(B['thin'],'<f4').astype('f8');F=np.asarray(B['full'],'<f4').astype('f8');b=T.copy()
        if i==-1:b+=(F-T)*g
        else:
            c=P.axes[i];cg=.26+.74*np.clip((age-c.birth)/8,0,1);b+=(F-T)*cg
            if str(c.parent)in expected['branches']:
                h=B['sides'];pg=.26+.74*np.clip((age-P.axes[c.parent].birth)/8,0,1);b[:h]=T[:h]+(F[:h]-T[:h])*pg
        b+=delta(q,raw,i,age);o=D.objects['Wood continuous bole · shared annual rings'if i==-1 else f'Wood seamless proximal support {i:04d}'];ev=o.evaluated_get(dg);mesh=ev.to_mesh()
        try:
            if i==-1:
                owner=np.asarray(B['owner']);w=np.empty_like(b)
                for j in P.main:
                    x=owner==j;m=np.asarray(rig[j].evaluated_get(dg).matrix_world@Matrix.Translation(-Vector(P.xyz(j))),dtype='f8');w[x]=b[x]@m[:3,:3].T+m[:3,3]
                pts=np.asarray([tuple(ev.matrix_world@v.co)for v in mesh.vertices]);err=float(np.max(np.linalg.norm(pts-w,axis=1)));assert err<.00008
                if S.frame_current==43:
                    ring=pts.reshape(-1,32,3);idx=max(k for k,z in enumerate(B['rings'])if P.axes[z['owner']].birth<age);base=float(np.linalg.norm(ring[0,0]-ring[0].mean(0)));tip=float(np.linalg.norm(ring[idx,0]-ring[idx].mean(0)));assert .003<base<.008 and .0004<tip<.002
            else:
                pts=np.asarray([tuple(v.co)for v in mesh.vertices]);err=float(np.max(np.linalg.norm(pts-b,axis=1)));assert err<.00008
            errs.append(dict(axis=i,actual_max_source_vertex_error_m=err))
        finally:ev.to_mesh_clear()
    ans=dict(actual_r53_all_active_nonroot_native_wood_vertex_source_rows=errs,actual_r53_max_source_vertex_error_m=max(x['actual_max_source_vertex_error_m']for x in errs))
    sr=json.loads((Path(socket)/'derived-only-proof.json').read_bytes());ground=D.objects['Uneven continuous terrain under and beyond real roots'].evaluated_get(dg);root_rows=[]
    for r in sr['actual_source_root_socket_rows']:
        i=r['axis'];x=rig[i].evaluated_get(dg);a=r['actual_original_root_socket_xyz'][2];b=r['actual_early_target_root_socket_z'];u=np.clip((age-5)/14.5,0,1);v=np.clip((age-1.1)/1.7,0,1);z=a+(b-a+.0025*v*v*(3-2*v))*(1-u*u*(3-2*u));err=abs(float(x.location.z)-z);assert err<2e-7
        o=x.matrix_world.translation;hit,p,n,idx=ground.ray_cast(Vector((o.x,o.y,5.)),Vector((0,0,-1)),distance=12.);assert hit;h=o.z-p.z
        if S.frame_current==43:assert abs(h-.00325)<.00025,(i,h)
        if age>=19.5:assert abs(float(x.location.z)-a)<2e-7
        root_rows.append(dict(axis=i,actual_local_root_socket_z_error_m=err,actual_world_root_socket_above_terrain_m=h))
    ans['actual_7_root_socket_world_grade_rows']=root_rows
    if S.frame_current==43:ans.update(actual_f43_native_base_radius_m=base,actual_f43_native_apical_radius_m=tip)
    return ans
