"""Small corrective pass on the authored study, not a new tree."""
from pathlib import Path
import sys,bpy,math,numpy as np,hashlib,json
from mathutils import Vector as V
s=bpy.context.scene;D=bpy.data;C=D.collections;out=Path(sys.argv[-1])
assert not out.exists() and s['parent_maple_sha256']=='6b3f80b7f1b06eca99bfccd29a533e25011de7c047e3894710fd74be42405eac'
assert s['wing_flight_count']==90 and not any(ob.name.startswith('L · Under the raceme')for ob in s.objects)
bpy.context.preferences.filepaths.save_version=0;bpy.context.preferences.edit.use_global_undo=False
s.frame_set(1)
o=D.objects['Kaede | fine paired mounts']
mask=o.data.attributes
for name,n in [('rest_facing',3),('chord_m',1)]:
    k='vector'if n==3 else 'value'
    B=np.empty(len(o.data.vertices)*n,'f');mask[name].data.foreach_get(k,B)
    mask.new('before_spacing_'+name,'FLOAT_VECTOR' if n==3 else 'FLOAT','POINT')
    mask['before_spacing_'+name].data.foreach_set(k,B)
    if name=='rest_facing':
        B=B.reshape(-1,3)
        for i in (132,133):B[i,2]+=1.055;B[i,0]+=.512 if mask['variant'].data[i].value==11 else .197
        for i in (136,137):B[i,2]-=.472
    else:
        for i in (132,133):B[i]*=.81
        for i in (136,137):B[i]*=.90
    mask[name].data.foreach_set(k,B.ravel())
o.data.update()
ledger=json.loads(D.texts['Keys | bloom and release ledger'].as_string())
site=D.objects['Fruit site 07']
for letter,az,el in [('L',-75,-52),('M',-60,-65),('N',-75,-30),('O',-30,-65),('P',150,30)]:
    x=math.radians(az);y=math.radians(el)
    front=V((-math.cos(x)*math.cos(y),-math.sin(x)*math.cos(y),math.sin(y)))
    c=D.cameras.new(letter+' · Under the raceme | 07')
    c.lens=92;c.clip_start=.001;c.clip_end=40.
    dist=.217
    c.dof.use_dof=True;c.dof.focus_distance=dist;c.dof.aperture_fstop=53.;c.dof.aperture_blades=9
    origin=V((.004,-.014,-.026))
    cam=D.objects.new(c.name,c);C['18 | Under the leaves · bloom and flight'].objects.link(cam)
    cam.parent=site;cam.location=origin+front*dist;cam.rotation_mode='QUATERNION';cam.rotation_quaternion=(-front).to_track_quat('-Z','Y')
    cam['site']=7;cam['focus_distance_m']=dist;cam['framing']='Under the flower stem at site 07'
    ledger['views'][letter]=7
text=D.texts['Keys | bloom and release ledger'];text.clear();text.write(json.dumps(ledger,separators=(',',':')))
D.texts.new('Source · between_the_leaves.py').from_string(Path(__file__).read_text())
D.texts['Open first · Keys in the wind'].write("""\nL through P track the same seventh indexed cluster from different directions.
The two surrounding leaf pairs have room to clear it. Their prior inclination,
heading and size are retained as before_spacing attributes.
""")
print('SITES',len(ledger['sites']),'FLOWERS',s['bloom_count'])
s.frame_set(1);bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
print(out.name,out.stat().st_size)

