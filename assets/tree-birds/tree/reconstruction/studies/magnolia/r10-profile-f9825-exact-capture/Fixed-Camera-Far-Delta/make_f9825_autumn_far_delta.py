"""Build a pure geometry far-distance overlay for original Magnolia f9825.
Source-grid selectors shared with the separately reviewed summer prototype
algorithm (original producer SHA256 478fff6ef17f9d8529bd065e70bb0cd5ebe760ad2b38ba0569204aae1b7b9427).
Here they are applied to exact autumn samples; no app, swatches or runtime code.
"""
import hashlib, json
from pathlib import Path
from zipfile import ZipFile
from collections import defaultdict, Counter, deque
from itertools import combinations
import numpy as np
from scipy.spatial import cKDTree, ConvexHull
import sys
from zipfile import ZIP_DEFLATED, ZipInfo
assert len(sys.argv)==3
src=Path(sys.argv[1]);out=Path(sys.argv[2])
assert not out.exists()
sha=lambda x:hashlib.sha256(x).hexdigest()
SOURCE='ab3eea6da68bef15e0dde66340800b04938c87976405d41250892fde2ea30351'
assert sha(src.read_bytes())==SOURCE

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

def min_point_mesh(points, mesh):
    best=float(cKDTree(mesh.reshape(-1,3)).query(points)[0].min())
    # A triangle's bounding box provides a conservative lower bound on any
    # true point-to-triangle distance. Only provably farther pairs are skipped.
    boxes=np.stack((mesh.min(1),mesh.max(1)),axis=1)
    for i in range(0,len(mesh),64):
        bb=boxes[i:i+64]
        d=np.maximum(np.maximum(bb[:,0,None,:]-points,points-bb[:,1,None,:]),0)
        pairs=np.einsum('ijk,ijk->ij',d,d)<=np.nextafter(best*best,np.inf)
        for j,choose in enumerate(pairs):
            if choose.any():
                best=min(best,float(nearest_tri(points[choose],mesh[i+j:i+j+1]).min()))
    return best

role_reduction={0:'lamina role',1:'petiole role',2:'primary midrib role'}
delta={}

