"""Four actual repaired Jac root active source half-date proof.
One shared exact old all-wood world pose decode per date, four complete
retained host/lateral physical meshes with original f220/f245 hidden gates.
All old same source checks, both fan triangulations, and actual cross-added
socket/body pair checks. No hidden contact waived. True original old host
tip changes independently verified; native acceptance held.
"""
from pathlib import Path
import sys,json,hashlib,itertools
import numpy as np
import verify_recovered_root_upper_continuous_world_merge_v1 as original
from verify_actual_recovered_jac_lateral_and_repaired_host_focal_v2 import tip_repair,TIP_PINS,broad_sat,fan
from recovered_exact_lateral_curved_sections_v1 import read_source,candidate,topology,hasharray
from calculate_recovered_root6_distal_bend_v3 import corrected_root6_source
ROOTS=(1,2,5,6)
FOCAL={1:"7ccc588ce893aa68a973b2df049c6d128a537b61671266b64f893dfeff4b5b02",2:"8d8e50ba4f339750771ba86aca090e92f3d8cd28e5bc31d0b1f527978d0dc0a8",5:"b4503e5d9d7f8157c3486950e3d995181519d36dc3e088cae484add439510a2a",6:"86d55c556b32ea5044a96c1e5f45fe57ba0020e062fa25a73bdce33162172f24"}
HIDDEN={1:"876e301eb69f3c3bec7f6e36b70a331c3f0819a658ed53bcaae8303fad88927d",2:"b95f7abeaf120c1414ecfa63d3840125bd0b27be3b97df1003254f8e7e667715",5:"a1b00f5e2ca49e5a4a3790a75a25eccb09de2d2ecf817a589c3b70e76366e454",6:"83e152808daa839a664b753dbfc4f71f3e330db830293c28610d8689dd2c7e32"}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def build(base):
    E=original.binding(base,'jac');K=E['K'];folder=base/'structural-realism/actual-recovered-lateral-roundness-source-study';D=Path(__file__).resolve().parent
    p=D/'actual-jac-repaired-root-tip-contact-and-soil-v1.json';assert sha(p)=='bbdca3abcffb3d2dd7220a363d0f9c891632b335368936c6b653aa4af76b9920'
    assert json.loads(p.read_bytes())['actual_changed_tip_old_wood_contact_and_soil_source_pass']
    data={};pair_bounds={}
    for a in ROOTS:
        focal=D/'actual-jac-repaired-root-active-lateral-focal-v2'/f'root-{a}.json';h=D/'actual-jac-complete-socket-hidden-switch-proof-v1'/f'root-{a}.json'
        assert sha(focal)==FOCAL[a] and sha(h)==HIDDEN[a]
        f=json.loads(focal.read_bytes());assert f['actual_focal_full_old_wood_and_host_contact_pass'] and json.loads(h.read_bytes())['actual_both_full_changed_skin_hidden_switches_pass']
        doc,x=read_source(folder.parent,'jac',a,'separate_crest_and_cap_source')
        d,raw=E['original'][a];old=E['lo'][a];host=tip_repair(old,a).reshape(-1,143,3)
        assert hasharray(old.reshape(-1,143,3))==doc['exact_old_original_root_vertices_float32_archive_sha256']
        baseline=np.concatenate((old.reshape(-1,143,3),x),1);assert hasharray(baseline)==doc['exact_new_native_full_absolute_key_vertex_payload_sha256']
        if a==6:
            q=folder/'ACTUAL-JAC-ROOT6-DISTAL-BEND-SOURCE-v3.json';assert sha(q)=='ebccaa1dd1c8db6e18932efbb6825c77c7cadb7f7dc7b54ee930a9efcf05a7ef'
            _,_,x,_=corrected_root6_source(folder.parent,'separate_crest_and_cap_source',json.loads(q.read_bytes())['common_actual_f245_terminal_ring_down_m'])
        small=np.concatenate((host,x),1);large=np.concatenate((host,candidate(x)),1)
        assert hasharray(host)==f['actual_repaired_root_tip_host_archive_sha256'] and hasharray(large)==f['new_complete_247_archive_sha256']
        assert np.array_equal(small,large[:,:199])
        oldtri=[fan(doc['actual_native_exact_root_helper_face_lists'],j)for j in(0,1)]
        newtri=[fan(topology(doc),j)for j in(0,1)]
        oldbody=[t[(t>=143).any(1)]for t in oldtri];newbody=[t[(t>=143).any(1)]for t in newtri]
        # All introduced body *and socket/collar* changed triangle vertices,
        # two topology fans (same vertex set), for complete temporal pairing.
        v=np.unique(np.concatenate(newbody).reshape(-1))
        pair_bounds[a]=large[:,v]
        data[a]=(d,baseline,small,large,oldtri,newtri,oldbody,newbody)
    # Conservative complete continuous source interval AABBs including actual
    # collar and socket old root material boundary, not just appended body.
    dates=data[1][0];start=np.flatnonzero(dates==220)[0];pairrows=[]
    for a,b in itertools.combinations(ROOTS,2):
        assert np.array_equal(data[a][0],data[b][0]);x=pair_bounds[a][start:].astype('f8');y=pair_bounds[b][start:].astype('f8')
        alo=np.minimum(x[:-1],x[1:]).min(1);ahi=np.maximum(x[:-1],x[1:]).max(1)
        blo=np.minimum(y[:-1],y[1:]).min(1);bhi=np.maximum(y[:-1],y[1:]).max(1)
        gap=np.maximum(blo-ahi,alo-bhi).max(1)
        pairrows.append(dict(axes=[a,b],actual_source_intervals=len(gap),minimum_conservative_source_separation_m=float(gap.min()),all_source_intervals_strictly_separated=bool(gap.min()>K['TOL'])))
    return E,K,data,pairrows
