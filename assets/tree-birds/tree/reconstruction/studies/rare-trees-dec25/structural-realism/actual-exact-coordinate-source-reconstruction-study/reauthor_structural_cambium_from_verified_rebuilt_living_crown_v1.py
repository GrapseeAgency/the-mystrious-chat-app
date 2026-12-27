"""Distinct JAC V3 / SILK V4 full structural reconstruction source.

Old historical scene author remains immutable and its exact historical bytes
are not claimed recovered. Actual newly reconstructed V2/V3.1 native stock
must independently prove the same raw coordinate inputs, content/source
owner actions and donor identity. Archived corrected ring arrays and prior
precompute receipt MUST be full byte-identical original numeric archive.
Replay the exact original structural artist code with reconstructed-parent
custody assertions in place of historical original native-path asserts.
Old original precompute/array checks remain intact. This is full editable
source anatomy/season revision reconstruction, not final mature art.
"""
from pathlib import Path
import ast,hashlib,json,sys
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
import reconstruct_archived_prior_wood_key_coordinates_v1 as source

ORIGINAL=("structural-realism/persian-jacaranda-reviewed-v4-v3/author_structural_continuity.py","7cf5d5c7e9eda25c99c6eb28f362ad9c9ff9a72fd5dc48f4d089aa0309b3a83b")
HIST={
"jac":("cerrado-jacaranda-study","cerrado-jacaranda-study/v3-structural-native-author-attempt1/cerrado-jacaranda-native-v3-living-junctions.author.json","965c6144f57c91de20395476b50e6e3a07f470dcbe6ba601ec972a36c0ca1220"),
"silk":("persian-silk-tree","persian-silk-tree/v4-structural-clean-native-source/persian-silk-tree-native-v4-living-junctions.author.json","0a3e26294e3e515e4f386295730d66b7a4dd160e7cdacc31755472db6c856dbe")
}
def compare_identity(old,new):
    names=('species','status','seed','full_profile_camera','native_macro_optics','summary','stable_axis_history','real_leaf_traits','leaf_anchor_witnesses','flower_anchor_witnesses','fruit_anchor_witnesses','life_camera_rows','physical_pose_frames')
    matches={n:old[n]==new[n]for n in names};assert all(matches.values()),[n for n,x in matches.items()if not x]
    return matches
def bind_new_stock(root,sp,P,SHA,STOCK,stock_sha):
    assert source.sha(P)==SHA and source.sha(STOCK)==stock_sha and Path(bpy.data.filepath).resolve()==P
    R=json.loads(STOCK.read_bytes());A=json.loads(P.with_suffix('.author.json').read_bytes())
    assert R['species']==sp and R['actual_rebuilt_master_sha256']==SHA==A['sha256']
    assert R['actual_rebuilt_author_sha256']==source.sha(P.with_suffix('.author.json'))
    assert R['actual_complete_rebuilt_living_crown_stock_pass'] and R['all_actual_native_prior_original_coordinate_keys_exact'] and R['actual_original_historical_native_binary_recovery_not_claimed']
    q=source.PINS[sp];pr=source.bound(root,q['receipt']);p=json.loads(pr.read_bytes())
    assert R['actual_native_wood_axes']==q['total_axes'] and R['actual_native_shape_keys']==q['total_keys']
    assert all(w['axis']==i and w['actual_old_native_raw_coordinate_sha256']==p['axes'][i]['exact_old_coordinate_bytes_sha256'] for i,w in enumerate(R['actual_native_source_wood_key_rows']))
    assert R['actual_native_source_max_owner_location_error_m']==0.
    archive=pr.parent/p['array_archive_filename']
    assert archive.is_file()and not archive.is_symlink()and archive.stat().st_size==p['array_archive_bytes']
    assert source.sha(archive)==p['array_archive_sha256']==q['expected_ring_archive']
    assert source.sha(root/source.PINS[sp]['author'][0])==q['author'][1]
    return R,pr,archive

