"""Portrait-only foreground coverage on already shed leaves, not a change to the standing tree."""
import bpy,sys,hashlib,json
from pathlib import Path
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here if (here/'geometry.py').is_file() else here.parent/'stage'/'Source'))
from geometry import Nodes
p=sys.argv.index('--')
out,receipt,original_receipt=map(lambda x:Path(x).resolve(),sys.argv[p+1:p+4])
base=Path(bpy.data.filepath).resolve();H=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
D=bpy.data;S=bpy.context.scene;before=H(base)
assert S['revision']=='What winter keeps' and before=='d3e1fb33eea473998325b53b77f9fd5ee40e5bd368eadcd66a2868e547b23814'
assert S.camera.name=='Profile | 390 × 844' and not D.libraries and out!=base
base_cfg=json.loads(original_receipt.read_text());assert base_cfg['source_sha256']=='1cf53aa7ac6f9b97c144e027eeab72f3a815aa55c2d81069fbf9e28a7873ea11'
done=[]
for m in sorted(D.materials,key=lambda m:m.name):
 if not m.name.startswith('Rested paper | ') or not m.node_tree:continue
 g=m.node_tree;Q=Nodes(g)
 o=next(n for n in g.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output)
 s=o.inputs['Surface'];assert len(s.links)==1
 sign=s.links[0].from_socket
 c=Q.add('ShaderNodeTexCoord','The original portrait floor begins at the lower paper edge',-1100,-1900)
 f=Q.add('ShaderNodeSeparateXYZ','Normalized screen height',-875,-1900);Q.feed(c.outputs['Window'],f.inputs[0])
 shade=Q.map(f.outputs['Y'],.081,.108,0.,1.,'Give the original paper edge precedence',-660,-1900)
 age=Q.add('ShaderNodeAttribute','Apply the foreground occlusion as the litter settles into the cold',-1115,-2165)
 age.attribute_type='INSTANCER';age.attribute_name='winter_keeps_age'
 phase=Q.map(age.outputs['Fac'],.02,.23,0.,1.,'No matte at the exact original handoff',-870,-2170)
 camera=Q.add('ShaderNodeLightPath','The existing profile separates the visible ground from the text',-645,-2180)
 factor=Q.math('MULTIPLY',Q.math('MULTIPLY',shade,phase,'Far side of the original paper blend',-420,-1900),
    camera.outputs['Is Camera Ray'],'Keep soil, shadow and viewpoint unchanged',-220,-1900)
 clear=Q.add('ShaderNodeBsdfTransparent','The floor behind the paper is still present',-200,-2150)
 mix=Q.add('ShaderNodeMixShader','Portrait foreground coverage for old litter only',160,-1900)
 Q.feed(factor,mix.inputs[0]);Q.feed(sign,mix.inputs[1]);Q.feed(clear.outputs[0],mix.inputs[2]);Q.feed(mix.outputs[0],s)
 done.append(m.name)
assert len(done)==27,len(done)
S['winter_keeps_portrait_read']='Only winter litter seen above the existing native paper/grass blend is occluded for the portrait, with a soft cutoff. Its 3D origin and shadow are retained.'
S['winter_keeps_portrait_after_handoff_input']=before
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
base_cfg['portrait_layer']=dict(previous_authored_sha256=before,only_materials=done,
       normalized_y=[.081,.108],maturity_factor=[.02,.23],
       scope='Occlude the back of the floor behind the existing paper edge in the portrait. No original material, viewpoint, UI layout, leaf site, plant mesh, movement, age, or soil change.')
receipt.write_text(json.dumps(base_cfg,indent=2,ensure_ascii=False))
print('SAVED PROFILE MATTE',out.name,out.stat().st_size,len(done),flush=True)
