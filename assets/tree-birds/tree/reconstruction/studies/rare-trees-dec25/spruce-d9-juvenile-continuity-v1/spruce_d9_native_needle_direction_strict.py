"""D9 direct needle generation and strict native checks for an additive native continuation.
This module is intentionally independent of the pending physical root correction.
No native launch or save by worker. No change to needle template size, sites,
parent, clocks, older leaf or bark/crown source.
"""
import sys,json,hashlib,math,collections
from pathlib import Path
import numpy as np
from mathutils import Vector,Euler
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;BASE=HERE.parent;sys.path.insert(0,str(BASE/'spruce-d8-juvenile-anatomy-v1'))
import spruce_d8_verify_text_fixed as V
import spruce_d9_needle_direction as P9
PURE='9b92869a9b249594377d40ff341b176625876f98bff3b43e8bf126e0173048da'
CACHE='30f666d4037cdfdd693feaec43a08c1d49ea61fde73031b97acf4efd2d66c390'
EXPECT=BASE/'colorado-blue-spruce/d9-direct-needle-expectations'
D8SOURCE=BASE/'colorado-blue-spruce/d8-native-expectations'
D8AUTHOR=BASE/'colorado-blue-spruce/native-author-guarded-d8/author-proof.json'
D8JUV=BASE/'colorado-blue-spruce/native-reopen-guarded-d8-import-fixed/juvenile-native-proof.json'
def H(b):return hashlib.sha256(b).hexdigest()
def js(q):return json.dumps(q,sort_keys=True,separators=(',',':')).encode()
def f32(a):return np.asarray(a,dtype='<f4').tobytes()
def digest_mesh(m,omit_rotation=False):
    h=hashlib.sha256();assert not len(m.edges)and not len(m.polygons)and m.shape_keys is None
    h.update(f32([tuple(v.co)for v in m.vertices]));h.update(js([x.name if x else None for x in m.materials]))
    fields={'FLOAT':('value','f4',1),'FLOAT_VECTOR':('vector','f4',3),'INT':('value','i4',1),'BOOLEAN':('value','?',1),'FLOAT2':('vector','f4',2),'INT8':('value','i4',1),'FLOAT_COLOR':('color','f4',4),'BYTE_COLOR':('color','f4',4)}
    for a in sorted(m.attributes,key=lambda x:x.name):
        if omit_rotation and a.name=='organ_rotation':continue
        h.update(js([a.name,a.domain,a.data_type,len(a.data)]))
        if not len(a.data):continue # actual zero rows, exact empty topology and attributes already hashed
        assert a.data_type in fields,(m.name,a.name,a.data_type)
        key,d,n=fields[a.data_type];arr=np.empty(n*len(a.data),dtype=d);a.data.foreach_get(key,arr);h.update(arr.tobytes())
    return h.hexdigest()
