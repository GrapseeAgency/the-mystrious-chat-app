"""True young root-plate emergence from original eight anatomical roots.

Keep every older literal native bole key, original upper stem, source bark
hosts, growth/weather clocks and source root tips' burial. Add only a young
low annular collar, whose lobes follow actual underlying original root axes.
No render, no camera fit. Full source surface projected-fold and both
terrain triangulation checks on all sampled source ages and wind extrema.
"""
from pathlib import Path
import argparse,hashlib,json,math
import numpy as np
from positive_root_chart_from_replayed_e5 import actual_grade,smooth,triangulate
def H(x):return hashlib.sha256(x).hexdigest()
def J(x):return (json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def pose(K,a):
    g=a/27.5*(.6+.4*a/27.5);r=smooth((a-.8)/3.6);l=smooth((a-1.65)/1.15)
    return K[0]+(K[1]-K[0])*g+(K[2]-K[1])*g*r+(K[3]-K[2])*g*r*l
def envelope(a):return smooth((a-.78)/2.02)*(1-smooth((a-4.4)/7.6))
def metric(v,F,tip,grade,rx,ry):
    # Actual hook owner0 scale is 1 for all original timeline ages >=.85.
    # Independent conservative rectangle for all original two-axis wind
    # driver maxima; sample corners and neutral, not a continuous interval.
    x,y,z=v.T;cx,sx=math.cos(rx),math.sin(rx);cy,sy=math.cos(ry),math.sin(ry)
    w=np.stack((cy*x+sy*(sx*y+cx*z),cx*y-sx*z,-sy*x+cy*(sx*y+cx*z)),1)
    q=w[F];N=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);g=q[:,:,2]-grade(q[:,:,:2])[1];vis=np.max(g,axis=1)>.004;tipv=w[tip]
    return dict(folds=int(np.sum((N[:,2]<=0)&vis)),tip=float(np.max(tipv[:,2]-grade(tipv[:,:2])[0])),minarea=float(np.min(np.linalg.norm(N,axis=1))),height=float(np.max(g)),visible=int(vis.sum()))
