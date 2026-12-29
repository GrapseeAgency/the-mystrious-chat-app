"""Actual tropical evergreen source V743 leaf emergence gate tied to actual
V736 physical growing terminal ring and V742 corrected paired root. Preserve
all original site clocks/old mask. New tissue only becomes visible after its
literal supporting ring-edge exists; no global leaf change. Source only.
"""
import argparse,functools,hashlib,json
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def sm(x):x=np.clip(x,0,1);return x*x*(3-2*x)
@functools.lru_cache(None)
def inverse(v):
    lo,hi=0.,1.
    for _ in range(50):
        m=(lo+hi)*.5
        if m*m*(3-2*m)<v:lo=m
        else:hi=m
    return (lo+hi)*.5
def main(clocks,renew,foliage,season,proof,out):
    cb=clocks.read_bytes();wb=renew.read_bytes();lb=foliage.read_bytes();sb=season.read_bytes();P=json.loads(proof.read_bytes());assert H(cb)=='847676ab53b28d229cd8529c190960624c1e6e0eaf1452799ede84ae11322d09'and H(wb)=='133969f467c6534bad62e3e9d1237c28662235a0d2914fb20a177603811cc67e'and H(lb)=='2f4e7bf2ec25d2a9e7d9915f76def603c9cbd71ccbbe30cb950d2d9c5fa0cd94'and H(sb)==P['actual_source_payload_sha256'];C=json.loads(cb);W=json.loads(wb);L=json.loads(lb);R=json.loads(sb);site={(r['host'],r['index']):r for r in C['sites']};clock={(r['host'],r['index']):r for r in W['site_clock']};assert len(site)==len(clock)==2137 and set(site)==set(clock)
    template=[]
    for var,t in enumerate(W['templates']):
        d={(a['host_stem'],a['generation'],a['node'],a['opposed_side']):(a,h)for h in t for a in h['new_nodes']};roots=[];gen=[];station=[];host=[];node=[];side=[];A=[];B=[];edge=[];g0=[];inv=[]
        for a in L['templates'][var]:
            q,h=d[a['host_stem'],a['generation'],a['node'],a['opposed_side']];V=np.asarray(h['ring_vertices'],'f8').reshape(-1,6,3);k=q['root_ring'];f=q['edge_fraction'];sector=(q['ring_sector']+a.get('source_same_node_sector_shift',0))%6;segment=h['segments'][q['generation']];s=(k-segment['start_ring']+f)/3;assert abs(s-q['stem_station'])<1e-12;root=V[k,sector]*(1-f)+V[k+1,sector]*f;assert np.linalg.norm(root-a['root_edge'])<1e-12
            roots.append(root);gen.append(q['generation']);station.append(s);host.append(q['host_stem']);node.append(q['node']);side.append(q['opposed_side']);A.append(V[k,sector]);B.append(V[k+1,sector]);edge.append(f);g0.append(k-segment['start_ring']);inv.append(inverse(s))
        template.append(tuple(np.asarray(x)for x in (roots,gen,station,host,node,side,A,B,edge,g0,inv)))
    rows=[];stats={};maxerr=0.;support=0;changed=0;hidden=0;partial=0
    for r in R:
        key=(r['host'],r['index']);org=site[key]['original'];q=clock[key];var=r['variant'];assert var==q['variant'] and org['birth']==q['original_birth'] and org['retire']==q['original_retire'];root,gen,station,stem,node,side,A,B,edge,g0,inv=template[var];weather=r['source_calendar_time'];first=q['first_successor_birth']
        newborn=first+gen+.17*station+.005;full=newborn+.05;life=1.8+.6*((r['host']*31+r['index']*19+stem*43+gen*101+node*59+side*7)%997)/996.;ret=full+life;prior0=sm((weather-newborn)/(full-newborn));prior0=np.where(weather<ret,prior0,0.);prior=np.rint(prior0*255).astype('u1')
        mask=np.unpackbits(np.frombuffer(bytes.fromhex(r['new_leaf_active_bits']),'u1'),bitorder='little')[:len(gen)];p=np.asarray(r['new_partial_leaf_opening'],'i4').reshape(-1,2);assert np.array_equal(mask,prior>0) and np.array_equal(p,np.c_[np.flatnonzero((prior>0)&(prior<255)),prior[(prior>0)&(prior<255)]])
        arrival=first+gen+.17*inv+.005;start=np.maximum(newborn,arrival);n0=sm((weather-start)/.05);n0=np.minimum(n0,prior0);n0=np.where(weather<ret,n0,0.);opening=np.rint(n0*255).astype('u1');active=opening>0
        current=r['current_terminal_generation'];extent=float(r['current_terminal_extension_fraction']);assert np.all(gen[active]<=current);ix=np.flatnonzero(active&(gen==current));assert np.all(station[ix]<=extent+1e-10);support+=len(ix);partial+=int(current>=0 and 0<extent<1)
        if len(ix):
            i=ix;fraction=np.clip(3*extent-g0[i],0,1);assert np.all(edge[i]<=fraction+1e-10);K=A[i]+(B[i]-A[i])*fraction[:,None];v=A[i]+(K-A[i])*(edge[i]/fraction)[:,None];er=float(np.max(np.linalg.norm(v-root[i],axis=1)));assert er<1e-12;maxerr=max(maxerr,er)
        changed+=int(np.sum(opening!=prior));hidden+=int(np.sum((prior>0)&~active));j=np.flatnonzero((opening>0)&(opening<255));z=dict(r);z.update(new_leaf_active_bits=np.packbits(active,bitorder='little').tobytes().hex(),new_partial_leaf_opening=[[int(k),int(opening[k])]for k in j],actual_current_source_wood_extent=extent,original_site_and_old_leaf_clock_exact=True);rows.append(z)
        k=str(r['actual_original_age'])+'/'+str(r['local_weather_day']);x=stats.setdefault(k,dict(sites=0,prior_visible=0,target_visible=0,target_full=0,pre_support_hidden=0));x['sites']+=1;x['prior_visible']+=int(np.sum(prior>0));x['target_visible']+=int(active.sum());x['target_full']+=int(np.sum(opening==255));x['pre_support_hidden']+=int(np.sum((prior>0)&~active))
    assert len(rows)==P['actual_source_season_site_rows']==22904;out.mkdir(exist_ok=False);b=raw(rows);(out/'eucalyptus-actual-support-gated-season-v750-source.json').write_bytes(b);q=dict(scope='V743 actual evergreen leaf seasonal source with V736 physical current growth cap and corrected V742 ring-root gate. All old source clocks and active fields immutable; gradual new leaf opening starts only after actual edge exists. No native, old V7291 mesh/full-crown/wind/art claim.',actual_v743_source_sha256=H(sb),actual_v736_source_sha256=H(wb),actual_v742_source_sha256=H(lb),actual_original_site_count=len(site),actual_source_state_rows=len(rows),actual_current_partial_wood_rows=partial,actual_current_new_root_clipped_edge_witnesses=support,actual_max_root_reconstruction_error_m=maxerr,actual_new_opening_values_changed=changed,actual_pre_support_start_values_hidden=hidden,actual_output_source_sha256=H(b),actual_output_source_bytes=len(b),actual_state_stats=stats,old_V7291_and_external_V733_held_unchanged=True)
    (out/'eucalyptus-actual-support-gated-season-v750-proof.json').write_bytes(raw(q));print(json.dumps({k:v for k,v in q.items()if k!='actual_state_stats'},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(x,type=Path)for x in ('clocks','renew','foliage','season','proof','out')];a=p.parse_args();main(a.clocks,a.renew,a.foliage,a.season,a.proof,a.out)
