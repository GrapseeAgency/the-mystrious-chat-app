"""Read-only evaluation of the saved file with Blender's dependency graph.
Usage: blender -b --disable-autoexec Maple-Clearing.blend -P verify.py -- checks"""
from pathlib import Path
from mathutils import Vector
from mathutils.kdtree import KDTree
from collections import Counter,defaultdict
import bpy,hashlib,json,sys,math,numpy as np
p=Path(sys.argv[sys.argv.index('--')+1]).resolve();p.mkdir(exist_ok=True,parents=True)
s=bpy.context.scene
G=bpy.context.evaluated_depsgraph_get()
cols=bpy.data.collections
W=list(cols['Source woody axes'].objects)
root=next(o for o in W if o['source_organ_id']==s['tree_root_id'])
layers=list(cols['06 | Leaf stations · select by point'].objects)
woodlayers=list(cols['05 | Annual extensions · four flushes'].objects)
newwood=[o for o in woodlayers if 'annual wood' in o.name]
rigname='Acer | higher resolution sway · leeward shoulder'
assert len(W)==2889 and len(cols['Editable leaf organs'].objects)==3678
extras=list(cols['10 | Bole and pendant bough'].objects)
layers.append(next(o for o in extras if o.name.startswith('Acer | Opposite pairs')))
assert len(layers)==6
assert len([o for o in cols['07 | Inherited leaf palette · hidden in scene'].objects if o.data.shape_keys.key_blocks.get('Acer | taper to deep sinuses')])==19
assert len([o for o in extras if o.modifiers[0].object==bpy.data.objects[rigname]])==3
shirt=next(o for o in extras if o.name.startswith('Cambium |'))
def age_curve(o):
    fc=next(f for f in o.data.shape_keys.animation_data.action.fcurves if 'Annual cambium' in f.data_path)
    return np.array([[*p.co,*p.handle_left,*p.handle_right] for p in fc.keyframe_points])
assert np.allclose(age_curve(shirt)[:,:2],age_curve(root)[:,:2])
twig=next(o for o in extras if o.name.startswith('Acer | Pendant'))
assert twig.data.shape_keys.animation_data.action==layers[-1].data.shape_keys.animation_data.action
additional=[o for o in cols['13 | Scaffold · silver bark and sheltered forks'].objects if o.type=='MESH']
paired=next(o for o in additional if o.name.startswith('Kaede | fine paired'))
layers.append(paired);assert len(layers)==7
assert len(additional)==6 and s['new_pair_mounts']==len(paired.data.vertices)
assert len([o for o in cols['07 | Inherited leaf palette · hidden in scene'].objects if o.data.shape_keys.key_blocks.get('Kaede | irregular teeth and curled tips')])==19
assert all(o.modifiers[0].object==bpy.data.objects[rigname]for o in additional)
assert all(o.modifiers[0].type=='LATTICE' and o.modifiers[1].type=='NODES' for o in layers)
assert all(o.modifiers[0].object==bpy.data.objects[rigname] for o in W+layers+woodlayers)
assert not [i for i in bpy.data.texts if i.use_module]
external=[x for x in bpy.utils.blend_paths(absolute=False,packed=False,local=True) if x]
assert not external
def xyz(me):
    V=np.empty(len(me.vertices)*3,dtype='f')
    me.vertices.foreach_get('co',V)
    return V.reshape(-1,3)
def base_xyz(me):
    data=me.shape_keys.key_blocks
    def arr(k):
        t=np.empty(len(k.data)*3,dtype='f');k.data.foreach_get('co',t);return t.reshape(-1,3)
    prev=arr(data[0]);A=prev.copy()
    for k in list(data)[1:]:
        a=arr(k);A+=k.value*(a-arr(k.relative_key))
    return A
def rootinfo():
    V=xyz(root.evaluated_get(G).data)[:16]
    return float(np.mean(np.linalg.norm(V[:8]-V[8:16],axis=1))),float(np.linalg.norm((V-base_xyz(root.data)[:16]).mean(0)))
