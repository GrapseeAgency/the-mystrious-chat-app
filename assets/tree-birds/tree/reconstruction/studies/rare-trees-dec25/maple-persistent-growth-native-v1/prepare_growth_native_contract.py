"""Pure exact native V12 SDNA input contract for source-proven early growth.
Read only the immutable current V12 source, previous V11 donor and already
sealed correction. Actual object and shape-key identities, unchanged old
mature second-year source, no native Blender execution or binary transfer.
"""
import hashlib,json,sys,runpy,collections,importlib.util
from pathlib import Path
import numpy as np
BASE=Path(__file__).resolve().parent.parent;HERE=Path(__file__).resolve().parent
V12='f619f322f3820785b36a4d72781c186896182923ac07bdd8bf73a0c2bbadd693';AUTH='0012c9254b8eb28d90d691f54753a93748a61c471b39fc0a274db63cc9c548b6';STOCK='d1b9629f883de650a280bd88fe2dd9d4d3bb64c0ba0f6b54d9cfa7c437d95a65';SOURCE='95a847ca4147d02236ff52b4589e1ab18bc4d41f3599638df8d60fffee98baee';INTER='86349989cfff52270ef514f75ee941d3d9e80a18cf09040b4b81102e0c000f29';G='c6595461c519527320392a91714580f222bb6ded4ce25dc4a2b8e02cfddc03d9';P12='9e897e2ebd1c21c625deb73b01bf07fe8b6e64da8a724c89efe60b821f63491f';HELPER='b62e1ede164119e498151aa16ccf327d4380c71eb4415ac8aa6ad617dcad365d'
def H(b):return hashlib.sha256(b).hexdigest()
def disk(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(n,p):
    s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m

def derive():
    g=BASE/'maple-persistent-growth-candidate-v1/maple_growth_transport_source.py';assert disk(g)==G;T=load('old_exact_growth',g);x=T.authority();L=x['L'];anc=x['anc'];assert len(L)==len(anc)==1040
    S=BASE/'japanese-maple/persistent-growth-transport-study-v1';assert disk(S/'source-proof.json')==SOURCE and disk(S/'intermediate-source-proof.json')==INTER;old=json.loads((S/'source-proof.json').read_bytes());proof=json.loads((S/'intermediate-source-proof.json').read_bytes());assert old['actual_source_correction_ready_for_native_review']and proof['actual_actual_source_intermediate_geometry_candidate_ready_for_review']
    root=BASE/'japanese-maple/native-author-guarded-adult-year-v12-material-binding-fixed';master=root/'Japanese-Maple-Adult-Year-V12.blend';assert disk(master)==V12 and disk(root/'author-proof.json')==AUTH and disk(root/'verify-source/proof.json')==STOCK
    author=json.loads((root/'author-proof.json').read_bytes());assert author['native_sha256']==V12 and author['actual_spring_flower_count']==584 and len(author['detached_wing_actors'])==398
    pure=BASE/'maple-v12-adult-phenology-source-v1/maple_v12_phenology_source.py';assert disk(pure)==P12;P=load('v12_actual_sdna_reader',pure);helper=BASE/'maple-metadata-proof/clean_native_fileselect_metadata.py';assert disk(helper)==HELPER
    r=P.Reader.__new__(P.Reader);a=runpy.run_path(str(helper),run_name='verified_v12_growth_sdna_readonly');r.raw=a['decode'](master);r.blocks=list(a['blocks'](r.raw));d=next(n for n in r.blocks if n[0]==b'DNA1');r.N,r.T,r.S,r.SS=a['sdna'](r.raw[d[-2]:d[-1]]);r.index=collections.defaultdict(list)
    for u in r.blocks:
        if u[2]:r.index[u[2]].append(u)
    r.layout={}
    wood=r.obj('OBMaple V11 · organic living fork and roots');wo,counts=r.mesh(wood);assert counts==(53505,99797,49971,199594);WK,W=r.mesh_poses(wo,53505);leaf=r.obj('OBOpposite leaf pairs · authored mounts');lm,counts=r.mesh(leaf);assert counts==(3306,0,0,0);LK,LL=r.mesh_poses(lm,3306)
    assert list(W)==list(x['poses']) and list(LL)==list(x['leaf']['poses']) and all(np.array_equal(v,x['poses'][n])for n,v in W.items())and all(np.array_equal(v,x['leaf']['poses'][n])for n,v in LL.items())
    ad=r.obj('OBV12 adult year two · true existing leaf stations');am,cnt=r.mesh(ad);assert cnt==(3306,0,0,0);AK,adult=r.mesh_poses(am,3306);assert list(adult)==list(LL) and all(H(v.tobytes())==q['new_source_shape_sha256']for v,q in zip(adult.values(),json.loads((BASE/'japanese-maple/v12-adult-phenology-source-proof.json').read_bytes())['actual_new_adult_leaf_pose_records']))
    NW=np.fromfile(S/'wood-poses.f32','<f4').reshape(15,53505,3);NL=np.fromfile(S/'original-leaf-poses.f32','<f4').reshape(27,3306,3);assert np.array_equal(NW[-1],list(W.values())[-1])and np.array_equal(NW[0],list(W.values())[0])and np.array_equal(NL[0],list(LL.values())[0])and all(np.array_equal(v,z)for v,z in zip(list(LL.values())[14:],NL[14:]))
    # Original f88 two exact prior repaired seats remain actual exact bytes.
    f88=list(W).index('Authored pose 088');exact=[]
    for i in (88,195):
        off,n,s=L[i];ids=list(range(off+2*s,off+4*s));assert all(np.array_equal(NW[f88,j],W['Authored pose 088'][j])for j in ids);exact+=ids
    moved=set(old['actual_translated_axes_including_exact_descendants']);assert min(moved)>=208 and not {0,3,18,88,195}&moved
    objects=sorted(r.name(z)[2:]for z in r.blocks if z[0]==b'OB\0\0');assert len(objects)==453 and len(set(objects))==453 and sum(n.startswith('V12 wing ')for n in objects)==398
    rootids=x['P']['root']['base']+sum(x['P']['root']['loops'],[])+[x['P']['root']['bottom']];assert len(rootids)>0
    for v,z in zip(W.values(),NW):assert np.array_equal(v[rootids],z[rootids])
    q=dict(scope='Exact stored V12 original wood, old leaf carrier, separate second-year adult carrier, all 453 object IDs, former attached/root/mature source and candidate geometry contract; no native execution.',source_V12_sha256=V12,source_V12_author_sha256=AUTH,source_V12_static_sha256=STOCK,source_verified_growth_sha256=SOURCE,source_every_early_frame_sha256=INTER,actual_all_453_original_object_names=objects,actual_old_wood_object=r.name(wood)[2:],actual_old_leaf_object=r.name(leaf)[2:],actual_separate_adult_leaf_object=r.name(ad)[2:],actual_old_wood_mesh_name=r.name(wo)[2:],actual_old_leaf_mesh_name=r.name(lm)[2:],actual_separate_adult_leaf_mesh_name=r.name(am)[2:],actual_original_15_wood_key_names=list(W),actual_original_27_old_leaf_key_names=list(LL),actual_exact_original_wood_pose_hashes=[H(v.tobytes())for v in W.values()],actual_exact_original_leaf_pose_hashes=[H(v.tobytes())for v in LL.values()],actual_exact_new_15_wood_pose_hashes=[H(v.tobytes())for v in NW],actual_exact_new_27_leaf_pose_hashes=[H(v.tobytes())for v in NL],actual_exact_unmodified_separate_adult_leaf_pose_hashes=[H(v.tobytes())for v in adult.values()],actual_exact_original_wood_action=r.action(WK),actual_exact_original_earlier_leaf_action=r.action(LK),actual_exact_original_adult_leaf_action=r.action(AK),actual_1040_original_axis_layout=L,actual_1040_original_axis_ancestry=anc,actual_109_to_transport_axis_indices=sorted(moved),actual_original_shared_root_vertex_ids=rootids,actual_former_f88_fixed_original_seat_vertex_ids=exact)
    return q
if __name__=='__main__':
    assert len(sys.argv)==2;out=Path(sys.argv[1]);assert out==HERE/'native-contract.json'and not out.exists();q=derive()
    with out.open('x')as f:json.dump(q,f,sort_keys=True,indent=2);f.write('\n')
    print(out,disk(out),out.stat().st_size)
