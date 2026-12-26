"""Future conditional V16 same-tree native wood author module. No CLI, no
native invocation or save. Caller binds accepted actual V15 native proof,
original V12 annual/flight provenance, pure audited V16 material/topology,
and all original source objects. Mutates only a separate new candidate.
Old actual wood mesh retained; source tree original mesh/shape action and
all original object identities are preserved. Fail closed on any remap."""
import hashlib,sys,json,importlib.util
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;BASE=HERE.parent
TOPO='8f6b80f92e13e9206bbe166e9ad9ef0103e2c2ded8926ba61b0cc919b5f8389f';MAT='3cbf88bdc1d18f8e4cbcc635c1cef298c96265e44129a2615d09937f44084253';G='595ec7c31d3bd6b99daf31a65dc1f6db208b75916cf99f1b42ba575d9d004b30';D='f88b4b3cc071c87ef7925ae10c2909b3e1fc0351af201b2385878ae0a8b092ac';CCON='ac341c4afe1acc07c1cb6fe551f7b6775b3fa339634ef2c7750b2d3197e3c433';MATERIAL='691d96665438e01aac6579eac497607c762e02875e2f97eb24a302102be9ca15'
OLDN='Maple V11 · organic living fork and roots';NEWN='Maple V16 · real adult-year living annual wood';N=53505;TOTAL=56001
def hashb(b):return hashlib.sha256(b).hexdigest()
def rd(p,h):b=p.read_bytes();assert hashb(b)==h;return b
def array(items,prop,width,dt):
    a=np.empty(len(items)*width,dtype=dt);items.foreach_get(prop,a);return a.reshape(len(items),width)
def shape(k):
    return array(k.data,'co',3,'<f4')
def attr(m,name,width,ty):
    a=m.attributes[name];assert a.domain=='POINT' and len(a.data)==len(m.vertices)
    dt=np.dtype(ty);boolean=dt==np.dtype('u1');assert boolean or dt==np.dtype('<f4')
    assert a.data_type==('BOOLEAN'if boolean else('FLOAT_VECTOR'if width==3 else'FLOAT'))
    return array(a.data,'vector'if width==3 else'value',width,'?'if boolean else'<f4').astype(dt)
def keyrow(k):return dict(name=k.name,relative=k.relative_key.name,interpolation=k.interpolation,slider_min=k.slider_min,slider_max=k.slider_max,mute=k.mute,vertex_group=k.vertex_group)
def load():
    p=BASE/'japanese-maple';tc=p/'annual-topology-attribute-continuity-v16-expectations';mc=p/'annual-cortex-temporal-source-v161-expectations';g=p/'adult-vegetative-renewal-v164-expectations'
    t=json.loads(rd(tc/'source-proof.json',TOPO));m=json.loads(rd(mc/'source-proof.json',MAT));q=json.loads(rd(g/'annual-shoot-grafts-and-seats.json',G));cc=json.loads(rd(BASE/'maple-root-and-growth-combined-native-v15/combined-native-contract.json',CCON))
    assert t['source_V16_4_graft_sha256']==G and m['source_exact_topology_sha256']==TOPO and m['source_exact_grafts_sha256']==G and m['source_readable_material_sha256']==MATERIAL
    C={}
    for path,recipe in [(tc,t),(mc,m)]:
        for r in recipe['local_source_caches']:
            n=r['name'];assert n not in C;b=rd(path/n,r['sha256']);assert len(b)==r['bytes'];C[n]=b
    W=np.frombuffer(C['all-15-old-and-new-dormant-coordinates.f32'],'<f4').reshape(15,TOTAL,3)
    assert [hashb(x[:N].tobytes())for x in W]==cc['actual_exact_15_combined_wood_pose_hashes'];faces=[tuple(f)for f in q['exact_new_complete_wood_faces']];assert len(faces)==52531
    off=np.frombuffer(rd(g/'annual-shoot-new-full-mature-offsets.f32',D),'<f4').reshape(2496,3)
    mat=BASE/'maple-annual-cortex-temporal-source-v161/maple_annual_cortex_material.py';assert hashb(mat.read_bytes())==MATERIAL;sp=importlib.util.spec_from_file_location('maple_actual_annual_cortex',mat);M=importlib.util.module_from_spec(sp);sp.loader.exec_module(M)
    return dict(T=t,MC=m,G=q,CC=cc,C=C,W=W,offset=off,F=faces,tc=tc,mc=mc,M=M)
