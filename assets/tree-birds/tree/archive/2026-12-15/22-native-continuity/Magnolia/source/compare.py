"""Compare both complete archived native readbacks and first-year evidence."""
from pathlib import Path
import json,sys,hashlib
d=Path(__file__).resolve().parents[1]
base=Path(sys.argv[1]).resolve()
digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text())
single=read(d/'first-year-control.json')
terminal=read(d/'terminal.json')
history=read(d/'continuity.json')
master=digest(d/'Magnolia-First-Wood.blend')
left=read(base/'verification.json')
right=read(d/'verification.json')
assert master==right['fileSHA256']==single['editable_SHA256']==history['output_SHA256']
assert history['input_SHA256']==digest(base/'Magnolia-Silk.blend')
assert left.keys()==right.keys()
equal=[k for k in left if left[k]==right[k]]
assert set(left)-set(equal)=={'fileSHA256'}
data=dict(editable=master,previous_file=history['input_SHA256'],silk_report=digest(base/'verification.json'),
          new_report=digest(d/'verification.json'),matched_report_fields=equal,omitted=['fileSHA256'],
          description='Parsed reports agree except the native-file hash. The parent report predates the published path cleanup. Source cage and packed texture checks use the actual published parent. Live contact denotes mesh intersection anywhere on the leaf and bearer. For the initially embedded lateral only, parity at its heel is tested by four outgoing rays.')
for code in ['01','04']:
 q=single[code];v=q['frames']
 joins=[f for f in v.values() if 'arm_skin_crosses' in f]
 assert q['matched']==q['petioles_sampled']
 assert all(x['arm_heel_inside_or_touching'] for x in joins)
 assert max(q['winter']['f1144_to_f1145_wood_max_millimetres'])<.000005
 cap=terminal[code]
 reopened=[x['terminal_contact']for x in v.values() if 'terminal_contact' in x]
 assert len(cap)==95 and all(x['new_intersections']for x in cap)
 assert len(reopened)==17 and min(reopened)>0
 assert len(right[code]['almanac']['calendar'])==24
 assert all(set(year['days'])==set(('1','78','182','287','365')) for year in right[code]['almanac']['calendar'])
 data[code]=dict(first_season_dates=len(v),terminal_direct=sum(1 for x in cap if x['new_intersections']),terminal_reopened=len(reopened),live_contacts=q['matched'],side_joins=len(joins),surface_intersections=sum(int(x['arm_skin_crosses'])for x in joins),dormant_seats=q['winter']['winter_organs'],inherited_calendar_samples=120)
(d/'comparison.json').write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
print('Matched parent readbacks and all sampled first-year contacts.')