def carrier_context(bpy,direction_proof,require_old=True):
    q=Path(direction_proof);assert P9.disk(q)==PURE;p=json.loads(q.read_bytes());raw=(EXPECT/'direction-records.json').read_bytes();assert len(raw)==p['actual_direction_cache_bytes']==1917354 and H(raw)==CACHE==p['actual_direction_cache_sha256']
    d=json.loads(raw);assert {k:len(v)for k,v in d.items()}==p['actual_direction_records_by_carrier'] and sum(map(len,d.values()))==2379
    assert P9.disk(D8AUTHOR)==P9.AUTHOR and P9.disk(D8JUV)==P9.JUV
    a=json.loads(D8AUTHOR.read_bytes());oldj=json.loads(D8JUV.read_bytes())
    S=bpy.context.scene;C=bpy.data.objects['Clock · plant age apart from local weather'];assert S.frame_current==43 and V.timing_ledger(bpy)==a['actual_preserved_timing_parent_camera_sha256']
    if require_old:
        assert P9.disk(bpy.data.filepath)==P9.D8
        V.bind(bpy,D8SOURCE,D8AUTHOR)
    P=V.build('spruce');rig={int(o['native_axis_id']):o for o in S.objects if 'native_axis_id'in o};assert set(rig)==set(range(3110))
    trunk=bpy.data.objects['Wood continuous bole · shared annual rings'];supports={int(o['replacement_support_id']):o for o in S.objects if 'replacement_support_id'in o};assert len(supports)==281
    G=bpy.data.node_groups[V.NEW_G];proto=bpy.data.objects[V.PROTO];ident=a['needle']['wood_identifier'];V.check_gn(bpy,a,G,proto)
    assert len(proto.data.vertices)==24 and [tuple(v.co)for v in proto.data.vertices]==[tuple(v.co)for v in bpy.data.objects['Needle · solitary four angled waxed body'].data.vertices]
    assert [tuple(f.vertices)for f in proto.data.polygons]==[tuple(f.vertices)for f in bpy.data.objects['Needle · solitary four angled waxed body'].data.polygons]
    assert V.graph_signature(proto.data.materials[0].node_tree)==a['needle']['new_needle_material_sha256']
    carriers={}
    for g,prop in enumerate(('d6_actual_juvenile_surface_owner','d8_supplement_owner')):
        for o in S.objects:
            if prop not in o:continue
            i=int(o[prop]);k=f'{g}:{i}';assert k in d and k not in carriers
            rows=d[k];old=[q['source']for q in rows];new=[dict(x['source'],direction=x['new_direction'])for x in rows];wood=trunk if P.axes[i].role=='leader'else supports[i]
            assert len(old)==len(new) and all({j:v for j,v in x.items()if j!='direction'}=={j:v for j,v in y.items()if j!='direction'}for x,y in zip(old,new))
            if require_old:V.verify_site_data(o,old,P,rig,proto,G,ident,wood)
            carriers[k]=dict(obj=o,axis=i,group=g,old=old,new=new,wood=wood)
    assert set(carriers)==set(d)and len(carriers)==60
    assert sum(len(v['old'])for v in carriers.values()if v['group']==0)==744 and sum(len(v['old'])for v in carriers.values()if v['group']==1)==1635
    return dict(S=S,C=C,P=P,rig=rig,trunk=trunk,supports=supports,G=G,ident=ident,proto=proto,oldauthor=a,oldjuvenile=oldj,carriers=carriers,d=d,proof=p)
def preserve_nonrotation(x):
    o=x['obj'];return dict(source_object=o.name,parent=o.parent.name,source_axis=x['axis'],source_group=x['group'],object_source_rna=[tuple(o.location),o.rotation_mode,tuple(o.rotation_euler),tuple(o.scale),[list(r)for r in o.matrix_parent_inverse]],clock_driver_sources=[(f.data_path,int(f.array_index),f.driver.expression,[(v.name,v.type,[(t.id.name if t.id else None,t.data_path)for t in v.targets])for v in f.driver.variables])for f in o.animation_data.drivers],source_wood_object=x['wood'].name,original_modifier=o.modifiers[0].name,original_graph=o.modifiers[0].node_group.name)
def linked_source(bpy,c):
    S=c['S'];rows=[];seen={}
    for o in sorted((o for o in S.objects if 'shared_distal_site_owner'in o),key=lambda a:a.name):
        if o.data.name not in seen:seen[o.data.name]=H(f32([tuple(v.co)for v in o.data.vertices])+js([tuple(f.vertices)for f in o.data.polygons])+js([m.name if m else None for m in o.data.materials]))
        rows.append([o.name,o.parent.name if o.parent else None,int(o['shared_distal_site_owner']),int(o['shared_distal_site_index']),o.data.name,seen[o.data.name],tuple(o.location),tuple(o.rotation_euler),tuple(o.scale),[(f.data_path,int(f.array_index),f.driver.expression,[(v.name,v.type,[(t.id.name if t.id else None,t.data_path)for t in v.targets])for v in f.driver.variables])for f in o.animation_data.drivers]])
    assert len(rows)==5488 and len(seen)==2
    return H(js(rows))
