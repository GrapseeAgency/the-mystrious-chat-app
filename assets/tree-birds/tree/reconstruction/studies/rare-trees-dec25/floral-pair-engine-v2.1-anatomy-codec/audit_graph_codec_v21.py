"""Source-only regression of exact V2 geometry and bounded JSON wrapping.
No Blender dependency, no native execution, no writes to either original scene.
Pass the prior source directory and private failure log as local read-only inputs.
Only the sanitized digest/stage witnesses are reported from that log.
"""
import argparse,ast,dataclasses,hashlib,importlib.util,json,re,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from plant_graph import graph,SPECIES
from graph_text_codec import encode_graph,check_stored_graph,bounded_record,canonical,sha,MAX_LINE

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(x,m):
 if not x:raise AssertionError(m)

def run_species(slug,old_codec):
 cfg,axes,sites=graph(slug);records=[dataclasses.asdict(x) for x in axes]
 original=dict(config=cfg,axes=records,sites=sites)
 compact=json.dumps(original,separators=(',',':'),ensure_ascii=True,allow_nan=False)
 decoded_compact=json.loads(compact)
 old_failure=False
 try:old_codec.encode_graph(cfg,axes,sites)
 except AssertionError:old_failure=True
 record_sizes=[len(json.dumps(x,separators=(',',':'),ensure_ascii=True)) for x in records]
 long_ids=[i for i,n in enumerate(record_sizes) if n+(i+1<len(records))>MAX_LINE]
 need(bool(long_ids) and old_failure,'actual long-axis regression did not reproduce V2 failure')
 doc,proof=encode_graph(cfg,axes,sites);stored=json.loads(doc)
 need(doc.replace('\n','')==compact,'compact JSON bytes changed')
 need(stored==decoded_compact,'full parsed graph data differed')
 need(canonical(stored)==canonical(decoded_compact),'canonical graph differed')
 need(check_stored_graph(doc,proof)==check_stored_graph(doc.rstrip('\n'),proof)==proof['canonical_graph_sha256'],'normal and trailing-LF-free readback failed')
 need(proof['max_line_chars']<=MAX_LINE,'native Text cap exceeded')
 for i in long_ids:
  row=records[i];wrapped=bounded_record(row);need(json.loads(wrapped)==decoded_compact['axes'][i] and max(map(len,wrapped.splitlines()))<=MAX_LINE,'polyline field record differed')
 # A fresh deterministic reconstruction (same unchanged graph functions)
 # must reproduce the complete canonical value used in native reopen.
 cfg2,axes2,sites2=graph(slug)
 other=dict(config=cfg2,axes=[dataclasses.asdict(a) for a in axes2],sites=sites2)
 need(sha(canonical(other))==proof['canonical_graph_sha256'],'fresh graph recreation differed')
 return dict(species=slug,taxon=cfg['taxon'],old_v2_line_cap_failure_reproduced=old_failure,axis_record_length_max_chars=max(record_sizes),axes_with_previously_overlong_records=len(long_ids),overlong_axis_ids=long_ids,polyline_points=sum(len(a.points) for a in axes),radius_values=sum(len(a.radii) for a in axes),all_config_axis_site_fields_exact=True,all_long_axis_polyline_records_exact=True,canonical_graph_reconstructed_exact=True,compact_json_sha256=sha(compact.encode('ascii')),bounded_json_sha256=sha(doc.encode('ascii')),**proof)

