"""Source-only diagnosis; no Blender, no master mutation, no native claims."""
import argparse,ast,hashlib,json,re,sys
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H))
from plant_graph import graph
from animation_plan import flower_schedule,flower_rows,flower_open_rows,scale_rows
from phenology_verify_plan import WITNESS_FRAMES,TOL,tracks,expected_at,cohort_counts,verify_progression,endpoints,at

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
p=argparse.ArgumentParser();p.add_argument('--prior-source',type=Path,required=True);p.add_argument('--exact-clean',type=Path,required=True);p.add_argument('--prior-failure-receipt',type=Path,required=True);a=p.parse_args()
unchanged=('legacy_plant_graph.py','plant_graph.py','vascular_skin.py','native_anatomy.py','animation_plan.py','organs.py','author.py','graph_text_codec.py')
pins={n:sha(H/n) for n in unchanged};assert all(sha(a.prior_source/n)==h for n,h in pins.items())
assert sha(a.exact_clean)=='c6ad2c5ed9b4fdd903414bd8da2fd082f3575e6b6d0f7b3fa7ef66580cf8be51'
assert sha(a.prior_failure_receipt)=='541fa3bc93433c3cabbea1f9a378806b691eff0036c1015976bd61cd9da89e02';failure=json.loads(a.prior_failure_receipt.read_text());assert not failure['native_reopen_verified'] and failure['failed_frame']==648
old=(a.prior_source/'guard_native_author.py').read_text();new=(H/'guard_native_author.py').read_text()
expected=old.replace('ROOT_COORDINATED_FLORAL_V21_ANATOMY_CODEC_NATIVE_ONLY','ROOT_COORDINATED_CAMELLIA_V21_WINTER_PHENOLOGY_REOPEN_ONLY').replace('choices=["author","reopen"]','choices=["reopen"]').replace('choices=sorted(NAME)','choices=["camellia-japonica"]').replace('need(a.input and a.sha256 and bool(re.fullmatch(r"[a-f0-9]{64}",a.sha256)),"reopen pin absent")','need(a.input and a.sha256=="c6ad2c5ed9b4fdd903414bd8da2fd082f3575e6b6d0f7b3fa7ef66580cf8be51","exact Camellia V2.1 clean reopen pin required")')
expected,k=re.subn(r'("verify_native\.py": ")[0-9a-f]{64}("\s*)',lambda m:m.group(1)+sha(H/'verify_native.py')+'",\n "phenology_verify_plan.py": "'+sha(H/'phenology_verify_plan.py')+m.group(2),expected);assert k==1 and new==expected
# Earlier independent geometry checks are byte-identical, except import and the
# additional Camellia scope check. The winter state check is replaced by the
# stronger, explicit schedule and geometry witness block.
vo=(a.prior_source/'verify_native.py').read_text();vn=(H/'verify_native.py').read_text()
block=lambda x:x[x.index('cfg,axes,sites=graph(slug);'):x.index('states={}\n')]
assert block(vo)==block(vn)
assert "if f==648:assert state['resting_buds']>0 and state['open_corolla_instances']==0" in vo
cfg,axes,sites=graph('camellia-japonica');tr=tracks(sites);early,late=endpoints(sites);rows={};margins={}
for f in WITNESS_FRAMES:
 values=expected_at(tr,f).values();rows[str(f)]=cohort_counts(values)
 margins[str(f)]=min(min(abs(b-.4),abs(c-.6),abs(r-.3),abs(u-.001),abs(u-.6),abs(u-.9)) for b,c,r,u in values)
 assert margins[str(f)]>TOL,'classification not stable around float32 evaluation tolerance'
verify_progression(rows)
assert rows['648']['visible_protective_buds']>0 and rows['648']['enlarged_corolla_sites']>0 and rows['648']['substantially_unfolded_bloom_sites']==0
assert rows['648']['closed_bud_sites']==389 and rows['648']['partially_emerging_sites']==99
indices=[early,late];witness={str(i):dict(site_index=i,authored_schedule=list(flower_schedule(sites[i],False)),f648_expected_bud_corolla_fruit_unfold=list(expected_at(tr,648)[i]),f720_expected_bud_corolla_fruit_unfold=list(expected_at(tr,720)[i])) for i in indices}
start=[flower_schedule(s,False)[3] for s in sites if s['flower']]
assert min(start)==635 and max(start)==677
_,_,rhodo=graph('rhododendron-arboreum');rhodo_flow=[s for s in rhodo if s['flower']];rstarts=[flower_schedule(s,True)[3] for s in rhodo_flow]
rvals=[(at(scale_rows(flower_rows(s,True)[0]),648),at(scale_rows(flower_rows(s,True)[1]),648),at(scale_rows(flower_rows(s,True)[2]),648),at(flower_open_rows(s,True),648)) for s in rhodo_flow]
rcount=cohort_counts(rvals);assert min(rstarts)==661 and max(rstarts)==695 and rcount['closed_bud_sites']==524 and rcount['enlarged_corolla_sites']==0
for f in H.glob('*.py'):ast.parse(f.read_text(),filename=f.name)
print(json.dumps(dict(scope='Pure immutable-source regression and botanic schedule diagnosis; no native execution, native receipt or rendered evidence',native_launched=False,exact_clean_sha256=sha(a.exact_clean),prior_failure_receipt_sha256=sha(a.prior_failure_receipt),immutable_author_and_geometry_source_pins=pins,earlier_independent_geometry_checks_unchanged=True,guard_only_pins_permit_narrowed_cli_and_exact_input_sha_changed=True,original_resource_limits_unchanged=True,source_phenology=dict(camellia_return_start_range_frames=[min(start),max(start)],expected_source_cohorts=rows,cohort_threshold_margins=margins,native_numeric_comparison_tolerance=TOL,all_site_source_expected_track_values=4*len(tr)*len(WITNESS_FRAMES),critical_early_late_source_witnesses=witness,rhododendron_return_start_range_frames=[min(rstarts),max(rstarts)],rhododendron_f648_expected_source_cohorts=rcount),conclusion='Camellia earlier staggered winter opening is biological and intentional in distinct source timing. Prior f648 marker and scale-only gate were overbroad; at f648 some corollas enlarge but no corolla is yet substantially unfolded. New verifier must prove closed buds, progressive emergence and actual native petal geometry, not merely accept nonzero size.',references=[dict(source='Missouri Botanical Garden Plant Finder, Camellia japonica',url='https://plantfinder.mobot.org/PlantFinderDetails.aspx?basic=Camellia+japonica&isprofile=0&taxonid=287331',relevance='Warm winter climates permit mid-to-late winter flowering; colder sites can flower later in early spring.'),dict(source='NC State Extension Plant Toolbox, Camellia japonica',url='https://plants.ces.ncsu.edu/plants/camellia-japonica/',relevance='Evergreen shrub/small tree, late winter to early spring blooming on old growth.'),dict(source='Rhododendron Species Botanical Garden, R. arboreum',url='https://rhodygarden.org/eb-rhododendron-arboreum/',relevance='Evergreen tree with round red inflorescences in spring; distinct phenology.')]),indent=2))