def motions():
    o=next(o for o in newwood if o.name.endswith('4'))
    coords=xyz(o.evaluated_get(G).data);still=base_xyz(o.data)
    tip=int(np.argmax(still[:,2]));delta=coords-still
    V=xyz(trunk.evaluated_get(G).data);B=base_xyz(trunk.data)
    return dict(upper_tip_m=coords[tip].tolist(),tip_motion_mm=round(float(1000*np.linalg.norm(delta[tip])),3),
                most_flexible_vertex_mm=round(float(np.max(np.linalg.norm(delta,axis=1))*1000),3),
                trunk_center_motion_mm=round(float(1000*np.linalg.norm(np.mean((V-B)[:16],axis=0))),4))
def blades():
    mat=[];template={};basecount=Counter();indices=defaultdict(list)
    for item in G.object_instances:
        if not item.is_instance:continue
        obj=item.object
        if not obj.name.startswith('Leaf ·'):continue
        if obj.name not in template:template[obj.name]=xyz(obj.data)
        M=np.array(item.matrix_world,dtype='f')
        indices[obj.name].append(len(mat));mat.append(M)
    return np.array(mat,dtype='f'),template,indices
def extent(mat,template,index):
    # All blade vertices (including petioles and veins), plus evaluated fine wood.
    # The garden camera uses a conventional horizontal fit at 1520 x 1152.
    cam=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('A ·'))
    q=cam.matrix_world.to_quaternion()
    U=np.asarray(((q@Vector((1,0,0)))[:],(q@Vector((0,1,0)))[:]),dtype='f')
    center=U@np.asarray(cam.location)
    extremes=[]
    for label,ix in index.items():
        vertices=template[label].T
        for j in range(0,len(ix),256):
            A=mat[ix[j:j+256]]
            xy=(U@A[:,:3,:3])@vertices+(A[:,:3,3]@U.T)[:,:,None]
            extremes.extend([np.min(xy,(0,2)),np.max(xy,(0,2))])
    for o in woodlayers+extras+additional+W:
        if o.type!='MESH' or o in layers:continue
        p=xyz(o.evaluated_get(G).data)+np.array(o.location)
        xy=p@U.T;extremes.extend([np.min(xy,0),np.max(xy,0)])
    e=np.array(extremes);k=1520/cam.data.ortho_scale
    left,bottom=(np.min(e,axis=0)-center)*k+np.array([760,576])
    right,top=np.array([760,576])-(np.max(e,axis=0)-center)*k
    return dict(left_px=round(float(left),3),right_px=round(float(right),3),top_px=round(float(top),3),bottom_px=round(float(bottom),3))
def attachment_error(mat):
    # In-memory diagnostic duplicates expose each station just before the GN
    # instancer. No duplicate or temporary object is saved into the file.
    copies=[]
    for layer in layers:
        tmp=layer.copy();tmp.name='Temporary audit copy';s.collection.objects.link(tmp)
        tmp.modifiers.remove(tmp.modifiers[1]);copies.append(tmp)
    bpy.context.view_layer.update()
    points=np.concatenate([xyz(o.evaluated_get(G).data) for o in copies],axis=0)
    kd=KDTree(len(points))
    for i,r in enumerate(points):kd.insert(r,i)
    kd.balance()
    dists=np.array([kd.find(x)[2] for x in mat[:,:3,3]])
    for o in copies:bpy.data.objects.remove(o,do_unlink=True)
    return dict(instances=len(mat),unmatched_above_10um=int((dists>.00001).sum()),max_distance_m=float(dists.max()))
