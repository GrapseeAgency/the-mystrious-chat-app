"""Independently combine final verification; no Blender writes."""
import sys,json,hashlib,math
from pathlib import Path
p=Path(sys.argv[1]);A=p/'Audit';out=A/'Verification-Summary.json'
R=lambda z:json.loads(z.read_text())
rec={}
for n in ('Studio','Profile'):
 b=R(A/f'{n}-Build.json')
 audits=[R(A/f'{n}-{k}.json')for k in ('small','scaffold','orchard','mature')]
 expected=b['output_sha256']
 assert all(q['target_sha256']==expected and q['source_sha256']==b['published_input']for q in audits)
 with (p/b['output_name']).open('rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()==expected
 r=b['records'];O=[q for a in audits for q in a['samples']]
 assert len(O)==66 and len({f['frame']for f in O})==65
 assert sum(f['frame']==57.5 for f in O)==2  # repeated shared baseline across the two audit scopes
 h={q['frame']:q for a in audits for q in a['samples'] if 'matched_exact_original_ids'in q}
 assert len(h)==13 and sum(a['matched_exact_original_ids']for a in h.values())==4341
 assert all(0.<=q['source_shader_seed']<=1. for q in r)
 movers=[-1000.*q['support_settle_m']for q in r if q['support_settle_m']<0.]
 rec[n]=dict(body=expected,exact_parent=b['published_input'],native_checks=len(O),distinct_native_dates=len({f["frame"]for f in O}),
  true_donor_instances=len(r),recorded_ages=len(h),largest_transfer_element_delta=max(q['largest_handoff_matrix_element_delta']for q in h.values()),
  adjusted_suspended_blades=len(movers),max_vertical_settling_mm=max(movers,default=0.),
  unchanged_original_cage=audits[0]['exact_original_data'],
  handoff_frames_and_counts={k:q['matched_exact_original_ids']for k,q in sorted(h.items())},
  later_original_young_gaps={str(q['frame']):q['carried']for q in O if q['frame'] in (72,92,177,197,1332,1352)})
 assert sorted([q['frame']for q in O if q['frame']>=1382])==[1382,1403,1447,1456,1522,1567,1623,1688,1702]
x,y=[R(A/f'{n}-Build.json')for n in ('Studio','Profile')]
key=lambda r:(r['year'],r['bank'],r['id'],r['template'])
assert {key(r)for r in x['records']}=={key(r)for r in y['records']}
s=R(A/'Matched-Optics.json')
assert s['current_sha256']==rec['Studio']['body']
out.write_text(json.dumps(dict(views=rec,unchanged_canonical_optics=True,matched_photo_readback=s['captures'],same_donor_ids_studio_and_profile=True,
               result='A real originally landed subset across all thirteen earlier winters; original same tree and adult seasonal controls.',scope='Measured native sampled data only. No mobile runtime, field-decay or general collision claim.'),indent=2)+'\n')
print(json.dumps(rec,indent=2))