def main():
 p=argparse.ArgumentParser();p.add_argument('--prior-source',type=Path,required=True);p.add_argument('--failure-log',type=Path,required=True);a=p.parse_args()
 old=a.prior_source
 same=('legacy_plant_graph.py','plant_graph.py','vascular_skin.py','native_anatomy.py','organs.py','animation_plan.py','render_native.py')
 unchanged={n:digest(HERE/n) for n in same}
 need(all(digest(old/n)==h for n,h in unchanged.items()),'a geometry, growth, organ, shared anatomy or render source changed')
 old_auth=(old/'author.py').read_text();new_auth=(HERE/'author.py').read_text()
 expected=old_auth.replace('V2 Cambial anatomy — additive new native wooded skin, actual petal unfold, gradual rooted growth','V2.1 Cambial anatomy — V2 geometry and growth unchanged; bounded JSON record fix').replace('v2-Anatomy.blend','v2.1-Anatomy.blend')
 need(new_auth==expected,'native author changed beyond revision label and output name')
 old_guard=(old/'guard_native_author.py').read_text();new_guard=(HERE/'guard_native_author.py').read_text()
 expected_guard=old_guard.replace('v2-Anatomy.blend','v2.1-Anatomy.blend').replace('ROOT_COORDINATED_FLORAL_V2_ANATOMY_NATIVE_ONLY','ROOT_COORDINATED_FLORAL_V21_ANATOMY_CODEC_NATIVE_ONLY')
 for n in ('graph_text_codec.py','author.py','verify_native.py'):
  expected_guard,k=re.subn(r'("'+re.escape(n)+r'": ")[0-9a-f]{64}("\s*,?)',lambda m:m.group(1)+digest(HERE/n)+m.group(2),expected_guard);need(k==1,'pin replaced incorrectly')
 need(new_guard==expected_guard,'guard changed beyond exact pins, permit and output name')
 old_codec_spec=importlib.util.spec_from_file_location('prior_v2_graph_codec',old/'graph_text_codec.py');old_codec=importlib.util.module_from_spec(old_codec_spec);old_codec_spec.loader.exec_module(old_codec)
 # Escapes, Unicode, signs, exponent forms and long nested arrays are not split
 # within JSON scalar values. An indivisible oversized string is rejected.
 sample=dict(escaped='quoted " slash \\ newline\n unicode café 葉',points=[[i*1e-7,-i*3.14159, i+.125] for i in range(600)])
 encoded=bounded_record(sample)
 need(json.loads(encoded)==sample and encoded.replace('\n','')==json.dumps(sample,separators=(',',':'),ensure_ascii=True,allow_nan=False),'token wrapping changed JSON scalar syntax')
 need(max(map(len,encoded.splitlines()))<=MAX_LINE,'nested test exceeded line cap')
 oversized_rejected=False
 try:bounded_record('x'*(MAX_LINE+1))
 except ValueError:oversized_rejected=True
 need(oversized_rejected,'unsafe oversized indivisible value accepted')
 log=a.failure_log.read_bytes();text=log.decode('utf-8',errors='replace')
 marks=[json.loads(l[len('AUTHOR_STAGE '):]) for l in text.splitlines() if l.startswith('AUTHOR_STAGE ')]
 need('assert max(map(len,ls))<=MAX_LINE' in text and 'AssertionError' in text and marks[-1]['stage']=='axial_graph_text_begin','unexpected original failure proof')
 native_witness=dict(private_original_log_sha256=sha(log),private_original_log_bytes=len(log),raw_log_retained_not_copied=True,completed_native_source_stages=[m['stage'] for m in marks],last_completed_stage=marks[-1]['stage'],last_stage_elapsed_seconds=marks[-1]['elapsed_seconds'],failure='Graph codec original per-axis single line cap exceeded after complete native geometry authoring; no save or render',native_output_created=False)
 sources={x.name:dict(bytes=x.stat().st_size,sha256=digest(x)) for x in sorted(HERE.glob('*.py'))}
 for x in HERE.glob('*.py'):ast.parse(x.read_text(),filename=x.name)
 print(json.dumps(dict(scope='V2.1 pure codec regression only; no native launch, save, render, geometry or clock change',native_launched=False,prior_failure=native_witness,unchanged_geometry_clock_source_pins=unchanged,author_only_revision_and_filename_changed=True,guard_only_pins_permit_and_filename_changed=True,oversized_indivisible_json_token_rejected=True,synthetic_nested_escaped_scalar_roundtrip=True,source_pins=sources,species=[run_species(k,old_codec) for k in SPECIES]),indent=2))
if __name__=='__main__':main()
