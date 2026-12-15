"""Compare inherited identities, basis geometry, parent IDs and corresponding placement.
Example: blender -b -t 2 --disable-autoexec Maple-After-the-Rain.blend --python-exit-code 2 -P source/identity.py -- ../previous/Maple-Paired-Buds.blend checks"""
import bpy,sys,hashlib,json
import numpy as np
from pathlib import Path
prior,folder=map(lambda x:Path(x).resolve(),sys.argv[sys.argv.index('--')+1:])
new_file=Path(bpy.data.filepath).resolve()
assert bpy.context.scene.get('bl_templates')==38
assert hashlib.sha256(prior.read_bytes()).hexdigest()==next(s for s in bpy.data.scenes if s.get('origin_parent_sha256'))['origin_parent_sha256']
def read(frame):
    s=bpy.context.scene
    # Objects hidden in early frames may cache the world transform from the
    # last evaluated visible pose. Standardise that history on both files.
    s.frame_set(2720);s.frame_set(frame)
    header=dict(tree_root_id=s['tree_root_id'],source_day=s['source_day'])
    summary={}
    for label in ['Source woody axes','Editable leaf organs','Recorded compact buds','Permanent leaf scars','05 | Annual extensions · four flushes','06 | Leaf stations · select by point','07 | Inherited leaf palette · hidden in scene','10 | Bole and pendant bough','12 | Garden · the moss under the collar','13 | Scaffold · silver bark and sheltered forks','14 | Clearing · moss, sedge and distance','15 | Nursery · ten springs before the clearing','16 | Leaf load, buds and close study','17 | Laterals in the light','18 | Under the leaves · bloom and flight','19 | Rootward · open garden','21 | In the litter · nineteen folded fans','22 | First green · extension and return','23 | First green · Outer leaves of the bud','23 | First green · Lower leaves of the bud','24 | Side Veins · shared stencils','26 | Opposite · where the twig thickens','27 | Opposite · scale and node masters','29 | After the Rain · wood from last year’s buds','30 | After the Rain · source scales and scars','32 | Under Silver Wood · the next branch order','33 | Under Silver Wood · native tissue forms','35 | Between the Lobes · tissue stencil']:
        a=sorted([o for o in bpy.data.collections[label].objects if o.type=='MESH' ],key=lambda o:o.name);h=hashlib.sha256();positions=hashlib.sha256()
        for o in a:
            h.update(json.dumps([o.name,o.get('source_organ_id'),o.get('source_parent_id')],ensure_ascii=False).encode())
            positions.update(np.array(o.matrix_world,dtype='<f4').tobytes())
            v=np.empty(len(o.data.vertices)*3,'<f4');o.data.vertices.foreach_get('co',v);h.update(v.tobytes())
            idx=np.empty(len(o.data.loops),'<i4')
            if len(idx):o.data.loops.foreach_get('vertex_index',idx);h.update(idx.tobytes())
        summary[label]=dict(count=len(a),sha256=h.hexdigest(),world_transform_sha256=positions.hexdigest())
    header['collections']=summary
    h=hashlib.sha256()
    for item in sorted((x for x in bpy.data.objects if x.type=='MESH' and (x.name.startswith('Leaf ·') or x.name.startswith('Windrow ·') or x.name.startswith('Calyx ') or x.name.startswith('First green |'))),key=lambda x:x.name):
        h.update(item.name.encode())
        for k in item.data.shape_keys.key_blocks if item.data.shape_keys else ():

            h.update(k.name.encode())
            co=np.empty(len(k.data)*3,'<f4');k.data.foreach_get('co',co);h.update(co.tobytes())
    header['retained_leaf_flower_and_extension_keys']=h.hexdigest()
    anchors=next(o for o in s.objects if o.name.startswith('Acer | young leaf pairs'))
    def digest(field):
        z=np.empty(len(anchors.data.vertices),'<f4')
        anchors.data.attributes[field].data.foreach_get('value',z);return hashlib.sha256(z.tobytes()).hexdigest()
    header['original_calendar']=[digest(name) for name in 
        (('previous_opening','previous_bud_birth') if anchors.data.attributes.get('previous_opening') else ('first_flush','bud_birth'))]
    header['profile_registration']=[dict(name=o.name,location=list(o.location),rotation=list(o.rotation_quaternion),optical_span=o.data.ortho_scale,root_xy=list(o['root_xy']))
        for o in sorted(s.objects,key=lambda o:o.name) if o.name.startswith('B · Profile')]
    cam=s.camera;cameradata=[]
    for data in (cam,cam.data):
        cameradata+=[(f.data_path,f.array_index,[(pt.co.x,pt.co.y,*pt.handle_left,*pt.handle_right,pt.interpolation) for pt in f.keyframe_points])for f in data.animation_data.action.fcurves]
    header['tracking_camera']=hashlib.sha256(json.dumps(cameradata).encode()).hexdigest()
    return header
new=read(1)
curves={}
for name in ('Under the keys | moss hummocks','Under the keys | fine grass'):
    ob=bpy.data.objects[name]
    f=ob.animation_data.action.fcurves.find('location',index=2)
    curves[name]={str(t):float(f.evaluate(t)) for t in (1,1260,1390,1510,1610,1710,2596)}
    assert all(f.evaluate(t)==0 for t in range(1710,2773)) and f.evaluate(1)<-.0579
assert len(curves)==2
bpy.ops.wm.open_mainfile(filepath=str(prior),load_ui=False,use_scripts=False)
old=read(1)
folder.mkdir(exist_ok=True,parents=True)
check=dict(early_bank_offset_m=curves,source_sha256=hashlib.sha256(prior.read_bytes()).hexdigest(),output_sha256=hashlib.sha256(new_file.read_bytes()).hexdigest(),
    comparison='Object names and source IDs, parent IDs, world matrices at source frame 1 vs new frame 1 following the same late summer (2720) evaluation to refresh hidden objects, base mesh positions and vertex loop indices. Also checks original B-profile camera location, rotation, optical span and anchor. Also checks former live leaf, litter and floret shape-key positions, including Side Veins. Excludes animation curves, modifiers, point attributes, material nodes and cameras other than F and B.',
    identical=old==new,previous=old,current=new)
(folder/'identity.json').write_text(json.dumps(check,indent=2,ensure_ascii=False))
assert old==new
print('IDENTICAL',sum(v['count'] for v in new['collections'].values()),flush=True)







