"""Broad phase AABB and evaluated 945-triangle BVHs, including GN leaf instances.
A derivative of continuation/source/check_snapshot_lamina.py. Static only."""
from pathlib import Path
import bpy,sys,numpy as np,json,itertools,math
from collections import defaultdict
from mathutils.bvhtree import BVHTree
scene=bpy.context.scene
args=sys.argv[sys.argv.index('--')+1:];out=Path(args[0])
def evaluate(frame):
    scene.frame_set(frame);g=bpy.context.evaluated_depsgraph_get()
    meshcache={};bb=[];width=.20
    for di in g.object_instances:
        o=di.object
        if di.is_instance:
            if not o.name.startswith('Leaf ·'):continue
        elif o.get('kind')!='source-leaf' or o.hide_render:continue
        mat=np.asarray(di.matrix_world,dtype=np.float32);mesh=o.data
        if mesh.name not in meshcache:
            xyz=np.empty((len(mesh.vertices),3),dtype=np.float32)
            mesh.vertices.foreach_get('co',xyz.ravel())
            mesh.calc_loop_triangles()
            tri=np.empty((len(mesh.loop_triangles),3),dtype=np.int32)
            mesh.loop_triangles.foreach_get('vertices',tri.ravel())
            tri=tri[np.all(tri<526,axis=1)]
            assert len(tri)==945
            meshcache[mesh.name]=(xyz[:526].copy(),tri.tolist())
        V,_=meshcache[mesh.name]
        pts=V@mat[:3,:3].T+mat[:3,3]
        lo,hi=pts.min(0),pts.max(0)
        assert np.all(hi-lo<width)
        center=(lo+hi)*.5
        cell=tuple(np.floor(center/width).astype(int))
        bb.append((tuple(lo),tuple(hi),mat,mesh.name,cell))
    bb.sort(key=lambda row:row[4])
    buckets=defaultdict(list);trees={};hits=[];checks=0;last=None
    def mesh_bvh(idx):
        if idx not in trees:
            M,k=bb[idx][2:4];V,tri=meshcache[k]
            pts=V@M[:3,:3].T+M[:3,3]
            trees[idx]=BVHTree.FromPolygons(pts.tolist(),tri,all_triangles=True,epsilon=0)
        return trees[idx]
    for i,(a,b,_,_,(x,y,z)) in enumerate(bb):
        if x!=last:
            last=x;trees={idx:tr for idx,tr in trees.items() if bb[idx][4][0]>=x-1}
        for X in (x-1,x):
            for Y in (y-1,y,y+1):
                for Z in (z-1,z,z+1):
                    for j in buckets.get((X,Y,Z),()):
                        c,d=bb[j][:2]
                        if a[0]>d[0] or a[1]>d[1] or a[2]>d[2] or c[0]>b[0] or c[1]>b[1] or c[2]>b[2]:continue
                        checks+=1
                        cross=mesh_bvh(i).overlap(mesh_bvh(j))
                        if cross:hits.append((i,j,len(cross),bb[i][2][:3,3].tolist(),bb[j][2][:3,3].tolist()))
        buckets[(x,y,z)].append(i)
    result=dict(frame=frame,blades=len(bb),all_pairs=len(bb)*(len(bb)-1)//2,overlapping_boxes=checks,blade_pairs_intersecting=len(hits),example_pairs_local_indices_and_bases=hits[:20],
                scope='Evaluated static lamina triangles, not beyond this frame, not petioles, wood or coplanar tolerance; 945 blade triangles per instance.')
    (out/('lamina-%03d.json'%frame)).write_text(json.dumps(result,indent=2))
    print('LAMINA',frame,len(bb),checks,len(hits),flush=True)
for frame in map(int,args[1:]):evaluate(frame)
