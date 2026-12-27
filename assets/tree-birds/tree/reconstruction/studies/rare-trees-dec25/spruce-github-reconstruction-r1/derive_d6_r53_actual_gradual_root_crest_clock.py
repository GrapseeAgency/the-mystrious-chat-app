"""Distinct R53 source only: retain R52 bounded actual root shape targets,
raise physical root center crest gradually with true root growth.
No changes to any other source body, root shape, needle or soil."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
from juvenile_anchored_root_pose import smooth
def H(r):return hashlib.sha256(r).hexdigest()
def J(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def increment(a):return .0025*float(smooth((a-1.1)/1.7))*float(1-smooth((a-5.)/14.5))
def main(src,out):
    assert not out.exists();raw=(src/'derived-only-proof.json').read_bytes();p=json.loads(raw);assert p['actual_original_nonroot_r51_target_bytes_exact'];t=(src/'trunk-cambial-targets.f32').read_bytes();s=(src/'support-cambial-targets.f32').read_bytes();assert H(t)==p['actual_trunk_key_data_sha256'] and H(s)==p['actual_support_key_data_sha256']
    for r in p['actual_source_root_socket_rows']:
        r['actual_early_target_root_socket_z']=r['actual_young_target_root_socket_z'];r['actual_established_juvenile_target_root_socket_z']=r['actual_young_target_root_socket_z']+.0025;r['actual_root_crest_clock_years']=[1.1,2.8]
        for x in r['actual_root_source_rows']:
            a=x['age'];d=increment(a);x['actual_local_root_rig_z_delta_m']+=d;x['actual_root_tip_grade_m']+=d;x['actual_root_socket_grade_m']+=d
            if a>=19.5:assert d==0
    out.mkdir(mode=0o700);(out/'trunk-cambial-targets.f32').write_bytes(t);(out/'support-cambial-targets.f32').write_bytes(s);p.update(scope='R53 actual gradual root crest emergence on same bounded R52 source shape targets; measured soil plus 0.75mm early to3.25mm at2.8y, restores original root socket by19.5; all literal shape data same. Independent physical root source screen pending.',actual_parent_r52_derivation_sha256=H(raw),actual_all_r52_shape_target_bytes_exact=True,actual_early_root_crest_grade_target_m=.00075,actual_juvenile_root_crest_grade_target_m=.00325,actual_candidate_ready=False)
    (out/'derived-only-proof.json').write_bytes(J(p));print(H((out/'derived-only-proof.json').read_bytes()))
if __name__=='__main__':
    a=argparse.ArgumentParser();[a.add_argument(k,type=Path)for k in ('src','out')];q=a.parse_args();main(q.src,q.out)
