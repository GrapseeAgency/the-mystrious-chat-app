"""Fresh D6 exact source juvenile needle orientation correction, not D9 native
recovery. Preserve actual 744 direct source stations, azimuth, size, donor
kind, birth/retire/current radial seat; add irregular forward sweep from
same authentic axis tangent. Pure source, not visual/native acceptance.
"""
import argparse,hashlib,json,math,sys
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;BASE=HERE.parent;SRC=BASE/'colorado-blue-spruce/revision-d6/Source'
def H(x):return hashlib.sha256(x).hexdigest()
def js(x):return (json.dumps(x,sort_keys=True,separators=(',',':'))+'\n').encode()
def unit(x):return x/max(1e-12,float(np.linalg.norm(x)))
def main(cache,out):
    assert not out.exists();p=json.loads((cache/'replay-proof.json').read_bytes());raw=(cache/'source-expectations.json').read_bytes();assert H(raw)==p['local_cache_sha256'];d=json.loads(raw);sys.path.insert(0,str(SRC));sys.dont_write_bytecode=True
    from architecture import build
    import continuity_wood as W
    import spruce_juvenile_d6 as J
    P=build('spruce');B=d['blueprint'];rows=J.prepare(P,B,W.branch_geometry);orig=J.pure_proof(P,B,W.branch_geometry,rows);assert orig['source_sites_sha256']==p['actual_juvenile_proof']['source_sites_sha256']and orig['source_new_actual_single_needle_sites']==744
    data={};old=[];new=[];seed=[];worst=1.
    for i,q in rows.items():
        b=P.axes[i];o=[]
        for x in q:
            t=x['source_site_t'];z=unit(np.array(b.at(min(.999,t+.013)))-np.array(b.at(max(0.,t-.013))));v=unit(np.asarray(x['direction'],'f8'));ax=float(v@z);radial=unit(v-z*ax);radial0=float(v@radial);assert radial0>0.;old_pitch=math.degrees(math.asin(np.clip(ax,-1.,1.)))
            # Actual source branch ID/statistical local position, asymmetry
            # not a global angle pasted at every needle.
            phase=x['index']*1.61803398875+i*.71;deg=19.0+18.5*(.5+.5*math.sin(phase))+.8*math.sin(x['source_site_t']*math.tau);s=math.radians(deg);vr=unit(radial*math.cos(s)+z*math.sin(s));actual_pitch=math.degrees(math.asin(float(vr@z)));err=float(np.linalg.norm(unit(vr-z*(vr@z))-radial));assert err<1e-10 and vr@radial>.75;worst=min(worst,float(vr@radial));r=dict(x,direction=vr.tolist());assert all(r[k]==x[k]for k in x if k!='direction');o.append(r);old.append(old_pitch);new.append(actual_pitch);seed.append(dict(axis=i,index=x['index'],old_pitch_from_radial_deg=old_pitch,new_pitch_from_radial_deg=actual_pitch,source_azimuth_nonmovement=err))
        data[str(i)]=o
    assert len(seed)==744
    out.mkdir(mode=0o700);b=js(data);(out/'source-needle-orientation.json').write_bytes(b);r=dict(scope='Fresh regenerated 744 D6 exact original juvenile source needles; only outward-forward direction changed, actual local host tangency and all age/size/azimuth fields retained. No D9 recovery, native or art claim.',source_replay_sha256=H((cache/'replay-proof.json').read_bytes()),actual_original_needle_source_sha256=orig['source_sites_sha256'],actual_candidate_local_bytes=len(b),actual_candidate_local_sha256=H(b),actual_needle_count=len(seed),actual_axis_count=len(rows),old_pitch_from_radial_deg=[float(min(old)),float(np.median(old)),float(max(old))],new_pitch_from_radial_deg=[float(min(new)),float(np.median(new)),float(max(new))],actual_minimum_outward_radial_dot=worst,actual_birth_retire_metric_length_and_all_source_seats_exact=True,actual_all_source_azimuth_preserved=True);(out/'source-proof.json').write_bytes(js(r));print(json.dumps(r,indent=2),flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('cache',type=Path);ap.add_argument('out',type=Path);u=ap.parse_args();main(u.cache,u.out)