def baseline(bpy,obj,c,action_rows):
    old=obj.data;T=c['T'];W=c['W'];C=c['C'];assert obj.name==OLDN and old.name==OLDN and bpy.data.meshes.get(NEWN)is None
    assert (len(old.vertices),len(old.edges),len(old.polygons),len(old.loops))==tuple(T['actual_original_counts']) and obj.matrix_world.is_identity
    K=old.shape_keys;assert K.use_relative and K.animation_data and K.animation_data.action and not K.animation_data.drivers and not K.animation_data.nla_tracks
    keys=list(K.key_blocks);assert len(keys)==15 and [hashb(shape(k).tobytes())for k in keys]==c['CC']['actual_exact_15_combined_wood_pose_hashes'];assert [k.name for k in keys]==T['actual_source_native_original_mesh']['original_pose_names']
    original=[keyrow(k)for k in keys];assert all(k.relative_key==keys[0]for k in keys)
    action=K.animation_data.action;rows=action_rows(action);assert len(rows)==14
    assert len(old.materials)==1 and old.materials[0].name==T['actual_source_native_original_mesh']['material']
    for row in T['actual_native_point_field_recipe']:
        ty=row['type'];a=attr(old,row['name'],row['component_count'],ty);assert hashb(a.tobytes())==row['original_prefix_sha256']
    ed=np.frombuffer(C['new-edges-old-prefix-exact.i32'],'<i4').reshape(-1,2)[:len(old.edges)];assert np.array_equal(array(old.edges,'vertices',2,'<i4'),ed)
    owner=np.frombuffer(C['original-face-new-index.i32'],'<i4');assert len(owner)==49971
    F=c['F'];repl=c['G']['exact_original_face_replacements'];S={x['source_old_quad_id']:x for x in c['G']['shoots']};assert len(S)==64
    assert all(tuple(p.vertices)==(F[owner[p.index]]if owner[p.index]>=0 else tuple(S[p.index]['source_old_quad_vertices']))for p in old.polygons)
    assert np.array_equal(array(old.edges,'select',1,'?')[:,0],np.frombuffer(C['new-select-edge.u8'],'u1')[:len(old.edges)].astype('?'))
    po=np.frombuffer(C['annual-new-face-source-id.i32'],'<i4');first=np.full(len(old.polygons),-1,'i4')
    for j,i in enumerate(po):
        if first[i]<0:first[i]=j
    assert np.all(first>=0)
    assert np.array_equal(array(old.polygons,'select',1,'?')[:,0],np.frombuffer(C['new-select-face.u8'],'u1')[first].astype('?'))
    assert np.array_equal(array(old.polygons,'use_smooth',1,'?')[:,0],~np.frombuffer(C['new-sharp-face.u8'],'u1')[first].astype('?'))
    assert not np.any(array(old.polygons,'material_index',1,'<i4'))
    cv=np.frombuffer(C['new-corner-vertex.i32'],'<i4');ce=np.frombuffer(C['new-corner-edge.i32'],'<i4');offs=np.frombuffer(C['new-face-offset.i32'],'<i4')
    oldcv=array(old.loops,'vertex_index',1,'<i4')[:,0];oldce=array(old.loops,'edge_index',1,'<i4')[:,0];ost=array(old.polygons,'loop_start',1,'<i4')[:,0];ot=array(old.polygons,'loop_total',1,'<i4')[:,0]
    for i,j in enumerate(owner):
        if j>=0:
            assert np.array_equal(oldcv[ost[i]:ost[i]+ot[i]],cv[offs[j]:offs[j+1]])and np.array_equal(oldce[ost[i]:ost[i]+ot[i]],ce[offs[j]:offs[j+1]])
    # Exact old original material and geometry ledger provided by caller
    # remains separate and authoritative; this function mutates nothing.
    return dict(mesh=old,keys=original,action=action,action_rows=rows,material=old.materials[0])
