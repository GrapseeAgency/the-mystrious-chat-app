#!/usr/bin/env python3
"""Offline fixed-camera geometry candidate. Nothing here runs a renderer or changes a master."""
import argparse, gzip, hashlib, json, os, runpy, struct, zipfile
from pathlib import Path
from collections import Counter, defaultdict, deque
from itertools import combinations
# Numerical replay uses the published single-thread reference profile.
os.environ["OPENBLAS_NUM_THREADS"]="1"
import numpy as np
from scipy.spatial import cKDTree, ConvexHull

if not __debug__:
    raise SystemExit("Do not disable input/output guards with Python -O.")

packet=Path(__file__).resolve().parent
argv=argparse.ArgumentParser(description=__doc__)
argv.add_argument("--source",required=True,type=Path,help="Exact reassembled public f9721 canonical capture")
argv.add_argument("--out",required=True,type=Path,help="New working directory, outside the repo and recipe")
args=argv.parse_args()
source=args.source.resolve(strict=True)
folder=args.out.resolve()
pins=json.loads((packet/"source-and-output-pins.json").read_bytes())
canon=pins["canonical"]
expected=pins["reference_output"]
SOURCE=canon["archive_sha256"]
MASTER=canon["author_master_sha256"]
LEAVES=set(canon["leaf_prototype_ids"])
sha=lambda d:hashlib.sha256(d).hexdigest()
assert source.stat().st_size==canon["archive_bytes"] and sha(source.read_bytes())==SOURCE
assert not folder.exists() and packet not in folder.parents, "use a new output directory outside the recipe"
folder.mkdir()
p=c=b=runpy.run_path(str(packet/"mesh_primitives.py"))

def graph_quads(tri, faces):
    polygons=defaultdict(Counter)
    for tt,f in zip(tri,faces):
        polygons[int(f)].update(combinations(sorted(map(int,tt)),2))
    graph=defaultdict(set)
    for edges in polygons.values():
        assert len(edges)==5
        for (i,j), n in edges.items():
            if n==1:graph[i].add(j);graph[j].add(i)
    return graph

def bfs(graph,start):
    q=deque([start]); depth={start:0}
    while q:
        i=q.popleft()
        for j in graph[i]:
            if j not in depth:depth[j]=depth[i]+1;q.append(j)
    return depth

def grid_of(xyz,tri,faces):
    graph=graph_quads(tri,faces)
    roots=sorted(sorted((i for i in graph if len(graph[i])==2),key=lambda i:xyz[i,0])[:2], key=lambda i:xyz[i,1])
    aa,bb=[bfs(graph,r) for r in roots]; width=aa[roots[1]]
    assert width==24 and len(graph)==1225
    grid=np.full((49,25),-1,dtype=int)
    for i,r0 in aa.items():
        r=(r0+bb[i]-width)//2; col=r0-r
        assert r0+bb[i]-width==2*r and grid[r,col]==-1
        grid[r,col]=i
    assert grid.min()>=0 and len(np.unique(grid))==1225
    return grid

def components(tri):
    g=defaultdict(set)
    for tt in tri:
        for i,j in combinations(map(int,tt),2):g[i].add(j);g[j].add(i)
    left=set(g);cc=[]
    while left:
        r=left.pop(); a=[r]
        for i in a:
            for j in g[i]:
                if j in left:left.remove(j);a.append(j)
        cc.append(np.asarray(a,dtype=int))
    return cc