def patch_artist_exact_reconstruction(T):
    # The original historical receipt/array validation remains unchanged.
    # Only exact native provenance assertions are exchanged for independently
    # verified new reconstruction stock pin checks. Use exact AST string match
    # and require every one exactly once; all other artist code untouched.
    text={
      "assert sha(P) == pin['master'] and sha(Apath) == pin['author']":"assert sha(P) == NEW_PARENT_SHA and sha(Apath) == NEW_AUTHOR_SHA",
      "assert sha(P.parent / 'neutral-factory-ui-identity-proof.json') == pin['clean']":"assert VERIFIED_STOCK['actual_original_historical_native_binary_recovery_not_claimed'] and VERIFIED_STOCK['actual_complete_rebuilt_living_crown_stock_pass']",
      "assert sha(P.parent / 'independent-stock-reopen-v1/native-reopen.json') == pin['reopen']":"assert sha(STOCK_PATH) == STOCK_SHA and VERIFIED_STOCK['actual_rebuilt_master_sha256'] == NEW_PARENT_SHA",
      "assert sha(P.parent / 'independent-stock-reopen-v1/actual-live-taper-and-bed.json') == pin['taper']":"assert VERIFIED_STOCK['all_actual_native_prior_original_coordinate_keys_exact'] and VERIFIED_STOCK['actual_native_source_max_owner_location_error_m'] == 0.0",
      "assert A['sha256'] == pin['master'] and A['species'] == pin['species']":"assert A['sha256'] == NEW_PARENT_SHA and A['species'] == pin['species']",
      "assert sha(P) == pin['master'] and sha(PRE) == PRE_SHA and (sha(ARRAYS) == pre['array_archive_sha256'])":"assert sha(P) == NEW_PARENT_SHA and sha(PRE) == PRE_SHA and sha(ARRAYS) == pre['array_archive_sha256']",
    }
    counts={k:0 for k in text}
    for i,n in enumerate(T.body):
        if isinstance(n,ast.Assert):
            k=ast.unparse(n)
            if k in text:
                T.body[i]=ast.parse(text[k]).body[0];counts[k]+=1
    assert all(v==1 for v in counts.values()),counts
    # Distinct provenance only; archived old historical pins still used for the
    # immutable source precompute receipt checks. Avoid a false 'old native
    # master recovered' field in the new native content record.
    matches={}
    for n in ast.walk(T):
        if isinstance(n,ast.keyword)and n.arg in ('exact_prior_native_master_sha256','exact_prior_native_author_sha256'):
            old=n.arg
            n.arg=old.replace('prior_native','verified_reconstructed_prior_native')
            n.value=ast.Name(id='NEW_PARENT_SHA' if 'master' in old else 'NEW_AUTHOR_SHA',ctx=ast.Load())
            matches[old]=matches.get(old,0)+1
    assert matches=={'exact_prior_native_master_sha256':1,'exact_prior_native_author_sha256':1}
    insert=[i for i,n in enumerate(T.body)if isinstance(n,ast.Expr) and isinstance(n.value,ast.Call) and ast.unparse(n.value.func)=='write_json' and 'OUT.with_suffix' in ast.unparse(n.value)]
    assert len(insert)==1
    T.body.insert(insert[0],ast.parse("A['distinct_structural_reconstruction_provenance']=PROVENANCE").body[0])
    return ast.fix_missing_locations(T)

