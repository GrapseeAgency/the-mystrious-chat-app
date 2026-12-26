"""Pure native author contract for the exact V16.4/V16.5 same-tree annual
vegetative grafts. Bind actual source topology and all Blender stored mesh
attribute domains, old key positions and old face/corner/edge identities.
Do not mutate actual source or execute Blender. Future native material
copy must use a temporal metric chart only on the newly growing tissue."""
import sys,json,hashlib,math,collections,runpy,struct,importlib.util
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;BASE=HERE.parent
V12='f619f322f3820785b36a4d72781c186896182923ac07bdd8bf73a0c2bbadd693'
V15='f0d8461bda7a45198c55a0e486c380fe08e254259a0bc506ab63d1a56cbd3e84'
CCON='ac341c4afe1acc07c1cb6fe551f7b6775b3fa339634ef2c7750b2d3197e3c433'
GRAFT='595ec7c31d3bd6b99daf31a65dc1f6db208b75916cf99f1b42ba575d9d004b30'
DORM='d26df0c3495f0f11ebe4fef8a9403fb2dad3f5555c8329eebe97448988d91678'
OFFSET='f88b4b3cc071c87ef7925ae10c2909b3e1fc0351af201b2385878ae0a8b092ac'
CAL='b635607a1d69e689dc0fd01bb1340a5ab59d12aa8f935ef853c727b10f4e88f7'
def H(b):return hashlib.sha256(b).hexdigest()
def disk(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def js(o):return (json.dumps(o,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def rd(p,h):assert disk(p)==h;return p.read_bytes()
def load(n,p,h):
    assert disk(p)==h;s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def arr(x):return np.asarray(x,'<f4')
def read_native():
    v=BASE/'japanese-maple/native-author-guarded-adult-year-v12-material-binding-fixed/Japanese-Maple-Adult-Year-V12.blend';assert disk(v)==V12
    h=BASE/'maple-metadata-proof/clean_native_fileselect_metadata.py';assert disk(h)=='b62e1ede164119e498151aa16ccf327d4380c71eb4415ac8aa6ad617dcad365d'
    P=load('exact_v12_stored_SD',BASE/'maple-v12-adult-phenology-source-v1/maple_v12_phenology_source.py','9e897e2ebd1c21c625deb73b01bf07fe8b6e64da8a724c89efe60b821f63491f');a=runpy.run_path(str(h),run_name='verified_annual_native_SD');r=P.Reader.__new__(P.Reader);r.raw=a['decode'](v);r.blocks=list(a['blocks'](r.raw));d=next(x for x in r.blocks if x[0]==b'DNA1');r.N,r.T,r.S,r.SS=a['sdna'](r.raw[d[-2]:d[-1]]);r.index=collections.defaultdict(list)
    for b in r.blocks:
        if b[2]:r.index[b[2]].append(b)
    r.layout={};wood=r.obj('OBMaple V11 · organic living fork and roots');mesh,counts=r.mesh(wood);assert counts==(53505,99797,49971,199594);fields={}
    defs={10:('<f4',1),48:('<f4',3),50:('u1',1),46:('<i4',2),11:('<i4',1)}
    for k,n in zip(('vdata','edata','pdata','ldata'),counts):
        off=mesh[-2]+r.fields('Mesh')[k][0];nl=struct.unpack_from('<i',r.raw,off+r.fields('CustomData')['totlayer'][0])[0];lay=r.one(r.ptr(off),'CustomDataLayer');D={}
        for i in range(nl):
            x=lay[-2]+120*i;name=r.raw[x+32:x+100].split(b'\0',1)[0].decode();ty=struct.unpack_from('<i',r.raw,x)[0];dt,width=defs[ty];size=np.dtype(dt).itemsize*n*width;padded=(size+3)//4*4;raw=r.data(r.ptr(x+104),padded)[:size];D[name]=(ty,np.frombuffer(raw,dt).reshape(n,width).copy())
        fields[k]=D
    assert set(fields['vdata'])=={'Maple V9 original birth','Maple V9 adult local radius','Maple V9 rest height above actual grade','position','Maple V9 rest position','Maple V11 living metric axial and circular chart','.select_vert'}
    assert set(fields['edata'])=={'.edge_verts','.select_edge'}and set(fields['pdata'])=={'.select_poly','sharp_face'}and set(fields['ldata'])=={'.corner_vert','.corner_edge'}
    offsets=np.frombuffer(r.data(r.ptr(mesh[-2]+r.fields('Mesh')['*poly_offset_indices'][0]),(counts[2]+1)*4),'<i4');cv=fields['ldata']['.corner_vert'][1][:,0];ce=fields['ldata']['.corner_edge'][1][:,0];E=fields['edata']['.edge_verts'][1]
    F=[tuple(map(int,cv[i:j]))for i,j in zip(offsets[:-1],offsets[1:])];assert all(len(f)in (3,4,5,6,8,64) for f in F)
    for i,f in enumerate(F):
        a=offsets[i]
        assert all(set(E[ce[a+j]])=={v,f[(j+1)%len(f)]}for j,v in enumerate(f))
    # Native one unique actual cortical material. All old face assignments
    # implicit default (no material_index layer); verify actual slot pointer.
    mcount=struct.unpack_from('<h',r.raw,mesh[-2]+r.fields('Mesh')['totcol'][0])[0];assert mcount==1
    ptr=r.field_ptr(mesh,'**mat');b=r.index[ptr][0];assert b[1]==8;material=r.name(r.one(r.ptr(b[-2]),'Material'))[2:]
    K,poses=r.mesh_poses(mesh,counts[0]);return fields,F,E,dict(material=material,original_pose_names=list(poses),original_source_pose_hashes=[H(x.tobytes())for x in poses.values()],original_face_offsets=H(offsets.tobytes()))
def main(out):
    assert not out.exists();src=BASE/'japanese-maple';g0=src/'adult-vegetative-renewal-v164-expectations';V=src/'root-and-growth-combined-source-v15-expectations';r23=src/'v13-curved-root-rib-v23-expectations'
    Q=json.loads(rd(g0/'annual-shoot-grafts-and-seats.json',GRAFT));calendar=json.loads(rd(src/'adult-vegetative-calendar-v165-expectations/source-proof.json',CAL));assert calendar['actual_all256_distinct_existing_prototype_new_leaf_flight_source_plans']and calendar['actual_true_new_wood_all64_shoots_persist_to_winter'];C=json.loads(rd(BASE/'maple-root-and-growth-combined-native-v15/combined-native-contract.json',CCON))
    W=np.frombuffer(rd(V/'root-and-persistent-growth-combined-wood-poses.f32',V15),'<f4').reshape(15,53505,3);D=np.frombuffer(rd(g0/'annual-shoot-dormant-added-15-source-poses.f32',DORM),'<f4').reshape(15,2496,3);delta=np.frombuffer(rd(g0/'annual-shoot-new-full-mature-offsets.f32',OFFSET),'<f4').reshape(2496,3)
    A=np.concatenate((W,D),axis=1);rest=A[-1].copy();full=rest.copy();full[53505:]+=delta;shape=np.asarray([H(x.tobytes())for x in W]);assert list(shape)==C['actual_exact_15_combined_wood_pose_hashes']
    fields,F,E,old=read_native();Fnew=[tuple(x)for x in Q['exact_new_complete_wood_faces']];R={int(k):[tuple(v)for v in x]for k,x in Q['exact_original_face_replacements'].items()};Fwalk=[];powners=[];oldmap=[];cursor=0
    for i,f in enumerate(F):
        row=R.get(i,[f]);assert Fnew[cursor:cursor+len(row)]==row
        Fwalk.extend(row);powners.extend([i]*len(row));oldmap.append(cursor if i not in R else -1);cursor+=len(row)
    assert Fwalk==Fnew and len(R)==64 and len(Fnew)==52531
    edges={tuple(sorted(map(int,e))):i for i,e in enumerate(E)};assert len(edges)==len(E)
    oldedge=set(edges);allnew=set(tuple(sorted((x,y)))for f in Fnew for x,y in zip(f,f[1:]+f[:1]));assert oldedge<=allnew
    ex=np.asarray(list(E)+sorted(allnew-oldedge),'<i4');eidx={tuple(sorted(map(int,e))):i for i,e in enumerate(ex)};assert len(eidx)==len(ex)
    cverts=np.asarray([v for f in Fnew for v in f],'<i4');cedges=np.asarray([eidx[tuple(sorted((x,y)))]for f in Fnew for x,y in zip(f,f[1:]+f[:1])],'<i4');counts=collections.Counter(map(int,cedges));assert len(counts)==len(ex) and all(n==2 for n in counts.values())
    # Actual preserved old original corner witness, in the exact old order
    # for every unaffected face. Replacements have explicit old face IDs.
    off0=np.r_[0,np.cumsum([len(f)for f in F])];off1=np.r_[0,np.cumsum([len(f)for f in Fnew])];cv0=fields['ldata']['.corner_vert'][1][:,0];ce0=fields['ldata']['.corner_edge'][1][:,0]
    for i,j in enumerate(oldmap):
        if j>=0:
            assert np.array_equal(cverts[off1[j]:off1[j+1]],cv0[off0[i]:off0[i+1]])and np.array_equal(cedges[off1[j]:off1[j+1]],ce0[off0[i]:off0[i+1]])
    pts=fields['vdata'];restname='Maple V9 rest position';chartname='Maple V11 living metric axial and circular chart';gradename='Maple V9 rest height above actual grade';birthname='Maple V9 original birth';radiusname='Maple V9 adult local radius'
    bx={restname:W[-1],chartname:np.frombuffer(rd(r23/'root-rest-bark-chart.f32','a7872eabcdcdc2e1399e0c84b4d6c4e996395aa20770685aeac9f447334585a8'),'<f4').reshape(-1,3),gradename:np.frombuffer(rd(r23/'root-rest-grade.f32','44cf64845136028b38bedb69583f36a5cd494445fe6d917638d56ed2ea2ca9f8'),'<f4').reshape(-1,1),'position':W[0]}
    P={};source_rows=Q['exact_new_dormant_source_barycentric_rows'];assert len(source_rows)==2496
    ids=np.asarray([x['source_old_triangle_vertex_ids']for x in source_rows]);bary=np.asarray([x['source_exact_barycentric']for x in source_rows],'f8');assert np.max(abs(bary.sum(1)-1.))<1e-12 and bary.min()>0.
    errors={}
    for name,(ty,x) in pts.items():
        if ty==50:
            assert name=='.select_vert';P[name]=np.concatenate((x,np.zeros((2496,1),'u1')))
            continue
        assert H(x.tobytes())==C['actual_exact_declared_native_source_fields'][name]['actual_old_stored_f32_sha256'];x=bx.get(name,x);assert H(x.tobytes())==C['actual_exact_declared_native_source_fields'][name]['actual_new_stored_f32_sha256'];tail=np.einsum('ij,ijk->ik',bary,x[ids].astype('f8'));y=arr(tail);errors[name]=float(np.max(abs(y.astype('f8')-tail)))
        if name=='position':assert np.array_equal(y,D[0]);y=D[0]
        if name==restname:assert np.array_equal(y,D[-1]);y=D[-1]
        P[name]=np.concatenate((x,y));assert P[name][:53505].tobytes()==x.tobytes()
    for j in range(15):
        pred=arr(np.einsum('ij,ijk->ik',bary,W[j,ids].astype('f8')));assert np.array_equal(pred,D[j])
    # Future metric source fields are explicitly separate, original bark
    # chart/age/radius/grade remain exact at dormant and on every old vertex.
    future_chart=P[chartname].copy();future_rest=full.copy();future_radius=P[radiusname][:,0].copy();future_birth=P[birthname][:,0].copy()
    # Actual pre-existing soil/terrain grade reconstructed by same V16.5
    # exact-scene reader; new grown metric values not visual masks.
    V165=load('same_terrain_reader',BASE/'maple-adult-vegetative-calendar-v165/prove_all_annual_shoots_and_leaf_flights.py','b1cabb688df3d0322b078c16fb8f7b79509d0d61297ea320cf7988e9ece5a242');_,grade,terrainv,terrainf=V165.prototype_and_grade();assert terrainv==calendar['actual_source_terrain_stored_position_sha256']and terrainf==calendar['actual_source_terrain_topology_sha256']
    future_grade=P[gradename][:,0].copy();future_grade[53505:]=arr(full[53505:,2]-grade(full[53505:]))
    phase=np.zeros(len(full),'<f4');birth=np.zeros(len(full),'<f4');finish=np.zeros(len(full),'<f4');blend=np.zeros(len(full),'<f4');arcrows=[]
    for S in Q['shoots']:
        rs=[S['actual_new_real_parent_welded_socket_ring']]+S['actual_new_6_vertex_cambial_growth_rings'];ii=np.asarray([v for ring in rs for v in ring]);assert len(ii)==39;phase[ii]=S['source_bud_phase']+1;birth[ii]=S['actual_living_new_annual_shoot_birth'];finish[ii]=S['actual_living_new_annual_shoot_full'];oldc=future_chart[rs[0]].mean(0);cent=np.asarray([full[r].mean(0)for r in rs]);arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(cent.astype('f8'),axis=0),axis=1))];arcrows.append(float(arc[-1]))
        # Thin new actual annual tissue. Leave socket ring0 exact parent
        # bark fields; ramp tissue from existing parent collar into leaf node.
        for k,ring in enumerate(rs[1:],1):
            r=np.linalg.norm(full[ring].astype('f8')-cent[k],axis=1);theta=np.arange(6)*math.tau/6.+S['axis']*.317;future_chart[ring]=arr(np.c_[oldc[0]+r*np.cos(theta),oldc[1]+r*np.sin(theta),np.full(6,float(oldc[2])+arc[k])]);future_radius[ring]=arr(r);future_birth[ring]=1.;blend[ring]=min(1.,k/2.)
    assert np.count_nonzero(phase)==2496 and np.count_nonzero(blend)==2304
    assert np.array_equal(future_chart[:53505],P[chartname][:53505])and np.array_equal(future_radius[:53505],P[radiusname][:53505,0])and np.array_equal(future_birth[:53505],P[birthname][:53505,0])
    # Full field buffers are exact candidate-author recipes, no native writes.
    B={'all-15-old-and-new-dormant-coordinates.f32':A.astype('<f4'),'annual-new-face-source-id.i32':np.asarray(powners,'<i4'),'original-face-new-index.i32':np.asarray(oldmap,'<i4'),'new-edges-old-prefix-exact.i32':ex,'new-corner-vertex.i32':cverts,'new-corner-edge.i32':cedges,'new-face-offset.i32':off1.astype('<i4'),'new-select-edge.u8':np.r_[fields['edata']['.select_edge'][1][:,0],np.zeros(len(ex)-len(E),'u1')],'new-select-face.u8':fields['pdata']['.select_poly'][1][powners,0],'new-sharp-face.u8':fields['pdata']['sharp_face'][1][powners,0],'annual-growth-phase.f32':phase,'annual-growth-birth-frame.f32':birth,'annual-growth-full-frame.f32':finish,'annual-tissue-chart-blend.f32':blend,'annual-future-metric-chart.f32':future_chart,'annual-future-rest-position.f32':future_rest,'annual-future-grade.f32':future_grade,'annual-future-radius.f32':future_radius,'annual-future-birth.f32':future_birth}
    rows=[]
    for i,(n,a) in enumerate(P.items()):
        z=f'point-field-{i:02d}.'+('u8'if a.dtype==np.dtype('u1')else'f32');B[z]=a;rows.append(dict(name=n,file=z,type=str(a.dtype),component_count=a.shape[1],original_preserved_bytes=53505*a.shape[1]*a.dtype.itemsize,original_prefix_sha256=H(a[:53505].tobytes()),new_complete_field_sha256=H(a.tobytes())))
    result=dict(scope='Exact additive annual V16.5 native topology/metric field contract, no Blender or source mutation. Existing faces/edge/vertex IDs and attributes proven; original host faces only the 64 physical welded donor sockets replaced.',source_V12_exact_sha256=V12,source_V15_exact_pending_native_wood_sha256=V15,source_V16_4_graft_sha256=GRAFT,source_V165_all_365_date_proof_sha256=CAL,actual_source_native_original_mesh=old,actual_original_counts=[53505,len(E),len(F),len(cv0)],actual_continuous_new_counts=[len(full),len(ex),len(Fnew),len(cverts)],actual_old_53505_vertex_id_and_old_99797_edge_id_prefix_exact=True,actual_original_49907_unchanged_face_and_corner_rows_exact=len(F)-len(R),actual_removed_original_quads_exact_64=len(R),actual_new_closed_oriented_edge_incidence_two=True,actual_all_15_2496_dormant_source_barycentric_coordinates_exact_f32=True,actual_all_original_float_vector_and_bool_domains_preserved=True,actual_dormant_extended_field_barycentric_f32_encoding_error=errors,actual_all_new_annual_wood_metric_arc_totals_minmax_m=[min(arcrows),max(arcrows)],actual_original_material_must_be_kept_exact=True,actual_future_replacement_material_requires_equivalent_copied_original_inputs_at_dormancy_and_growth_blended_metric_values_only_on_new_tissue=True,actual_future_native_verify_full_stock_face_corner_edge_mapping_required=True,actual_future_native_verify_original_prebirth_rendering_required=True,actual_actual_native_or_visual_acceptance=False,actual_native_point_field_recipe=rows,local_source_caches=[])
    out.mkdir(mode=0o700)
    for n,a in B.items():
        z=out/n;raw=a.tobytes();z.write_bytes(raw);result['local_source_caches'].append(dict(name=n,bytes=len(raw),sha256=H(raw)))
    z=out/'source-proof.json';z.write_bytes(js(result));print(disk(z),z.stat().st_size,result['actual_continuous_new_counts'],errors,flush=True)
if __name__=='__main__':assert len(sys.argv)==2;main(Path(sys.argv[1]))