def vane(xyz,tri,face):
    grid=grid_of(xyz,tri,face)
    # Keep exact margins, central fold, real rounded shoulder and distal tip.
    rows=[0,2,5,10,17,25,33,40,45,48]
    cols=[0,12,24]
    surface=grid[np.ix_(rows,cols)]
    output=[]
    for i in range(len(rows)-1):
        for j in range(len(cols)-1):
            a,b,c,d=surface[i,j],surface[i,j+1],surface[i+1,j+1],surface[i+1,j]
            output.extend([(a,b,c),(a,c,d)])
    orient=defaultdict(int)
    for ii in tri:
        w=np.cross(xyz[ii[1]]-xyz[ii[0]],xyz[ii[2]]-xyz[ii[0]])
        orient['z']+=int(np.sign(w[2]))
    if np.sign(orient['z'])!=np.sign(sum(np.cross(xyz[j]-xyz[i],xyz[k]-xyz[i])[2] for i,j,k in output)):
        output=[(i,k,j) for i,j,k in output]
    # Exact affine evaluation in the source-grid parameterization. A parameter
    # rectangle's corner plane is compared at every original node here.
    bound=0.
    for ra,rb in zip(rows,rows[1:]):
        for ca,cb in zip(cols,cols[1:]):
            yy,xx=np.mgrid[ra:rb+1,ca:cb+1]
            u=(xx-ca)/(cb-ca); v=(yy-ra)/(rb-ra)
            a,bb,c,d=xyz[grid[ra,ca]],xyz[grid[ra,cb]],xyz[grid[rb,cb]],xyz[grid[rb,ca]]
            up=(a[None,None,:]*(1-u[...,None])+bb[None,None,:]*(u-v)[...,None]+c[None,None,:]*v[...,None])
            down=(a[None,None,:]*(1-v[...,None])+d[None,None,:]*(v-u)[...,None]+c[None,None,:]*u[...,None])
            interp=np.where((u>=v)[...,None],up,down)
            bound=max(bound,float(np.linalg.norm(xyz[grid[yy,xx]]-interp,axis=2).max()))
    return output,bound

def stalk(xyz,t,tf):
    graph=graph_quads(t,tf)
    ends=sorted((i for i in graph if len(graph[i])==5),key=lambda i:xyz[i,0])
    assert len(ends)==2
    ids=np.unique(t); rings=[]
    # Original tips are retained; choose real pentagonal cross-section points
    # in two short slice bands just inside the ends of this actual stalk.
    aa,bb=xyz[ends]
    for fraction in (0.11,0.86):
        x=aa[0]+fraction*(bb[0]-aa[0]); select=ids[np.abs(xyz[ids,0]-x)<0.00145]
        assert len(select)>=10
        center=np.median(xyz[select,1:3],axis=0)
        n=len(select)
        delta=xyz[select,1:3]-center
        radius=np.linalg.norm(delta,axis=1)
        anchor=[]
        for j in range(5):
            angle=2*np.pi*j/5
            v=np.array([np.cos(angle),np.sin(angle)])
            score=delta@v - np.abs(xyz[select,0]-x)*0.25
            anchor.append(int(select[np.argmax(score)]))
        assert len(set(anchor))==5
        rings.append(anchor)
    u,v=rings
    faces=[]
    for j in range(5):
        k=(j+1)%5
        faces.extend([(ends[0],u[k],u[j]),(u[j],u[k],v[k]),(u[j],v[k],v[j]),(ends[1],v[j],v[k])])
    return faces,ends

def add_midvein(xyz,t):
    cc=components(t)
    main=max(cc,key=lambda a:np.ptp(xyz[a,0]))
    x=xyz[main,0]
    pct=(0.025,0.16,0.31,0.48,0.64,0.81,0.975)
    pairs=[]
    for frac in pct:
        center=x.min()+frac*np.ptp(x); ix=np.argsort(np.abs(x-center))[:18]
        cross=main[ix]; ccross=xyz[cross]; y=np.argsort(ccross[:,1])
        pairs.append((int(cross[y[0]]),int(cross[y[-1]])))
    out=[]
    for (l,r),(a,b) in zip(pairs,pairs[1:]):
        out.extend([(l,r,b),(l,b,a)])
    assert len({i for tr in out for i in tr})==14
    return out

def face_normal(q):
    a,b,c=q
    n=np.cross(b-a,c-a); m=np.linalg.norm(n)
    if m<1e-12:raise ValueError("degenerate selected triangle")
    return n/m

def closest_segments(x, a, z):
    q=z-a
    s=np.clip(((x-a)*q).sum(1)/np.maximum((q*q).sum(),1e-26),0,1)
    return np.linalg.norm(x-(a+s[:,None]*q),axis=1)

def nearest_tri(points,tris):
    best=np.full(len(points),np.inf)
    for tri in tris:
        a,b,c=tri
        u=b-a; v=c-a; z=np.cross(u,v); z=z/np.linalg.norm(z)
        plane=(points-a)@z
        planar=points-plane[:,None]*z
        dot00=u@u; dot01=u@v; dot11=v@v
        q=planar-a
        det=dot00*dot11-dot01**2
        s=(dot11*(q@u)-dot01*(q@v))/det
        t=(dot00*(q@v)-dot01*(q@u))/det
        inside=(s>=0)&(t>=0)&(s+t<=1.)
        dd=np.where(inside,np.abs(plane),np.minimum(closest_segments(points,a,b),
            np.minimum(closest_segments(points,b,c),closest_segments(points,c,a))))
        best=np.minimum(best,dd)
    return best

