"""Grain | Follow the 68 existing fruits past flowering.
Use Blender 4.3.2 with the untouched Sprig project already open.
The file to be written must not already exist. No handlers or external data.
"""
from pathlib import Path
from mathutils import Matrix,Vector as V,Euler,Quaternion
import os,bpy,numpy as np,json,hashlib,math
D=bpy.data;s=bpy.context.scene
root=Path(__file__).resolve().parent
target=Path(os.environ.get('TARGET',root.parent/'Wisteria-Grain.blend')).resolve()
assert not target.exists() and s.name.startswith('Sprig')
assert hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest()=='1fc7e786c227a331513cebf288b21084a0d68cf1d11430199b587a8e61d025c7'
files=['grain.py','valves.py','folds.py','cork.py','fibre.py','kernel.py','litter.py','matrix.py','optics.py','foliage.py']
for name in files[1:]:exec(compile((root/name).read_text(),str(root/name),'exec'),globals())
plant=next(k for k in D.collections if k.name.startswith('01  /  Standard'))
stage=next(k for k in D.collections if k.name.startswith('02  /  Photography'))
cluster=next(k for k in plant.children if k.name.startswith('06  /'))
pods=sorted([o for o in cluster.all_objects if o.type=='MESH'],key=lambda a:a.name)
assert len(pods)==68
hero=pods[66]
assert hero.name=='A · arm5.side2__n4__pod__9'
phone=next(o for o in stage.all_objects if o.type=='CAMERA'and o.name.startswith('21 ·'))
cam=phone.matrix_world.inverted();clip=phone.data.ortho_scale*.5*752/1483
def group(name):
    c=D.collections.new(name);s.collection.children.link(c)
    return c
cloud=group('03  /  Grain · dispersed seeds')
ground=group('04  /  Grain · spent valves')
hidden=group('05  /  Grain · folding tables')
hidden.hide_render=hidden.hide_viewport=True
for i in ('Kioku','Fuyume'):
    cork(D.materials[i+' • sap through silvered grain'],i=='Fuyume')
for prefix in ('06 · ','06B · ','10 · ','11 · ','12 · '):
    m=next(m for m in D.materials if m.name.startswith(prefix))
    if prefix.startswith('06') or {'Lamina','silk_age'} <= {getattr(n,'attribute_name','') for n in m.node_tree.nodes}:
        living_skin(m,prefix.startswith('06'))
        print('Grain · pigment',m.name,flush=True)
mat=palette();register(vertex_matrix(pods[0].data))
tables={v:blank(hidden,v,3,mat) for v in (2,3,4)}
seeds=[seedmodel(i,mat) for i in range(3)]
g,ports=make_valves(pods[0].data.materials[1],mat[3])
husks=[];leader=None
for ix,o in enumerate(pods):
    raceme=D.objects[o.name.replace('__pod__','__raceme__')]
    assert o.parent==raceme.parent and (o.location-raceme.location).length<1e-6
    assert not o.constraints and all(m.type=='SUBSURF'for m in o.modifiers)
    for m in o.modifiers:m.show_render=False;m.show_viewport=False
    current=vertex_matrix(o.data)
    origin,M,L,offset,width=measure(current)
    assert np.abs(arc-offset).max()<1.e-6 and np.abs(radius-width).max()<1.e-6
    k=o.animation_data.action.fcurves.find('scale',index=0).keyframe_points
    assert len(k) in (5,6) and all(k[i].co.y==1.0 for i in (2,3))
    drop=int(k[3].co.x); assert 917<drop<1000
    birth=k[0].co.x
    own=random.Random(1007+ix)
    v=own.randrange(2,5)
    split=drop-own.choice([18,20,23,25,26])
    speed=own.uniform(.87,1.17)
    if o==hero:split=943;speed=1.;v=3
    dry=min(split-42,own.uniform(848.,875.))
    budding=birth+own.uniform(23.,38.)
    o['Grain · floral axis']=raceme.name
    o['Grain · variation id']=v
    o['Grain · open']=split
    o['Grain · speed']=speed
    o['Grain · transfer']=drop
    o['Grain · ripe']=dry
    # Native modifier settings, never baked poses in the edited source tree.
    values={'Form':tables[v],'At stalk':tuple(origin),'Direction':tuple(Matrix(M).to_euler()),'Size':tuple(L),
        'Fill':float(budding),'Dry':float(dry),'Split':float(split),'Speed':float(speed),'Transfer':float(drop),
        'Pile':float(own.uniform(.263,.413))}
    fill(o,g,ports,values)
    husks.append(catcher(o,ix,ground,ports,drop))
    for j,t in enumerate(form(3)):
        centre=origin+M@(L*baseline(t,v))
        tangent=Matrix(M@np.stack(axes(t,v),axis=1))
        # Adopt the old three bulges instead of adding a fourth fruit or
        # distributing seeds evenly over the narrow beak.
        radii=(own.uniform(.005995,.00632),own.uniform(.00162,.00190),own.uniform(.00596,.00643)*L[2])
        cast=split+round((5.65-j*.985)/speed)
        visible=math.ceil(budding+46)
        assert visible<cast-16 and cast+7<drop
        a=make_flight(o,ix,j,cast,cam,tangent,seeds[j],cloud,visible,clip,centre,radii)
        if o==hero and j==2:leader=a
