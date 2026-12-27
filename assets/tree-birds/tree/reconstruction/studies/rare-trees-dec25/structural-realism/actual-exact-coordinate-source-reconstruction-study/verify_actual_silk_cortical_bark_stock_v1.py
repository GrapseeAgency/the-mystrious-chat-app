"""Independent actual Silk bark material readback. Exact old and altered
wood coordinates, stable rest attributes, per-axis native age knots, actual
shader graph/physical bump values, prior organ local curves unchanged.
No native save/render or final photorealism claim.
"""
from pathlib import Path
import sys,json,hashlib
import numpy as np,bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
import verify_recovered_root_upper_continuous_world_merge_v1 as merge
from verify_reauthored_v1_native_editable_stock_v1 import coords
from author_reconstructed_supported_emergence_v1 import preserve_local,boolean_curves
ATTR='Silk cortex material rest coordinate'
MAT='Silk cortical skin | smooth mottled gray-brown | fine lenticels'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def hd(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def run(base,P,SHA,RECEIPT,out):
    assert sha(P)==SHA and Path(bpy.data.filepath).resolve()==P
    rec=P.parent/'actual-silk-cortical-material-author-receipt.json';assert sha(rec)==RECEIPT
    r=json.loads(rec.read_bytes());a=json.loads(P.with_suffix('.author.json').read_bytes())
    assert r['actual_saved_master_sha256']==a['sha256']==SHA and r['actual_saved_author_sha256']==sha(P.with_suffix('.author.json'))
    D=Path(__file__).resolve().parent;source=D/'actual-silk-bark-cortical-source-v1/actual-silk-bark-cortical-source-receipt.json';npz=source.parent/'actual-silk-bark-cortical-atlas-v1.npz'
    assert sha(source)==r['actual_bark_source_receipt_sha256']=='ecffd92f4c89b5d06673536f231bd169d486c4ef0bb5eb5f8dd367e63fe7972a'and sha(npz)==r['actual_bark_atlas_archive_sha256']=='858a62246b49848c7857f02fde9091c9db670d8c7475bd4356a15becf9500494'
    physical=D/'actual-silk-root-upper-diagnostic-native-v1/Persian-Silk-Rebuilt-Root-Upper-Diagnostic-v1.blend';stock=D/'actual-silk-root-upper-diagnostic-native-stock-v1/actual-root-upper-diagnostic-native-stock-receipt.json'
    assert sha(physical)==r['actual_parent_master_sha256']and sha(stock)==r['actual_parent_stock_sha256']
    ps=json.loads(stock.read_bytes());assert ps['actual_root_upper_diagnostic_stock_pass']and ps['master_sha256']==sha(physical)
    E=merge.binding(base,'silk');targets=E['combined'];source_rows=json.loads(source.read_bytes())['rows'];count=0;points=0;age=0
    mat=bpy.data.materials[MAT];N=mat.node_tree.nodes;L=mat.node_tree.links;assert len(N)==r['actual_material_node_count']
    assert N['Persistent seam-free woody ring material coordinates'].attribute_name==ATTR and N['Persistent seam-free woody ring material coordinates'].attribute_type=='GEOMETRY'
    assert N['Actual native age key color channel'].bl_idname=='ShaderNodeObjectInfo'
    assert N['Actual native cortical age'].mode=='RGB'
    assert abs(N['Fine smooth skin micrograin'].inputs['Distance'].default_value-.00016)<1e-8
    assert abs(N['Raised cork lenticel skin only'].inputs['Distance'].default_value-.00060)<1e-8
    assert abs(N['Sparse irregular cork pore centres'].inputs['Scale'].default_value-75.)<1e-7
    assert tuple(round(x,3)for x in N['Lenticel transverse dot/dash proportions'].inputs[1].default_value)==(1.,1.,3.1)
    links={(x.from_node.name,x.from_socket.name,x.to_node.name,x.to_socket.name)for x in L}
    assert ('Actual native age key color channel','Color','Actual native cortical age','Color')in links
    assert ('Raised cork lenticel skin only','Normal','Principled BSDF','Normal')in links
    assert ('Subtle cork lenticel color','Color','Principled BSDF','Base Color')in links
    with np.load(E['arr'],allow_pickle=False)as z,np.load(npz,allow_pickle=False)as b:
        for i,(w,row,sr) in enumerate(zip(a['stable_axis_history'],r['rows'],source_rows)):
            assert i==w['id']==row['axis']==sr['axis'];o=bpy.data.objects[w['native_object']];assert len(o.data.materials)==1 and o.data.materials[0]==mat
            assert bpy.data.materials[row['prior_material']].use_fake_user
            k=f'axis_{i:04d}';raw=z[k+'_rings'];want=targets.get(i,raw);keys=o.data.shape_keys.key_blocks
            assert len(keys)==len(raw)and np.array_equal(coords(o.data.vertices,'co',3),raw[0].reshape(-1,3))
            for q,v in zip(keys,want):assert np.array_equal(coords(q.data,'co',3),v.reshape(-1,3));count+=1
            at=o.data.attributes[ATTR];p=b[k+'_coord'].reshape(-1,3);assert at.data_type=='FLOAT_VECTOR'and at.domain=='POINT'and np.array_equal(coords(at.data,'vector',3),p)
            points+=len(p)
            assert hd(p)==row['actual_cortical_coordinate_sha256']==sr['source_mature_stable_material_coordinate_sha256']
            fc=o.animation_data.action.fcurves.find('color',index=0);x=coords(fc.keyframe_points,'co',2)
            assert hd(x)==row['actual_native_age_action_keys_sha256']and len(x)==row['actual_native_age_action_keys']and all(k.interpolation=='LINEAR'for k in fc.keyframe_points)
            ds=b[k+'_frame'];g=b[k+'_age'];assert np.array_equal(np.interp(ds,x[:,0],x[:,1]).astype('f4'),g)
            age+=len(x)
    assert count==22731 and points==r['actual_exact_atlas_point_count']==38788 and age==r['actual_native_compact_age_keys']
    parent=D/'actual-rebuilt-supported-emergence-silk-v1/actual-distinct-supported-emergence-author-receipt.json';support=json.loads(parent.read_bytes())
    organs=0
    for row in support['organ_rows']:
        o=bpy.data.objects[row['actor']];assert preserve_local(o)==row['preserved_local_action_fingerprint'] and o.data.name==row['mesh']
        gates=boolean_curves(o)
        if row['new_visibility_gate']:assert np.array_equal(gates,np.asarray(row['new_visibility_gate'],dtype='f4'))
        else:assert hd(gates)==row['old_visibility_float32_sha256']
        organs+=1
    assert organs==4607
    S=bpy.context.scene;checks=0;mx=0.
    for f in (1,115,231,451,534,738,840):
        S.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
        for row in r['rows']:
            o=bpy.data.objects[row['actor']];fc=o.animation_data.action.fcurves.find('color',index=0)
            if not o.hide_viewport:
                e=abs(float(o.evaluated_get(dg).color[0])-float(fc.evaluate(f)));mx=max(mx,e);checks+=1;assert e<1e-6
    assert checks==len(r['actual_visible_native_age_color_checks'])
    assert sha(P)==SHA
    report=dict(scope='Independent actual Silk cortical bark stock. All exact previous physical native wood keys, original geometric basis, stable material point source, exact native age and all 4607 organ local/gate actions verified; real material graph and sub-mm bump values bound. Further matched optics required.',species='silk',master_sha256=SHA,actual_author_receipt_sha256=RECEIPT,actual_all_wood_keys_exact=count,actual_bark_material_point_coordinates_exact=points,actual_age_action_knots_exact=age,actual_material_node_count=len(N),actual_material_links=len(L),actual_original_organ_actor_actions_exact=organs,actual_visible_native_age_checks=checks,actual_maximum_visible_native_age_color_residual=mx,actual_cortical_material_native_stock_pass=True,actual_optical_acceptance_held=True)
    (out/'actual-silk-cortical-material-stock-receipt.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':
    p,h,r,o,permit=sys.argv[sys.argv.index('--')+1:];assert permit=='ROOT_COORDINATED_SILK_CORTICAL_BARK_NATIVE_STOCK_ONLY';run(Path(__file__).resolve().parents[2],Path(p).resolve(),h,r,Path(o).resolve())
