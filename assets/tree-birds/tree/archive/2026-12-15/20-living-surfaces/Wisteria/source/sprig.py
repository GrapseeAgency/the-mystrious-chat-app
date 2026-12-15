"""Work on the verified Fuyume in memory. Always save a separate scene."""
from pathlib import Path
from mathutils import Matrix,Vector as V,Euler,Quaternion
import os,bpy,numpy as np,json,hashlib
D=bpy.data;s=bpy.context.scene
root=Path(__file__).resolve().parent
target=Path(os.environ.get('TARGET',root.parent/'Wisteria-Sprig.blend')).resolve()
assert not target.exists() and s.name.startswith('Fuyume')
assert hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest()=='7ce6864f5b43df63ab98b27af185ed943d72055659dfb7540cc933a0cf67aed8'
files=['sprig.py','down.py','edges.py','windlight.py']
for name in files[1:]:exec(compile((root/name).read_text(),str(root/name),'exec'),globals())
def coords(seq):
 a=np.empty(len(seq)*3,'f');seq.foreach_get('co',a);return a.reshape(-1,3).astype('d')
def write(seq,v):seq.foreach_set('co',np.ascontiguousarray(v,dtype='f').ravel())
plant=next(k for k in D.collections if k.name.startswith('01  /  Standard'))
stage=next(k for k in D.collections if k.name.startswith('02  /  Photography'))
g,ports=nap()
axils=sorted([o for o in plant.all_objects if 'Fuyume • leaf' in o],key=lambda v:v.name)
assert len(axils)==101
for o in axils:
 m=o.data
 assert len(m.vertices)==568 and len(m.shape_keys.key_blocks)==3 and m.users==1
 rake=float(o['Fuyume • rake'])
 form=int(o['Fuyume • form'])
 for k,key in enumerate(m.shape_keys.key_blocks):
    p=coords(key.data)*1000.;p[:,2]-=p[:,0]*rake
    q=adjust(p,form,k);q[:,2]+=q[:,0]*rake
    write(key.data,q*.001)
    if k==0:write(m.vertices,q*.001)
 m.update()
 leaf=D.objects[o['Fuyume • leaf']]
 starts=json.loads(o['Fuyume • starts'])
 young='Ibuki attachment intervals'in leaf
 depth=max([0]+[mod.render_levels for mod in leaf.modifiers if mod.type=='SUBSURF'and mod.show_render])
 density=[.178,.092,.038][depth]
 reach=1.017 if young else 1.21
 coat(leaf,g,ports,starts,22. if young else 54.,reach,density)
 print('USAGE',leaf.name,depth,starts,flush=True)
print('AXILS',len(axils),flush=True)
for idx in [0,1,2,3,4,5,6,7,8,9]:
 m=axils[0].data.materials[idx];tree=m.node_tree;P=tree.nodes['Principled BSDF']
 if idx==8:
  # A worn winter margin. A pure band reads as a cut flat tip.
  mix=next(n for n in tree.nodes if n.label=='Live phase')
  mix.inputs[1].default_value=(.133,.052,.032,1.)
  mix.inputs[2].default_value=(.181,.100,.039,1.)
 if idx in (5,8,9):
  tr=tree.nodes.new('ShaderNodeBsdfTranslucent');tr.location=(890,-500)
  tr.label='Light entering a thin scale'
  tree.links.new(P.inputs['Base Color'].links[0].from_socket,tr.inputs['Color'])
  mix=tree.nodes.new('ShaderNodeMixShader');mix.location=(1210,240);mix.inputs[0].default_value=.18 if idx==8 else .093
  tree.links.new(P.outputs[0],mix.inputs[1]);tree.links.new(tr.outputs[0],mix.inputs[2])
  out=tree.nodes['Material Output'];out.location=(1510,307)
  tree.links.new(mix.outputs[0],out.inputs['Surface'])
  P.inputs['Sheen Weight'].default_value=.19 if idx==8 else .118
 if idx==4:
  mix=next(n for n in tree.nodes if n.label=='Live phase')
  mix.inputs[1].default_value=(.083,.046,.023,1.)
  mix.inputs[2].default_value=(.144,.061,.029,1.)
leaf1=D.objects['Leaf • young lateral 01.03'];leaf2=D.objects['Unfurling pinna • 13.02']
eye(74,'Down before summer',leaf1,[(181,205)],188,.0268,0,1.)
eye(75,'A returning leaflet',leaf2,[(678,731),(1036,1089)],691,.021,0,-1.)
s.name='Sprig • Japanese wisteria'
s['Source commit']='e5c20760e6708b2ffa4e16416862b55e3a6df735'
s['Source Git blob']='d0cbc49eb426dee9e340335565a6058455c0ff9c'
s['Seed scene']='19-seasonal-transitions/Wisteria/Wisteria-Fuyume.blend'
s['Sprig']='101 same buds, 101 same emerging leaves. Select the leaflet to see the native Sprig modifier. No auto-run needed.'
D.texts.new('00 · Sprig | down in spring').write("""Sprig | Wisteria floribunda
Open in Blender 4.3.2. The 1,092-frame Fuyume calendar, six main arms,
buds, flower chains, litter and original cameras have not been replaced.
Reworked at the leaf-cane seam: lower asymmetric leaf scar, folded tapered
scales, and a light coat of short down on the returning leaves. The down
follows the actual unfolding vertices. It recedes at each leaf's own pace.
Camera 70 at 151 and 179, 71 at 185, 74 on the blade from 181 to 205.
Camera 72 at 582, 620 and 672. 73 at 681, then 75 at 691 and 1050.
For the full vine use 20. Portrait lens 21 omits the presentation ground.
The down is on for render, off in the viewport to keep editing responsive.
To inspect it interactively enable the Sprig modifier and any preceding
render subdivision for the selected leaf. No scripts or drivers required.
""")
for name in files:D.texts.new('Sprig • '+name).write((root/name).read_text())
s.frame_set(726);s.render.filepath='//renders/Sprig-'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
print('Saved',target.stat().st_size,flush=True)