trunk=max((o for o in W if 1.23<o.location.z<1.4),key=lambda o:o['collar_radius_m'])
results={};movers=[];profiles={};anchor={}
wraps={v+offset for v in (129,309,489,669,849) for offset in (-1,0,1)}
for f in sorted(wraps|set(range(748,813,4))|{1,203,390,577,654,670,696,723,752,762,772,782,792,796,803,814,825,837,845,869,895,941}):
    s.frame_set(f);dia,dev=rootinfo()
    result=dict(root_diameter_m=round(dia,7),root_center_error_m=round(dev,9))
    if f in (1,203,390,577,752,796,845,941):
        mantle=xyz(shirt.evaluated_get(G).data).reshape(191,76,3)
        middle=mantle.mean(1);r=np.linalg.norm(mantle-middle[:,None,:],axis=2)
        result['mantle_basal_mean_diameter_m']=round(float(r[0].mean()*2),6)
        result['upper_and_lower_bends']=[]
        for lo,hi in ((.40,.59),(.91,1.14)):
            radii=r[(middle[:,2]>=lo)&(middle[:,2]<=hi)].mean(1)
            check=dict(band_m=[lo,hi],mean_radius_low_m=round(float(radii.min()),6),mean_radius_high_m=round(float(radii.max()),6),largest_adjacent_ring_change_m=round(float(np.max(np.abs(np.diff(radii)))),6))
            result['upper_and_lower_bends'].append(check)
            if f==796:assert check['mean_radius_low_m']>.078 and check['largest_adjacent_ring_change_m']<.012
    if f in wraps:
        result['blades_over_10cm_at_calendar_wrap']=sum(1 for inst in G.object_instances if inst.is_instance and inst.object.name.startswith('Leaf ·') and inst.matrix_world.translation.z>.10)
    if f in (748,752,756,760,764,768,772,776,780,784,788,792,796,800,804,808,812):
        result['terminal_fan_world_m']=xyz(bpy.data.objects['Kaede | pendant terminal fans'].evaluated_get(G).data)[-8:].mean(0).tolist()
        result['basal_skin_elevation_m']=float(xyz(shirt.evaluated_get(G).data)[:76].mean(0)[2])
    if f>=748:
        info=motions();result.update(info);movers.append(info['upper_tip_m'])
    if f in (752,796,803,837,845,869,941):
        mat,template,index=blades();result['all_generated_blades']=len(mat)
        result['generated_over_10cm']=int((mat[:,2,3]>.10).sum())
        profiles[f]=extent(mat,template,index)
        if f in (752,796,869,941):anchor[f]=attachment_error(mat)
    results[f]=result
    print('CHECK',f,result,flush=True)
# With the age controls settled, measure actual spatial change on the
# exposed crown and on the low, lee-side twig, independent of static habit.
def span(nums):
    p=np.array(nums)
    return round(float(np.linalg.norm(p[:,None,:]-p[None,:,:],axis=2).max())*1000,5)
period=list(range(772,813,4))
air=dict(frames=period,upper_delta_mm=span([results[f]['upper_tip_m'] for f in period]),
         terminal_delta_mm=span([results[f]['terminal_fan_world_m'] for f in period]),
         max_ring_center_offset_mm=round(1000*max(results[f]['root_center_error_m']for f in period),6))
assert air['upper_delta_mm']>3 and air['terminal_delta_mm']>1
summary=dict(steady_growth_motion_ranges=air,blender_version=bpy.app.version_string,previous_blend_sha256=s['heritage_sha256'],
    file_sha256=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),tree_root_id=s['tree_root_id'],
    heritage_pendant_sites=len(layers[-2].data.vertices),new_paired_sites=len(layers[-1].data.vertices),paired_samaras=s['paired_samaras'],profile_cameras=[dict(name=o.name,root_xy=list(o['root_xy'])) for o in s.objects if o.name.startswith('B · Profile')],inherited_wood_count=len(W),inherited_first_leaves=3678,breeze_bound_objects=s['field_rebindings']+len(additional),
    authored_extension_count=s['added_shoots'],renewal_stations=s['renewal_stations'],external_paths=external,
    timeline=results,full_garden_clearances_1520x1152=profiles,socket_to_instance_base=anchor,
    limits='Measured on the garden camera, not the intentionally close profile crops. Includes airborne and settled litter, excludes ground cover and tiny buds and scars. Clearance is required at 752, 796, 869, 941; a negative value during abscission can indicate litter moving off screen. Tip displacement includes the fixed mature habit key as well as the changing breeze. The mantle begins beneath the original root flare. Motion ranges between 772 and 812 are pairwise maximum distances over sampled positions. Sampled origin and clearance readings are not swept collision checks or device tests.')
(p/'motion-and-framing.json').write_text(json.dumps(summary,indent=2))
assert not any(results[f]['blades_over_10cm_at_calendar_wrap'] for f in wraps)
assert max(v['root_center_error_m'] for v in results.values())<.00035
assert max(v['tip_motion_mm'] for k,v in results.items() if k>=752)>5
assert all(v['unmatched_above_10um']==0 for v in anchor.values())
assert all(min(profiles[f].values())>0 for f in (752,796,869,941))
assert results[845]['generated_over_10cm']==0
print('VERIFIED',json.dumps(anchor),flush=True)