def main(cache,chart,out):
    assert not out.exists()
    raw=(cache/'source-expectations.json').read_bytes();r=json.load(open(cache/'replay-proof.json'));assert H(raw)==r['actual_cache_sha256'];d=json.loads(raw);B=d['blueprint']
    cb=(chart/'new-root-full.f32').read_bytes();cr=json.load(open(chart/'source-proof.json'));assert cr['actual_candidate_ready'] and H(cb)==cr['actual_new_root_pose_sha256']
    K=[np.asarray(B[k],'<f4').astype('f8')for k in ('thin','full','root_full')]+[np.frombuffer(cb,'<f4').reshape(-1,3).astype('f8')]
    L=np.asarray([B['report']['actual_integrated_root_plate']['shared_original_bole_vertex_indices']]+B['root_new_loops']);assert L.shape==(23,64)
    eligible=L[1:].ravel();assert np.all(np.asarray(B['owner'])[eligible]==0);keep=np.setdiff1d(np.arange(len(K[0])),eligible)
    F=triangulate(B,set(eligible));grade=actual_grade(d['terrain']);v=pose(K,2.8);q=v[L];c=q.mean(1)
    dirs=[]
    for i in range(26,34):
        a=d['branches'][str(i)];z=np.asarray(a['world'],'f8').reshape(a['rings'],a['sides'],3).mean(1);v0=z[len(z)//2,:2]-z[0,:2];a0=math.atan2(v0[1],v0[0]);dirs.append((i,a0))
    # Existing source radial profile and source root anatomical directions.
    u=np.linspace(0,1,len(L))[:,None];r=np.linalg.norm(q[:,:,:2]-c[:,None,:2],axis=2);vec=(q[:,:,:2]-c[:,None,:2])/r[:,:,None];theta=np.arctan2(vec[:,:,1],vec[:,:,0]);lobes=np.max(np.stack([np.exp(-(np.angle(np.exp(1j*(theta-a)))/(.18+.03*(i%3)))**2)for i,a in dirs]),axis=0)
    # Gradual broadened low root foot; no high stem swelling or new exposed toe.
    # The original low annulus moves outward only, with true source roots
    # visibly stronger than intervening soil valleys.
    profile=smooth((u-.58)/.42);wind=[(0.,0.)]+[(x,y)for x in (-.0032,.0032)for y in (-.002304,.002304)]
    ages=sorted(set([.85,1.2,1.8,2.8,4.4,5.3,8.,10.5,12.]+list(np.linspace(.85,12.,85))))
    baseline={a:[metric(pose(K,a),F,L[-1],grade,*w)for w in wind]for a in ages};variants=[]
    for strength in (1.,.8,.6,.4):
        delta=np.zeros_like(v);dr=strength*profile*(.006+.018*lobes);dz=-strength*smooth((u-.43)/.4)*smooth((1-u)/.12)*(.010+.007*(1-lobes));delta[L.ravel(),:2]=(vec*dr[:,:,None]).reshape(-1,2);delta[L.ravel(),2]=dz.ravel()
        new=(K[3]+delta).astype('<f4');new[keep]=K[3][keep].astype('<f4');delta=new.astype('f8')-K[3]
        assert np.array_equal(new[keep],K[3][keep].astype('<f4'))
        rows=[];valid=True
        for a in ages:
            prior=pose(K,a);after=prior+delta*envelope(a);m=[metric(after,F,L[-1],grade,*w)for w in wind];b=baseline[a];ok=all(x['folds']<=y['folds'] and x['tip']<.006 and x['minarea']>1e-12 for x,y in zip(m,b));valid &= ok
            rows.append({'age':a,'old_worst_visible_folds':max(x['folds']for x in b),'new_worst_visible_folds':max(x['folds']for x in m),'new_worst_tip_grade_m':max(x['tip']for x in m),'new_min_cross_m2':min(x['minarea']for x in m),'valid':bool(ok)})
        variants.append({'strength':strength,'actual_candidate_ready':bool(valid),'actual_age_rows':rows})
        if valid:
            out.mkdir(mode=0o700);blob=new.tobytes();(out/'young-root-foot-target.f32').write_bytes(blob)
            m=v+delta;low=L[18];oldr=np.linalg.norm(v[low,:2],axis=1);newr=np.linalg.norm(m[low,:2],axis=1)
            fact={'scope':'Actual young root annulus source only; true eight original root directions and preserved adult/upper stem; sampled conservative wind corners not continuous collision proof; no native or optic acceptance.','actual_candidate_ready':True,'actual_parent_cache_sha256':H(raw),'actual_relative_key_sha256':H(cb),'actual_target_sha256':H(blob),'actual_target_bytes':len(blob),'actual_changed_vertices':int(np.sum(np.any(delta!=0,axis=1))),'actual_exact_other_vertices':len(keep),'actual_root_directions':dirs,'actual_age_rows':rows,'actual_no_change_after_age':12.,'actual_strength':strength,'actual_f43_low_root_radius_old_range_m':[float(oldr.min()),float(oldr.max())],'actual_f43_low_root_radius_new_range_m':[float(newr.min()),float(newr.max())],'actual_f43_max_source_root_xy_change_m':float(np.linalg.norm(delta[:,:2],axis=1).max()),'actual_f43_max_source_root_lowering_m':float(-delta[:,2].min()),'actual_root_foot_clock':'smooth((a-.78)/2.02)*(1-smooth((a-4.4)/7.6))'}
            (out/'source-proof.json').write_bytes(J(fact));print(json.dumps({k:x for k,x in fact.items()if k!='actual_age_rows'},sort_keys=True),flush=True);return
    out.mkdir(mode=0o700);(out/'held-proof.json').write_bytes(J({'actual_candidate_ready':False,'actual_source_variants':variants}));print('HELD',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(k,type=Path)for k in ('cache','chart','out')];a=p.parse_args();main(a.cache,a.chart,a.out)
