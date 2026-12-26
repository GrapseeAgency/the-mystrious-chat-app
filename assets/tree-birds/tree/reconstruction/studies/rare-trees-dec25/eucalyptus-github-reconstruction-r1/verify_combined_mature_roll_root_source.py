"""Compare real mature E5 source with combined R4 + late bole + paper curl.
Check actual body and root-plate triangle projection in both orientations
and actual original curl interpolation stages. Relative against inherited
old contact, not independent native/Hook or art acceptance.
"""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
import physical_peel_on_replayed_e5 as P

def H(x):return hashlib.sha256(x).hexdigest()
def js(x):return (json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()

def tree(B,V):
    F=[]
    for f in B['faces']:
        if len(f)==4:
            a,b,c,d=f;F.extend(((a,b,c),(a,c,d),(a,b,d),(b,c,d)))
    T=V[np.asarray(F,dtype=np.int32)];n=P.unit(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]));return T,n,cKDTree(T.mean(1))
def main(cache,adult,peel,out):
    assert not out.exists();raw=(cache/'source-expectations.json').read_bytes();base=json.loads((cache/'replay-proof.json').read_bytes());assert H(raw)==base['actual_cache_sha256'];B=json.loads(raw)['blueprint'];a=json.loads((adult/'source-proof.json').read_bytes());b=json.loads((peel/'source-proof.json').read_bytes());rb=(adult/'new-adult-bole-root-target.f32').read_bytes();pb=(peel/'new-curl-pose.f32').read_bytes();assert H(rb)==a['actual_new_taper_sha256'] and H(pb)==b['actual_new_pose_sha256'] and a['actual_source_cache_sha256']==base['actual_cache_sha256']and b['source_cache_sha256']==base['actual_cache_sha256']
    old=np.asarray(B['root_full'],'f8');new=np.frombuffer(rb,'<f4').reshape(-1,3).astype('f8');poses=np.frombuffer(pb,'<f4').reshape(48,902,3).astype('f8');T0,n0,tr0=tree(B,old);T1,n1,tr1=tree(B,new)
    report=[];holds=[];oldsum=newsum=0
    for i,(r,pose)in enumerate(zip(B['ribbons'],poses)):
        f=np.asarray(r['full'],'f8');c=np.asarray(r['curl'],'f8')
        for t in (0.,.25,.50,.75,1.):
            q=f+t*(c-f);k=f+t*(pose-f);before=P.metrics(q,r,T0,n0,tr0);after=P.metrics(k,r,T1,n1,tr1);oldsum+=before['penetration_count'];newsum+=after['penetration_count'];ok=after['penetration_count']<=before['penetration_count']and after['min_signed_host_clearance_m']>=before['min_signed_host_clearance_m']-.00035 and after['projected_witness_count']>=before['projected_witness_count']*.97 and after['min_double_layer_thickness_m']>.00016
            data=dict(patch_id=r['patch_id'],curl_fraction=t,old=before,new=after,actual_relative_mature_source_gate=bool(ok));report.append(data)
            if not ok:holds.append(data)
    out.mkdir(mode=0o700);proof=dict(scope='Pure mature combined source body/root/rolled flake triangle projection, including five actual normalized curl stages. Does not prove real animated Hooks, actual semantic geometry or optical acceptance.',source_replay_sha256=H((cache/'replay-proof.json').read_bytes()),actual_adult_source_receipt=H((adult/'source-proof.json').read_bytes()),actual_roll_source_receipt=H((peel/'source-proof.json').read_bytes()),actual_old_inherited_source_contact_count=oldsum,actual_new_source_contact_count=newsum,actual_measured_patch_phase_count=len(report),actual_held_patch_phase_count=len(holds),actual_all_source_reports=report,actual_candidate_ready=not holds)
    (out/('source-proof.json'if not holds else'held-proof.json')).write_bytes(js(proof));print(json.dumps({k:v for k,v in proof.items()if k!='actual_all_source_reports'},indent=2),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('cache',type=Path);p.add_argument('adult',type=Path);p.add_argument('peel',type=Path);p.add_argument('out',type=Path);q=p.parse_args();main(q.cache,q.adult,q.peel,q.out)
