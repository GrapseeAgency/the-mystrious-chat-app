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
 front=next(sc for sc in bpy.data.scenes if sc.name.startswith('04'))
 lens=next(o for o in front.objects if o.name.startswith('Mirror'))
 caps=sorted([o for o in c.objects if o.type=='MESH' and 'Cup source' in o],key=lambda o:o.name)
 h=hashlib.sha256();bytype={}
 for ob in caps:
  h.update(ob.name.encode());verts=np.empty(len(ob.data.vertices)*3,dtype='<f4');ob.data.vertices.foreach_get('co',verts);h.update(verts.tobytes())
  faces=np.empty(len(ob.data.loops),dtype='<i4');ob.data.loops.foreach_get('vertex_index',faces);h.update(faces.tobytes())
  family=ob.name.split()[0];bytype[family]=bytype.get(family,0)+1
 assert len(caps)==176,bytype
 retained=dict(counts=bytype,library_XYZ_loops_SHA256=h.hexdigest(),Mirror_basis=[list(x) for x in lens.matrix_basis],Mirror_ortho_scale=lens.data.ortho_scale)
 other={}
 for ob in c.objects:
  if not (ob.name.startswith('Blade ') or ob.name.endswith('• casing and spur')):continue
  h=hashlib.sha256()
  for k in ob.data.shape_keys.key_blocks:
   v=np.empty(len(k.data)*3,dtype='<f4');k.data.foreach_get('co',v);h.update(k.name.encode());h.update(v.tobytes())
  other[ob.name]=h.hexdigest()
 assert len(other)==22,len(other)
 return dict(blade_and_winter_bud_cages=other,inherited=retained,cup_shape_keys=cups,poses={s.name:axes(s)for s in bpy.data.scenes if s.name.startswith(('01','04'))},packed={x.name:digest(x.packed_file.data)for x in bpy.data.images if x.packed_file})
old=digest(Path(bpy.data.filepath).read_bytes())
assert old=='3b5242b57f40bccc33481a0ace0a8bf016d6ad92dc4c1cdfb28e8954bbfc2a7f'
before=read()
bpy.ops.wm.open_mainfile(filepath=str(d/'Magnolia-Unfurl.blend'),load_ui=False,use_scripts=False)
after=read();assert before==after
links={}
for sc in bpy.data.scenes:
 if not sc.name.startswith(('01','04')):continue
 trunk=next(o for o in sc.objects if o.get('V67 ID')=='trunk')
 ref=sc.objects['Axil / '+sc.name[:2]+' / linked pre-contact stem']
 assert ref.data==trunk.data and ref.hide_render
 assert ref.hide_viewport and ref.display_type=='WIRE' and not ref.get('V67 ID')
 assert all(m.node_group==n.node_group for m,n in zip(ref.modifiers,trunk.modifiers) if m.type=='NODES')
 assert len(ref.modifiers)+1==len(trunk.modifiers)
 assert trunk.modifiers[-1].name=='Axil • bearing the weight'
 elements=[]
 for ob in sc.objects:
  if ob.get('support')=='trunk' and 'V67 ID' in ob:
   assert ob.modifiers[-1].node_group.nodes['Parent stem'].inputs['Object'].default_value==ref
   elements.append(ob['V67 ID'])
 assert len(elements)==10
 links[sc.name[:2]]=dict(unmodified_linked_stem=ref.name,mesh=ref.data.name,arms=sorted(elements))
 assert sc['Edition'].startswith('Unfurl')
 assert sc['Previous native SHA256']==old and sc['Git source']=='1d9a1bc35289f5f812ea303c86b7384e4dc4c934'
 assert all(k.is_valid for m in trunk.modifiers if m.type=='NODES' for k in m.node_group.links)
new=digest(Path(bpy.data.filepath).read_bytes())
proof=dict(input_SHA256=old,output_SHA256=new,matched=True,linked_stems=links,scope='Per-pose ordered axis ID, support, activation year and order, keyed names plus raw little-endian float32 XYZ for every tagged wood cage. Secondary hash covers the listed annual point carriers. Also verifies the 16 source flower sculpts, 176 individual cup/tepal/stamen parts, Mirror transform and scale, packed source images and rest-season bitfields of reproductive terminals. Not a comparison of surface shading, downstream modifiers or animation curves, which intentionally change.',unchanged=before)
(d/'continuity.json').write_text(json.dumps(proof,indent=2,ensure_ascii=False)+'\n')
print('Verified same source cages and packed maps',json.dumps(proof))