print('PODS',len(pods),len(husks),len(cloud.objects),flush=True)
# A single date with 68 rolled shells. The actual evaluated mesh, including
# every hair, determines each ground contact. No proxy plane-sized shadow.
s.frame_set(1024)
dep=bpy.context.evaluated_depsgraph_get()
contacts=[vertex_matrix(o.evaluated_get(dep).data)for o in husks]
print('PHYSICAL',min(map(len,contacts)),max(map(len,contacts)),flush=True)
assert min(map(len,contacts))>3400
for ix,(c,points) in enumerate(zip(husks,contacts)):
    land_shell(c,ix,cam,clip,points)
cameras(leader)
s.name='Grain • Japanese wisteria'
s['Source commit']='2ee86c83eb8f878611e3d20d4d5750b1cd033a8c'
s['Source Git blob']='6216aeccff153ba258ad88fc752755d0819ee1a9'
s['Seed scene']='20-living-surfaces/Wisteria/Wisteria-Sprig.blend'
s['Grain']='68 original fruits. Two rolling valves and three smooth seeds following the three existing swells in each shell. Camera 76 frames one fruit; 78 follows its last seed along the axis.'
D.texts.new('00 · Grain | After the flowers').write("""Grain | Japanese wisteria
Blender 4.3.2. No add-ons, driver scripts or external libraries required.
The original six arms and 1,092-frame calendar, all 179 sprays, 68 fruit
cages and the 101 winter nodes remain. The cane's soft green surface and
flecks of cork take their cue from its original tissue-age field.
Leaf colour breaks at margins and into small islands, on each original
leaf's clock. Petal rims soften as the tissue on the standard ages.

Cameras: 70 around 119, 151 and 179 for the first leaf scar and its
spring return. 72 around 620 for mature wood. 64 at 706 for the flowers.
76 from 770 to 967 for the same fruit. 80 from 800 to 965 for the broad
side. 77 at frames 940–955 for the split and release. 78 around 947–973
for a single seed, 79 after 974 to inspect it on the studio sweep.

Select a fruit in collection 06 under the live plant and inspect its
Grain modifier. The three tucked-away tables in 05 at scene root store
fold coordinates, lining and funicles. There is one animation per seed in
03. Its own fruit carries it until the frame of cast. Collection 04 holds
the same dry shells after separation. Edit a transfer date together with
its matching object's first visible frame and flight. The keyed travel is
art-directed, not a dynamics solution. Older notes refer to earlier saves.
""")
for name in files:D.texts.new('Grain • '+name).write((root/name).read_text())
s.frame_set(726);s.render.filepath='//renders/Grain-'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
print('Saved',target.stat().st_size,flush=True)