def main(base,start,stop,out):
    assert 0<=start<=stop<1241 and stop-start+1<=96 and not out.exists()
    E,K,data,pairrows=build(base)
    owner=original.owner_path(base,'jac');assert sha(owner)==original.OWNER_PINS['jac']['owner_archive_sha']
    ring=E['arr'];assert sha(ring)==original.RING_PINS['jac']['expected_ring_archive']
    old={};O={};top={}
    with np.load(ring,allow_pickle=False)as z,np.load(owner,allow_pickle=False)as a:
        for i in range(original.RING_PINS['jac']['total_axes']):
            key=f'axis_{i:04d}';d=z[key+'_dates'];v=z[key+'_rings']
            if i in E['combined']:v=E['combined'][i]
            if 1<=i<=6:v=tip_repair(v,i)
            old[i]=(d,v);top[i]=[K['indices'](*v.shape[1:3],m)for m in(0,1)]
            if i>=7:O[i]=(a[key+'_dates'],a[key+'_uniform_scale'],a[key+'_location'])
    times=np.arange(start,stop+1)*.5+220.;rows=[];held=[]
    for f in times:
        X={};bounds={}
        for i,(d,v) in old.items():
            x=E['sample'](d,v,f).reshape(-1,3)
            if i in O:
                dd,g,l=O[i];scale=np.interp(f,dd,g);loc=np.array([np.interp(f,dd,l[:,j])for j in range(3)])
                if scale==0:continue
                x=x*scale+loc
            X[i]=x;bounds[i]=(x.min(0),x.max(0))
        rr=[];body={};failed=False
        for a in ROOTS:
            d,b,s,n,ot,nt,ob,nb=data[a]
            base_b=E['sample'](d,b,f)
            y=E['sample'](d,n if f>=245 else s,f)
            active_tri=nt if f>=245 else ot;active_body=nb if f>=245 else ob
            body[a]=(y,active_body)
            newself=oldself=newhit=oldhit=checks=0;details=[]
            v=np.unique(np.concatenate(active_body).reshape(-1));lo=y[v].min(0);hi=y[v].max(0)
            for m in (0,1):
                n0,h=broad_sat(base_b,ot[m],base_b,ot[m],K,True);oldself+=len(h);checks+=n0
                n0,h2=broad_sat(y,active_tri[m],y,active_tri[m],K,True);newself+=len(h2);checks+=n0
                if h2:details.append(dict(fan=m,kind='whole_host_self',pairs=h2))
            for i,x in X.items():
                if i==a:continue
                l,h=bounds[i]
                if not np.all((l<=hi+K['TOL'])&(lo<=h+K['TOL'])):continue
                for m in(0,1):
                    n0,h0=broad_sat(base_b,ob[m],x,top[i][m],K);oldhit+=len(h0);checks+=n0
                    n0,h2=broad_sat(y,active_body[m],x,top[i][m],K);newhit+=len(h2);checks+=n0
                    if h2:details.append(dict(fan=m,kind='other_old_wood',other_axis=i,pairs=h2))
            if newself or newhit:failed=True
            rr.append(dict(root_axis=a,actual_active_rounded=f>=245,actual_original_full_host_contact_count=oldself,actual_candidate_full_host_contact_count=newself,actual_original_body_other_old_wood_contact_count=oldhit,actual_candidate_body_other_old_wood_contact_count=newhit,actual_narrow_checks=checks,held_contacts=details))
        paircontact=[];pairchecks=0
        for a,b in itertools.combinations(ROOTS,2):
            x,xt=body[a];y,yt=body[b]
            for m in(0,1):
                n0,h=broad_sat(x,xt[m],y,yt[m],K);pairchecks+=n0
                if h:paircontact.append(dict(axes=[a,b],fan=m,pairs=h))
        if paircontact:failed=True
        if failed:held.append(float(f))
        rows.append(dict(frame=float(f),actual_root_rows=rr,actual_cross_added_socket_body_narrow_checks=pairchecks,actual_held_cross_added_contacts=paircontact))
    result=dict(scope='Actual four repaired Jac full host and all old wood source contact halfdate chunk; exact active f220/f245 two-stage schedule. Additional actual full introduced socket/collar/body cross-pair samples and conservative continuous pair separation. Inherited dormant contacts before first activation disclosed, native/optic and full between-halfdate old wood acceptance held.',species='jac',
        actual_root_tip_source_pins=TIP_PINS,actual_focal_proof_pins=FOCAL,actual_hidden_switch_proof_pins=HIDDEN,
        actual_halfdate_index_range=[start,stop],actual_halfdate_range=[float(times[0]),float(times[-1])],actual_source_halfdates=len(rows),actual_root_halfdate_pairs=len(rows)*4,
        actual_full_socket_body_continuous_pair_bounds=pairrows,actual_narrow_checks=sum(sum(q['actual_narrow_checks']for q in r['actual_root_rows'])+r['actual_cross_added_socket_body_narrow_checks']for r in rows),held_halfdates=held,actual_all_four_active_source_halfdate_chunk_pass=not held,rows=rows)
    out.write_text(json.dumps(result,separators=(',',':'))+'\n')
    print(json.dumps({k:v for k,v in result.items()if k!='rows'}),flush=True)
    if held:raise SystemExit(3)
if __name__=='__main__':
    base,a,b,out=sys.argv[1:];main(Path(base).resolve(),int(a),int(b),Path(out).resolve())
