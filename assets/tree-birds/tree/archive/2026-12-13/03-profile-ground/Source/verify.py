"""Read-only, reproducible check: scene geometry, collar projection, alpha coverage."""
import bpy,bmesh,json,hashlib
from pathlib import Path
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
src=Path(bpy.data.filepath).resolve()
s=bpy.context.scene;folder=src.parent
assert s.name.startswith('Verge') and len(bpy.data.scenes)==1 and len(bpy.data.libraries)==0
assert len([i for i in bpy.data.images if i.filepath])==0
meshes=[o for o in s.objects if o.type=='MESH']
assert len(meshes)==14 and all(o.data.color_attributes.get('Pigment') for o in meshes)
body=next(o for o in meshes if 'closed bank' in o.name)
bm=bmesh.new();bm.from_mesh(body.data)
assert all(e.is_manifold for e in bm.edges)
volume=bm.calc_volume();bm.free()
assert volume>0
report={'file':src.name,'SHA256':hashlib.sha256(src.read_bytes()).hexdigest(),'version':bpy.app.version_string,'mesh layers':len(meshes),'material count':len(bpy.data.materials),'grass blades':s['Grass blades'],'camera count':len([o for o in s.objects if o.type=='CAMERA']),'linked libraries':len(bpy.data.libraries),'closed bank volume in cubic metres':volume,'geometry':{o.name:{'points':len(o.data.vertices),'faces':len(o.data.polygons)} for o in meshes},'profiles':{}}
assert sum(len(o.data.vertices) for o in meshes)>550000
for c in s.objects:
    if c.type!='CAMERA' or 'Profile' not in c.name:continue
    x,y=c['Frame W'],c['Frame H'];s.render.resolution_x=x;s.render.resolution_y=y
    v=world_to_camera_view(s,c,Vector((0,0,0)))
    assert abs(v[0]-.866)<1.e-5
    path=folder/'Profiles'/f'{x}x{y}.png';im=bpy.data.images.load(str(path))
    assert list(im.size)==[x*2,y*2]
    rgba=np.empty(im.size[0]*im.size[1]*4,'f');im.pixels.foreach_get(rgba)
    alpha=rgba.reshape((y*2,x*2,4))[:,:,3]
    assert alpha[:40,:].min()>.98 and alpha[int(y*2*.18):,:].max()==0.
    solid=np.where(alpha>.5)[0]
    report['profiles'][f'{x}x{y}']={'pixel dimensions':list(im.size),'collar x from left':round(v[0]*x,2),'collar y from top':round((1-v[1])*y,2),'highest grass from bottom at alpha >50%':round((solid.max()+1)*.5,1),'minimum bottom alpha':float(alpha[:40,:].min())}
    bpy.data.images.remove(im)
print(json.dumps(report,indent=2))
(folder/'verification.json').write_text(json.dumps(report,indent=2)+'\n')
