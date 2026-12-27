"""Actual shallow geometric living-cortex relief at real source phase
boundaries. Protect every existing physical peel mesh host and branch collar
through actual sampled ages, all original root/upper bole coordinates.
New cyclical local day source shape targets, no native/optical acceptance."""
import argparse,hashlib,json,math
from pathlib import Path
import numpy as np
from physical_peel_on_replayed_e5 import smooth
def H(b):return hashlib.sha256(b).hexdigest()
def J(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def gain(a):u=min(1,max(0,a/27.5));return u*(.6+.4*u)
def sm(x,a,b):u=np.clip((x-a)/(b-a),0,1);return u*u*(3-2*u)
def main(cache,chart,adult,flank,peel,clear,add,secondary,broad,fields,out):
    assert not out.exists();raw=(cache/'source-expectations.json').read_bytes();Q=json.loads(raw);B=Q['blueprint'];T=np.asarray(B['thin']);G=np.asarray(B['full']);Old=np.asarray(B['root_full']);C=np.frombuffer((chart/'new-root-full.f32').read_bytes(),'<f4').reshape(-1,3).astype('f8');A=np.frombuffer((adult/'new-adult-bole-root-target.f32').read_bytes(),'<f4').reshape(-1,3).astype('f8');V=np.frombuffer((flank/'new-root-tube-crest-target.f32').read_bytes(),'<f4').reshape(-1,3).astype('f8')
    p0=json.loads((flank/'source-proof.json').read_bytes());assert H(V.astype('<f4').tobytes())==p0['actual_source_new_root_target_sha256']
    P=np.frombuffer((peel/'new-curl-pose.f32').read_bytes(),'<f4').reshape(48,902,3);cc=np.frombuffer((clear/'paired-host-normal-correction.f32').read_bytes(),'<f4').reshape(48,451,3);cc=np.concatenate((cc,cc),axis=1)
    sheets=[(np.asarray(r['thin']),np.asarray(r['full'])+cc[i],P[i]+cc[i])for i,r in enumerate(B['ribbons'])]
    for directory,nm,count in ((add,'new-accepted-peel-source.json',14),(secondary,'new-accepted-secondary-flake-source.json',35),(broad,'new-accepted-broad-primary-lamina-source.json',12)):
        b=(directory/nm).read_bytes();r=json.loads(b);assert len(r)==count;sheets.extend(tuple(np.asarray(x[k])for k in ('thin','full','curl'))for x in r)
    assert len(sheets)==109
    rings=B['rings'];n=len(V);eligible=np.zeros(n,bool)
    for i,r in enumerate(rings):
        if 1.05<r['s']<6.45:eligible[i*64:(i+1)*64]=True
    Fs=np.asarray([f for f in B['faces']if len(f)==4 and any(eligible[i]for i in f)],dtype=np.int32);tri=np.asarray([x for a,b,c,d in Fs for x in ((a,b,c),(a,c,d),(a,b,d),(b,c,d))],dtype=np.int32)
    protected=~eligible.copy();prows=[]
    def source(a):
        g=gain(a);return T+(G-T)*g+(Old-G)*g*smooth((a-.8)/3.6)+(C-Old)*g*smooth((a-1.65)/1.15)+(A-C)*g*smooth((a-12)/5.5)+(V-A)*g*smooth((a-12)/6.)
    # Conservative exact AABB protection across mature tissue ages and
    # all physical sheet target endpoints (linear curl envelopes).
    for age in (12.,17.5,22.,24.75,27.5):
        W=source(age);face=W[Fs];lo=face.min(1);hi=face.max(1);g=gain(age);hits=np.zeros(len(Fs),bool)
        for thin,full,curl in sheets:
            x=thin+g*(full-thin);z=thin+g*(curl-thin);aa=np.minimum(x.min(0),z.min(0))-.012;bb=np.maximum(x.max(0),z.max(0))+.012;hits|=np.all(lo<=bb,axis=1)&np.all(hi>=aa,axis=1)
        protected[Fs[hits].ravel()]=True;prows.append(dict(age=age,actual_source_faces_in_any_109_paper_envelope=int(hits.sum())))
    # Preserve all original actual wood branch bases/old scar sockets.
    axis=Q['source_ledger']['genome_axes'];faces=V[Fs];lo=faces.min(1);hi=faces.max(1);hosthits=np.zeros(len(Fs),bool)
    for k,r in Q['branches'].items():
        b=axis[int(k)]
        if b['role']=='root':continue
        X=np.asarray(r['world'])[:3*r['sides']];aa=X.min(0)-.045;bb=X.max(0)+.045;hosthits|=np.all(lo<=bb,axis=1)&np.all(hi>=aa,axis=1)
    protected[Fs[hosthits].ravel()]=True
    # Sample actual existing original phase atlases and real source metric
    # edge/ridge fields at every original source UV point.
    uv=np.asarray(B['uv']);iy=np.clip(np.rint(uv[:,1]*3071),0,3071).astype(int);ix=np.mod(np.rint(uv[:,0]*768).astype(int),768);a=np.frombuffer((cache/'phase-primary.raw').read_bytes(),'u1').reshape(3072,768,4)[iy,ix].astype('f8')/255;b=np.frombuffer((cache/'phase-neighbor.raw').read_bytes(),'u1').reshape(3072,768,4)[iy,ix].astype('f8')/255;f=np.frombuffer((fields/'cortex-field.raw').read_bytes(),'u1').reshape(3072,768,4)[iy,ix].astype('f8')/255;x=np.arctan2(2*a[:,1]-1,2*a[:,0]-1)/math.tau;y=np.arctan2(2*b[:,1]-1,2*b[:,0]-1)/math.tau;w=.84*sm(a[:,2],.34,.66)+.16*a[:,2];edge=f[:,0];ridge=f[:,2];powder=f[:,3]
    # Real source local phase-edge shoulder: evaluate adjacent original
    # circumferential source vertices on each side of actual torn margin.
    # Only true next-to-edge older tissue is allowed a raised lip.
    neighbour=np.zeros_like(edge)
    e0=edge[:len(rings)*64].reshape(len(rings),64);neighbour[:len(rings)*64]=np.maximum(np.roll(e0,1,axis=1),np.roll(e0,-1,axis=1)).ravel()
    radial=np.zeros_like(V)
    for i,r in enumerate(rings):
        d=V[i*64:(i+1)*64]-np.asarray(r['p']);u=np.asarray(r['u']);d-=np.sum(d*u,axis=1)[:,None]*u;radial[i*64:(i+1)*64]=d/np.maximum(np.linalg.norm(d,axis=1),1e-12)[:,None]
    eligible_final=eligible&~protected;assert eligible_final.sum()>180
    daykeys=[0.,45.,90.,135.,180.,225.,270.,315.,365.];targets=[];reports=[];norm0=V[tri];nr0=np.cross(norm0[:,1]-norm0[:,0],norm0[:,2]-norm0[:,0]);nr0/=np.maximum(np.linalg.norm(nr0,axis=1),1e-18)[:,None]
    for day in daykeys:
        d=0. if day==365. else day;age0=np.mod(x+d/365,1);age1=np.mod(y+d/365,1);older=sm(age0,.28,.77)*(1-w)+sm(age1,.28,.77)*w
        # Actual old torn-living boundary recess. A separate modest
        # raised ridge supports relief only where physical paper/collars
        # are absent; actual freshness returns to smooth, not uniform noise.
        depression=-(.0013+.0035*ridge)*sm(edge,.12,.75)*older
        rise=.0017*sm(neighbour,.24,.84)*(1-sm(edge,.09,.56))*older*(.60+.40*powder)
        relief=(depression+rise)*eligible_final;Z=V+radial*relief[:,None];Z=Z.astype('<f4').astype('f8');assert np.array_equal(Z[protected],V[protected]);delta=Z-V
        norm=Z[tri];no=np.cross(norm[:,1]-norm[:,0],norm[:,2]-norm[:,0]);nn=np.linalg.norm(no,axis=1);dots=np.sum(no*nr0,axis=1)/np.maximum(nn,1e-18);assert dots.min()>.97 and np.min(nn)>1e-8
        # Real unchanged topology, root and all protected attachment
        # bodies exact; record actual radial geometry relief.
        nonzero=np.flatnonzero(np.any(delta!=0,axis=1));reports.append(dict(day=day,actual_changed_source_vertices=len(nonzero),actual_max_radial_recession_m=float(-min(relief)),actual_max_radial_ridge_m=float(max(relief)),actual_max_total_displacement_m=float(np.max(np.linalg.norm(delta,axis=1))),actual_min_unchanged_face_normal_dot=float(dots.min()),actual_day_shape_sha256=H(Z.astype('<f4').tobytes())));targets.append(Z.astype('<f4'))
    assert np.array_equal(targets[0],targets[-1]) and max(x['actual_max_radial_recession_m']for x in reports)>.0016 and max(x['actual_changed_source_vertices']for x in reports)>180 and max(x['actual_max_radial_ridge_m']for x in reports)>.0005
    out.mkdir(mode=0o700);data=np.asarray(targets,'<f4').tobytes();(out/'new-cortex-day-relief-poses.f32').write_bytes(data);proof=dict(scope='Actual local day geometric living rind shallow fissure/ridge targets with exact protected paper/branch hosts and source old root chart. Source geometry only; native stock and optical acceptance pending.',actual_source_parent_cache_sha256=H(raw),actual_root_flank_target_sha256=H(V.astype('<f4').tobytes()),actual_phase_source_fields_sha256=H((fields/'cortex-field.raw').read_bytes()),actual_source_eligible_bole_vertices=int(eligible.sum()),actual_source_final_unprotected_bole_vertices=int(eligible_final.sum()),actual_original_109_sheet_hosts_union_protected=True,actual_source_sheet_protection_rows=prows,actual_source_branch_collar_protected_face_count=int(hosthits.sum()),actual_original_protected_root_upper_wood_and_host_vertices=int(protected.sum()),actual_source_day_rows=reports,actual_source_day_cycle_closed_exact=True,actual_real_adjacent_phase_edge_shoulders_used=True,actual_source_day_relief_sha256=H(data),actual_source_day_relief_bytes=len(data),actual_candidate_ready=True);(out/'source-proof.json').write_bytes(J(proof));print(json.dumps(proof,sort_keys=True),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();[a.add_argument(k,type=Path)for k in ('cache','chart','adult','flank','peel','clear','add','secondary','broad','fields','out')];q=a.parse_args();main(q.cache,q.chart,q.adult,q.flank,q.peel,q.clear,q.add,q.secondary,q.broad,q.fields,q.out)