def compare_carriers(bpy,c,receipt):
    assert set(receipt)==set(c['carriers'])
    for k,x in c['carriers'].items():
        o=x['obj'];r=receipt[k];old=bpy.data.meshes[r['old_native_mesh']]
        assert old.use_fake_user and old!=o.data and o.data.name==r['new_native_mesh']
        assert digest_mesh(old)==r['old_exact_full_mesh_sha256'] and digest_mesh(old,True)==digest_mesh(o.data,True)==r['all_nonrotation_data_exact_sha256']
        assert digest_mesh(o.data)==r['new_exact_full_mesh_sha256']and H(js(preserve_nonrotation(x)))==r['all_parent_clock_driver_and_wood_group_source_sha256']
        a=old.attributes['organ_rotation'].data;b=o.data.attributes['organ_rotation'].data;assert len(a)==len(b)==len(x['old'])
        for j,(u,v)in enumerate(zip(a,b)):
            z=Vector((0,0,1));z.rotate(Euler(u.vector));assert (z-Vector(x['old'][j]['direction'])).length<3e-6
            z=Vector((0,0,1));z.rotate(Euler(v.vector));assert (z-Vector(x['new'][j]['direction'])).length<3e-6
        V.verify_site_data(o,x['new'],c['P'],c['rig'],c['proto'],c['G'],c['ident'],x['wood'])
    assert V.timing_ledger(bpy)==c['oldauthor']['actual_preserved_timing_parent_camera_sha256']
def change_directions(bpy,c):
    initial=linked_source(bpy,c);rows={}
    for k,x in sorted(c['carriers'].items()):
        o=x['obj'];old=o.data;prior=dict(old_native_mesh=old.name,old_exact_full_mesh_sha256=digest_mesh(old),all_nonrotation_data_exact_sha256=digest_mesh(old,True),all_parent_clock_driver_and_wood_group_source_sha256=H(js(preserve_nonrotation(x))))
        old.use_fake_user=True;m=old.copy();m.name=f"D9 actual needle orientation {x['group']} axis {x['axis']:04d}"
        assert digest_mesh(m)==prior['old_exact_full_mesh_sha256']
        q=m.attributes['organ_rotation'];a=np.asarray([tuple(Vector(r['direction']).to_track_quat('Z','Y').to_euler())for r in x['new']],dtype='f4')
        assert len(q.data)==len(a);q.data.foreach_set('vector',a.reshape(-1));m.update();o.data=m
        prior.update(new_native_mesh=m.name,new_exact_full_mesh_sha256=digest_mesh(m));assert prior['new_exact_full_mesh_sha256']!=prior['old_exact_full_mesh_sha256'];rows[k]=prior
    c['S'].frame_set(43);bpy.context.view_layer.update()
    compare_carriers(bpy,c,rows);assert linked_source(bpy,c)==initial
    return dict(actual_60_original_native_carrier_meshes_retained=rows,actual_exact_original_5488_linked_native_source_sha256=initial,actual_all_direct_fields_except_only_rotation_exact=True)