def limit_view_matrices(camera,actors):
    v=np.asarray(camera["world_matrix"],dtype=float).reshape(4,4)
    pj=np.asarray(camera["projection_matrix"],dtype=float).reshape(4,4)
    fit=np.diag([camera["raster"][0]/camera["raster"][1],1.])*168
    view=fit@(pj@np.linalg.inv(v))[:2,:3]
    trans={k:np.asarray(a,dtype=float).reshape(-1,4,4)[:,:3,:3] for k,a in actors.items()}
    return {k:view@a for k,a in trans.items()}

def directions_bound(src,use,t):
    # Support error includes actual actor transforms and source optical geometry.
    # Finite 32 screen directions, not a render, view mismatch or total image proof.
    angles=np.arange(32)*2*np.pi/32; unit=np.column_stack((np.cos(angles),np.sin(angles)))
    src=src[ConvexHull(src).vertices]; use=use[ConvexHull(use).vertices]
    worst=0.
    for i in range(0,len(t),64):
        dirs=np.einsum('dA,nAb->ndb',unit,t[i:i+64])
        ap=np.einsum('uk,ndk->ndu',src,dirs).max(axis=-1)
        bp=np.einsum('uk,ndk->ndu',use,dirs).max(axis=-1)
        worst=max(worst,float(np.abs(ap-bp).max()))
    return worst

