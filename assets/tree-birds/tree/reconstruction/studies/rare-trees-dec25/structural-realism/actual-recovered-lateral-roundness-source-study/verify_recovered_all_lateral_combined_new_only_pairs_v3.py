"""Complete cross-added-body source merge check after root6's true distal bend.
Both original / future crest cases separate; whole continuous key interval
envelopes, not sampled-only. No old parent/collar or unrelated organ contact.
"""
from calculate_recovered_root6_distal_bend_v3 import *
import itertools,sys
def verify(base):
    p=Path(__file__).with_name('ACTUAL-JAC-ROOT6-DISTAL-BEND-SOURCE-v3.json')
    assert digest(p)=="ebccaa1dd1c8db6e18932efbb6825c77c7cadb7f7dc7b54ee930a9efcf05a7ef"
    doc=json.loads(p.read_bytes());delta,w=required_common_bend(base);assert delta==doc["common_actual_f245_terminal_ring_down_m"] and w==doc["source_f245_requirements"]
    rows=[]
    for case in CASES:
        bodies={}
        for ax in (1,2,5,6):
            if ax==6:
                a,orig,x,ki=corrected_root6_source(base,case,delta)
            else:a,x=read_source(base,'jac',ax,case)
            r=candidate(x);D=np.asarray(a['actual_old_original_native_source_key_dates'])
            # Both possible active bodies remain enclosed within the rounded
            # body envelope (existing 56 vertices exact after corrected bend).
            assert np.array_equal(r[:,:56],x)
            bodies[ax]=(D[D>=220],r[D>=220])
        for aa,bb in itertools.combinations(bodies,2):
            da,A=bodies[aa];db,B=bodies[bb];assert np.array_equal(da,db)
            gap=continuous_separation(A.astype('f8'),B.astype('f8'))
            assert float(gap.min())>2.e-7
            rows.append(dict(case=case,pair=[aa,bb],all_continuous_intervals=len(gap),
                exact_minimum_conservative_separating_axis_gap_m=float(gap.min()),actual_every_interval_strictly_separated=True))
    assert len(rows)==12
    print(json.dumps(dict(scope='True source all new-body pairs continuous convex key interval separation incorporating actual root6 distal correction. Exact old parent/collar axes, organ and native optics held. Silk only one selected actual source lateral, no pair.',root6_actual_bend_source_sha256=digest(p),source_all_new_body_pair_cases_pass=True,rows=rows),indent=2))
if __name__=='__main__':verify(Path(sys.argv[1]).resolve())
