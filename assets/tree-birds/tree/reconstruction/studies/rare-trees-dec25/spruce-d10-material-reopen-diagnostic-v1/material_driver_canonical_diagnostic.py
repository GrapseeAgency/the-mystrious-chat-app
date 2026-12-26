"""Actual D10 saved stock only: diagnose native material/driver row serialization.
No save, no render, no material modification, no acceptance of old failed scope.
Inspects all five actual materials on the exact prior master and native author
Text, preserves graph and diffuse exact fields and every actual driver target.
"""
import sys,json,hashlib
from pathlib import Path
import bpy
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;BASE=HERE.parent;sys.path.insert(0,str(BASE/'spruce-d10-interwhorl-optimized-v1'))
import spruce_d10_native_interwhorl as D
assert Path(D.__file__).resolve()==BASE/'spruce-d10-interwhorl-optimized-v1/spruce_d10_native_interwhorl.py'
MASTER='8b97dff73a6b78b50e665d4fcdfadb4962fcb50185b4626c79b5d1b03e182a66';AUTH='6d8fb9cf6c72b47887fc2716335d375ec3c784c37371835b51dd6b6e92372b4e';FAIL='49ec12344e2c49d40b1b82d0432b74e0865a3a1ec32a1555532bedcf4ed0b7c1';BASELINE='fb997766209479bddab3c33424a757bd60d0cb52e886ffff4aab33247c9eb5ff'
OUT,=map(Path,sys.argv[sys.argv.index('--')+1:]);assert OUT==BASE/'colorado-blue-spruce/native-d10-material-canonical-diagnostic-v1/proof.json' and not OUT.exists()
assert Path(bpy.data.filepath)==D.MASTER and D.disk(D.MASTER)==MASTER and D.disk(D.AUTH)==AUTH and D.disk(D.ROOT/'verify-source/native.log')==FAIL and D.disk(D.ROOT/'baseline-raw/proof.json')==BASELINE
assert bpy.app.version_string=='4.3.2'and not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False)
a=json.loads(D.AUTH.read_bytes());e=json.loads(bpy.data.texts[D.TEXT].as_string());assert a['native_sha256']==MASTER and all(a[k]==v for k,v in e.items()) and a['actual_independent_full_raw_D9_baseline_sha256']==BASELINE
S=bpy.context.scene;assert S.frame_current==43
S.frame_set(43);bpy.context.view_layer.update()
C=bpy.data.objects['Clock · plant age apart from local weather'];expected_age=float(C.evaluated_get(bpy.context.evaluated_depsgraph_get())['Years'])
assert abs(expected_age-2.8)<1e-5
def diffs(a,b,path=()):
    if isinstance(a,(tuple,list))and isinstance(b,(tuple,list)):
        if len(a)!=len(b):return [(list(path),'length',len(a),len(b))]
        rows=[] if type(a)==type(b) else [(list(path),'sequence_type',type(a).__name__,type(b).__name__)]
        return rows+[r for i,(x,y)in enumerate(zip(a,b))for r in diffs(x,y,path+(i,))]
    if isinstance(a,dict)and isinstance(b,dict):
        if set(a)!=set(b):return [(list(path),'dictionary_keys',sorted(a),sorted(b))]
        return [r for k in sorted(a)for r in diffs(a[k],b[k],path+(k,))]
    return [] if type(a)==type(b) and a==b else [(list(path),'scalar_or_type',str(type(a)),str(type(b)),a,b)]
rows=[]
for name,expect in sorted(a['actual_new_native_materials'].items()):
    mat=bpy.data.materials[name];actual=D.material_signature(mat);ds=diffs(actual,expect);drivers=[];ad=mat.node_tree.animation_data
    for fc in (ad.drivers if ad else []):
        d=fc.driver;assert len(d.variables)==1 and len(d.variables[0].targets)==1
        target=d.variables[0].targets[0];node=mat.node_tree.nodes['D10 actual plant age']
        drivers.append(dict(data_path=fc.data_path,actual_simple_expression=bool(d.is_simple_expression),actual_valid=bool(d.is_valid),actual_driver_expression=d.expression,actual_exact_target_name=target.id.name_full,actual_exact_target_path=target.data_path,actual_driven_node_value=float(node.outputs[0].default_value),actual_native_plant_age=expected_age,actual_absolute_age_error=abs(float(node.outputs[0].default_value)-expected_age),actual_exact_source_target=target.id==C))
    row=dict(name=name,actual_graph_sha256=actual['graph'],expected_graph_sha256=expect['graph'],actual_graph_equal=actual['graph']==expect['graph'],actual_diffuse_RGBA=list(actual['diffuse']),expected_diffuse_RGBA=expect['diffuse'],actual_diffuse_equal=actual['diffuse']==expect['diffuse'],actual_full_material_canonical_bytes_equal=D.js(actual)==D.js(expect),actual_driver_canonical_bytes_equal=D.js(actual['actual_native_shader_drivers'])==D.js(expect['actual_native_shader_drivers']),actual_full_material_canonical_sha256=D.H(D.js(actual)),expected_full_material_canonical_sha256=D.H(D.js(expect)),actual_old_python_raw_equality=actual==expect,actual_exact_raw_type_or_value_differences=ds,actual_live_shader_driver_rows=drivers)
    rows.append(row)
assert len(rows)==5
affirm=all(r['actual_graph_equal'] and r['actual_diffuse_equal'] and r['actual_full_material_canonical_bytes_equal'] and r['actual_driver_canonical_bytes_equal'] and all(x[1]=='sequence_type' and x[2:] == ('tuple','list') for x in r['actual_exact_raw_type_or_value_differences']) and all(x['actual_simple_expression'] and x['actual_valid'] and x['actual_driver_expression']=='a' and x['actual_exact_source_target'] and x['actual_exact_target_path']=='["Years"]' and x['actual_absolute_age_error']<1e-5 for x in r['actual_live_shader_driver_rows']) for r in rows)
# Preserve actual contrary evidence too; forensic scope only, not acceptance.
assert D.disk(D.MASTER)==MASTER and D.disk(D.AUTH)==AUTH and S.frame_current==43 and not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False)
z=dict(scope='Actual existing saved D10 narrow material graph/runtime/canonical driver forensic only; no stock acceptance, no render/save.',native_sha256=MASTER,source_author_sha256=AUTH,source_failed_verify_native_log_sha256=FAIL,source_exact_original_raw_baseline_sha256=BASELINE,actual_all_5_material_rows=rows,actual_shader_driver_material_count=sum(bool(r['actual_live_shader_driver_rows'])for r in rows),actual_native_material_and_driver_canonical_exact_tuple_list_only=affirm and sum(not r['actual_old_python_raw_equality']for r in rows)==3 and sum(bool(r['actual_live_shader_driver_rows'])for r in rows)==3,actual_original_native_source_unchanged=True,complete=True)
with OUT.open('x')as f:json.dump(z,f,sort_keys=True,indent=2);f.write('\n')