def topology_check(m,c,new):
    C=c['C'];T=c['T'];assert (len(m.vertices),len(m.edges),len(m.polygons),len(m.loops))==tuple(T['actual_continuous_new_counts'])
    ed=np.frombuffer(C['new-edges-old-prefix-exact.i32'],'<i4').reshape(-1,2);cv=np.frombuffer(C['new-corner-vertex.i32'],'<i4');ce=np.frombuffer(C['new-corner-edge.i32'],'<i4');offs=np.frombuffer(C['new-face-offset.i32'],'<i4')
    assert np.array_equal(array(m.edges,'vertices',2,'<i4'),ed)and np.array_equal(array(m.loops,'vertex_index',1,'<i4')[:,0],cv)and np.array_equal(array(m.loops,'edge_index',1,'<i4')[:,0],ce)
    assert np.array_equal(array(m.polygons,'loop_start',1,'<i4')[:,0],offs[:-1])and np.array_equal(array(m.polygons,'loop_total',1,'<i4')[:,0],np.diff(offs))
    assert all(tuple(p.vertices)==f for p,f in zip(m.polygons,c['F']))
    if new:
        for row in T['actual_native_point_field_recipe']:
            a=attr(m,row['name'],row['component_count'],row['type']);assert hashb(a.tobytes())==row['new_complete_field_sha256']and hashb(a[:N].tobytes())==row['original_prefix_sha256']
        for data,prop,file,negate in [(m.edges,'select','new-select-edge.u8',False),(m.polygons,'select','new-select-face.u8',False),(m.polygons,'use_smooth','new-sharp-face.u8',True)]:
            want=np.frombuffer(C[file],'u1').astype('?');want=~want if negate else want;assert np.array_equal(array(data,prop,1,'?')[:,0],want)
        assert np.array_equal(array(m.polygons,'material_index',1,'<i4')[:,0],np.frombuffer(C['annual-replacement-face-mask.u8'],'u1').astype('i4'))
