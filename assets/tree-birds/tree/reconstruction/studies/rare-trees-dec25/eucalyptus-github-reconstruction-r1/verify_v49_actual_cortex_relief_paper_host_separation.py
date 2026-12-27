"""Independent concrete source AABB proof: all changed actual wood faces
through every local day interpolation remain disjoint from all 109 real
paper target envelopes at 13 developmental ages. Root/upper wood exact.
No native Hook/optical acceptance."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from physical_peel_on_replayed_e5 import smooth
def H(b):return hashlib.sha256(b).hexdigest()
def J(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def gain(a):u=min(1,max(0,a/27.5));return u*(.6+.4*u)
def main(cache,chart,adult,flank,peel,clear,add,secondary,broad,relief,out):
    assert not out.exists();b=(cache/'source-expectations.json').read_bytes();Q=json.loads(b);B=Q['blueprint'];T=np.asarray(B['thin']);G=np.asarray(B['full']);O=np.asarray(B['root_full']);C=np.frombuffer((chart/'new-root-full.f32').read_bytes(),'<f4').reshape(-1,3).astype('f8');A=np.frombuffer((adult/'new-adult-bole-root-target.f32').read_bytes(),'<f4').reshape(-1,3).astype('f8');V=np.frombuffer((flank/'new-root-tube-crest-target.f32').read_bytes(),'<f4').reshape(-1,3).astype('f8')
    p=json.loads((relief/'source-proof.json').read_bytes());raw=(relief/'new-cortex-day-relief-poses.f32').read_bytes();assert H(raw)==p['actual_source_day_relief_sha256'] and p['actual_candidate_ready'];Z=np.frombuffer(raw,'<f4').reshape(9,len(V),3).astype('f8');delta=Z-V;assert np.array_equal(Z[0],Z[-1]);changed=np.flatnonzero(np.any(delta!=0,axis=(0,2)));assert len(changed)<=p['actual_source_final_unprotected_bole_vertices']
    F=np.asarray([f for f in B['faces']if len(f)==4 and any(i in set(changed)for i in f)],dtype=np.int32)
    # Use true mature and thin source endpoints of every previously
    # accepted physical sheet, independent whole-sheet envelope.
    R=np.frombuffer((peel/'new-curl-pose.f32').read_bytes(),'<f4').reshape(48,902,3);cc=np.frombuffer((clear/'paired-host-normal-correction.f32').read_bytes(),'<f4').reshape(48,451,3);cc=np.concatenate((cc,cc),axis=1);sheets=[(np.asarray(x['thin']),np.asarray(x['full'])+cc[i],R[i]+cc[i])for i,x in enumerate(B['ribbons'])]
    for d,n in ((add,'new-accepted-peel-source.json'),(secondary,'new-accepted-secondary-flake-source.json'),(broad,'new-accepted-broad-primary-lamina-source.json')):sheets.extend(tuple(np.asarray(x[k])for k in ('thin','full','curl'))for x in json.loads((d/n).read_bytes()))
    assert len(sheets)==109;rows=[];total=0
    dlo=delta.min(0)[F];dhi=delta.max(0)[F]
    for a in (12.,13.5,15.,17.5,18.5,20.,21.5,22.,23.35,24.75,25.5,26.4,27.5):
        g=gain(a);base=T+(G-T)*g+(O-G)*g*smooth((a-.8)/3.6)+(C-O)*g*smooth((a-1.65)/1.15)+(A-C)*g*smooth((a-12)/5.5)+(V-A)*g*smooth((a-12)/6.);w=g*smooth((a-12)/5.0)
        face=base[F];lo=(face+dlo*w).min(1);hi=(face+dhi*w).max(1);over=0;minimum=1e6
        for thin,full,curl in sheets:
            x=thin+g*(full-thin);z=thin+g*(curl-thin);aa=np.minimum(x.min(0),z.min(0));bb=np.maximum(x.max(0),z.max(0));axisgap=np.maximum(aa-hi,lo-bb);sep=np.max(axisgap,axis=1);minimum=min(minimum,float(sep.min()));over+=int(np.sum(sep<=0))
        rows.append(dict(age=a,actual_changed_source_faces=len(F),actual_full_day_and_curl_envelope_face_pairs=len(F)*109,actual_aabb_overlap_pairs=over,actual_min_separating_axis_interval_m=minimum));total+=over
    out.mkdir(mode=0o700);q=dict(scope='Independent actual real source changed wood face vs all 109 sheet AABB envelopes, conservative full annual day interpolation and physical full-to-curl interpolation, 13 source developmental ages. No native Hook/wind or visual acceptance.',actual_source_relief_receipt_sha256=H((relief/'source-proof.json').read_bytes()),actual_source_relief_sha256=H(raw),actual_changed_source_vertex_union=len(changed),actual_changed_source_faces=len(F),actual_all_source_age_rows=rows,actual_total_aabb_overlap_pairs=total,actual_min_separating_axis_interval_m=min(x['actual_min_separating_axis_interval_m']for x in rows),actual_candidate_ready=total==0);(out/('source-proof.json'if total==0 else'held-proof.json')).write_bytes(J(q));print(json.dumps(q,sort_keys=True),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();[a.add_argument(k,type=Path)for k in ('cache','chart','adult','flank','peel','clear','add','secondary','broad','relief','out')];q=a.parse_args();main(q.cache,q.chart,q.adult,q.flank,q.peel,q.clear,q.add,q.secondary,q.broad,q.relief,q.out)
