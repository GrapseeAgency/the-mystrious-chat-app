"""Actual Silk early living organ source affine map: exact native supported
organ local action source arrays for all 4,607 original leaf/flower/fruit
actors and actual source owner/gates. Any visible positive organ body must
remain above mixed root triangles under common positive affine field.
Actual daylit and alternate folding relative leaf donor geometry enclosed;
no fictional nursery leaf replacement or native claim."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
from scipy.spatial.transform import Rotation
import verify_recovered_root_upper_continuous_world_merge_v1 as orig
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def hd(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def main(base,out):
 assert not out.exists();g=D/'actual-silk-young-vertical-growth-field-v1.json';w=D/'actual-silk-young-height-wood-affine-source-v1.json';assert sha(g)=='0292e27ec3a0583055c4a11907e1b8beba7ede6e9cbbfaa7342840f8c05588a2'and sha(w)=='ea306030d8bfbe9541121e8e312dae9f2e636b3f5bc2dca93fd569aa9387d527';G=json.loads(g.read_bytes());W=json.loads(w.read_bytes());assert W['actual_pass'];d=np.asarray([r['frame']for r in W['rows']]);h=np.asarray([r['actual_aboveground_vertical_growth_scale']for r in G['rows']]);mix=np.asarray([r['actual_highest_mixed_root_triangle_z']for r in W['rows']]);assert len(d)==441
 sp=D/'actual-rebuilt-supported-emergence-silk-v1/actual-distinct-supported-emergence-author-receipt.json';assert sha(sp)=='ffe4c91aa0e418a1d836eb089d86cddb5bab88e7fd919119a64f6b00eda5d9eb';S=json.loads(sp.read_bytes());support={r['actor']:r for r in S['organ_rows']};assert len(support)==4607
 lp=D/'actual-silk-existing-leaf-actions-pure-v1/actual-silk-existing-leaf-source-actions-receipt.json';ln=lp.parent/'actual-silk-existing-leaf-source-actions.npz';assert sha(lp)=='e7076f892dc1f5b7d2f026b74c26b275f16805b9c2fb91fa72fde8713ab2250c'and sha(ln)=='3d5a3acbdce202c3489815cf68d9749c4031c05af6b92bbec432daec19924fa1';L=json.loads(lp.read_bytes())
 fp=D/'actual-silk-existing-flower-actions-pure-v1/actual-silk-existing-flower-source-actions-receipt.json';fn=fp.parent/'actual-silk-existing-flower-source-actions.npz';assert sha(fp)=='3686e79dd622b07fa5eb3b75ce97c5eea709671d9171c3b42b43f396b8223c22';F=json.loads(fp.read_bytes());assert sha(fn)==F['actual_numeric_archive_sha256']
 rp=D/'actual-silk-native-fruit-pair-actions-pure-v1/actual-silk-fruit-pair-source-actions-receipt.json';rn=rp.parent/'actual-silk-fruit-pair-source-actions.npz';assert sha(rp)=='ddeaa3282a1e67e1eecf9f728c4709123457bd0f9523562147f98da6c04810a7';R=json.loads(rp.read_bytes());assert sha(rn)==R['actual_source_archive_sha256']
 ep=D/'actual-silk-native-organ-donor-numeric-pure-v3/actual-silk-organ-donor-source-numeric-receipt.json';en=ep.parent/'actual-silk-organ-donor-source-numeric.npz';assert sha(ep)=='055261f74962297983f1f8e93fd70f3ffffe64b8e1ee21707e913b20e50c6f23'and sha(en)=='21d71f6d4172076d386f26510491e493aa5fa8b3f5a1b07d82e043be7a35387d';donor={}
 with np.load(en)as z:
  for r in json.loads(ep.read_bytes())['rows']:
   k=r['archive_tag'];v=z[k+'_positions'];assert hd(v)==r['actual_original_position_sha256'];arr=[v.astype('f8')]
   for i,pin in enumerate(r['actual_relative_key_sha256']):
    x=z[k+f'_shape_{i:02d}'];assert hd(x)==pin;arr.append(x.astype('f8'))
   assert len(arr) in (1,3);donor[r['donor']]=arr
 own=orig.owner_path(base,'silk');assert sha(own)==orig.OWNER_PINS['silk']['owner_archive_sha'];counts={};rows=[];held=[];checks=0;active_kinds={}
 with np.load(ln)as l,np.load(fn)as f,np.load(rn)as r,np.load(own)as o:
  for kind,source,rr in [('leaf',l,L['rows']),('flower',f,F['rows']),('fruit',r,[row[k]for row in R['rows']for k in ('green','dry')])]:
   counts[kind]=len(rr);active_kinds[kind]=0
   for x in rr:
    a=support[x['actor']];assert a['kind']==kind and a['axis']==x['axis']and a['mesh']==x.get('source_donor',x.get('donor'));i=x['axis'];C=x['actual_native_curves'];q={}
    for t in ('location','rotation_euler','scale'):
     cols=[]
     for j in range(3):
      v=source[C[t+':'+str(j)]['array']];assert hd(v)==C[t+':'+str(j)]['sha256'];cols.append(np.interp(d,v[:,0],v[:,1]))
     q[t]=np.column_stack(cols)
    gate=source[C['hide_render:0']['array']];assert np.array_equal(gate,source[C['hide_viewport:0']['array']]);
    if a['new_visibility_gate']:assert np.array_equal(gate,np.asarray(a['new_visibility_gate'],dtype='f4'))
    else:assert hd(gate)==a['old_visibility_float32_sha256']
    vis=gate[np.clip(np.searchsorted(gate[:,0],d,'right')-1,0,len(gate)-1),1]<.5
    if i<7:sc=np.ones(len(d));loc=np.zeros((len(d),3));active=np.ones(len(d),bool)
    else:
     k=f'axis_{i:04d}';od=o[k+'_dates'];s=o[k+'_uniform_scale'];l0=o[k+'_location'];sc=np.interp(d,od,s);loc=np.column_stack([np.interp(d,od,l0[:,j])for j in range(3)]);active=(d>=od[1])&(sc>1e-8)
    active &= vis&(q['scale'].max(1)*sc>1e-8)
    if not active.any():continue
    active_kinds[kind]+=1;assert a['mesh'] in donor,(kind,a['mesh']);M=Rotation.from_euler('xyz',q['rotation_euler'][active]).as_matrix();S0=q['scale'][active];C0=(q['location']*sc[:,None]+loc)[active,2];fmin=np.full(active.sum(),np.inf)
    for v in donor[a['mesh']]:
     z0=np.sum(v[None,:,:]*M[:,None,2,:]*S0[:,None,:],axis=2)*sc[active,None]+C0[:,None];fmin=np.minimum(fmin,z0.min(1));checks+=z0.size
    gap=(fmin-mix[active])*h[active];bad=gap<=2e-7
    for j,k in enumerate(np.flatnonzero(active)):
     if bad[j]:held.append(dict(actor=x['actor'],frame=float(d[k]),actual_gap_m=float(gap[j]),actual_original_body_min_z=float(fmin[j]),actual_mixed_root_max_z=float(mix[k])))
    rows.append(dict(actor=x['actor'],axis=i,kind=kind,actual_early_positive_native_halfdates=int(active.sum()),actual_min_common_affine_gap_m=float(gap.min()),actual_held_count=int(bad.sum())))
 assert counts==dict(leaf=3081,flower=1290,fruit=236);Q=dict(scope='Actual all supported original Silk organ local action and gates/owner source, actual early visible positive body over both actual daylit/folding leaf donor targets in common positive affine map. All inactive flower/fruit clocks verified. Native/optical held.',actual_native_support_source_sha256=sha(sp),actual_growth_source_sha256=sha(g),actual_wood_source_sha256=sha(w),actual_all_original_organ_clocks_checked=counts,actual_early_positive_actor_counts=active_kinds,actual_donor_vertex_pose_checks=checks,actual_min_shared_affine_gap_m=min(r['actual_min_common_affine_gap_m']for r in rows),actual_held_count=len(held),actual_held_rows=held,actual_pass=not held,rows=rows);out.write_text(json.dumps(Q,indent=2)+'\n');print(json.dumps({k:v for k,v in Q.items()if k not in ('rows','actual_held_rows')}),flush=True)
 if held:raise SystemExit(3)
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