def convert(archive,header):
    def read(x):
        d=archive.read(x["path"]);assert len(d)==x["bytes"] and sha(d)==x["sha256"]
        return d
    id_to_roster=defaultdict(list); effective={}
    a=read(header["rows"])
    rows=[]
    for line in a.splitlines():
        row=json.loads(line); rows.append(row)
        if row["mesh"] in LEAVES:
            id_to_roster[row["mesh"]].append(row["matrix_world"])
            names=tuple(e[1][0] for e in row["effective_slots"])
            assert len(names)==4 and names[0].startswith("Blade ") and names[1:]==("Petioles • olive","Midrib • pale sap","Unfurl • indumentum")
            effective.setdefault(row["mesh"],set()).add(names)
    assert len(rows)==34044
    assert sum(map(len,id_to_roster.values()))==29570 and set(id_to_roster)==LEAVES
    maxproj=limit_view_matrices(header["camera"],id_to_roster)
    result=p["Pack"]()
    clip=p["multiplication"](p["numbers"](header["camera"]["projection_matrix"],16),
            p["multiplication"](p["inverse_rigid_view"](header["camera"]["world_matrix"]),p["CI"]))
    width,height=header["camera"]["raster"]
    result.fixed_view=dict(clip=p["transposed"](clip),aspect=width/height,height_css=168,max_dpr=2)
    source_maps={}; receipt=[]
    for mesh in header["prototype_table"]:
        d={}
        for k in ("xyz_f32","corner_normal_f32","corner_vertex_i32","triangle_corner_i32","triangle_face_i32","face_material_i32"):
            d[k]=np.frombuffer(read(mesh["streams"][k]),dtype="<f4" if k.endswith("_f32") else "<i4")
        xyz=d["xyz_f32"].reshape(-1,3); v=d["corner_vertex_i32"]; cn=d["corner_normal_f32"].reshape(-1,3)
        tc=d["triangle_corner_i32"].reshape(-1,3); tf=d["triangle_face_i32"]; mat=d["face_material_i32"][tf]
        tri=v[tc]; m=mesh["index"]; groups=defaultdict(list); verts=[]
        if m in LEAVES:
            vane_faces,interp=vane(xyz,tri[mat==0],tf[mat==0])
            stalk_faces,ends=stalk(xyz,tri[mat==1],tf[mat==1])
            rib_faces=add_midvein(xyz,tri[mat==2])
            assert [len(vane_faces),len(stalk_faces),len(rib_faces)]==[36,20,12]
            selected=np.asarray(vane_faces+stalk_faces+rib_faces,dtype=np.int32)
            # Every new face corner is an original emitted XYZ sample. Flat normals
            # are specific to this optical approximation, not original split normals.
            for k, faces in enumerate((vane_faces,stalk_faces,rib_faces)):
                for ids in faces:
                    norm=p["rotated"](face_normal(xyz[list(ids)]))
                    for i in ids:
                        groups[k].append(len(verts))
                        verts.append(p["rotated"](xyz[i])+norm)
            t=maxproj[m]; max_px_per_m=float(np.linalg.svd(t,compute_uv=False)[:,0].max())
            plain=xyz[np.unique(tri[mat==0])]
            original_stalk=xyz[np.unique(tri[mat==1])]
            prox=xyz[selected]
            md=nearest_tri(xyz.astype(float),prox.astype(float))
            # This diagnostic is vertex-to-proxy, not continuous surface
            # Hausdorff. The explicit optical hold below also checks support.
            support=directions_bound(xyz,xyz[np.unique(selected)],t)
            exact_seat=float(cKDTree(plain).query(original_stalk)[0].min())
            proxy_stalk=xyz[np.unique(stalk_faces)]
            proxy_vane=xyz[np.unique(vane_faces)]
            proxy_seat=min(float(nearest_tri(proxy_stalk,xyz[vane_faces]).min()),
                           float(nearest_tri(proxy_vane,xyz[stalk_faces]).min()))
            seat_pxp=(proxy_seat-exact_seat)*max_px_per_m
            receipt.append(dict(prototype=m,actors=len(t),source_shape=list(mesh["source_mesh"]),
                source_material_roles=sorted(list(effective[m])),triangles=68,source_triangles=len(tri),
                observed_projected_support_max_px=support,source_node_proxy_max_upper_px=float(md.max())*max_px_per_m,
                lamina_parameter_node_upper_px=interp*max_px_per_m,
                petiole_proxy_max_upper_px=float(md[np.unique(tri[mat==1])].max())*max_px_per_m,
                fine_omitted_role_max_upper_px=float(md[np.unique(tri[(mat==2)|(mat==3)])].max())*max_px_per_m,
                actor_linear_upper_px_per_m=max_px_per_m,native_stalk_tip_ids=ends,
                original_sampled_seat_gap_mm=exact_seat*1000.0,low_mesh_sampled_seat_gap_mm=proxy_seat*1000.0,
                low_mesh_seat_gap_delta_upper_px=seat_pxp,
                native_stalk_tip_positions=xyz[ends].tolist(),exact_retained_source_xyz_samples=len(np.unique(selected))))
        else:
            remap=[];seen={}
            for j,k in enumerate(v):
                attrs=p["rotated"](xyz[k])+p["rotated"](cn[j])
                if attrs not in seen:seen[attrs]=len(verts);verts.append(attrs)
                remap.append(seen[attrs])
            for s, corners in zip(mat,tc):groups[int(s)].extend(remap[k] for k in corners)
        source_maps[m]=result.mesh(verts,groups)
    for row in rows:
        mesh=source_maps[row["mesh"]]
        matrix=p["multiplication"](p["C"],p["multiplication"](p["numbers"](row["matrix_world"],16),p["CI"]))
        slots=row["effective_slots"]; fallback=row["object"][0]
        material={k:p["rgb"](slots[k][1][0] if 0<=k<len(slots) and slots[k][1] else fallback) for k in result.meshes[mesh][1]}
        # Compact source-authority swatches: angular geometry carries only these
        # original role families. Period materials/shaders are not reproduced.
        if row["mesh"] in LEAVES: material[1]=[.33,.34,.18];material[2]=[.69,.62,.41]
        result.actor(mesh,matrix,material)
    return result, rows, receipt

