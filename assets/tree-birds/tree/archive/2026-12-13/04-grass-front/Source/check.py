"""Check the native predecessor or the continuation without saving either.
Run on Anuxeve-Verge.blend first and the continuation second, using the same working folder argument.
"""
import bpy, bmesh, json, sys, hashlib, numpy as np
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
root=Path(sys.argv[sys.argv.index('--')+1]).resolve()
root.mkdir(exist_ok=True,parents=True)
src=Path(bpy.data.filepath).resolve();s=bpy.context.scene
prev='ededbd5e6c6d54fc571df6bd43fa22d7f1107226abf74d86e77d729fef536960'
def sha(q):return hashlib.sha256(q.read_bytes()).hexdigest()
def snap(o):
    m=o.data;h=hashlib.sha256()
    def read(seq,field,k,typ):
        data=np.empty((len(seq)*k),typ)
        seq.foreach_get(field,data)
        h.update(data.tobytes())
    h.update(np.array(o.matrix_world,'f').tobytes())
    read(m.vertices,'co',3,'f');read(m.loops,'vertex_index',1,'i');read(m.polygons,'loop_start',1,'i')
    read(m.color_attributes['Pigment'].data,'color',4,'f')
    h.update(m.materials[0].name.encode('utf8'))
    return {'points':len(m.vertices),'faces':len(m.polygons),'geometry+pigment hash':h.hexdigest()}
snapshot={o.name:snap(o) for o in s.objects if o.type=='MESH'}
fingerprint=sha(src)
if fingerprint==prev:
    assert len(snapshot)==14
    (root/'baseline.json').write_text(json.dumps(snapshot,indent=2)+'\n');print('Pinned predecessor inspected.')
else:
    assert s['Original SHA256']==prev and len(snapshot)==22
    base=json.loads((root/'baseline.json').read_text())
    assert len(base)==14 and all(snapshot[name]==stats for name,stats in base.items())
    print('All original 14 meshes preserved.',flush=True)
    assert not bpy.data.libraries and len(bpy.data.scenes)==1 and not any(i.filepath for i in bpy.data.images)
    assert s['New blades']==sum(o.get('Rooted blades',0) for o in s.objects)
    assert s['Grass blades']==s['Original blades']+s['New blades']
    report={'model':src.name,'blender':bpy.app.version_string,'SHA256':fingerprint,
      'source commit':s['Base commit'],'incoming SHA256':prev,'original meshes with identical geometry, transform and pigmentation':len(base),
      'mesh layers':len(snapshot),'grass blades':s['Grass blades'],'new blades':s['New blades'],
      'native camera count':len([o for o in s.objects if o.type=='CAMERA']),'linked libraries':0,'profiles':{}}
    def volume(name):
        o=next(o for o in s.objects if name in o.name)
        m=bmesh.new();m.from_mesh(o.data)
        assert all(e.is_manifold for e in m.edges)
        assert m.calc_volume()>0
        report[o.name+' (m3)']=round(m.calc_volume(),5);m.free()
        assert np.allclose(o.matrix_world,np.eye(4))
        return BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get())
    bank=volume('closed bank');new=volume('closed ground')
    c=s.camera;assert 'Edge' in c.name
    ex,ey=c['Frame W'],c['Frame H']
    ori=c.matrix_world.to_3x3()
    assert ex==2340 and ey==660 and abs(c.data.ortho_scale-6.24)<.0001
    d=ori@V((0,0,-1));up=ori@V((0,1,0));right=ori@V((1,0,0));scale=6.24/ex
    # This is a camera ray test, not an RGB classifier. Omit the vegetation altogether:
    # the new top must meet every line of sight to the previous bank face *before* the old mount.
    # The original generator writes a 486 x 116 upper grid followed by the 486 x 68 cut.
    hit_count=occluded=front_exposed=0
    face_min=486*116;face_end=face_min+486*68
    min_overlap=100.
    for row in range(ey):
        start=c.location+up*((row+.5-ey*.5)*scale)
        for col in range(ex):
            p=start+right*((col+.5-ex*.5)*scale)
            hit=bank.ray_cast(p,d)
            if hit[0] is None:continue
            if face_min<=hit[2]<face_end:
                hit_count+=1
                newhit=new.ray_cast(p,d)
                if newhit[0] is not None and newhit[3]<hit[3]:
                    occluded+=1
                    min_overlap=min(min_overlap,hit[3]-newhit[3])
                    if newhit[2]>=382*117:front_exposed+=1
    report['face check']={'native camera':c.name,'pixel centres':ex*ey,'rays hitting old face without grass':hit_count,
      'occluded by new topsoil volume':occluded,'visible old face':hit_count-occluded,'new face instead of top':front_exposed,
      'minimum depth separation metres':round(min_overlap,5)}
    print('RAY CHECK',report['face check'],flush=True)
    assert hit_count>275000 and occluded==hit_count and front_exposed==0
    for cam in s.objects:
        if cam.type!='CAMERA' or 'Profile' not in cam.name:continue
        x,y=cam['Frame W'],cam['Frame H'];s.render.resolution_x=x;s.render.resolution_y=y
        v=world_to_camera_view(s,cam,V((0,0,0)))
        assert abs(v[0]-.866)<1.e-5 and abs(v[1]*y/x-1.023/6.24)<.00001
        path=src.parent/'Profiles'/f'{x}x{y}.png'
        if path.exists():
            im=bpy.data.images.load(str(path));xx,yy=list(im.size)
            assert xx==x*(1 if x==752 else 2) and yy==y*(1 if x==752 else 2)
            rgb=np.empty(xx*yy*4,'f');im.pixels.foreach_get(rgb)
            alpha=rgb.reshape((yy,xx,4))[:,:,3];assert alpha[:40,:].min()>.98 and alpha[int(yy*.18):,:].max()==0.
            report['profiles'][f'{x}x{y}']={'dimensions':list(im.size),'collar x from left':round(v[0]*x,2),'collar y from top':round((1-v[1])*y,2),'grass height from bottom at alpha over 50%':round((np.where(alpha>.5)[0].max()+1)*x/xx,1),'minimum bottom alpha':float(alpha[:40,:].min())}
            bpy.data.images.remove(im)
    report['geometry']=snapshot
    (root/'verification.json').write_text(json.dumps(report,indent=2)+'\n')
    print('PASSED',len(report['profiles']),'PNG frames present')
