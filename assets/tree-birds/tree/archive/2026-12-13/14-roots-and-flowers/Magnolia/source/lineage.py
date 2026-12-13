"""Compare superseding and input cages in two read-only opens. No sampling of evaluated modifiers."""
import bpy,sys,numpy as np,json,hashlib
from pathlib import Path
d=Path(sys.argv[sys.argv.index('--')+1]).resolve()
def digest(q):return hashlib.sha256(q).hexdigest()
def axes(scene):
 trees=sorted([a for a in scene.objects if 'V67 ID' in a],key=lambda a:a['V67 ID'])
 assert len(trees)==1016
 h=hashlib.sha256();n=0;verts=0
 for o in trees:
  h.update(json.dumps([o['V67 ID'],o['support'],o['first sampled age'],o['branch order']],ensure_ascii=False).encode('utf8'))
  for k in o.data.shape_keys.key_blocks:
   h.update(k.name.encode('UTF-8'));coords=np.empty(len(k.data)*3,dtype='<f4')
   k.data.foreach_get('co',coords);h.update(coords.tobytes());n+=1;verts+=len(k.data)
 aux=hashlib.sha256();used=[];roles=hashlib.sha256()
 for ob in sorted(scene.objects,key=lambda a:a.name):
  if ob.name.endswith(('Spur wood','Feather shoots','Nursery flush','Young tips','Spur casings','Bud • winter casing','Leaf • living calendar','Soft terminal leaves','Flower • before leaves','Side flowers','Early cups','Fruit set')):
   used.append(ob.name);aux.update(ob.name.encode('utf8'))
   if 'rest seasons' in ob.data.attributes:
    v=ob.data.attributes['rest seasons'].data;rr=np.empty(len(v),dtype='<f4');v.foreach_get('value',rr);roles.update(ob.name.encode());roles.update(rr.tobytes())
   for k in ob.data.shape_keys.key_blocks:
    coords=np.empty(len(k.data)*3,dtype='<f4');k.data.foreach_get('co',coords);aux.update(coords.tobytes())
 return dict(named_axes=len(trees),annual_controls=n,vertex_positions=verts,tagged_wood_SHA256=h.hexdigest(),carrier_names=used,carrier_positions_SHA256=aux.hexdigest(),bud_history_SHA256=roles.hexdigest())
def read():
 c=next(s for s in bpy.data.scenes if s.name.startswith("03"))
 cups={}
 for ob in c.objects:
  if not ob.name.endswith("• nine tepals"):continue
  h=hashlib.sha256();n=0
  for k in ob.data.shape_keys.key_blocks:
   v=np.empty(len(k.data)*3,dtype='<f4');k.data.foreach_get('co',v);h.update(k.name.encode());h.update(v.tobytes());n+=1
  cups[ob.name]=[n,len(ob.data.vertices),h.hexdigest()]
 assert len(cups)==16
 return dict(cup_shape_keys=cups,poses={s.name:axes(s)for s in bpy.data.scenes if s.name.startswith(('01','04'))},packed={x.name:digest(x.packed_file.data)for x in bpy.data.images if x.packed_file})
old=digest(Path(bpy.data.filepath).read_bytes())
assert old=='72f2610fcd22ac4b02f0369742e9d9a357e56aff7ba8809e74693c8ff2c5e36c'
before=read()
bpy.ops.wm.open_mainfile(filepath=str(d/'Magnolia-Anthesis.blend'),load_ui=False,use_scripts=False)
after=read();assert before==after
new=digest(Path(bpy.data.filepath).read_bytes())
proof=dict(input_SHA256=old,output_SHA256=new,matched=True,scope='Per-pose ordered axis ID, support, activation year and order, keyed names plus raw little-endian float32 XYZ for every tagged wood cage. Secondary hash covers the listed annual point carriers. Also verifies the 16 source flower sculpts, packed source images and rest-season bitfields of reproductive terminals. Not a comparison of surface shading, downstream modifiers or animation curves, which intentionally change.',unchanged=before)
(d/'continuity.json').write_text(json.dumps(proof,indent=2,ensure_ascii=False)+'\n')
print('Verified same source cages and packed maps',json.dumps(proof))



