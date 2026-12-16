"""Keep the new fork shoulder in the bark of the actual neighbouring child."""
from pathlib import Path
import json,hashlib,sys
sys.dont_write_bytecode=True
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H))
from first_green_utils import *
from seats import NS,Nodes
SOURCE='215b825984bc1abea0baa277bec02ced2b36402937e28291eb142be4aaed50d1'
ROOT='5bdba8fc3197092f59273e8e269d6e1e3b09ff46facdb823aab3d30f5dd2828a'

def scan(nt,seen):
    if not nt or nt in seen:return []
    seen.add(nt);return list(nt.nodes)+[q for n in nt.nodes if n.type=='GROUP' for q in scan(n.node_tree,seen)]
def data_attrs(mat):
    return sorted({n.attribute_name for n in scan(mat.node_tree,set()) if n.type=='ATTRIBUTE'and n.attribute_type=='GEOMETRY'and n.attribute_name})
def find_render_sources(scene,children):
    schedules=(1,365,760,1260,1801,2972,3004)
    models={o:dict(mats=set(),att={},window={}) for o in children}
    for f in schedules:
        scene.frame_set(f);g=bpy.context.evaluated_depsgraph_get()
        for o in children:
            m=o.evaluated_get(g).data
            base=models[o];base['mats'].update(x for x in m.materials if x)
            base['att'].update({x.name:x.data_type for x in m.attributes})
            used=sorted({m.materials[x.material_index].name for x in m.polygons if x.material_index<len(m.materials)and m.materials[x.material_index]})
            base['window'][f]=used
            print('SAME FORK BARK SOURCE',f,o.name,used,flush=True)
    # Capture additional source slots referenced by the original editable nodes,
    # even if a day's cover is not present in this sparse native readback.
    for o,base in models.items():
        base['mats'].update(m for m in o.data.materials if m)
        for md in o.modifiers:
            if md.type!='NODES':continue
            for nd in scan(md.node_group,set()):
                if nd.bl_idname=='GeometryNodeSetMaterial'and nd.inputs['Material'].default_value:
                    base['mats'].add(nd.inputs['Material'].default_value)
    return models
def wrap(shoulder,child,baseline):
    g,x,y=group(NS+'Native cortex at '+child.name.split()[-1][:7],[('The identical shoulder','Geometry')],[('The original living bark','Geometry')],-1850,2250)
    g.is_modifier=True;K=Nodes(g);K.point()
    b=x.outputs[0];B=K.info(child,'RELATIVE','Actual evaluated bark on this branch')['Geometry']
    # Compare every shoulder to its own distal seat, which meets the child bark
    # native surface. A fixed spoke preserves a coherent material over the saddle.
    point=K.sample(b,148,K.p,'FLOAT_VECTOR','A real point in the same distal shoulder ring')
    nearest=K.node('GeometryNodeSampleNearest','Nearest native child bark face');nearest.domain='FACE'
    K.put(nearest,'Geometry',B);K.put(nearest,'Sample Position',point)
    ix=nearest.outputs['Index']
    materials=sorted(baseline['mats'],key=lambda v:v.name)
    assert len(materials)>0
    marked={'bark_birth','bark_light','grey_branch','outer_grain'}
    for mat in materials:
        src=K.node('GeometryNodeMaterialSelection','Actual child face uses '+mat.name)
        K.put(src,'Material',mat)
        use=K.sample(B,ix,src.outputs['Selection'],'BOOLEAN','Read that material on the native facing cortex')
        node=K.node('GeometryNodeSetMaterial','Match the existing branch: '+mat.name)
        K.put(node,'Geometry',b);K.put(node,'Selection',use);K.put(node,'Material',mat)
        b=node.outputs['Geometry']
        marked.update(data_attrs(mat))
    pp=K.node('GeometryNodeSampleNearest','Nearest cortex point');pp.domain='POINT'
    K.put(pp,'Geometry',B);K.put(pp,'Sample Position',point)
    copied=[]
    for attr,kind in sorted(baseline['att'].items()):
        if attr not in marked or kind not in ('FLOAT','FLOAT_VECTOR','FLOAT_COLOR','BOOLEAN','INT'):continue
        field=K.att(attr,kind)
        if kind in ('FLOAT','FLOAT_VECTOR','FLOAT_COLOR'):
            n=K.node('GeometryNodeSampleNearestSurface','Carry the same interpolated cortex field '+attr)
            n.data_type=kind
            K.put(n,'Mesh',B);K.put(n,'Sample Position',K.p)
            active=next(q for q in n.inputs if q.name=='Value' and q.enabled and not q.is_unavailable)
            g.links.new(field,active)
            value=next(q for q in n.outputs if q.name=='Value' and q.enabled and not q.is_unavailable)
        else:
            value=K.sample(B,pp.outputs['Index'],field,kind,'Carry the same native shading attribute')
        b=K.st(b,attr,value,kind);copied.append((attr,kind))
    K.put(y,0,b)
    md=shoulder.modifiers.new(NS+'Follow the living cortex','NODES');md.node_group=g
    shoulder.color=child.color
    return dict(shoulder=shoulder.name,child=child.name,mats=[m.name for m in materials],attributes=copied,source_by_date=baseline['window'])
def main():
    source=Path(D.filepath);output=Path(sys.argv[-1]).resolve()
    assert hashlib.sha256(source.read_bytes()).hexdigest()==SOURCE and not output.exists()
    bpy.context.preferences.filepaths.save_version=0;bpy.context.preferences.edit.use_global_undo=False
    L=json.loads(D.texts[NS+'Native ledger'].as_string())
    assert L['parent_sha256']==ROOT
    S=D.scenes['Maple | Between the Lobes']
    W=bpy.context.window;W.scene=S
    data=[(D.objects[x['established']['name']],D.objects[x['established']['child']])for x in L['forks']]
    ref=find_render_sources(S,[c for a,c in data])
    for ss,child in data:print('SAME FORK MATERIAL MATCH',ss.name,child.name,flush=True)
    r=[wrap(ss,child,ref[child])for ss,child in data]
    ledger=dict(rounded_checkpoint_sha256=SOURCE,parent_sha256=ROOT,changes=r,origin_surface_unchanged=True,
                method='Only two established shoulder material modifiers. The source faces are sampled directly when the tree changes in native Blender.')
    D.texts.new(NS+'Matched native bark ledger').from_string(json.dumps(ledger,ensure_ascii=False,separators=(',',':')))
    D.texts.new(NS+'inherit_bark.py').from_string(Path(__file__).read_text())
    S.frame_set(1)
    assert len(D.scenes)==3 and S.camera.name==L['original_cameras'][1]
    bpy.ops.wm.save_as_mainfile(filepath=str(output),compress=True)
    print('SAME FORK RESURFACED',output.stat().st_size,flush=True)
main()
