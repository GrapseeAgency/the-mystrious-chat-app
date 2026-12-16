"""Install the reversible Opening Canopy study in either Living Forks editable."""
import bpy,sys,json,math,hashlib
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from geometry import Nodes,attribute,schema
from lamina import analyse,group_for,skin_copy,PREFIX
from scene_clock import phase_clock
D=bpy.data;S=bpy.context.scene
args=sys.argv[sys.argv.index('--')+1:]
out,report=map(lambda p:Path(p).resolve(),args[:2])
base=Path(D.filepath).resolve()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
hash0=sha(base)
parent='9375e793e63374d1f21918620391f65692b41cc9'
assert hash0 in ('51cf18cf318dfc1d65611d4310dcd12afa5223a645c6974a193948e4bbf8a3f4',
                 'a40c36965df0470480a059b574bd3cdad04269c3f4da1618dfb2bbea216deac5')
assert S['revision']=='Living Forks'
windows=json.loads(S['annual_windows'])
# Each exposure window starts before known visible blades, and gives the new
# margins time to reach the existing expanded shape before the summer crown.
# The first imported pose is already wearing leaves; it is not a germination.
schedule=[(a+23,a+66) for a,n in windows[1:13]]+[(1385,1442),(1626,1683)]
phase=phase_clock(schedule)
C=D.collections['D | Serrate blades with petiole']
control=[]
for j,o in enumerate(sorted(C.objects,key=lambda t:t.name)):
    if o.type!='MESH' or 'blade_tip' not in o or 'petiole_first' not in o:continue
    angle,material,info=analyse(o)
    mesh=o.data
    descriptor=f'Opening Canopy | {o.name}'
    attribute(mesh,PREFIX+'angle',angle)
    attribute(mesh,PREFIX+'lamina',material)
    # All materials on active leaf tissue can inherit the warm new-growth skin.
    # Geometry mask restricts that inheritance, keeping original stalk surfaces.
    ids=sorted({p.material_index for p in mesh.polygons if any(material[k]>.3 for k in p.vertices)})
    pairs=[(mesh.materials[k],skin_copy(mesh.materials[k]))for k in ids]
    lag=.045*math.sin(1.413*j+.3)+.024*math.sin(.692*j+.65)
    amplitude=.88+.12*(.5+.5*math.cos(1.711*j+.7))
    G,k=group_for(o,phase,pairs,lag,amplitude,.33,.90,info)
    control.append(dict(name=o.name,group=G.name,amplitude=amplitude,phase=[.33+lag,.90+lag],
                        material_pairs=[[x.name,y.name]for x,y in pairs],**info))
assert len(control)==22,len(control)
S['opening_canopy_base']=parent
S['opening_canopy_windows']=json.dumps(schedule,separators=(',',':'))
S['opening_canopy_templates']=len(control)
S['opening_canopy_scope']='Native spring deformation only on the established serrate leaf templates. Original branch connections, leaf seats, original tissue and flower/leaf schedules remain intact.'
S['revision']='Opening Canopy'
# Set the editable file on the familiar studio/profile state without changing its camera.
S.frame_set(min(max(1,S.frame_current),S.frame_end));bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
out.parent.mkdir(parents=True,exist_ok=True)
assert out!=base and not bpy.data.libraries
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
report.parent.mkdir(parents=True,exist_ok=True)
report.write_text(json.dumps(dict(parent=parent,source=base.name,source_sha256=hash0,
    output=out.name,raw_sha256=sha(out),body=bpy.app.version_string,schedule=schedule,
    templates=control),indent=2,ensure_ascii=False))
print('SAVED',out.name,out.stat().st_size,hash0,report.name,flush=True)
