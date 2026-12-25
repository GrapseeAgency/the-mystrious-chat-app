"""Receipt-bound original source classification for E6.
The 26 non-simple original drivers are proven dormant legacy meshes: valid,
unmuted, hidden in both render and viewport, exact original expression and
key value zero. They are never executed/re-enabled or rewritten. Every other
original and all new driver channels must be natively simple and valid.
"""
import hashlib,json,collections
from pathlib import Path
import numpy as np
P='key_blocks["Radius settles without moving the living centre lines"].value'
E='min(1.0,max(0.0,a/27.5)**1.25)'
DIAG='2a35e2cc20752fad14362f2bc825cb50168bad4ffdf6353c9e8894c293de4814'
ORIGINAL='cfa69e3875ae3f928bd62a653740744e9c1c7385d256aea71fead374ffa2e447'
EXPRS='1a60c0abf89334c10b415858f7cf8e613cb906d1ab7af9179b8434aeca923d6f'
NEW={'E6 Rainbow eucalyptus · living torn tissue and powdery weather','E6 true thin peeling cork · outer','E6 true thin peeling cork · inner','E6 true thin peeling cork · rim'}
owner_names={f'Wood {i:04d} · leader'for i in range(26)}
LEGACY={};B=None
def H(b):return hashlib.sha256(b).hexdigest()
def js(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def disk(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def row(id,f,owners):
    d=f.driver
    vs=[]
    for v in d.variables:
        vs.append(dict(name=v.name,type=v.type,targets=[dict(id_name=t.id.name_full if t.id else None,id_type=t.id_type,path=t.data_path,bone=t.bone_target,transform_type=t.transform_type,transform_space=t.transform_space,rotation_mode=t.rotation_mode)for t in v.targets]))
    return dict(owner_type=id.bl_rna.identifier,owner=id.name_full,mesh_objects=sorted(owners),path=f.data_path,index=f.array_index,driver_type=d.type,expression=d.expression,variables=vs)
def bind(bpy,path):
    global B,LEGACY
    assert B is None and disk(path)==DIAG
    q=json.loads(Path(path).read_bytes());assert len(q['observations'])==2 and q['frame_restored']==43 and q['all_stored_driver_count']==17757 and q['all_shape_key_driver_count']==1511 and q['original_stored_fractional_radius_count']==26
    assert q['native_master_sha256']=='0c6daa5bc3f60a8eff2957e05973f47450bc8a6f7a797afb308f475381e63f7e'and q['prior_clean_stock_receipt_sha256']=='927aa80e220e41436c8d9836c9ba1ffa8679e3a51a3eed53adc381552866d83d'
    a,b=q['observations'];assert [a['frame'],b['frame']]==[43,241]
    for r in (a,b):
        assert r['driver_source_ledger_sha256']==ORIGINAL and r['expressions_sha256']==EXPRS and r['owner_type_census']=={'Key':1511,'Object':16242,'ShaderNodeTree':4}
        assert len(r['actual_non_simple'])==26 and len(r['actual_invalid'])==0
        assert r['all_driver_status_counts']==[dict(FCurve_valid=True,count=26,driver_valid=True,muted=False,simple=False),dict(FCurve_valid=True,count=17731,driver_valid=True,muted=False,simple=True)]
        assert len(r['actual_fractional_radius_witnesses'])==26
        for v in r['actual_fractional_radius_witnesses']:
            assert all(v[k]for k in ('original_hide_render','original_hide_viewport','evaluated_hide_render','evaluated_hide_viewport'))
            assert v['actual_original_key_value']==v['actual_evaluated_key_value']==0.
    assert a['actual_non_simple']==b['actual_non_simple']
    LEGACY={v['source']['owner']:v['source']for v in a['actual_non_simple']}
    assert len(LEGACY)==26 and {x['mesh_objects'][0]for x in LEGACY.values()}==owner_names
    assert all(x['expression']==E and x['path']==P and x['owner_type']=='Key'and x['driver_type']=='SCRIPTED'and x['index']==0 for x in LEGACY.values())
    B=bpy
def assert_channel(id,f):
    d=f.driver
    # Actual live/new drivers are NEVER exempted from the Blender simple and
    # valid parser check. A preserved original dormant Key is classified by
    # exact ID/path/variables/expression and explicit dual hide/legacy states.
    assert d.is_valid and f.is_valid and not f.mute
    if d.type!='SCRIPTED':raise AssertionError((id.name_full,f.data_path,d.type))
    if d.is_simple_expression:
        assert id.name_full not in LEGACY or not (id.bl_rna.identifier=='Key'and f.data_path==P)
        return False
    assert id.bl_rna.identifier=='Key'and id.name_full in LEGACY
    old=LEGACY[id.name_full];assert f.data_path==P and d.expression==E
    assert row(id,f,old['mesh_objects'])==old
    o=B.data.objects[old['mesh_objects'][0]]
    assert o.data.shape_keys==id and o.get('legacy_segment_hidden')and o.hide_render and o.hide_viewport and id.key_blocks['Radius settles without moving the living centre lines'].value==0.
    return True
def phase(bpy,dg):
    S=bpy.context.scene;rows=[]
    for name in sorted(LEGACY):
        q=LEGACY[name];o=bpy.data.objects[q['mesh_objects'][0]];e=o.evaluated_get(dg);id=o.data.shape_keys
        f=[f for f in id.animation_data.drivers if f.data_path==P];assert len(f)==1 and assert_channel(id,f[0])
        k=id.key_blocks['Radius settles without moving the living centre lines'];kd=e.data.shape_keys
        assert kd and k.name in kd.key_blocks
        v=float(kd.key_blocks[k.name].value)
        assert o.hide_render and o.hide_viewport and e.hide_render and e.hide_viewport and k.value==v==0.
        rows.append(dict(object=o.name,owner_key=id.name_full,exact_unchanged_expression=True,original_and_evaluated_hidden=True,actual_original_key_value=float(k.value),actual_evaluated_key_value=v,actual_driver_valid=True,actual_FCurve_valid=True,originally_non_simple=True))
    assert len(rows)==26
    return dict(frame=S.frame_current,all_original_dormant_radius_drivers_exact_and_unevaluated=True,dormant_legacy_rows_sha256=H(js(rows)),actual_legacy_count=26)
def geom_hash(bpy):
    h=hashlib.sha256()
    for name in sorted(LEGACY):
        q=LEGACY[name];ob=bpy.data.objects[q['mesh_objects'][0]];m=ob.data;assert len(m.shape_keys.key_blocks)==2
        a=np.empty(len(m.vertices)*3,dtype='f4');m.vertices.foreach_get('co',a)
        h.update(js(dict(object=ob.name,parent=ob.parent.name if ob.parent else None,mesh=m.name,materials=[x.name if x else None for x in m.materials],faces=[list(f.vertices)for f in m.polygons],indices=[p.material_index for p in m.polygons],shape_key_names=[k.name for k in m.shape_keys.key_blocks])))
        h.update(a.astype('<f4').tobytes())
        for k in m.shape_keys.key_blocks:
            v=np.empty(len(k.data)*3,dtype='f4');k.data.foreach_get('co',v);h.update(v.astype('<f4').tobytes())
    return h.hexdigest()
def catalog(bpy,after):
    ids={};owners=collections.defaultdict(list)
    def add(id):
        if not isinstance(id,bpy.types.ID):return
        if id.as_pointer()in ids:return
        ids[id.as_pointer()]=id
        t=getattr(id,'node_tree',None)
        if t is not None:add(t)
    for prop in bpy.data.bl_rna.properties:
        if prop.type!='COLLECTION':continue
        for x in getattr(bpy.data,prop.identifier):add(x)
    for o in bpy.data.objects:
        if o.type=='MESH'and o.data.shape_keys:owners[o.data.shape_keys.as_pointer()].append(o.name)
    actual_new={m.name:m.node_tree for m in bpy.data.materials if m.name in NEW}
    assert set(actual_new)==(NEW if after else set())
    newids={x.as_pointer():n for n,x in actual_new.items()}
    original=[];new=[];non=[];expressions=collections.Counter()
    for id in sorted(ids.values(),key=lambda q:(q.bl_rna.identifier,q.name_full)):
        a=getattr(id,'animation_data',None)
        if not a:continue
        for f in a.drivers:
            old_dormant=assert_channel(id,f);r=row(id,f,owners[id.as_pointer()])
            if id.as_pointer()in newids:
                assert not old_dormant
                new.append(dict(material=newids[id.as_pointer()],source=r))
            else:
                original.append(r);expressions[r['expression']]+=1
                if old_dormant:non.append(r)
    assert len(original)==17757 and H(js(original))==ORIGINAL and H(js(sorted(expressions.items())))==EXPRS
    assert {r['owner']:r for r in non}==LEGACY and len(non)==26
    census=collections.Counter((r['material'],r['source']['expression'])for r in new)
    if after:
        assert len(new)==5 and census==collections.Counter({('E6 Rainbow eucalyptus · living torn tissue and powdery weather','d/365+1'):1,('E6 Rainbow eucalyptus · living torn tissue and powdery weather','min(1,max(0,(a-2)/6))'):1,('E6 true thin peeling cork · outer','d/365'):1,('E6 true thin peeling cork · inner','d/365'):1,('E6 true thin peeling cork · rim','d/365'):1})
        C=bpy.data.objects['Clock · plant age apart from local weather']
        for x in new:
            r=x['source'];v=r['variables'];assert len(v)==1 and len(v[0]['targets'])==1 and v[0]['type']=='SINGLE_PROP' and v[0]['targets'][0]['id_name']==C.name
            assert (v[0]['name'],v[0]['targets'][0]['path'])==(('a','["Years"]')if r['expression'].startswith('min')else('d','["Day"]'))
    else:assert not new
    assert bpy.context.scene.frame_current==43
    return dict(actual_original_all_driver_source_sha256=ORIGINAL,actual_original_all_driver_count=17757,actual_original_strict_simple_valid_count=17731,actual_original_dormant_hidden_non_simple_count=26,source_actual_E5_driver_compatibility_receipt_sha256=DIAG,actual_original_hidden_26_geometry_material_and_shape_key_sha256=geom_hash(bpy),actual_legacy_dual_hide_and_zero_key_values_at_f43=phase(bpy,bpy.context.evaluated_depsgraph_get()),actual_new_strict_simple_valid_count=len(new),actual_new_material_driver_source_sha256=H(js(new)),actual_new_material_driver_source_rows=new)
