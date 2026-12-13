"""Read-only evaluation of the saved file with Blender's dependency graph.
Usage: blender -b --disable-autoexec Maple-Living.blend -P verify.py -- checks"""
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
rigname='Acer | breeze field · anchored at grade'
assert len(W)==2889 and len(cols['Editable leaf organs'].objects)==3678
assert len(layers)==5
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
def portrait(mat,template,indices):
    results=[];cameras=[o for o in s.objects if o.name.startswith('Profile ') and o.type=='CAMERA']
    first=cameras[0]
    q=first.matrix_world.to_quaternion();vx=q@Vector((1,0,0));vy=q@Vector((0,1,0));U=np.array((vx[:],vy[:]),dtype='f')
    assert all((cam.matrix_world.to_quaternion().rotation_difference(q)).angle<.0001 for cam in cameras)
    edges=np.zeros((len(mat),4),dtype='f')
    # Include evaluated flex, veins and petiole. For the crown only, take both
    # axes of every instance bound to avoid ignoring a leaf straddling the edge.
    for name,ix in indices.items():
        V=template[name];T=V.T.copy()
        for i in range(0,len(ix),384):
            sub=ix[i:i+384];A=mat[sub]
            B=U@A[:,:3,:3];C=(A[:,:3,3]@U.T)[:,:,None]
            xy=B@T+C
            edges[sub,:2]=np.min(xy,2);edges[sub,2:]=np.max(xy,2)
    wood_top=-100.
    for o in newwood:
        V=xyz(o.evaluated_get(G).data)
        wood_top=max(wood_top,float((V@U[1]).max()))
    for cam in sorted(cameras,key=lambda o:o['output_width_px']):
        w,h=cam['output_width_px'],cam['output_height_px']
        scale=cam.data.ortho_scale;center=U@np.asarray(cam.location)
        px=h/scale;hspan=.5*w/px
        match=(edges[:,0]<=center[0]+hspan)&(edges[:,2]>=center[0]-hspan)
        peak=max(wood_top,float(np.max(edges[match,3])) if np.any(match) else wood_top)
        crown=(.5*h-(peak-center[1])*px)
        rootline=.5*h+center[1]*px
        rootx=.5*w-center[0]*px
        top=cam['reserved_top_px'];bottom=cam['reserved_bottom_px']
        floor_leaves=match & ((.5*h-(edges[:,1]-center[1])*px)>h-bottom)
        results.append(dict(viewport=[w,h],assumed_header_px=top,assumed_controls_px=bottom,
            projected_crown_y_px=round(float(crown),2),projected_root_xy_px=[round(float(rootx),2),round(float(rootline),2)],
            top_clearance_px=round(float(crown-top),2),root_clearance_px=round(float(h-bottom-rootline),2),
            safe_height_occupied=round(float((rootline-crown)/(h-top-bottom)),5),
            active_or_detached_instances_touching_lower_band=int(floor_leaves.sum())))
    return results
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
for f in sorted(wraps|{1,203,390,577,654,670,696,723,752,762,772,782,792,803,814,825,837,845,869,895,941}):
    s.frame_set(f);dia,dev=rootinfo()
    result=dict(root_diameter_m=round(dia,7),root_center_error_m=round(dev,9))
    if f in wraps:
        result['blades_over_10cm_at_calendar_wrap']=sum(1 for inst in G.object_instances if inst.is_instance and inst.object.name.startswith('Leaf ·') and inst.matrix_world.translation.z>.10)
    if f>=752:
        info=motions();result.update(info);movers.append(info['upper_tip_m'])
    if f in (752,803,837,845,869,941):
        mat,template,index=blades();result['all_generated_blades']=len(mat)
        result['generated_over_10cm']=int((mat[:,2,3]>.10).sum())
        profiles[f]=portrait(mat,template,index)
        if f in (752,869,941):anchor[f]=attachment_error(mat)
    results[f]=result
    print('CHECK',f,result,flush=True)
summary=dict(blender_version=bpy.app.version_string,previous_blend_sha256=s['previous_blend_sha256'],
    file_sha256=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),tree_root_id=s['tree_root_id'],
    inherited_wood_count=len(W),inherited_first_leaves=3678,breeze_bound_objects=s['breeze_bound_objects'],
    authored_extension_count=s['added_shoots'],renewal_stations=s['renewal_stations'],external_paths=external,
    timeline=results,profile_samples=profiles,socket_to_instance_base=anchor,
    limits='Counts include airborne and settled litter. Header/control bands are assumed. The root point and canopy stay in the art area; litter can sit behind controls. Static screen-space and attachment readings are not swept collision checks or device tests.')
(p/'motion-and-framing.json').write_text(json.dumps(summary,indent=2))
assert not any(results[f]['blades_over_10cm_at_calendar_wrap'] for f in wraps)
assert max(v['root_center_error_m'] for v in results.values())<.00035
assert max(v['tip_motion_mm'] for k,v in results.items() if k>=752)>5
assert all(v['unmatched_above_10um']==0 for v in anchor.values())
assert all(a['root_clearance_px']>0 and a['top_clearance_px']>0 for t in profiles.values() for a in t)
assert results[845]['generated_over_10cm']==0
print('VERIFIED',json.dumps(anchor),flush=True)
