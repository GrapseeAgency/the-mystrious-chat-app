"""Unexecuted native helper: V67 closed juvenile prototype on V681 actual
moving wood support, one shared native field, exact original old actors/time
source preserved. Root must independently verify actual native dates; no
native author/save/run here.
"""
import hashlib,json,math
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw_attr(mesh,name):
    if name=='position':
        a=np.empty(len(mesh.vertices)*3,'<f4');mesh.vertices.foreach_get('co',a)
    else:
        f=mesh.attributes[name];vec=f.data_type=='FLOAT_VECTOR';a=np.empty(len(f.data)*(3 if vec else 1),'<f4');f.data.foreach_get('vector'if vec else'value',a)
    return a.tobytes()
def key_hash(k):
    a=np.empty(len(k.data)*3,'<f4');k.data.foreach_get('co',a);return H(a.tobytes())
def sock(n,name,out=False):
    seq=n.outputs if out else n.inputs;v=[s for s in seq if s.name==name and s.enabled and not getattr(s,'is_unavailable',False)];assert len(v)==1,(n.name,name);return v[0]
def install(bpy,S,D,audit,proof):
    a=Path(audit).read_bytes();p=Path(proof).read_bytes();A=json.loads(a);P=json.loads(p)
    assert H(a)=='7069db76d30ad463e6d57ec36b7d2917e39e24e8563661c3a3ddef0629fa523c' and H(p)=='ba091bd2f9f6433786dd485da6eb00c2f87b5a82a2d2cdbbdccf84f93fa358bd' and P['actual_actor_audit_sha256']==H(a) and P['actual_all_sampled_owner_rays_pass'] and not P['actual_hold_rows'] and P['actual_total_source_rays']==15924
    R={(x['owner'],x['station']):x for x in P['actual_source_actor_rows']};meta={(x['owner'],x['station']):x for x in A['actual_actor_rows']};rows={}
    for x in A['actual_correction_direction_source_rows']:rows.setdefault(x['owner'],[]).append(x)
    assert len(rows)==43 and len(R)==258
    old=D.node_groups['V67 actual early ovate leaves on exact original sites'];old.use_fake_user=True;g=old.copy();g.name='V681 living host surface juvenile leaf field';hostsock=g.interface.new_socket(name='Actual living wood host',in_out='INPUT',socket_type='NodeSocketObject')
    def n(t,name):
        x=g.nodes.new(t);x.label=name;x.name=name;return x
    def put(x,y):
        if hasattr(x,'is_output'):g.links.new(x,y)
        else:y.default_value=x
    def attr(name,typ):
        x=n('GeometryNodeInputNamedAttribute',name);x.data_type=typ;x.inputs['Name'].default_value=name;return sock(x,'Attribute',True)
    def vm(op,x,y=None):
        z=n('ShaderNodeVectorMath','V681 '+op);z.operation=op;put(x,z.inputs[0])
        if y is not None:put(y,z.inputs['Scale']if op=='SCALE'else z.inputs[1])
        return z.outputs['Value'if op=='DOT_PRODUCT'else'Vector']
    def math(op,x,y=None):
        z=n('ShaderNodeMath','V681 '+op);z.operation=op;put(x,z.inputs[0])
        if y is not None:put(y,z.inputs[1])
        return z.outputs[0]
    def choose(typ,flag,a,b):
        z=n('GeometryNodeSwitch','V681 use actual twig ring for twig owner');z.input_type=typ;put(flag,z.inputs['Switch']);put(a,z.inputs['False']);put(b,z.inputs['True']);return z.outputs['Output']
    I=next(x for x in g.nodes if x.bl_idname=='NodeGroupInput');ins=next(x for x in g.nodes if x.bl_idname=='GeometryNodeInstanceOnPoints');oldpoint=ins.inputs['Points'].links[0].from_socket;oldrot=ins.inputs['Rotation'].links[0].from_socket
    ob=n('GeometryNodeObjectInfo','V681 exact live support in leaf owner space');ob.transform_space='RELATIVE';put(I.outputs['Actual living wood host'],ob.inputs['Object']);ob.inputs['As Instance'].default_value=False
    pos=n('GeometryNodeInputPosition','V681 actual support vertex position').outputs[0]
    branch=attr('V681 branch support','BOOLEAN');count=attr('V681 actual ring sides','INT');b0=attr('V681 first ring index','INT');b1=attr('V681 second ring index','INT');u=attr('V681 ring fraction','FLOAT')
    def sample(index):
        z=n('GeometryNodeSampleIndex','V681 actual current ring member');z.data_type='FLOAT_VECTOR';z.domain='POINT';z.clamp=False;put(ob.outputs['Geometry'],z.inputs['Geometry']);put(pos,sock(z,'Value'));put(index,z.inputs['Index']);return sock(z,'Value',True)
    def center(base):
        z=None
        # Actual rings are 4,8,16-sided: modulo sequence 0..15 repeats each
        # member equally. The mean is exactly the real current cross-section.
        for i in range(16):
            x=sample(math('ADD',base,math('MODULO',float(i),count)));z=x if z is None else vm('ADD',z,x)
        return vm('SCALE',z,1/16)
    c0=center(b0);c1=center(b1);t=vm('NORMALIZE',vm('SUBTRACT',c1,c0));center_now=vm('ADD',c0,vm('SCALE',vm('SUBTRACT',c1,c0),u))
    A0=attr('V681 original axial source center','FLOAT_VECTOR');side0=attr('V681 original node radial side','FLOAT_VECTOR');d0=attr('V681 original radial corrected direction','FLOAT_VECTOR');pitch=attr('V681 original axial pitch','FLOAT')
    side=vm('NORMALIZE',vm('SUBTRACT',side0,vm('SCALE',t,vm('DOT_PRODUCT',side0,t))));d=vm('ADD',vm('SCALE',side,math('SQRT',math('SUBTRACT',1.,math('MULTIPLY',pitch,pitch)))),vm('SCALE',t,pitch))
    center_now=choose('VECTOR',branch,A0,center_now);side=choose('VECTOR',branch,side0,side);d=choose('VECTOR',branch,d0,d)
    ray=n('GeometryNodeRaycast','V681 real oriented host surface hit');ray.data_type='FLOAT_VECTOR';ray.mapping='INTERPOLATED';put(ob.outputs['Geometry'],ray.inputs['Target Geometry']);put(center_now,ray.inputs['Source Position']);put(side,ray.inputs['Ray Direction']);ray.inputs['Ray Length'].default_value=.25
    # A very shallow positive petiole insertion, proportional to actual live
    # length and capped at 50 micrometres local. Never floating on a surface.
    length=ins.inputs['Scale'].links[0].from_socket;inset=math('MINIMUM',.00005,math('MULTIPLY',length,.01));target=vm('SUBTRACT',ray.outputs['Hit Position'],vm('SCALE',side,inset))
    setp=n('GeometryNodeSetPosition','V681 actual live leaf insertion');put(oldpoint,setp.inputs['Geometry']);put(ray.outputs['Is Hit'],setp.inputs['Selection']);put(target,setp.inputs['Position'])
    # Persist actual ray witness on raw points for independent native stock.
    s=n('GeometryNodeStoreNamedAttribute','V681 source ray hit witness');s.data_type='BOOLEAN';s.domain='POINT';s.inputs['Name'].default_value='V681 actual host ray hit';put(setp.outputs['Geometry'],s.inputs['Geometry']);put(ray.outputs['Is Hit'],sock(s,'Value'))
    s2=n('GeometryNodeStoreNamedAttribute','V681 source ray normal witness');s2.data_type='FLOAT_VECTOR';s2.domain='POINT';s2.inputs['Name'].default_value='V681 actual host ray normal';put(s.outputs['Geometry'],s2.inputs['Geometry']);put(ray.outputs['Hit Normal'],sock(s2,'Value'))
    # Preserve source roll as far as compatible with the corrected real outward
    # blade direction. Native stock must check local Z alignment after eval.
    align=n('FunctionNodeAlignEulerToVector','V681 true real radial lamina direction');align.axis='Z';align.pivot_axis='AUTO';put(oldrot,align.inputs['Rotation']);put(d,align.inputs['Vector'])
    s3=n('GeometryNodeStoreNamedAttribute','V681 actual corrected direction witness');s3.data_type='FLOAT_VECTOR';s3.domain='POINT';s3.inputs['Name'].default_value='V681 actual ray corrected direction';put(s2.outputs['Geometry'],s3.inputs['Geometry']);put(d,sock(s3,'Value'))
    g.links.new(s3.outputs['Geometry'],ins.inputs['Points']);g.links.new(align.outputs['Rotation'],ins.inputs['Rotation'])
    def put_attr(me,name,typ,values):
        z=me.attributes.new(name,typ,'POINT');v=np.asarray(values);z.data.foreach_set('vector'if typ=='FLOAT_VECTOR'else'value',v.ravel())
    facts=[]
    for i,x in sorted(rows.items()):
        x=sorted(x,key=lambda q:q['station']);r0=R[i,0];host=D.objects[r0['actual_host']];wood=host.data;K=wood.shape_keys.key_blocks;hashes=[key_hash(k)for k in K];expected=r0['actual_host_key_sha256'];branch0=not host.name.startswith('Wood continuous bole')
        assert hashes[:len(expected)]==expected and len(hashes)==len(expected)+(not branch0) and (branch0 or hashes[-1]==P['actual_v62_source_target_sha256'])
        f=np.array([p.loop_start for p in wood.polygons]+[len(wood.loops)],'<i4');c=np.empty(len(wood.loops),'<i4');wood.loops.foreach_get('vertex_index',c);assert H(f.tobytes())==r0['actual_native_poly_offset_sha256']and H(c.tobytes())==r0['actual_native_corner_vertices_sha256']
        o=D.objects[f'Native organs on {i:04d}'];md=o.modifiers['Biological opening at persistent sites'];assert md.node_group==old and len(o.data.vertices)==6;orig=o.data;orig.use_fake_user=True
        fields=x[0]['source_original_field_hashes'];assert all(v['source_original_field_hashes']==fields for v in x)and all(H(raw_attr(orig,k))==h for k,h in fields.items());me=orig.copy();me.name=f'V681 exact old actor fields plus real host {i:04d}';o.data=me
        sides=16 if host.name.startswith('Wood seamless')else 4 if 'shoot'in host.name else 8 if branch0 else 4
        rings=len(wood.vertices)//sides;assert not branch0 or rings*sides==len(wood.vertices)
        metas=[meta[i,j]for j in range(6)];f0=[];f1=[];us=[]
        for m in metas:
            z=m['source_t']*(rings-1)if branch0 else 0.;j=min(rings-2,int(z));f0.append(j*sides);f1.append((j+1)*sides);us.append(z-j)
        for name,typ,values in [('V681 branch support','BOOLEAN',[branch0]*6),('V681 actual ring sides','INT',[sides]*6),('V681 first ring index','INT',f0),('V681 second ring index','INT',f1),('V681 ring fraction','FLOAT',us),('V681 original axial source center','FLOAT_VECTOR',[z['source_original_center']for z in x]),('V681 original node radial side','FLOAT_VECTOR',[z['source_actual_radial_side']for z in x]),('V681 original radial corrected direction','FLOAT_VECTOR',[z['source_proposed_true_radial_direction_same_pitch']for z in x]),('V681 original axial pitch','FLOAT',[z['old_axis_pitch_dot']for z in metas])]:
            put_attr(me,name,typ,values)
        clocks={k.identifier:md[k.identifier]for k in old.interface.items_tree if k.item_type=='SOCKET'and k.in_out=='INPUT' and k.name in ('Age','Local day')};drivers=[(z.data_path,z.driver.expression)for z in o.animation_data.drivers if z.data_path.startswith(md.path_from_id())];assert len(drivers)==2
        md.node_group=g;md[hostsock.identifier]=host;assert all(md[k]==v for k,v in clocks.items())and [(z.data_path,z.driver.expression)for z in o.animation_data.drivers if z.data_path.startswith(md.path_from_id())]==drivers and all(H(raw_attr(me,k))==h for k,h in fields.items())
        facts.append({'owner':i,'actual_host':host.name,'actual_original_actor_mesh':orig.name,'actual_new_actor_mesh':me.name,'actual_old_fields_preserved':fields,'actual_host_keys_exact':hashes,'actual_source_ring_count':rings if branch0 else None})
    assert len(facts)==43
    r={'scope':'V681 actual host field for same 258 original V67 actors; native source candidate only. Actual native ray hit/normal/rotation/leaf collision must be independently evaluated before optic.','actual_actor_source_audit_sha256':H(a),'actual_physical_sample_ray_source_sha256':H(p),'actual_old_v67_group_preserved':old.name,'actual_new_group':g.name,'actual_43_owner_rows':facts,'actual_original_258_clock_fields_unchanged':True}
    D.texts.new('V681 literal young leaf host source receipt').write(json.dumps(r,sort_keys=True));return r
