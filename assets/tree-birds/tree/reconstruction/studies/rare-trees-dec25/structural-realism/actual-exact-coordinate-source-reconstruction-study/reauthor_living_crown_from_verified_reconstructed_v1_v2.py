"""Distinct reconstruction of exact original artist V2 Jac / V3.1 Silk source.

Do not alter the historical author files or bypass their exact old native-file
guards. A newly authored V1 scene is a DIFFERENT provenance chain. Require
its actual full independent stock receipt (all original wood keys, actual
radial replay, donor and actor source action evidence), the actual matching
new master and author bytes, and the independently recovered original prior
raw coordinate archive. Only then replay the exact frozen artist author code
with TWO literal old parent pins replaced by the new exact verified parent
pins. Explicitly re-label its parent provenance; original author logic stays
otherwise unchanged. Root-only native author, new output path, no render.
Historical original native .blend identities remain unavailable.
"""
from pathlib import Path
import ast,json,hashlib,sys
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
import reconstruct_archived_prior_wood_key_coordinates_v1 as source

OLD_PARENT={
"jac":("20df01f19937da3f24ee899e1fc1fb472fb65b0c14dc31c586d9d5c7a8d77189","7b84302f48d67bde2a4e713bfe05ed8ca85fd80610c46363c4c1894d9a14d69c"),
"silk":("a94f438b07a973c348087347268a35e6f1f525c4e4750b00e6bee9b236688e5d","87be691c0d69f432b433b86895383626e5a9bd63ac95cd5b6292deef6f9331be")}
def compare_creator_witness(old,new):
    # Native author receipts contain extra historical provenance/actual file
    # hash fields. Artist's complete source identities/biology/clock stay exact.
    names=('species','status','seed','full_profile_camera','native_macro_optics','summary','stable_axis_history','real_leaf_traits','leaf_anchor_witnesses','flower_anchor_witnesses','fruit_anchor_witnesses','life_camera_rows','physical_pose_frames')
    rows={k:old[k]==new[k] for k in names};assert all(rows.values()),[k for k,v in rows.items()if not v]
    return rows

def bind_new_parent(root,sp,P,SHA,stock_sha,raw,raw_sha):
    D=Path(__file__).resolve().parent
    R=D/f'actual-original-source-reauthor-{sp}-native-stock-v2'/'actual-native-reconstructed-original-stock-receipt.json'
    assert source.sha(R)==stock_sha
    r=json.loads(R.read_bytes())
    assert r['species']==sp and r['new_original_source_master_sha256']==SHA and source.sha(P)==SHA
    assert r['new_original_author_receipt_sha256']==source.sha(P.with_suffix('.author.json'))
    assert source.sha(raw)==raw_sha==r['exact_recovered_source_prior_raw_archive_sha256']
    assert r['complete_native_original_stock_scope_pass'] and r['all_original_wood_key_coordinate_matches'] and r['all_exact_radial_replay_prior_coordinate_matches'] and r['old_original_binary_scene_identity_not_claimed']
    assert r['all_actual_original_wood_axes_checked']==source.PINS[sp]['old_count']
    assert len(r['actual_native_true_leaf_flower_fruit_donor_rows'])==17 and r['actual_organ_source_native_max_location_error_m']==0.
    assert len(r['actual_original_source_unused_recipe_rows'])==4 and r['actual_original_source_unused_fruit_variant_ids']==[2,3]
    assert r['all_actual_original_fruit_actor_donor_assignments_exact'] and all(x['actual_native_linked_actor_count']==0 for x in r['actual_original_source_unused_recipe_rows'])
    assert len(r['actual_original_fruit_variant_counts'])==4 and sum(r['actual_original_fruit_variant_counts'].values())==r['actual_native_all_organ_owner_counts']['fruit']
    assert Path(bpy.data.filepath).resolve()==P and not bpy.data.libraries
    return R,r