def author_wood(bpy,obj,c,action_rows):
    old=baseline(bpy,obj,c,action_rows);W=c['W'];C=c['C'];m=bpy.data.meshes.new(NEWN);assert m.name==NEWN
    ed=np.frombuffer(C['new-edges-old-prefix-exact.i32'],'<i4').reshape(-1,2);m.from_pydata(W[0].tolist(),ed.tolist(),c['F']);m.update();topology_check(m,c,False)
    # Existing old mesh remains a recoverable native donor data block in
    # this new additive scene; never delete old source or overwrite file.
    old['mesh'].use_fake_user=True;obj.data=m
    m.materials.append(old['material']);season,feeds=c['M'].future_material(bpy,old['material']);m.materials.append(season);assert len(m.materials)==2
    for row in c['T']['actual_native_point_field_recipe']:
        n=row['name'];w=row['component_count'];ty=row['type'];v=np.frombuffer(C[row['file']],ty)
        if n=='position':assert np.array_equal(v.reshape(-1,3),W[0]);continue
        if n=='.select_vert':m.vertices.foreach_set('select',v.astype('?'));continue
        a=m.attributes.new(n,'FLOAT_VECTOR'if w==3 else'FLOAT','POINT');a.data.foreach_set('vector'if w==3 else'value',v)
    for data,prop,file,negate in [(m.edges,'select','new-select-edge.u8',False),(m.polygons,'select','new-select-face.u8',False),(m.polygons,'use_smooth','new-sharp-face.u8',True)]:
        z=np.frombuffer(C[file],'u1').astype('?');data.foreach_set(prop,~z if negate else z)
    m.polygons.foreach_set('material_index',np.frombuffer(C['annual-replacement-face-mask.u8'],'u1').astype('i4'))
    metric=c['M'].attach_exact_annual_fields(m,c['T'],c['tc'],c['MC'],c['mc']);m.update();topology_check(m,c,True)
    # Same object identity and existing action unchanged. New relative
    # shape delta is relative to the exact original last mature key, not
    # Basis: before the true annual birth the new key value is exactly zero.
    for row,v in zip(old['keys'],W):
        k=obj.shape_key_add(name=row['name'],from_mix=False);assert k.name==row['name'];k.data.foreach_set('co',v.reshape(-1))
        k.interpolation=row['interpolation'];k.slider_min=row['slider_min'];k.slider_max=row['slider_max'];k.mute=row['mute'];k.vertex_group=row['vertex_group'];assert hashb(shape(k).tobytes())==hashb(v.tobytes())
    K=m.shape_keys;assert K.use_relative;keys=list(K.key_blocks)
    for row,k in zip(old['keys'],keys):k.relative_key=K.key_blocks[row['relative']];assert keyrow(k)==row
    K.animation_data_create().action=old['action'];assert action_rows(K.animation_data.action)==old['action_rows']
    mature=keys[-1];assert np.array_equal(shape(mature),W[-1]);ph={}
    for s in c['G']['shoots']:
        b=s['actual_living_new_annual_shoot_birth'];e=s['actual_living_new_annual_shoot_full'];ph.setdefault((b,e),[]).append(s)
    assert len(ph)==11;newrows=[]
    for (b,e),ss in sorted(ph.items()):
        v=W[-1].copy();ids=np.asarray([i for s in ss for i in range(s['actual_new_source_vertex_start'],s['actual_new_source_vertex_start']+39)]);assert np.all(ids>=N) and len(np.unique(ids))==len(ids);v[ids]+=c['offset'][ids-N];assert np.array_equal(v[:N],W[-1,:N])
        k=obj.shape_key_add(name=f'Annual living cambium {b:04d}',from_mix=False);k.relative_key=mature;k.data.foreach_set('co',v.reshape(-1));assert hashb(shape(k).tobytes())==hashb(v.tobytes())
        x=f'min(1,max(0,(frame-{b})/{e-b}))';expr=f'{x}**3*({x}*(6*{x}-15)+10)';assert len(expr)<256
        fc=k.driver_add('value');dr=fc.driver;dr.type='SCRIPTED';dr.expression=expr;assert dr.is_simple_expression
        newrows.append(dict(name=k.name,source_birth=b,source_full=e,actual_relative_key_name=mature.name,source_driver_expression=expr,source_full_shape_sha256=hashb(v.tobytes()),source_added_exact_vertex_ids=ids.tolist()))
    assert action_rows(K.animation_data.action)==old['action_rows'] and len(K.key_blocks)==26 and len(K.animation_data.drivers)==11 and all(s.name==r['name']and hashb(shape(s).tobytes())==hashb(v.tobytes())for s,r,v in zip(list(K.key_blocks)[:15],old['keys'],W))
    return dict(actual_original_object_name=obj.name,actual_original_mesh_native_donor_name=old['mesh'].name,actual_new_mesh_name=m.name,actual_previous_action_exhaustive_rows_preserved=True,actual_native_exact_topology_and_complete_attribute_source_cache=True,actual_new_annual_mature_relative_shapes=newrows,actual_annual_material_feeds=feeds,actual_exact_new_annual_cortex_field_sha256=metric,actual_source_requires_independent_native_dynamic_and_organ_verification=True)
