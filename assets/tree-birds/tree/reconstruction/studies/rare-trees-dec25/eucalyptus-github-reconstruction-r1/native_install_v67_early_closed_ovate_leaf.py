"""Source-only native helper for actual early juvenile direct foliage.
Only selected original43 source owner groups switch to one physical
leaf prototype. Original actor point mesh/clock/rotation source, old
prototype, later juvenile/adult/linked botanical geometry remain intact."""
import hashlib,json
from pathlib import Path
import numpy as np
def H(x):return hashlib.sha256(x).hexdigest()
def install(bpy,S,D,source):
    source=Path(source);p=json.load(open(source/'source-proof.json'));scope=json.load(open(source/'actual-early-owner-scope-proof.json'));raw=(source/'actual-closed-juvenile-ovate-leaf-source.json').read_bytes();assert p['actual_candidate_ready']and scope['actual_candidate_ready'] and H(raw)==p['actual_new_source_sha256'] and scope['actual_v67_leaf_source_proof_sha256']==H((source/'source-proof.json').read_bytes()) and scope['actual_selected_latest_leaf_retire_age']<12
    q=json.loads(raw);old=D.objects['Leaf · young opposite ovate blade'];m=old.data;z=np.empty(len(m.vertices)*3,'f4');m.vertices.foreach_get('co',z);assert np.array_equal(z.reshape(-1,3),np.asarray(q['actual_original_juvenile_direct_prototype_vertices'],'f4')) and all(tuple(f.vertices)==tuple(x)for f,x in zip(m.polygons,q['actual_original_juvenile_direct_prototype_faces']))and len(m.polygons)==88
    me=D.meshes.new('V67 physical juvenile ovate leaf true petiole and veins');me.from_pydata(q['actual_new_physical_juvenile_vertices'],[],q['actual_new_physical_juvenile_faces']);me.update()
    obj=D.objects.new(me.name,me);S.collection.objects.link(obj);obj.location=old.location
    def value(name,rows):
        a=me.attributes.new(name,'FLOAT','POINT');a.data.foreach_set('value',rows)
    value('V67 physical leaf vein relief mask',q['actual_source_real_vein_mask']);value('V67 actual cylindrical petiole mask',q['actual_source_petiole_mask'])
    oldmat=m.materials[0]
    for i in range(2):
        mat=oldmat.copy();mat.name='V67 physical juvenile leaf '+('thin lamina and vein'if i==0 else'true petiole');g=mat.node_tree;P=next(n for n in g.nodes if n.bl_idname=='ShaderNodeBsdfPrincipled');orig=P.inputs['Base Color'].links[0].from_socket
        x=g.nodes.new('ShaderNodeAttribute');x.attribute_type='GEOMETRY';x.attribute_name='V67 physical leaf vein relief mask'if i==0 else'V67 actual cylindrical petiole mask'
        n=g.nodes.new('ShaderNodeMath');n.operation='MULTIPLY';g.links.new(x.outputs['Fac'],n.inputs[0]);n.inputs[1].default_value=.17 if i==0 else .44
        mx=g.nodes.new('ShaderNodeMixRGB');g.links.new(n.outputs[0],mx.inputs[0]);g.links.new(orig,mx.inputs[1]);mx.inputs[2].default_value=(.31,.42,.13,1)if i==0 else(.10,.22,.055,1);g.links.new(mx.outputs[0],P.inputs['Base Color']);P.inputs['Roughness'].default_value=.46 if i==0 else .56
        tr=next(n for n in g.nodes if n.bl_idname=='ShaderNodeBsdfTranslucent');g.links.new(mx.outputs[0],tr.inputs['Color']);me.materials.append(mat)
    for j,f in enumerate(me.polygons):f.material_index=q['actual_source_face_roles'][j];f.use_smooth=True
    base=D.node_groups['Cohorts from fixed organic sites · eucjuvenile'];base.use_fake_user=True;g=base.copy();g.name='V67 actual early ovate leaves on exact original sites';a=[n for n in g.nodes if n.bl_idname=='GeometryNodeObjectInfo'and n.inputs['Object'].default_value==old];assert len(a)==1;a[0].inputs['Object'].default_value=obj
    def socket_map(x):return {i.name:i.identifier for i in x.interface.items_tree if i.item_type=='SOCKET'}
    assert socket_map(base)==socket_map(g);sp=socket_map(base);report=[];old_users=[o for o in S.objects if o.type=='MESH'and any(x.type=='NODES'and x.node_group==base for x in o.modifiers)]
    for r in scope['actual_early_owner_rows']:
        o=D.objects[f"Native organs on {r['actual_original_owner_axis']:04d}"];assert o in old_users and len(o.data.vertices)==r['actual_source_station_count'];md=o.modifiers['Biological opening at persistent sites'];assert md.node_group==base
        clock=tuple(md[sp[k]]for k in ('Age','Local day'));driver=[(f.data_path,f.driver.expression)for f in o.animation_data.drivers if f.data_path.startswith(md.path_from_id())];assert len(driver)==2
        md.node_group=g;assert tuple(md[sp[k]]for k in ('Age','Local day'))==clock and [(f.data_path,f.driver.expression)for f in o.animation_data.drivers if f.data_path.startswith(md.path_from_id())]==driver
        report.append({'actual_original_owner_axis':r['actual_original_owner_axis'],'actual_original_station_count':len(o.data.vertices),'actual_same_original_mesh':o.data.name})
    assert len(report)==43 and sum(x['actual_original_station_count']for x in report)==258
    fact={'scope':'Actual early juvenile leaf physical prototype source candidate, exact same original owner meshes and clocks, later juvenile/adult geometry unchanged, no independent native stock/art claim.','actual_source_receipt_sha256':H((source/'source-proof.json').read_bytes()),'actual_owner_scope_sha256':H((source/'actual-early-owner-scope-proof.json').read_bytes()),'actual_old_juvenile_prototype_retained':old.name,'actual_new_physical_prototype':obj.name,'actual_original_group_retained':base.name,'actual_new_group':g.name,'actual_source_early_owner_rows':report,'actual_other_original_group_owner_count':len(old_users)-43}
    D.texts.new('V67 exact young physical leaf source receipt').write(json.dumps(fact,sort_keys=True));return fact
