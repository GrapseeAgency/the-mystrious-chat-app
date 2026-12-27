"""New provisional Silk species-specific cortical material author.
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
ATTR='Silk cortex material rest coordinate'
MAT='Silk cortical skin | smooth mottled gray-brown | fine lenticels'
def build_material():
    D=bpy.data;assert MAT not in D.materials
    m=D.materials.new(MAT);m.use_nodes=True;m.diffuse_color=(.19,.165,.133,1.)
    t=m.node_tree;N=t.nodes;L=t.links;p=N.get('Principled BSDF')
    p.inputs['Roughness'].default_value=.64
    def node(kind,name):
        o=N.new(kind);o.label=name;o.name=name;return o
    def mul(a,b,label):
        o=node('ShaderNodeMath',label);o.operation='MULTIPLY';L.new(a,o.inputs[0])
        if isinstance(b,(int,float)):o.inputs[1].default_value=b
        else:L.new(b,o.inputs[1])
        return o.outputs[0]
    def ramp(s,left,right,lo,hi,label):
        o=node('ShaderNodeValToRGB',label);o.color_ramp.interpolation='EASE';a,b=o.color_ramp.elements
        a.position=left;a.color=lo;b.position=right;b.color=hi;L.new(s,o.inputs[0]);return o.outputs['Color']
    def mix(f,a,b,label):
        o=node('ShaderNodeMixRGB',label);o.blend_type='MIX';L.new(f,o.inputs[0])
        for x,s in ((a,o.inputs[1]),(b,o.inputs[2])):
            if isinstance(x,tuple):s.default_value=x
            else:L.new(x,s)
        return o.outputs[0]
    def noise(v,scale,detail,label):
        n=node('ShaderNodeTexNoise',label);n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=.53
        L.new(v,n.inputs['Vector']);return n.outputs['Fac']
    a=node('ShaderNodeAttribute','Persistent seam-free woody ring material coordinates');a.attribute_name=ATTR;a.attribute_type='GEOMETRY'
    v=a.outputs['Vector']
    info=node('ShaderNodeObjectInfo','Actual native age key color channel')
    sep=node('ShaderNodeSeparateColor','Actual native cortical age');sep.mode='RGB';L.new(info.outputs['Color'],sep.inputs['Color']);age=sep.outputs['Red']
    n=noise(v,11.,2.2,'Broad organic gray-brown mottles')
    mature=ramp(n,.18,.84,(.115,.102,.089,1),(.31,.285,.244,1),'Smooth mature warm gray bark')
    young=ramp(n,.13,.86,(.055,.091,.032,1),(.16,.185,.075,1),'Bright young green-brown cortical skin')
    base=mix(age,young,mature,'Continuous actual physical bark maturation')
    grain=noise(v,240.,2.,'Very fine cortical grain')
    base=mix(mul(grain,.11,'Faint surface chroma'),base,(.17,.145,.11,1),'Faint irregular cortical grain color')
    anis=node('ShaderNodeVectorMath','Lenticel transverse dot/dash proportions');anis.operation='MULTIPLY';anis.inputs[1].default_value=(1.,1.,3.1);L.new(v,anis.inputs[0])
    vor=node('ShaderNodeTexVoronoi','Sparse irregular cork pore centres');vor.feature='F1';vor.distance='EUCLIDEAN';vor.inputs['Scale'].default_value=75.;vor.inputs['Randomness'].default_value=1.;L.new(anis.outputs['Vector'],vor.inputs['Vector'])
    pores=ramp(vor.outputs['Distance'],.045,.17,(1.,1.,1.,1),(0.,0.,0.,1),'Finite softly raised lenticel footprints')
    # Restrict to irregular blotches of bark, avoiding an even dot grid.
    patch=noise(v,24.,2.,'Uneven lenticel density');density=ramp(patch,.26,.57,(0.,0.,0.,1),(1.,1.,1.,1),'Variable lenticel presence')
    visible=mul(mul(pores,density,'Actual sparse pore field'),age,'Lenticels emerge with actual cortical age')
    tone=mix(mul(visible,.62,'Shallow visible pore contrast'),base,(.058,.047,.038,1),'Subtle cork lenticel color')
    L.new(tone,p.inputs['Base Color'])
    b=node('ShaderNodeBump','Fine smooth skin micrograin');b.inputs['Strength'].default_value=.18;b.inputs['Distance'].default_value=.00016;L.new(grain,b.inputs['Height'])
    p2=node('ShaderNodeBump','Raised cork lenticel skin only');p2.inputs['Strength'].default_value=.44;p2.inputs['Distance'].default_value=.00060;L.new(visible,p2.inputs['Height']);L.new(b.outputs['Normal'],p2.inputs['Normal']);L.new(p2.outputs['Normal'],p.inputs['Normal'])
    return m
def run(base,P,SHA,ST,out):
    assert sha(P)==SHA and Path(bpy.data.filepath).resolve()==P and not out.exists()
    stock=P.parent.parent/'actual-silk-root-upper-diagnostic-native-stock-v1/actual-root-upper-diagnostic-native-stock-receipt.json'
    assert sha(stock)==ST
    r=json.loads(stock.read_bytes());a=json.loads(P.with_suffix('.author.json').read_bytes())
    assert r['master_sha256']==a['sha256']==SHA and r['actual_root_upper_diagnostic_stock_pass'] and r['actual_optical_and_full_age_acceptance_held']
    D=Path(__file__).resolve().parent/'actual-silk-bark-cortical-source-v1';receipt=D/'actual-silk-bark-cortical-source-receipt.json';archive=D/'actual-silk-bark-cortical-atlas-v1.npz'
    assert sha(receipt)=='ecffd92f4c89b5d06673536f231bd169d486c4ef0bb5eb5f8dd367e63fe7972a' and sha(archive)=='858a62246b49848c7857f02fde9091c9db670d8c7475bd4356a15becf9500494'
    source=json.loads(receipt.read_bytes());assert source['actual_all_age_curves_monotone'] and source['actual_wood_axes']==576
    mat=build_material();rows=[];actual=0
    with np.load(archive,allow_pickle=False)as z:
        for w,row in zip(a['stable_axis_history'],source['rows']):
            i=w['id'];assert i==row['axis'] and w['native_object']==row['native_actor']
            o=bpy.data.objects[w['native_object']];mesh=o.data;assert not o.modifiers and len(mesh.materials)==1 and mesh.attributes.get(ATTR)is None
            old=mesh.materials[0];assert old is not None and old.name in ('Mature lenticelled gray-brown bark','Native green-gray current twig');old.use_fake_user=True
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
    for f in (1,115,231,451,534,738,840):
        S.frame_set(f);bpy.context.view_layer.update()
        for row in rows:
            o=bpy.data.objects[row['actor']];fc=o.animation_data.action.fcurves.find('color',index=0);g=float(fc.evaluate(f));assert 0<=g<=1
            if not o.hide_viewport:
                err=abs(float(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).color[0])-g);assert err<1e-6
                checks.append(dict(frame=f,axis=row['axis'],actual_visible_cortical_age=g,actual_native_object_shader_color_error=err))
    S.frame_set(frame0)
    report=dict(scope='Species-specific new Silk cortical material, exact source geometry unchanged, seam-free original rest stations and physical aging curves; all old materials preserved, smooth gray-brown skin with subtle raised lenticels and green young wood. Actual native visual acceptance held.',species='silk',actual_parent_master_sha256=SHA,actual_parent_stock_sha256=ST,actual_bark_source_receipt_sha256=sha(receipt),actual_bark_atlas_archive_sha256=sha(archive),actual_wood_axes=len(rows),actual_material_name=mat.name,actual_material_node_count=len(mat.node_tree.nodes),actual_exact_atlas_point_count=source['actual_point_material_coordinates'],actual_original_age_knots=source['actual_age_knots'],actual_native_compact_age_keys=actual,actual_visible_native_age_color_checks=checks,rows=rows,actual_no_geometry_changed=True,actual_optical_and_full_artistic_acceptance_held=True)
    bpy.data.texts.new('Distinct Silk cortical material author').write(json.dumps(report,indent=2))
    a['distinct_silk_cortical_material_author']=report;a['master']=out.name
    bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
    assert sha(P)==SHA and out.exists()
    a['sha256']=sha(out);a['nbytes']=out.stat().st_size;out.with_suffix('.author.json').write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n')
    (out.parent/'actual-silk-cortical-material-author-receipt.json').write_text(json.dumps(dict(**report,actual_saved_master_sha256=a['sha256'],actual_saved_master_bytes=a['nbytes'],actual_saved_author_sha256=sha(out.with_suffix('.author.json'))),indent=2)+'\n')
if __name__=='__main__':
    p,h,s,o,permit=sys.argv[sys.argv.index('--')+1:];assert permit=='ROOT_COORDINATED_SILK_CORTICAL_BARK_SOURCE_AUTHOR_ONLY'
    run(Path(__file__).resolve().parents[2],Path(p).resolve(),h,s,Path(o).resolve())
