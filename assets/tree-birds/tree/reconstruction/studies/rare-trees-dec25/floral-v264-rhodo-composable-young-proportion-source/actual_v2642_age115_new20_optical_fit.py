"""Real compact earlier living Rhodo age115 (future display180 maps to
old115.607) on future independently verified old-clock V2642 with actual
20 fixed lower evergreen leaf actors, old135 retention and local bark.
Direct actual source-age view NOT final mapped clock. Original full true
body and all living objects frame, no hidden or crop source."""
import ast,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent
def _sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
OLD_GEO=ROOT/'floral-v24731-rhododendron-future-optical-prep/render_rhododendron_v24731_true_f180_current_fit.py'
OLD_FIT=D/'actual_old_age115_whole_young.py'
def fit_current_actual(source_ns,scene,core,soil,stored,spec,slug,stock):
 if _sha(OLD_GEO)!='6efc583fe736a31f13e44ca9c39e567fd4ce7d10aa4cba2a0c553327581316be' or _sha(OLD_FIT)!='9f3002aa20e285e2fc55fdf0375279d1da757267a4cafe11d07d25312ee5b908':raise RuntimeError('exact approved source optical fit changed')
 n=dict(source_ns);n['F']=115;n['ROOT']=ROOT;t=ast.parse(OLD_FIT.read_text());fn=next(x for x in t.body if isinstance(x,ast.FunctionDef)and x.name=='whole_young')
 # Earlier source whole_young requires original old prior context
 # identity. Retain that exact requirement, report derivative distinct.
 exec(compile(ast.fix_missing_locations(ast.Module(body=[fn],type_ignores=[])),str(OLD_FIT),'exec'),n)
 oldspec=dict(spec);oldspec['master']='8915716d147a68f3860437f54f823e1d7f5904ecb45470811eb5743293695f4d';cam,q=n['whole_young'](scene,core,soil,stored,oldspec,slug,stock)
 expected=stock['actual_new_20_native_source_scope']['actual_new_native_old_clock_source_support_world_rows'];ids={r['node']for r in expected};shown={r['node_id']:r for r in q['actual_native_old_apical_individuals'] if r['node_id']>=26000}
 n['need'](len(expected)==len(ids)==20 and set(shown)==ids and all(r['actual_old_native_scale']>.05 for r in shown.values()),'actual 20 genuine new early evergreen leaves must be visible at old biological age115')
 n['need'](q['actual_native_visible_counts_by_type']['V24 attached juvenile leaf ']==117 and q['actual_native_old_meristem_count']==1 and q['actual_visible_resting_buds']==0 and q['actual_exposed_connected_body_points_in_projection']>1000 and 2.<q['actual_live_body_wood_bounds']['max_m'][2]<3.,'actual specific physically younger compact old-age body and lower retention census differs')
 ma=core.data.materials[0];bark=ma.node_tree.nodes
 n['need'](ma.get('v263_actual_young_rho_local_age_source')and len([x for x in bark if x.label=='V263 actual early local bark relief'])==1 and scene['v2642_actual_new20_true_fixed_early_evergreen_native_pairs']==20 and scene['v2642_original_global_source_clock_still_unretimed'],'actual new local younger bark source or physical old clock native metadata differs')
 q['actual_independent_new20_visible_early_leaf_ids']=sorted(shown);q['actual_new_fixed_lower_native_leaf_count']=len(shown);q['actual_new_fixed_lower_native_leaf_world_bounds']=[shown[k]for k in sorted(shown)];q['actual_old_prior_native_117_low_retained_leaves_visible']=117;q['actual_living_bark_local_age_gate_present']=True;q['actual_future_display_frame_is_not_yet_retimed']=True;q['actual_revised_source_unretimed_old_biological_age_frame']=115;q['actual_comparison_old_source_reference_sha256']=oldspec['master'];q['scope']='Actual separate V2642 original physical-clock f115 with all20 genuine new lower living leaf actors. Actual compact earlier real tree anatomy and new bark current fit. Not retimed display f180, not full film or optical acceptance.'
 return cam,q