with ZipFile(src) as z:
 s=json.loads(z.read('stage.json'));assert s['source_sha256']=='9f25761bc645c631be460fcfbd079863273f24b2512f6dea591a36654ef557b7' and s['frame']==9825 and s['stage']=='adult-autumn' and s['camera']['type']=='ORTHO'
 def checked(desc):
  d=z.read(desc['path']);assert len(d)==desc['bytes'] and sha(d)==desc['sha256']
  return d
 rows=[json.loads(x) for x in checked(s['rows']).splitlines()];assert len(rows)==29177
 group=defaultdict(list)
 for r in rows:
  a=r['source_carrier']
  if a and a[0] in ('P / Leaf • living calendar','Profile / Soft terminal leaves'): group[r['mesh']].append(r)
 assert set(group)==set(range(1027,1044)) and sum(map(len,group.values()))==24719
 proj=limit_view_matrices(s['camera'],{k:[r['matrix_world'] for r in rs] for k,rs in group.items()})
 total=sum(s['prototype_table'][r['mesh']]['counts']['triangle'] for r in rows)
 exact_nonleaf=total-sum(len(rs)*s['prototype_table'][k]['counts']['triangle'] for k,rs in group.items())
 report=[]
 for m,rs in sorted(group.items()):
  mesh=s['prototype_table'][m]
  eff=rs[0]['effective_slots'];assert all(r['effective_slots']==eff for r in rs)
  names=tuple(r[1][0] for r in eff)
  assert len(names)==4 and names[0].startswith('Blade ') and names[1:]==('Petioles • olive','Midrib • pale sap','Unfurl • indumentum')
  def arr(k,d='<i4'):return np.frombuffer(checked(mesh['streams'][k]),d)
  xyz=arr('xyz_f32','<f4').reshape(-1,3).astype(float)
  v=arr('corner_vertex_i32');tc=arr('triangle_corner_i32').reshape(-1,3);tri=v[tc];tf=arr('triangle_face_i32');mat=arr('face_material_i32')[tf]
  vane_tri,interp=vane(xyz,tri[mat==0],tf[mat==0])
  stalk_tri,ends=stalk(xyz,tri[mat==1],tf[mat==1]);assert ends==[2719,2730]
  rib_tri=add_midvein(xyz,tri[mat==2]);assert list(map(len,(vane_tri,stalk_tri,rib_tri)))==[36,20,12]
  selected=np.asarray(vane_tri+stalk_tri+rib_tri,np.int32)
  for t in selected:face_normal(xyz[t])
  tp=proj[m]; linear=float(np.linalg.svd(tp,compute_uv=False)[:,0].max())
  support=directions_bound(xyz,xyz[np.unique(selected)],tp)
  error=float(nearest_tri(xyz,xyz[selected]).max())*linear
  # Independently report both Ultra's same A/B terms and stricter symmetric metric,
  # using source vertices to the opposite role triangles for both true and proxied seats.
  original_vane=xyz[tri[mat==0]]; original_petiole=xyz[tri[mat==1]];
  prox_vane=xyz[vane_tri]; prox_petiole=xyz[stalk_tri]
  orig_vtx=xyz[np.unique(tri[mat==0])]; pet_vtx=xyz[np.unique(tri[mat==1])]
  old_fast=float(cKDTree(orig_vtx).query(pet_vtx)[0].min())
  new_gap=min(float(nearest_tri(xyz[np.unique(stalk_tri)],prox_vane).min()),
              float(nearest_tri(xyz[np.unique(vane_tri)],prox_petiole).min()))
  old_gap=min(min_point_mesh(pet_vtx,original_vane),min_point_mesh(orig_vtx,original_petiole))
  record={'i':m,'actors':len(rs),'donor':rs[0]['object'][0],'support_max_device_px':support,
   'source_node_proxy_upper_device_px':error,'lamina_grid_interpolation_upper_device_px':interp*linear,
   'legacy_signed_sample_gap_delta_px':(new_gap-old_fast)*linear,
   'symmetric_abs_sample_gap_delta_px':abs(new_gap-old_gap)*linear,
   'baseline_same_metric_gap_mm':old_gap*1000,'candidate_same_metric_gap_mm':new_gap*1000}
  # New triangles contain exact source role-specific corners; an old face
  # index on a new triangle is used solely as a material-slot alias, not
  # an assertion that the coarse triangle equaled that original polygon.
  dt=[]; dr=[]
  for material,facelets in enumerate((vane_tri,stalk_tri,rib_tri)):
   membership=np.flatnonzero(mat==material); native=tc[membership].ravel()
   lookup={int(v[c]):int(c) for c in native[::-1]}
   dtri=np.array([[lookup[int(j)] for j in pol] for pol in facelets],dtype='<i4')
   assert np.array_equal(v[dtri],facelets)
   dt.append(dtri); dr.append(np.full(len(facelets),tf[membership[0]],dtype='<i4'))
  for stream,value in [('triangle_corner_i32',np.concatenate(dt)),('triangle_face_i32',np.concatenate(dr))]:
   d=mesh['streams'][stream]
   raw=value.tobytes();delta[d['path']]=raw
   d.update(bytes=len(raw),sha256=sha(raw))
  mesh['counts']['triangle']=len(selected)
  record['retained_exact_role_aliases']=[names[k] for k in role_reduction]
  record['omitted_original_role_label_still_in_source_slots']=names[3]
  record['original_cap_vertex_ids']=ends
  report.append(record);print(json.dumps(record,sort_keys=True),flush=True)
 tri_total=exact_nonleaf+24719*68
 assert tri_total==5879031 and len(report)==17 and len(delta)==34
 support=max(x['support_max_device_px'] for x in report)
 vertex=max(x['source_node_proxy_upper_device_px'] for x in report)
 seat=max(x['symmetric_abs_sample_gap_delta_px'] for x in report)
 assert tri_total<=6500000 and support<=.23 and vertex<=.35 and seat<=.10
 s['presentation_lod']={'mode':'fixed-camera-autumn-source-sampled-leaf-geometry-v1',
  'canonical_archive_sha256':SOURCE,'full_source_geometry_unchanged':True,
  'fit_height_max_css_px':168,'device_pixel_ratio_max':2,
  'requires_exact_source_projection_and_rotation':True,'zoom_yaw_prohibited':True,
  'camera':s['camera']['name'],'coordinate_basis':s['coordinates']['basis'],
  'unchanged_actor_bytes':s['rows']['sha256'],'exact_actors':len(rows),'exact_leaf_placements':24719,
  'draw_triangle_count':tri_total,'exact_nonleaf_triangles':exact_nonleaf,
  'render_color_or_shader':'none specified; original slots preserved only as identifiers',
  'limits':{'sampled_support_device_px':.23,'source_node_proxy_device_px':.35,'sample_root_gap_change_device_px':.1},
  'measured':{'sampled_support_device_px':support,'source_node_proxy_device_px':vertex,'sample_root_gap_change_device_px':seat},
  'distant_omissions':'fine hairs and branching secondary veins; exact canonical ZIP is near-mode authority',
  'material_face_scope':'coarse triangle face index is a source role alias only, not original polygon identity',
  'prototypes':report}
 delta['stage.json']=json.dumps(s,ensure_ascii=False,sort_keys=True,allow_nan=False,separators=(',',':')).encode()
 with ZipFile(out,'x',compression=ZIP_DEFLATED,compresslevel=6) as w:
  for name,body in sorted(delta.items()):
   member=ZipInfo(name,(1980,1,1,0,0,0));member.create_system=3;member.external_attr=0o600<<16
   w.writestr(member,body,compress_type=ZIP_DEFLATED,compresslevel=6)
 print(json.dumps({'draw_triangles':tri_total,'support':support,'source_vertex_proxy':vertex,'seat':seat,
                   'delta_bytes':out.stat().st_size,'delta_sha256':sha(out.read_bytes())},sort_keys=True),flush=True)
