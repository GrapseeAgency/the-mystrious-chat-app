"""Read-only actual V11 f366 root-rib/upper-fork pixels and native geometry.
No render, native save, new camera or acceptance claim. Distinguish actual
surface grade/normal/junction from material and lighting in the real image.
"""
import bpy,sys,json,hashlib,math,struct,collections,importlib.util
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode=True
P,OUT=map(Path,sys.argv[sys.argv.index('--')+1:]);base=P.parent.parent
MASTER='e80fac8c82ca68e5a26c05452dd0ce3ab4ff1e6881b419b1c66c23a8264deb54';PLAN='5ecd175a642c78192a3c79c13b46c721fa42fddab395012151f9b638214caa42';STOCK='b8cbaca95a32075f175aeda15a3da69cf49b31cd80e9d9ed91801a64f84c6f20'
EXP='6b8be9fa7b2db58f340452dc22210401335da695220f564d8de6505d144deebb';PNG='f1394c7a3b084161b785d1dbed6e014e2e3bb12f5a3d6c62cb5f615b51c05a36';ARCH='efcc102ac7e02d0f18aa701a8ae613c8302023c72396c8a69c823445172592b0';RGB='67a756614a02e30d99fc883876a7e1fe4434278dd4a56920f3d11b5913579f90'
PIX=[('root-left',122,280,(121,108,93)),('root-left',133,277,(127,114,98)),('root-left',143,273,(114,101,87)),('root-left',149,276,(112,99,85)),('root-left',151,281,(90,78,65)),('root-left',155,285,(117,102,87)),('root-left',161,283,(129,117,103)),('root-bole',179,283,(105,95,84)),('root-bole',196,287,(91,78,66)),('root-bole',217,288,(104,93,81)),('root-right',234,286,(110,102,94)),('root-right',244,290,(108,100,92)),('root-right',249,294,(115,106,96)),('root-right',239,282,(97,91,85)),('root-control',257,294,(97,82,66)),('upper-fork',212,166,(150,139,118)),('upper-fork',214,165,(134,121,100)),('upper-fork',216,169,(92,89,63)),('upper-fork',218,172,(141,133,123)),('upper-fork',221,174,(132,125,116)),('upper-fork',225,175,(134,126,118)),('upper-fork',223,162,(85,76,66)),('upper-fork',230,165,(129,121,113)),('upper-fork',208,160,(120,103,75)),('upper-fork',206,173,(102,92,78)),('upper-fork',200,177,(118,97,74)),('upper-fork',199,186,(126,113,96)),('lower-seat',176,229,(106,102,86)),('lower-seat',174,232,(78,69,58)),('lower-seat',178,235,(74,65,54)),('lower-seat',182,233,(108,96,82)),('lower-seat',187,230,(132,120,107))]
def sha(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(name,path):
    su=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(su);su.loader.exec_module(m);return m
def mean(v):return sum(v,Vector((0,0,0)))/len(v)
assert sha(P)==PLAN;plan=json.loads(P.read_bytes());spec=plan['source'];rt=plan['official_runtime'];master=Path(bpy.data.filepath)
assert sha(master)==MASTER and master.stat().st_size==37043638 and not OUT.exists()
assert bpy.app.version_string==rt['version'] and bpy.app.build_hash.decode()==rt['build_hash']and sha(bpy.app.binary_path)==rt['binary_sha256'] and not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False)
for k,h in plan['provenance'].items():assert sha(base/k)==h
for k,h in plan['code'].items():assert sha(P.parent/k)==h
op=base/'japanese-maple/native-structural-scout-v11-root-profile-fixed/root-adult-matched-v11-root-profile-fixed'
assert sha(op/'native-exposures.jsonl')==EXP and sha(op/'root-adult-matched-v11-root-profile-fixed-f0366.png')==PNG and sha(op/'safe-archive/archive-receipt.json')==ARCH
arc=json.loads((op/'safe-archive/archive-receipt.json').read_bytes());assert arc['native_pixel_sha256']==RGB
rows=[json.loads(x)for x in(op/'native-exposures.jsonl').read_text().splitlines()];assert len(rows)==4 and rows[1]['exact_expected_camera']and rows[2]['source_frame']==366 and rows[3]['complete']
cam=rows[1]['camera_snapshot'];assert cam==rows[2]['native_proof']['actual_native_camera']and cam['type']=='ORTHO'
V=load('maple_v11_author',base/'japanese-maple-structural-v11/maple_v11_author.py')
G=load('maple_v11_optical_gate',P.parent/'maple_v11_optical_gate.py')
prior=json.loads((base/spec['independent_reopen']).read_bytes());assert sha(base/spec['independent_reopen'])==STOCK
S=bpy.context.scene;initial=S.frame_current;initialcam=S.camera;assert initial==484
s,pure,o,g,z,actual,exact=G.gate(bpy,V,base,prior);A=s['api'];S.frame_set(366);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);m=ev.to_mesh();ground=s['t'];root=s['P3']['root'];assert ground.matrix_world.is_identity and ev.matrix_world.is_identity
try:
    v=[ev.matrix_world@x.co for x in m.vertices];F=[tuple(x.vertices)for x in m.polygons];assert len(v)==53505 and len(F)==49971
    m.calc_loop_triangles();tris=[tuple(x.vertices)for x in m.loop_triangles];indices=[int(x.polygon_index)for x in m.loop_triangles];T=BVHTree.FromPolygons(v,tris,all_triangles=True,epsilon=0.)
    h=hashlib.sha256()
    for p0 in v:h.update(struct.pack('<3f',*p0))
    assert h.hexdigest()=='b09e1ca321bee9f2d10668b95b23891799c2e9f69e282b877ee4ceb59b31cb28'
    C=mean([v[i]for i in root['base']]);loops={i:(j,k)for j,rr in enumerate(root['loops'])for k,i in enumerate(rr)};rootids=set(loops)|set(root['base'])
    def grade(p):
        ok,h,_,_=ground.ray_cast(Vector((p.x,p.y,4.)),Vector((0,0,-1)),distance=12.);assert ok;return float(h.z)
    def record(p):return dict(world_m=list(p),actual_height_above_grade_m=float(p.z-grade(p)),actual_radius_from_bole_center_m=math.hypot(p.x-C.x,p.y-C.y))
    edge=collections.defaultdict(list)
    for i,f in enumerate(F):
        for a,b in zip(f,f[1:]+f[:1]):edge[tuple(sorted((a,b)))].append(i)
    def face_normal(f):
        V0=[v[i]for i in F[f]];n=sum((a.cross(b)for a,b in zip(V0,V0[1:]+V0[:1])),Vector((0,0,0)));assert n.length>1e-15;return n.normalized()
    def neighborhood(i):
        n=face_normal(i);angles=[]
        for a,b in zip(F[i],F[i][1:]+F[i][:1]):
            for j in edge[tuple(sorted((a,b)))]:
                if j==i:continue
                p0=face_normal(j);angles.append(dict(adjacent_face=j,shared_edge=[a,b],actual_dihedral_deg=math.degrees(math.acos(max(-1.,min(1.,n.dot(p0)))))))
        return angles
    T0=Matrix(cam['matrix']);di=-T0.to_3x3().col[2];di.normalize();scale=cam['ortho_scale'];out=[];sectors=set();near_faces=set()
    for label,x,y,rgb in PIX:
        origin=T0@Vector((((x+.5)/432-.5)*scale,(.5-(y+.5)/432)*scale,-cam['clip_start']))
        ok,p0,n0,ix,ob,_=S.ray_cast(dg,origin,di,distance=20.);scene=None
        if ok:scene=dict(object=getattr(ob,'original',ob).name,face_index=int(ix),actual_hit=record(p0),actual_camera_dot=float(n0.dot(-di)))
        hits=[];at=origin
        for j in range(3):
            p0,n0,ii,dist=T.ray_cast(at,di,20.)
            if p0 is None:break
            i=indices[ii];f=F[i];r0=[loops[a]for a in f if a in loops]
            if label.startswith('root')and r0:sectors.update(k for j,k in r0)
            if label in ('upper-fork','lower-seat'):near_faces.add(i)
            hits.append(dict(face_index=i,vertex_indices=list(f),depth_m=float((p0-origin).dot(di)+cam['clip_start']),actual_hit=record(p0),actual_normal_world=list(n0),actual_normal_dot_camera=float(n0.dot(-di)),actual_source_root_loops=r0,actual_V11_new_fork_vertex=any(a>=53395 for a in f),actual_adjacent_surface_angles=neighborhood(i)))
            at=p0+di*.00005
        out.append(dict(region=label,pixel=[x,y],actual_png_rgb=list(rgb),actual_scene_hit=scene,actual_target_wood_hits=hits))
    # Grade crossing and true transverse rib section at actual root rays,
    # sample complete top surface faces rather than only ring vertices.
    selected=set()
    for k in sectors:
        selected.update((k+j)%root['sides']for j in range(-2,3))
    profile=[]
    for k in sorted(selected):
        rows=[]
        for j,rr in enumerate(root['loops']):
            x=v[rr[k]];l=v[rr[(k-1)%root['sides']]];r=v[rr[(k+1)%root['sides']]]
            rows.append(dict(ring=j,**record(x),left_height_above_grade_m=float(l.z-grade(l)),right_height_above_grade_m=float(r.z-grade(r)),actual_transverse_shoulder_width_m=(r-l).length))
        profile.append(dict(angular_section=k,actual_ring_rows=rows))
    surfaces=[]
    for t,i in zip(tris,indices):
        if not set(t)<=rootids:continue
        angle={loops[a][1]for a in t if a in loops}
        if not angle&selected:continue
        p0,p1,p2=[v[i]for i in t]
        for j in range(13):
            for k in range(13-j):
                p=p0*(j/12)+p1*(k/12)+p2*((12-j-k)/12);z0=p.z-grade(p);surfaces.append((math.hypot(p.x-C.x,p.y-C.y),float(z0)))
    assert surfaces and profile and near_faces
    def radius(threshold):return max((r for r,h in surfaces if h>=threshold),default=0.)
    result=dict(scope='Actual V11 matched root/proximal upper-fork source pixel/ray and ring profile evidence only. No artistic acceptance or source write.',native_sha256=MASTER,stock_sha256=STOCK,actual_optical_receipt_sha256=EXP,actual_native_RGB_sha256=RGB,actual_camera=cam,actual_all_53505_world_vertex_sha256=h.hexdigest(),actual_exact_root_selected_lateral_sections=profile,actual_root_continuous_surface_samples=len(surfaces),actual_root_selected_surface_radial_exposure_m={str(t):radius(t)for t in(0.,.003,.010,.020)},actual_pixel_rows=out,actual_wood_face_normal_adjacency_count=len(near_faces),actual_scene_and_source_restored=True)
finally:ev.to_mesh_clear()
S.frame_set(initial);S.camera=initialcam;bpy.context.view_layer.update();assert A['camera_digest'](S)==z['actual_exact_original_camera_sha256']and G.V11Fields(V,bpy,s,pure,o,g)==exact and sha(master)==MASTER
with OUT.open('x')as f:json.dump(result,f,sort_keys=True,indent=2);f.write('\n')