def rewrite_pinned_artist_author(p,sp,SHA,author_sha,prov):
    old_master,old_author=OLD_PARENT[sp];T=ast.parse(p.read_bytes())
    replaced={old_master:0,old_author:0};kw_count=0
    for n in ast.walk(T):
        if isinstance(n,ast.Assert):
            # Exactly the two original input file SHA literals inside assert
            # nodes. No other old input source or geometry assertion modified.
            for q in ast.walk(n):
                if isinstance(q,ast.Constant) and q.value in replaced:
                    key=q.value;replaced[key]+=1;q.value=SHA if key==old_master else author_sha
        if isinstance(n,ast.keyword)and n.arg=='exact_neutral_original_parent_sha256':
            n.arg='exact_verified_reconstructed_original_parent_sha256';kw_count+=1
    assert set(replaced.values())=={1} and kw_count==1,(replaced,kw_count)
    # Add explicit provenance immediately before actual output author record
    # write; do NOT edit any prior source artist biology or geometry statements.
    insert=[]
    for i,n in enumerate(T.body):
        if isinstance(n,ast.With):
            q=n.items[0].context_expr
            if isinstance(q,ast.Call)and 'OUT.with_suffix' in ast.unparse(q) and 'author.json' in ast.unparse(q):
                insert.append(i)
    assert len(insert)==1
    line=ast.parse("A['distinct_reconstruction_provenance']=PROVENANCE").body[0]
    T.body.insert(insert[0],line);ast.fix_missing_locations(T)
    return T

if __name__=='__main__':
    sp,pp,master_sha,stock_sha,rawp,raw_sha,outp,args=sys.argv[sys.argv.index('--')+1:]
    assert args=='ROOT_COORDINATED_CONTENT_BOUND_LIVING_CROWN_RECONSTRUCTION_V2_ONLY'
    root=Path(__file__).resolve().parents[2]
    P=Path(pp).resolve();OUT=Path(outp).resolve();raw=Path(rawp).resolve()
    R,receipt=bind_new_parent(root,sp,P,master_sha,stock_sha,raw,raw_sha)
    assert OUT.parent.is_dir()and not OUT.exists()and not OUT.with_suffix('.author.json').exists()and OUT!=P
    q=source.PINS[sp];artist=source.bound(root,q['adapt']);old_author=source.bound(root,q['author'])
    prov=dict(scope="Distinct verified original-source V1 to living crown reauthor; historical original neutral native bytes not recovered. Exact artist source logic retained with new actual immutable reconstructed source owner and donor/geometry/clock stock binding.",source_original_artist_sha256=source.sha(artist),verified_new_original_native_master_sha256=master_sha,verified_new_original_author_sha256=source.sha(P.with_suffix('.author.json')),verified_new_original_native_stock_sha256=stock_sha,exact_original_prior_raw_coordinate_archive_sha256=raw_sha,published_original_historical_living_crown_author_sha256=source.sha(old_author))
    T=rewrite_pinned_artist_author(artist,sp,master_sha,prov['verified_new_original_author_sha256'],prov)
    env={"__name__":"distinct_content_bound_artist_reconstruction","__file__":str(artist),"PROVENANCE":prov}
    # The frozen original author reads exactly one output-path argument.
    orig=sys.argv;sys.argv=[str(artist),'--',str(OUT)]
    try:exec(compile(T,str(artist),'exec'),env)
    finally:sys.argv=orig
    new=json.loads(OUT.with_suffix('.author.json').read_bytes());old=json.loads(old_author.read_bytes())
    names=compare_creator_witness(old,new)
    assert new['distinct_reconstruction_provenance']==prov and source.sha(OUT)==new['sha256']
    result=dict(scope="Distinct living crown full native scene reconstructed from verified original V1, unchanged artist source geometry/anatomy actions. Every actual historical original author identity/biology/clock witness field matched. Independent native stock against actual recovered raw exact prior coordinate data remains required before structural correction.",species=sp,actual_new_living_crown_master_sha256=new['sha256'],actual_new_living_crown_master_bytes=new['nbytes'],actual_new_living_crown_author_sha256=source.sha(OUT.with_suffix('.author.json')),all_actual_historical_author_witnesses_match=names,original_historical_native_scene_byte_identity_not_claimed=True,provenance=prov)
    (OUT.parent/'living-crown-reconstruction-source-receipt.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(result,ensure_ascii=False),flush=True)
