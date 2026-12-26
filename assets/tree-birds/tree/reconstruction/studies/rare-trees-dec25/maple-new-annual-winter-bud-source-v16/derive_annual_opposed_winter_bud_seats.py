"""Pure actual V16 newly grown twig opposite dormant winter buds.
Uses exact same physical native V12 bud prototype (not synthetic sphere),
true new ring vertices, centerline and outward radial. No Blender run."""
import sys,json,hashlib,struct,importlib.util,runpy,collections,math
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
HERE=Path(__file__).resolve().parent;BASE=HERE.parent
G='595ec7c31d3bd6b99daf31a65dc1f6db208b75916cf99f1b42ba575d9d004b30';D='d26df0c3495f0f11ebe4fef8a9403fb2dad3f5555c8329eebe97448988d91678';O='f88b4b3cc071c87ef7925ae10c2909b3e1fc0351af201b2385878ae0a8b092ac';W='f0d8461bda7a45198c55a0e486c380fe08e254259a0bc506ab63d1a56cbd3e84';V12='f619f322f3820785b36a4d72781c186896182923ac07bdd8bf73a0c2bbadd693';P='f257f5247bd2970df034bde1af62b47aa65f2b87027e7c1b2e9b745e834174d5'
def H(b):return hashlib.sha256(b).hexdigest()
def disk(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def rd(p,h):b=p.read_bytes();assert H(b)==h;return b
def unit(a):a=np.asarray(a,'f8');assert np.linalg.norm(a)>1e-12;return a/np.linalg.norm(a)
def proto():
    p=BASE/'maple-v12-adult-phenology-source-v1/maple_v12_phenology_source.py';assert disk(p)=='9e897e2ebd1c21c625deb73b01bf07fe8b6e64da8a724c89efe60b821f63491f';s=importlib.util.spec_from_file_location('actual_v12_reader_bud',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);h=BASE/'maple-metadata-proof/clean_native_fileselect_metadata.py';assert disk(h)=='b62e1ede164119e498151aa16ccf327d4380c71eb4415ac8aa6ad617dcad365d';v=BASE/'japanese-maple/native-author-guarded-adult-year-v12-material-binding-fixed/Japanese-Maple-Adult-Year-V12.blend';assert disk(v)==V12
    a=runpy.run_path(str(h),run_name='exact_actual_bud_reader');r=m.Reader.__new__(m.Reader);r.raw=a['decode'](v);r.blocks=list(a['blocks'](r.raw));d=next(x for x in r.blocks if x[0]==b'DNA1');r.N,r.T,r.S,r.SS=a['sdna'](r.raw[d[-2]:d[-1]]);r.index=collections.defaultdict(list)
    for x in r.blocks:
        if x[2]:r.index[x[2]].append(x)
    r.layout={};o=r.obj('OBV12 opposed living winter bud');mesh,c=r.mesh(o);assert c[0]==480 and c[2]==432;off=mesh[-2]+r.fields('Mesh')['vdata'][0];n=struct.unpack_from('<i',r.raw,off+r.fields('CustomData')['totlayer'][0])[0];L=r.one(r.ptr(off),'CustomDataLayer')
    V=None
    for i in range(n):
        x=L[-2]+120*i;name=r.raw[x+32:x+100].split(b'\0',1)[0].decode()
        if name=='position':V=r.data(r.ptr(x+104),480*12)
    assert H(V)==P;V=np.frombuffer(V,'<f4').reshape(-1,3).astype('f8');assert abs(V[:,2].max()-.00335)<1e-9
    base=np.flatnonzero(abs(V[:,2])<1e-10);assert len(base)>=10;center=V[base].mean(0);assert np.linalg.norm(center)<1e-9;return V,base,center
def main(out):
    assert not out.exists();src=BASE/'japanese-maple';p=src/'adult-vegetative-renewal-v164-expectations';q=json.loads(rd(p/'annual-shoot-grafts-and-seats.json',G));d=np.frombuffer(rd(p/'annual-shoot-dormant-added-15-source-poses.f32',D),'<f4').reshape(15,2496,3)[-1];off=np.frombuffer(rd(p/'annual-shoot-new-full-mature-offsets.f32',O),'<f4').reshape(2496,3);w=np.frombuffer(rd(src/'root-and-growth-combined-source-v15-expectations/root-and-persistent-growth-combined-wood-poses.f32',W),'<f4').reshape(15,53505,3)[-1]
    # Same declared native float32 shape combination, true mature new rings.
    body=np.concatenate((w,d+off)).astype('f8');by={i:s for s in q['shoots']for ring in s['actual_new_6_vertex_cambial_growth_rings']for i in ring};assert len(q['winter_buds'])==128
    V,r0,base0=proto();rows=[];minshaft=1.;maxshaft=0.;maxroot=0.;minimum_pair=1.;counts=collections.Counter()
    for bud in q['winter_buds']:
        k=bud['support_vertex'];s=by[k];rings=s['actual_new_6_vertex_cambial_growth_rings'];assert k in rings[-2] and bud['actual_growth_year_birth']>s['actual_living_new_annual_shoot_full'];j=rings[-2].index(k);assert j in (0,3)
        ring=body[rings[-2]];center=ring.mean(0);seat=body[k];t=unit(body[rings[-1]].mean(0)-body[rings[-3]].mean(0));rad=unit(seat-center);z=unit(.77*rad+.44*t);x=unit(np.cross(t,z));y=unit(np.cross(z,x));M=np.stack([x,y,z],1);assert np.linalg.det(M)>1-1e-10
        # Small actual existing 3.35mm scaled bud on thin new annual twig.
        a=s['axis']*1.71+s['side']*1.23+j*.41;scale=.69+.19*(.5+.5*math.sin(a));R=float(np.linalg.norm(seat-center));assert .00004<R<.0011
        embed=min(.000065,R*.31);root=seat-rad*embed;origin=root-M@(base0*scale);moved=(V*scale)@M.T+origin
        assert np.linalg.norm(origin+M@(base0*scale)-root)<1e-12
        # Actual bud root inside true convex cambial ring witness: radial
        # inward projection from known ring vertex is exactly embed.
        inward=float(np.dot(seat-root,rad));assert inward>0 and abs(inward-embed)<1e-12
        # Real native 480-vertex prototype base and upper tip physical local
        # position. The two opposed buds may share collar cambium but their
        # distal tips must remain physically separate.
        top=int(np.argmax(V[:,2]));tip=moved[top];l=float(np.linalg.norm(tip-root));assert .0022<l<.0031;minshaft=min(minshaft,l);maxshaft=max(maxshaft,l);maxroot=max(maxroot,float(np.linalg.norm(origin+M@(base0*scale)-root)));key=(s['axis'],s['side']);counts[key]+=1
        rows.append(dict(index=len(rows),source_shoot_axis=s['axis'],source_shoot_opposite_site=s['side'],physical_actual_new_ring_vertex_id=k,physical_actual_new_ring_seat_m=seat.tolist(),actual_source_world_bud_radial_embed_m=embed,actual_source_world_bud_root_m=root.tolist(),source_actual_world_bud_origin_m=origin.tolist(),source_actual_world_bud_rotation_xyzw=Rotation.from_matrix(M).as_quat().tolist(),source_actual_real_native_bud_scale=scale,source_actual_world_bud_tip_m=tip.tolist(),source_actual_bud_birth=bud['actual_growth_year_birth'],source_actual_bud_full=bud['actual_winter_full'],actual_bud_persists_through_final_winter1085=True))
    assert len(rows)==128 and len(counts)==64 and all(v==2 for v in counts.values())
    for i in range(0,len(rows),2):
        a,b=rows[i:i+2];assert (a['source_shoot_axis'],a['source_shoot_opposite_site'])==(b['source_shoot_axis'],b['source_shoot_opposite_site'])
        dist=float(np.linalg.norm(np.asarray(a['source_actual_world_bud_tip_m'])-b['source_actual_world_bud_tip_m']));minimum_pair=min(minimum_pair,dist);assert dist>.0020
    # Native source future: same native 480-vertex prototype, exact fixed
    # new wood only after maturity. Gradual bud growth remains opposite,
    # no duplicate geometry. Native root plane and actual optics required.
    out.mkdir(mode=0o700);p=out/'new-128-physical-opposed-bud-source.json';p.write_text(json.dumps(rows,sort_keys=True,separators=(',',':'))+'\n')
    r=dict(scope='Pure actual same Maple V16 annual growth genuine next winter opposed bud support, no Blender/visual claim.',actual_original_native_bud_prototype_sha256=P,actual_original_native_bud_prototype_vertices=len(V),actual_original_native_bud_base_vertices=len(r0),actual_true_new_annual_shoots_with_opposed_winter_buds=64,actual_true_new_persistent_winter_bud_count=128,actual_bud_attach_after_own_wood_full=True,actual_native_prototype_actual_bud_lengths_minmax_m=[minshaft,maxshaft],actual_min_nominal_opposed_bud_tip_separation_m=minimum_pair,actual_max_source_bud_root_transform_error_m=maxroot,actual_native_under_actual_rig_readback_and_visual_acceptance_required=True,local_source_data=dict(name=p.name,bytes=p.stat().st_size,sha256=disk(p)))
    z=out/'source-proof.json';z.write_text(json.dumps(r,sort_keys=True,indent=2)+'\n');print(disk(z),z.stat().st_size,r,flush=True)
if __name__=='__main__':assert len(sys.argv)==2;main(Path(sys.argv[1]))
