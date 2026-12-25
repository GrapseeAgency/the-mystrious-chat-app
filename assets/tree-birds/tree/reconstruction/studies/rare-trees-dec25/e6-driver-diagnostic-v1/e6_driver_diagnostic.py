"""Read-only E5 driver compatibility diagnostic. No edits, rendering or save.
The source has 26 pre-existing fractional power expressions; native safe
parser/validity and actual deformation visibility must be observed, not assumed.
"""
import bpy,sys,hashlib,json,collections,math
from pathlib import Path
sys.dont_write_bytecode=True
def H(b):return hashlib.sha256(b).hexdigest()
def disk(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def js(q):return json.dumps(q,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
args=sys.argv[sys.argv.index('--')+1:];assert len(args)==2
base,out=map(Path,args)
master=base/'rainbow-eucalyptus/native-author-e5-neutral/Rainbow-Eucalyptus-Native-E5.blend'
old=base/'rainbow-eucalyptus/native-reopen-clean-e5/reopen-clean.json'
failure=base/'rainbow-eucalyptus/native-author-guarded-e6-cache-rna-v1/author.log'
assert Path(bpy.data.filepath)==master and disk(master)=='0c6daa5bc3f60a8eff2957e05973f47450bc8a6f7a797afb308f475381e63f7e'
assert disk(old)=='927aa80e220e41436c8d9836c9ba1ffa8679e3a51a3eed53adc381552866d83d'
assert disk(failure)=='6cd70a55395899edd4b1a4116b2dc7514b90c431fd547e93e972f818051e796c'
assert not out.exists() and bpy.app.version[:3]==(4,3,2) and not bpy.utils.blend_paths(absolute=False,packed=False)
S=bpy.context.scene;assert S.frame_current==43
C=bpy.data.objects['Clock · plant age apart from local weather']
E='min(1.0,max(0.0,a/27.5)**1.25)'
P='key_blocks["Radius settles without moving the living centre lines"].value'
expected_names={f'Wood {i:04d} · leader'for i in range(26)}
# All actual persisted driver owner ID types in the scene and any embedded node trees.
# Use data block pointer only for native deduplication, never persist it in reports.
ids={};owner_keys=collections.defaultdict(list)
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
    if o.type=='MESH' and o.data.shape_keys:
        owner_keys[o.data.shape_keys.as_pointer()].append(o.name)
def records():
    rows=[];statuses=[];exprs=collections.Counter()
    for id in sorted(ids.values(),key=lambda q:(q.bl_rna.identifier,q.name_full)):
        a=getattr(id,'animation_data',None)
        if not a:continue
        for f in a.drivers:
            d=f.driver
            variables=[]
            for v in d.variables:
                variables.append(dict(name=v.name,type=v.type,targets=[dict(id_name=t.id.name_full if t.id else None,id_type=t.id_type,path=t.data_path,bone=t.bone_target,transform_type=t.transform_type,transform_space=t.transform_space,rotation_mode=t.rotation_mode)for t in v.targets]))
            r=dict(owner_type=id.bl_rna.identifier,owner=id.name_full,mesh_objects=sorted(owner_keys[id.as_pointer()]),path=f.data_path,index=f.array_index,driver_type=d.type,expression=d.expression,variables=variables)
            rows.append(r);exprs[d.expression]+=1
            s=dict(simple_expression=bool(d.is_simple_expression)if d.type=='SCRIPTED'else None,driver_is_valid=bool(d.is_valid),FCurve_is_valid=bool(f.is_valid),FCurve_muted=bool(f.mute))
            statuses.append((r,s))
    assert len(rows)==17757 and sum(x['owner_type']=='Key'for x in rows)==1511
    exact=[r for r in rows if '**'in r['expression']]
    assert len(exact)==26 and all(r['expression']==E and r['path']==P and r['driver_type']=='SCRIPTED'and len(r['mesh_objects'])==1 and len(r['variables'])==1 for r in exact)
    assert {r['mesh_objects'][0]for r in exact}==expected_names
    assert all(r['variables'][0]['name']=='a'and r['variables'][0]['type']=='SINGLE_PROP'and len(r['variables'][0]['targets'])==1 and r['variables'][0]['targets'][0]['id_name']==C.name and r['variables'][0]['targets'][0]['path']=='["Years"]' for r in exact)
    return H(js(rows)),dict(collections.Counter(r['owner_type']for r in rows)),dict(collections.Counter(r['driver_type']for r in rows)),H(js(sorted(exprs.items()))),statuses
def witness():
    dg=bpy.context.evaluated_depsgraph_get();age=float(C.evaluated_get(dg)['Years'])
    expected=min(1.,max(0.,age/27.5)**1.25)
    identity,owners,types,exprs,status=records()
    # All native driver classifications, preserve complete exceptions rather than
    # hiding anything under a broad allowed-expressions category.
    non_simple=[dict(source=r,**s)for r,s in status if s['simple_expression']is False]
    invalid=[dict(source=r,**s)for r,s in status if not s['driver_is_valid']or not s['FCurve_is_valid']]
    selected=[]
    for r,s in status:
        if r['expression']!=E:continue
        o=bpy.data.objects[r['mesh_objects'][0]]
        q=o.evaluated_get(dg);k=o.data.shape_keys.key_blocks['Radius settles without moving the living centre lines']
        kd=q.data.shape_keys;v=float(kd.key_blocks[k.name].value)if kd and k.name in kd.key_blocks else None
        vv=float(k.value)
        assert math.isfinite(vv)and(v is None or math.isfinite(v))
        selected.append(dict(source=r,status=s,original_hide_render=bool(o.hide_render),original_hide_viewport=bool(o.hide_viewport),evaluated_hide_render=bool(q.hide_render),evaluated_hide_viewport=bool(q.hide_viewport),collection_render_flags={x.name:bool(x.hide_render)for x in o.users_collection},actual_original_key_value=vv,actual_evaluated_key_value=v,expected_intended_fraction=expected,original_value_delta=abs(vv-expected),evaluated_value_delta=None if v is None else abs(v-expected)))
    return dict(frame=S.frame_current,age=age,driver_source_ledger_sha256=identity,owner_type_census=owners,type_census=types,expressions_sha256=exprs,all_driver_status_counts=[dict(simple=k[0],driver_valid=k[1],FCurve_valid=k[2],muted=k[3],count=n)for k,n in sorted(collections.Counter((s['simple_expression'],s['driver_is_valid'],s['FCurve_is_valid'],s['FCurve_muted'])for _,s in status).items(),key=lambda x:str(x[0]))],actual_non_simple=non_simple,actual_invalid=invalid,actual_fractional_radius_witnesses=selected)
a=witness();S.frame_set(241);b=witness();S.frame_set(43)
assert a['driver_source_ledger_sha256']==b['driver_source_ledger_sha256'] and a['expressions_sha256']==b['expressions_sha256']
assert len(a['actual_fractional_radius_witnesses'])==len(b['actual_fractional_radius_witnesses'])==26 and S.frame_current==43
assert disk(master)=='0c6daa5bc3f60a8eff2957e05973f47450bc8a6f7a797afb308f475381e63f7e'
result=dict(scope='Read-only native source compatibility diagnosis. Driver classification is observed, not approval of any non-simple expression or bypass; no scripts enabled, no save/render.',native_master_sha256=disk(master),prior_clean_stock_receipt_sha256=disk(old),failed_native_guard_log_sha256=disk(failure),all_stored_driver_count=17757,all_shape_key_driver_count=1511,original_stored_fractional_radius_count=26,observations=[a,b],frame_restored=43)
with out.open('x')as f:json.dump(result,f,indent=2,sort_keys=True,ensure_ascii=False);f.write('\n')
print('Exact E5 driver classification captured:',len(a['actual_non_simple']),len(b['actual_non_simple']),len(a['actual_invalid']),len(b['actual_invalid']),flush=True)
