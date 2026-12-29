"""Actual R5851 annual conifer tissue gate plus physical R583 wood prefix.
Original R5821 clock series and prior R5851 records immutable. Young needle
cannot render before its literal ring-edge exists. Adjust visible opening
only when physical arrival later; no fake global foliage changes.
Native-ready compact per-site source tables, not native/external proof.
"""
import argparse,functools,hashlib,json,math
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return (json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def sm(x):x=np.clip(x,0,1);return x*x*(3-2*x)
@functools.lru_cache(None)
def inverse(v):
    lo,hi=0.,1.
    for _ in range(50):
        m=(lo+hi)*.5
        if m*m*(3-2*m)<v:lo=m
        else:hi=m
    return (lo+hi)*.5
def main(roots,renew,needle,season,seasonproof,out):
    rb=roots.read_bytes();wb=renew.read_bytes();nb=needle.read_bytes();pb=seasonproof.read_bytes();sb=season.read_bytes();P=json.loads(pb);assert H(rb)=='2c164c7c5fdf582c333c68019fb6a4753e9fce5425d24dbabf743830fb9040ba'and H(wb)=='05af6a84b1d6b60f8c1c835b14c3177094bf6e2350b2161e6c5a9712870f3aef'and H(nb)=='9872363b4b964e866d9be2295bed2915ca1418ac2fb443be07cecde05733eea4' and H(sb)==P['actual_payload_source_sha256'] and P['actual_original_individual_clocks_verified']==2563208
    R=json.loads(rb);W=json.loads(wb);N=json.loads(nb);S=json.loads(sb);site={(r['host'],r['local_site']):r for r in R['sites']};clocks={(r['host'],r['site']):r for r in W['original_site_clocks']};assert len(site)==len(clocks)==5488 and set(site)==set(clocks)
    donors=[]
    for var,t in enumerate(W['templates']):
        d={(r['host_stem'],r['generation'],r['node_serial']):(r,h)for h in t for r in h['new_needle_roots']};root=[];gen=[];serial=[];station=[];r0=[];r1=[];edge=[];g0=[];inv=[];axis=[]
        for q in N['templates'][var]:
            a,h=d[q['host_stem'],q['generation'],q['node_serial']];V=np.asarray(h['wood_vertices'],'f8').reshape(-1,6,3);k=a['root_ring'];f=a['edge_fraction'];j=a['ring_sector'];segment=h['segments'][a['generation']];start=segment['start_ring'];s=((k-start)+f)/3;assert abs(s-a['station'])<1e-12;v=V[k,j]*(1-f)+V[k+1,j]*f;assert np.linalg.norm(v-np.asarray(q['root_edge']))<1e-12
            root.append(v);gen.append(a['generation']);serial.append(a['node_serial']);station.append(s);r0.append(V[k,j]);r1.append(V[k+1,j]);edge.append(f);g0.append(k-start);inv.append(inverse(s));axis.append(q['host_stem'])
        donors.append(tuple(np.asarray(x)for x in (root,gen,serial,station,r0,r1,edge,g0,inv,axis)))
    rows=[];stats={};maxerr=0.;support_count=0;changed=0;hidden=0;partial_wood_count=0
    for row in S:
        key=(row['host'],row['site']);r=site[key];c=clocks[key];var=row['variant'];assert var==r['template_variant']==c['variant'] and c['original_birth']==r['original']['birth'] and c['original_retire']==r['original']['retire']
        age=row['age'];day=row['day'];weather=row['source_calendar_time'];first=c['first_successor_spring_year'];root,gen,serial,station,r0,r1,edge,g0,inv,axis=donors[var]
        born=first+gen+.11*station+.003;full=born+.055;life=4.7+3.4*((row['host']*97+row['site']*157+serial.astype('i8')*389)%997)/996.;ret=full+life
        old_open=sm((weather-born)/(full-born));old_open=np.where(weather<ret,old_open,0.);prior=np.rint(old_open*255).astype('u1');mask=np.unpackbits(np.frombuffer(bytes.fromhex(row['new_active_bits']),'u1'),bitorder='little')[:len(gen)];partial=np.array(row['new_partial_opening'],'i4').reshape(-1,2);assert np.array_equal(mask,prior>0) and np.array_equal(partial,np.c_[np.flatnonzero((prior>0)&(prior<255)),prior[(prior>0)&(prior<255)]])
        # Biological organ birth still exact original model record; visible
        # expansion waits until its actual physical ring edge exists.
        support_start=first+gen+.11*inv+.003;start=np.maximum(born,support_start);visible=sm((weather-start)/.055);visible=np.minimum(visible,old_open);visible=np.where(weather<ret,visible,0.);opening=np.rint(visible*255).astype('u1')
        current=row['current_terminal_generation'];extent=float(row['current_terminal_extension_open_fraction']);active=opening>0
        assert np.all(gen[active]<=current)
        current_ids=np.flatnonzero(active&(gen==current));assert np.all(station[current_ids]<=extent+1e-10);support_count+=len(current_ids)
        if current>=0 and 0<extent<1:partial_wood_count+=1
        # Proof actual true clipped wood ring-edge world/local coordinates:
        # full preceding segments remain exact; inside the current truncated
        # ring section use exact interpolation to actual current cap.
        if len(current_ids):
            ii=current_ids;interval=np.minimum(1.,np.maximum(0.,3*extent-g0[ii]));assert np.all(interval+1e-10>=edge[ii]);end=r0[ii]+(r1[ii]-r0[ii])*interval[:,None];point=r0[ii]+(end-r0[ii])*(edge[ii]/interval)[:,None];er=float(np.max(np.linalg.norm(point-root[ii],axis=1)));assert er<1e-12;maxerr=max(maxerr,er)
        changed+=int(np.sum(opening!=prior));hidden+=int(np.sum((opening==0)&(prior>0)))
        scale=r['original']['scale'];t=float(np.clip((age-r['original']['birth'])/.29,0,1));grow=t*t*t*(t*(6*t-15)+10);gain=.26+.74*float(np.clip((age-r['axis_birth'])/8,0,1));local=np.asarray(r['thin'])+(np.asarray(r['full'])-np.asarray(r['thin']))*gain
        assert np.isfinite(local).all()and np.linalg.norm(r['actual_direction'])>0.999999999
        q=np.flatnonzero((opening>0)&(opening<255));row2=dict(row);row2.update(actual_parent_local_root=local.tolist(),actual_source_direction=r['actual_direction'],actual_original_linked_scale=float(scale*grow),new_active_bits=np.packbits(active,bitorder='little').tobytes().hex(),new_partial_opening=[[int(i),int(opening[i])]for i in q],actual_true_current_wood_extent=extent,actual_old_original_source_clocks_unchanged=True);rows.append(row2)
        k=str(age)+'/'+str(day);z=stats.setdefault(k,dict(sites=0,prior_new=0,current_new=0,fully_open=0,physical_support_wait=0));z['sites']+=1;z['prior_new']+=int(np.sum(prior>0));z['current_new']+=int(active.sum());z['fully_open']+=int(np.sum(opening==255));z['physical_support_wait']+=int(np.sum((opening==0)&(prior>0)))
    assert len(rows)==34932;out.mkdir(exist_ok=False);b=raw(rows);(out/'spruce-actual-support-gated-season-r587-source.json').write_bytes(b);q=dict(scope='Actual R5851 local seasonal instances root pose and physical new needle visibility from actual clipped R583 growing wood. All 5488 original root site records, original 2.56M clock hashes, old active fields untouched; newly visible tissue delayed only to true host arrival. No wider/crown/wind/native/optical claim.',actual_prior_R5851_sha256=H(sb),actual_prior_R580_sha256=H(rb),actual_prior_R583_sha256=H(wb),actual_source_rows=len(rows),actual_original_site_count=len(site),actual_new_opening_values_changed=changed,actual_pre_support_old_started_values_hidden=hidden,actual_current_wood_partial_rows=partial_wood_count,actual_current_needle_root_clipping_witnesses=support_count,actual_root_max_exact_reconstruction_error_m=maxerr,actual_source_sha256=H(b),actual_source_bytes=len(b),actual_state_statistics=stats,prior_full_external_hold_unchanged=True)
    (out/'spruce-actual-support-gated-season-r587-proof.json').write_bytes(raw(q));print(json.dumps({k:v for k,v in q.items()if k!='actual_state_statistics'},indent=2),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(x,type=Path)for x in ('roots','renew','needle','season','seasonproof','out')];a=p.parse_args();main(a.roots,a.renew,a.needle,a.season,a.seasonproof,a.out)
