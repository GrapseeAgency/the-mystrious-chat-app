"""Select quiet but visible load response on five original sites of each arm."""
from pathlib import Path
import json,re,sys
p=Path(sys.argv[1]);out=Path(sys.argv[2]);j=json.loads(p.read_text())
C=j['candidates'];assert j['affected_candidate_count']==179 and j['native_release_roles']=={'whole blossom':296,'banner':156}
hero='A · arm2.side2.shoot1__n6__raceme__9'
chosen={hero:C[hero]}
def arm(n):return int(re.search(r'arm([0-5])(?=[._])',n).group(1))
def branch(n):return n.split('__n')[0]
for a in range(6):
 possible=[k for k in C if arm(k)==a and min((C[k]['peak_estimated_deflection_mm'],))>=6. and k not in chosen]
 for k in sorted(possible,key=lambda x:(-C[x]['peak_estimated_deflection_mm'],not x.startswith('A · '),x)):
  if len([x for x in chosen if arm(x)==a])>=5:break
  if len([x for x in chosen if branch(x)==branch(k)])>=2:continue
  chosen[k]=C[k]
assert len(chosen)==30
for k,q in chosen.items():
 correction=min(1.,18.5/q['peak_estimated_deflection_mm'])
 q['coefficients']=[[f,v*correction]for f,v in q['coefficients']]
 q['final_amplitude_multiplier']=correction
 q['checked_frames']=sorted(set([q['peak_frame']-.5,q['peak_frame'],q['peak_frame']+.5]+[k1 for d in q['native_release_dates']for k1 in [d-2,d,d+.5]]))
q=chosen[hero]
frames=list(range(714,735,2));check={str(f):dict(q['coefficients'])[f]for f in frames}
j0={k:j[k]for k in ('parent_sha256','source_count','floret_count','native_release_roles','original_release_donors')}
j0.update(chosen=chosen,common_check_frames=[300,669,687,702,714,724,726,735,752,804,919,961,1012,1032,1054.5,1067,1075,1084],
          old_dedicated_flight_subject='Aoba • on air 151',proof=dict(axis=hero,frames=frames,expected_weights=check),
          scope='Five original trained racemes per arm; causal finite averaging of the existing native bend, moderated by original flower openness. No key time changes; exact fade to zero either side of the spring edits and in all known release windows.' )
out.write_text(json.dumps(j0,indent=1,ensure_ascii=False)+'\n')
print('CHOSEN',len(chosen),'native flower sockets',sum(len(v['flowers'])for v in chosen.values()),'guarded sites',sum(bool(q['native_release_dates'])for q in chosen.values()),'proof',hero,flush=True)
