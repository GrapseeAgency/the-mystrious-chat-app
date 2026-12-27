"""New provisional Jacaranda species-specific cortical material author.
No geometry changed. Exact actual rooted/cambial candidate and independent
stock required. Stable wood point atlas drives smooth gray-brown blotched
skin and sparse shallow raised lenticels; actual native physical age drives
green youthful shoots to mature bark, never annual resetting. Biological
palette/spacing modeled artistically, optical comparison required.
"""
from pathlib import Path
import sys,json,hashlib
import numpy as np,bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from verify_reauthored_v1_native_editable_stock_v1 import coords
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
from build_actual_jac_cortical_bark_material_v1 import ATTR,MAT,build_material
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def run(base,P,SHA,ST,out):
    assert sha(P)==SHA and Path(bpy.data.filepath).resolve()==P and not out.exists()
    stock=P.parent.parent/'actual-jac-grounded-root-upper-host-native-stock-v1/actual-jac-grounded-root-upper-host-stock-receipt.json'
    assert sha(stock)==ST
    r=json.loads(stock.read_bytes());a=json.loads(P.with_suffix('.author.json').read_bytes())
    assert r['master_sha256']==a['sha256']==SHA and r['actual_grounded_root_upper_host_native_stock_pass'] and r['actual_native_optical_acceptance_held']
    D=Path(__file__).resolve().parent/'actual-jac-bark-cortical-source-v1';receipt=D/'actual-jac-bark-cortical-source-receipt.json';archive=D/'actual-jac-bark-cortical-atlas-v1.npz'
    assert sha(receipt)=='b28735b5cce9145879892cef4be987b6105b8cc41741d9eaa49120762aef0b84' and sha(archive)=='51cd1e4f63f1c79f1b7cde66bf7911990145d3f30db441406cc229671b16e28b'
    source=json.loads(receipt.read_bytes());assert source['actual_all_age_curves_monotone'] and source['actual_wood_axes']==802
    mat=build_material(bpy);rows=[];actual=0
    with np.load(archive,allow_pickle=False)as z:
        for w,row in zip(a['stable_axis_history'],source['rows']):
            i=w['id'];assert i==row['axis'] and w['native_object']==row['native_actor']
            o=bpy.data.objects[w['native_object']];mesh=o.data;assert not o.modifiers and len(mesh.materials)==1 and mesh.attributes.get(ATTR)is None
            old=mesh.materials[0];assert old is not None and old.name in ('Thin pale gray-cinnamon bark and shallow scaling','Native green-gray current twig');old.use_fake_user=True
            key=f'axis_{i:04d}';p=z[key+'_coord'].reshape(-1,3);d=z[key+'_frame'];g=z[key+'_age']
            assert hd(p)==row['source_mature_stable_material_coordinate_sha256'] and len(p)==len(mesh.vertices)and len(d)==row['actual_age_knots']
            assert hd(np.column_stack((d,g)).astype('f4'))==row['actual_age_curve_sha256']
            q=mesh.attributes.new(ATTR,'FLOAT_VECTOR','POINT');q.data.foreach_set('vector',p.reshape(-1));assert np.array_equal(coords(q.data,'vector',3),p)
            action=o.animation_data.action;assert action.users==1 and action.fcurves.find('color',index=0)is None
            before=list(o.color);k0=np.array([[float(f),float(v)]for f,v in zip(d,g)],dtype='f4')
            # Remove only exact consecutive plateau interiors; actual source
            # evaluations at every original knot must remain bit-exact.
            mask=np.ones(len(d),dtype=bool);mask[1:-1]=~((g[:-2]==g[1:-1])&(g[1:-1]==g[2:]))
            k1=k0[mask];assert np.array_equal(np.interp(d,k1[:,0],k1[:,1]).astype('f4'),g)
            fc=action.fcurves.new('color',index=0);fc.keyframe_points.add(len(k1));fc.keyframe_points.foreach_set('co',k1.reshape(-1))
            for x in fc.keyframe_points:x.interpolation='LINEAR'
            fc.update();assert np.array_equal(coords(fc.keyframe_points,'co',2),k1)
            mesh.materials[0]=mat;mesh.update();actual+=len(k1)
            rows.append(dict(axis=i,actor=o.name,prior_material=old.name,actual_cortical_coordinate_sha256=hd(p),actual_original_age_curve_sha256=hd(k0),actual_native_age_action_keys_sha256=hd(k1),actual_native_age_action_keys=len(k1),actual_prior_viewport_color=before))
    S=bpy.context.scene;frame0=S.frame_current;checks=[]
    for f in (1,115,231,451,474,738,840):
        S.frame_set(f);bpy.context.view_layer.update()
        for row in rows:
            o=bpy.data.objects[row['actor']];fc=o.animation_data.action.fcurves.find('color',index=0);g=float(fc.evaluate(f));assert 0<=g<=1
            if not o.hide_viewport:
                err=abs(float(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).color[0])-g);assert err<1e-6
                checks.append(dict(frame=f,axis=row['axis'],actual_visible_cortical_age=g,actual_native_object_shader_color_error=err))
    S.frame_set(frame0)
    report=dict(scope='Species-specific new Jacaranda cortical material, exact source geometry unchanged, seam-free original rest stations and physical aging curves; all old materials preserved, irregular thin gray-brown scale fissures and pale young wood. Actual native visual acceptance held.',species='jac',actual_parent_master_sha256=SHA,actual_parent_stock_sha256=ST,actual_bark_source_receipt_sha256=sha(receipt),actual_bark_atlas_archive_sha256=sha(archive),actual_wood_axes=len(rows),actual_material_name=mat.name,actual_material_node_count=len(mat.node_tree.nodes),actual_exact_atlas_point_count=source['actual_point_material_coordinates'],actual_original_age_knots=source['actual_age_knots'],actual_native_compact_age_keys=actual,actual_visible_native_age_color_checks=checks,rows=rows,actual_no_geometry_changed=True,actual_optical_and_full_artistic_acceptance_held=True)
    bpy.data.texts.new('Distinct Jacaranda cortical material author').write(json.dumps(report,indent=2))
    a['distinct_jac_cortical_material_author']=report;a['master']=out.name
    bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
    assert sha(P)==SHA and out.exists()
    a['sha256']=sha(out);a['nbytes']=out.stat().st_size;out.with_suffix('.author.json').write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n')
    (out.parent/'actual-jac-cortical-material-author-receipt.json').write_text(json.dumps(dict(**report,actual_saved_master_sha256=a['sha256'],actual_saved_master_bytes=a['nbytes'],actual_saved_author_sha256=sha(out.with_suffix('.author.json'))),indent=2)+'\n')
if __name__=='__main__':
    p,h,s,o,permit=sys.argv[sys.argv.index('--')+1:];assert permit=='ROOT_COORDINATED_JAC_CORTICAL_BARK_SOURCE_AUTHOR_ONLY'
    run(Path(__file__).resolve().parents[2],Path(p).resolve(),h,s,Path(o).resolve())