def lifecycle(bpy,c,report):
    S,C,P,rig,carriers,proto=c['S'],c['C'],c['P'],c['rig'],c['carriers'],c['proto']
    assert linked_source(bpy,c)==report['actual_exact_original_5488_linked_native_source_sha256']
    compare_carriers(bpy,c,report['actual_60_original_native_carrier_meshes_retained'])
    linked=[o for o in S.objects if 'shared_distal_site_owner'in o];ledger={o['source_axis_id']:o for o in S.objects if 'distal_spray_sites'in o};assert len(linked)==5488
    buds={int(o['d6_early_vegetative_bud_axis']):o for o in S.objects if 'd6_early_vegetative_bud_axis'in o};assert set(buds)==set(P.main[:7])
    for i,o in buds.items():
        b=P.axes[i];assert o.parent==rig[i]and (o.location-Vector(b.at(1.))).length<1e-6;assert len(o.animation_data.drivers)==5 and all(q.driver.is_valid and q.driver.is_simple_expression for q in o.animation_data.drivers)
    old={q['frame']:q for q in c['oldjuvenile']['actual_growth_and_season_observations']};out=[];initial=S.frame_current
    for f in (1,43,85,239,241,593):
        S.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();clock=C.evaluated_get(dg);age=float(clock['Years']);day=float(clock['Day']);active=[0,0];opened=[0,0];local=0.;long=0.;err=0.;points=[];cache={}
        try:
            for k,x in sorted(carriers.items()):
                o=x['obj'];wood=x['wood'];rr=x['new'];g=x['group'];i=x['axis'];e=o.evaluated_get(dg);m=e.to_mesh(preserve_all_data_layers=True,depsgraph=dg)
                try:
                    ids=[j for j,q in enumerate(rr)if float(np.float32(q['birth']))<age<float(np.float32(q['retire']))];active[g]+=len(ids);assert len(m.vertices)==24*len(ids)
                    if not ids:continue
                    if wood.name not in cache:
                        w=wood.evaluated_get(dg);cache[wood.name]=(w,w.to_mesh())
                    w,wm=cache[wood.name];a=m.attributes[V.JR.IDX];b=m.attributes[V.JR.PROIDX];assert len(a.data)==len(b.data)==len(m.vertices)
                    groups=collections.defaultdict(dict)
                    for v,j,t in zip(m.vertices,a.data,b.data):
                        assert t.value not in groups[j.value];groups[j.value][t.value]=e.matrix_world@v.co
                    assert set(groups)==set(ids)
                    rot=o.data.attributes['organ_rotation'].data
                    for j,pp in groups.items():
                        assert set(pp)==set(range(24));q=rr[j];seat=w.matrix_world@wm.vertices[q['wood_index0']].co.lerp(wm.vertices[q['wood_index1']].co,q['edge_fraction'])
                        base=sum((pp[t]for t in range(4)),Vector((0,0,0)))/4;gap=(seat-base).length;local=max(local,gap);assert gap<3e-5
                        tip=sum((pp[t]for t in range(20,24)),Vector((0,0,0)))/4;ln=(tip-base).length;assert ln<.035;long=max(long,ln)
                        # The same exact true needle shape, scaled by actual source opening and oriented from source tangent.
                        q0=dict(q,birth=float(np.float32(q['birth'])),length=float(np.float32(q['length'])));length=V.JR.state(q0,age)[1]
                        T=e.matrix_world.to_3x3()@Euler(rot[j].vector).to_matrix();actual=max((pp[t]-(seat+T@(proto.data.vertices[t].co*length))).length for t in range(24));err=max(err,actual);assert actual<3e-5,(f,k,j,actual)
                        if ln>.006:opened[g]+=1;points.extend(pp.values())
                finally:e.to_mesh_clear()
        finally:
            for w,m in cache.values():w.to_mesh_clear()
        sprays=0
        for o in linked:
            i=o['shared_distal_site_owner'];j=o['shared_distal_site_index'];m=ledger[i].data;born=float(m.attributes['organ_birth'].data[j].value);ret=float(m.attributes['organ_retire'].data[j].value);e=o.evaluated_get(dg);on=born<age<ret;assert bool(e.hide_render)==bool(e.hide_viewport)==(not on);sprays+=int(on)
        seen=[]
        for i,o in buds.items():
            e=o.evaluated_get(dg);on=float(o['d6_bud_birth'])<age<float(o['d6_bud_retire']);assert bool(e.hide_render)==bool(e.hide_viewport)==(not on)
            if on:seen.append(i)
        prior=old[f];assert [age,day]==[prior['actual_age_years'],prior['actual_day']]and active==[prior['actual_old_direct_needles'],prior['actual_new_direct_needles']] and opened==[prior['actual_old_opened_needles'],prior['actual_new_opened_needles']] and sprays==prior['actual_existing_linked_sprays']and seen==prior['actual_visible_vegetative_terminal_buds']
        assert abs(long-prior['actual_largest_needle_world_length_m'])<3e-5 and local<3e-5
        row=dict(frame=f,age_years=age,local_day=day,actual_direct_active=active,actual_direct_opened=opened,actual_largest_world_needle_length_m=long,actual_seat_error_m=local,actual_24_vertex_source_template_reconstruction_error_m=err,actual_linked_sprays=sprays,actual_terminal_buds=seen)
        if points:row['actual_visible_needle_bounds_m']=[[min(p[t]for p in points)for t in range(3)],[max(p[t]for p in points)for t in range(3)]]
        out.append(row)
    S.frame_set(initial);bpy.context.view_layer.update();assert V.timing_ledger(bpy)==c['oldauthor']['actual_preserved_timing_parent_camera_sha256']and linked_source(bpy,c)==report['actual_exact_original_5488_linked_native_source_sha256']
    return dict(actual_all_2379_source_sites_retained=True,actual_60_original_native_meshes_still_exact=True,actual_all_3110_original_axis_and_camera_timing_exact=True,actual_original_needle_prototype_geometry_and_length_exact=True,actual_all_six_growth_and_mature_season_lifecycle=out)