with zipfile.ZipFile(source) as arc:
    header=json.loads(arc.read("stage.json"))
    assert header["frame"]==9721 and header["source_sha256"]==MASTER and header["camera"]["type"]=="ORTHO"
    assert header["rows"]["sha256"]==canon["actor_rows_sha256"] and header["camera"]["raster"]==[752,1482]
    pp,rows,r=convert(arc,header)
    bound=max(x["source_node_proxy_max_upper_px"] for x in r)
    sup=max(x["observed_projected_support_max_px"] for x in r)
    seat=max(x["low_mesh_seat_gap_delta_upper_px"] for x in r)
    cc=Counter(row["mesh"] for row in rows)
    base_triangle_count=sum(mesh["counts"]["triangle"]*cc[mesh["index"]] for mesh in header["prototype_table"])
    body=dict(frame=9721,original_source=SOURCE,author_master=MASTER,canonical_rows_sha256=header["rows"]["sha256"],
              all_source_actor_rows=len(rows),all_leaf_placements=sum(x["actors"] for x in r),
              original_full_triangles=base_triangle_count, candidate_whole_mesh_triangles=pp.expanded,
              staged_parts_total=[],max_sampled_direction_support_px=sup,
              max_node_motion_upper_px=bound,max_proxy_seat_gap_delta_px=seat,diagnostics=r,admission="diagnostic only until explicit limits and native envelope are checked")
    (folder/"geometry-diagnostic.json").write_text(json.dumps(body,indent=2)+"\n")
    print(json.dumps({k:v for k,v in body.items() if k!="diagnostics"}),flush=True)
    # Scope/perceptual policy gates at authored Grove 168 CSS px cap and DPR 2.
    if pp.expanded>6_500_000 or bound>.35 or sup>.23 or max(
          abs(x["low_mesh_seat_gap_delta_upper_px"]) for x in r)>.10:
        raise SystemExit("HOLD: measured geometry exceeds whole-mesh screen-error or triangle admission")
    provenance=dict(format="magnolia-profile-stage-capture-v1",file=canon["reference_provenance_name"],scene=header["scene"],frame=9721,
      source_sha256=MASTER,actor_rows_sha256=header["rows"]["sha256"],exact_actors=len(rows),
      presentation_lod=dict(mode="fixed-camera-leaf-grid-role-mesh-v1",source_archive_sha256=SOURCE,
        exact_prototype_ids=sorted(LEAVES),triangle_budget=68,fit_height_max_css_px=168,device_pixel_ratio_max=2,
        not_original_geometry=True,requires_exact_source_projection_and_rotation=True,source_leaf_instances=29570,
        untouched_nonleaf_geometry=True,neutral_role_swatches=True,exact_xyz_sample_and_seat_tips=True,
        measured_32_direction_support_max_px=sup, vertex_proxy_upper_px=bound, sampled_stalk_seat_gap_delta_px=seat,
        dropped_detail="branching pale microveins and fine hairs; original main vein ribbon retained"))
    ready=pp.finish("Magnolia · Summer canopy (profile detail)",provenance)
    comp,_,initial=c["prepare"](c["PREFIX"]+json.dumps(ready,separators=(",",":"),default=lambda x: x.item())+";\n")
    n,size=struct.unpack_from("<II",comp,8); meta=json.loads(comp[16:16+n])
    data,after,records, gpu=b["batch"](meta,memoryview(comp)[16+n:],512)
    zipped=gzip.compress(data,compresslevel=8,mtime=0)
    assert gzip.decompress(zipped)==data and len(zipped)<16_000_000 and len(data)<27_000_000
    assert after["fixed_view"]==meta["fixed_view"] and after["triangle_instances"]==pp.expanded
    # Preserve gzip and decoded geometry pins from the reviewed generation.
    assert len(data)==expected["decoded_bytes"] and sha(data)==expected["decoded_sha256"], "decoded replay differs"
    assert len(zipped)==expected["gzip_bytes"] and sha(zipped)==expected["gzip_sha256"], "compressed replay differs"
    (folder/"magnolia-summer-profile.meshbin.gz").write_bytes(zipped)
    body.update(admission="bounded offline whole mesh; not native performance/appearance proof",
       geometry_sha256=sha(data),geometry_bytes=len(data),GPU_bytes=gpu,gzip_sha256=sha(zipped),gzip_bytes=len(zipped),
       baseline_draws=len(meta["draws"]),draws=len(after["draws"]),mesh_count=len(after["meshes"]),source_nonleaf_triangles=pp.expanded-29570*68,
       fixed_camera=after["fixed_view"],source_positions_and_matrices="same capture actors and exact nonleaf streams")
    (folder/"geometry-diagnostic.json").write_text(json.dumps(body,indent=2)+"\n")
    print(json.dumps({k:v for k,v in body.items() if k!="diagnostics"}),flush=True)