if __name__=='__main__':
    sp,parent,sha,stock,stock_sha,out,args=sys.argv[sys.argv.index('--')+1:]
    assert args=='ROOT_COORDINATED_CONTENT_BOUND_STRUCTURAL_RECONSTRUCTION_ONLY' and sp in HIST
    root=Path(__file__).resolve().parents[2];P=Path(parent).resolve();STOCK=Path(stock).resolve();OUT=Path(out).resolve()
    assert not OUT.exists()and not OUT.with_suffix('.author.json').exists()and OUT!=P
    R,PRE,ARRAYS=bind_new_stock(root,sp,P,sha,STOCK,stock_sha)
    p=source.bound(root,ORIGINAL);A=source.sha(P.with_suffix('.author.json'))
    slug,hist_path,hist_pin=HIST[sp]
    historical=source.bound(root,(hist_path,hist_pin))
    prov=dict(scope='Distinct native reconstructed V3/V4 source, no original historical native byte claim. Original full raw coordinate input and corrected-ring archive recovered byte-exact; exact actual new reconstructed native stock bound; archived structural artist source unchanged except input provenance binding/correct new provenance field names.',
        source_archived_structural_artist_sha256=ORIGINAL[1],verified_reconstructed_prior_native_master_sha256=sha,verified_reconstructed_prior_native_author_sha256=A,verified_reconstructed_prior_stock_sha256=stock_sha,
        original_historical_corrected_ring_archive_sha256=source.sha(ARRAYS),original_historical_precompute_receipt_sha256=source.sha(PRE),original_historical_structural_author_sha256=hist_pin)
    T=patch_artist_exact_reconstruction(ast.parse(p.read_bytes()))
    ns={"__name__":"distinct_reconstructed_structural_native_artist","__file__":str(p),"NEW_PARENT_SHA":sha,"NEW_AUTHOR_SHA":A,"VERIFIED_STOCK":R,"STOCK_PATH":STOCK,"STOCK_SHA":stock_sha,"PROVENANCE":prov}
    orig=sys.argv;sys.argv=[str(p),'--',slug,str(OUT),str(PRE),source.sha(PRE)]
    try:exec(compile(T,str(p),'exec'),ns)
    finally:sys.argv=orig
    old=json.loads(historical.read_bytes());new=json.loads(OUT.with_suffix('.author.json').read_bytes())
    matched=compare_identity(old,new)
    assert source.sha(OUT)==new['sha256'] and new['distinct_structural_reconstruction_provenance']==prov
    actual=new['structural_living_junction_revision'];original=old['structural_living_junction_revision']
    # Critical prior actual source independent metrics/camera remain as actually
    # authored, even with different native binary lineage. Exact all actual
    # coordinate archive was applied by original author logic.
    critical=['original_actor_identities_unchanged','existing_wood_axes_retained','existing_absolute_key_blocks_structurally_corrected','exact_offline_corrected_array_archive_sha256','camera_native_action_sha256','key_space_geometry_dates','maximum_supported_parent_seat_gap_m','maximum_child_base_to_parent_rms_radius_ratio','maximum_primary_branch_center_displacement_from_prior_m','root_toes_with_actual_visible_middle_top','root_toes_with_buried_distal_tip','existing_leaf_flower_and_fruit_actors_reseated','authored_node_seat_max_key_residual_m','early_compound_leaf_posture_actions_adjusted','native_zero_size_visibility_hinge_counts','existing_understory_blades_height_adjusted','maximum_actual_soil_key_relief_m']
    matches={k:actual[k]==original[k]for k in critical}
    assert all(matches.values()),[k for k,v in matches.items()if not v]
    result=dict(scope='New native reconstructed exact archived V3/V4 structural source artist. All actual source owner/organ geometry/camera/age witness fields and original historical artist critical coordinate/phase metrics match. Original native binary not recovered, later realism source and independent stock/optics pending.',species=sp,actual_new_structural_native_master_sha256=new['sha256'],actual_new_structural_native_author_sha256=source.sha(OUT.with_suffix('.author.json')),actual_new_structural_native_bytes=new['nbytes'],historical_original_author_witness_matches=matched,historical_actual_structural_metrics_matches=matches,original_native_binary_recovered=False,provenance=prov)
    (OUT.parent/'actual-distinct-structural-native-reconstruction-receipt.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(result,ensure_ascii=False),flush=True)
