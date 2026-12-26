"""Distinct live physical front cap candidate, follows unchanged actual
source centerline. The original future reserve tube rings are nearly
coincident until real elongation. Single-ring inflation was unsafe;
instead make a tiny continuous physically ordered cap using the same
reserved material vertices before original first leaf. Original
native absolute old keys and owner actions stay unchanged: future
additive offset helper uses actual source time, zero before/after.
Focal Silk source only, exact sampled local collision/shape gates;
no whole-scene/continuous/native/visual proof.
"""
from pathlib import Path
import hashlib,json,sys,numpy as np
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def smooth(t):t=np.clip(t,0.,1.);return t*t*(3.-2.*t)
def cap_target(old,scale,amp):
 center=old.mean(1);rad=np.sqrt(np.mean(np.sum((old-center[:,None])**2,axis=-1),axis=1));seg=np.linalg.norm(np.diff(center,axis=0),axis=1);s=1.
 live=np.flatnonzero(seg*scale>.0002)
 if len(live)<1 or live[-1]>=len(old)-3 or scale<.1:return old.copy(),-1,0.
 k=int(live[-1]+1);ext=float(np.sum(seg[k:])*scale)
 if k<1 or ext>.0006:return old.copy(),-1,0.
 taper=rad[k-1]*.43;target=max(rad[k],min(taper,.00014/max(scale,.1)))
 if (target-rad[k])*scale<2.e-6:return old.copy(),-1,0.
 # Preserve all originally fully extended stem rings before k. Reuse
 # actual formed preceding ring's angular correspondence and true live
 # tangent; cap spreads only formerly unextended material reserve.
 tang=center[k]-center[k-1];tang/=np.linalg.norm(tang)
 u=old[k-1]-center[k-1];u-=np.outer(u@tang,tang);u/=np.linalg.norm(u,axis=1)[:,None]
 tail=len(old)-1-k;a=np.linspace(0.,1.,tail+1)
 # Tiny original actual live stem-proportional cap, not added showy bud.
 L=max(target*1.65,min(ext/max(scale,.1),target*3.0));rr=target*(.10+.90*np.cos(a*np.pi/2.));cc=center[k]+a[:,None]*L*tang[None,:]
 want=old.copy();want[k:]=cc[:,None,:]+rr[:,None,None]*u[None,:,:]
 # No new root or clock. Confidence smoothly falls as reserve begins
 # real elongation; even when front index moves newly interpolated
 # point key data preserves a continuous spatial offset curve.
 conf=float(smooth(1.-ext/.0006));new=old+(want-old)*(amp*conf)
 assert np.array_equal(new[:k],old[:k]);return new,k,conf
def main(base):
 code=base/'structural-realism/actual-young-shoot-advancing-tip-taper-source-study/actual_pioneer_growing_tip_local_taper_candidate_v1.py';assert sha(code)=='06fe19f3ffe62e7dd19764c941fae826569a6832703c135189a66e7582bd9438'
 F={'__name__':'source_held_simple_cap'};exec(compile(code.read_bytes(),code.name,'exec'),F)
 p=F['P']['silk'];root=base/'structural-realism';a=base/p['author'];g=root/p['ring'];tr=root/p['trans'];stock=base/p['stock'];assert tuple(sha(z)for z in (a,g,tr,stock))==(p['A'],p['R'],p['T'],p['S'])
 f=base/'structural-realism/actual-young-shoot-advancing-tip-taper-source-study/actual-pioneer-f48-local-front-taper-attempt1/silk.json';assert sha(f)=='73646e0ab10ecfcbf5fa4cf6e40a38d66bf345865ac1a4531f1de3e0475be241';failure=json.loads(f.read_text());assert not failure['actual_local_source_candidate_pass']
 q=json.loads(a.read_text());ax=p['axis'];old=q['stable_axis_history'][ax];assert old['born']==31
 assert all(x['first']>=65 for x in q['leaf_anchor_witnesses']if x['axis']==ax) and not any(x['axis']==ax for key in ('flower_anchor_witnesses','fruit_anchor_witnesses')for x in q[key])and all(y['born']>=132 for y in q['stable_axis_history']if y['parent']==ax)
 pre='axis_%04d_'%ax;arc=np.load(g);tx=np.load(tr);dates=arc[pre+'dates'];v=arc[pre+'rings'];td=tx[pre+'dates'];sc=tx[pre+'uniform_scale'];loc=tx[pre+'location'];assert v.shape[1:]==(13,11,3)
 kern=root/'native-upper-cambium-source-study/native_changed_triangle_collision_kernel.py';acc=root/'actual-source-proof-exact-acceleration/exact_source_proof_acceleration_v1.py';assert sha(kern)=='17b95395a1586686540a28f63b55c351223caee70cf9e685e61095cfe864d2b8'and sha(acc)=='605fa3a96c219adc1ce983877b62ac6f8c652a13690befd65dad9484a2b56e77'
 K={};X={};exec(compile(kern.read_bytes(),kern.name,'exec'),K);exec(compile(acc.read_bytes(),acc.name,'exec'),X);X['install'](K)
 T=[K['indices'](13,11,z)for z in (0,1)]
 H=np.arange(36.,64.01,.5);testH=np.arange(36.,64.01,.25);trials=[];ok=None
 for weight in (1.,.6,.3):
  D=[];rr=[]
  for t in H:
   b=F['interp'](dates,v,t);s=float(np.interp(t,td,sc))
   phase=float(smooth((t-36.)/12.)*smooth((64.-t)/16.))
   n,k,conf=cap_target(b,s,weight*phase);delta=(n-b).astype('f4')
   assert not np.any(delta[:max(0,k)])
   if t in (36.,64.):assert not np.any(delta)
   D.append(delta);rr.append(dict(source_frame=float(t),actual_source_local_active_front_ring=k,source_candidate_alpha=weight*phase*conf,actual_source_original_owner_scale=s,actual_source_candidate_max_local_offset_m=float(np.linalg.norm(delta,axis=2).max())))
  D=np.stack(D);bad=0;badnormal=0;tests=0;badrows=[];maxjump=0.;maxworld=0.
  for x,y in zip(D[:-1],D[1:]):maxjump=max(maxjump,float(np.linalg.norm(y-x,axis=2).max()))
  for t in testH:
   b=F['interp'](dates,v,t);delta=F['interp'](H,D,t);s=float(np.interp(t,td,sc));n=b+delta
   if not np.any(delta)or s<=1.e-10:continue
   # Strict unchanged original proximal first material ring; latest
   # actual first existing organ date f65 unaffected as delta exactly
   # zero at f64 and after. No owner/key/camera clock changed.
   assert np.array_equal(n[0],b[0]);bb=(b*s).reshape(-1,3);nn=(n*s).reshape(-1,3);changed=np.any(bb!=nn,axis=1);maxworld=max(maxworld,float(np.linalg.norm(delta*s,axis=2).max()))
   for fan,tris in enumerate(T):
    O=K['Mesh'](bb,nn,tris,changed);newp,n0=K['new_pairs'](O,O,same=True);tests+=n0;bad+=len(newp)
    # Original physically extended stem through last touched material
    # front retains known old outward face orientation. Reserved old
    # near-coincident rings have no physical stem-span normal to
    # conserve; independently ensure positive nonzero area for new
    # cap shell triangles whenever genuinely changed and formed.
    c,r=F['rad'](b);seg=np.linalg.norm(np.diff(c,axis=0),axis=1);physical=np.flatnonzero(seg*s>.0002);front=int(physical[-1]+1)if len(physical)else -1
    oo=bb[tris];vv=nn[tris];aa=np.cross(oo[:,1]-oo[:,0],oo[:,2]-oo[:,0]);zz=np.cross(vv[:,1]-vv[:,0],vv[:,2]-vv[:,0]);ao=np.linalg.norm(aa,axis=1);az=np.linalg.norm(zz,axis=1)
    formed=O.changed&(ao>1.e-16)&(az>1.e-16)&(np.max(tris//11,axis=1)<=front)
    count=0
    if np.any(formed):
     co=(aa[formed]*zz[formed]).sum(1)/(ao[formed]*az[formed]);count=int(np.sum((co<0.)|(az[formed]<ao[formed]*.20)))
    badnormal+=count
    if len(newp)or count:badrows.append(dict(source_date=float(t),fan=fan,new_local_nonadjacent_source_triangle_pairs=len(newp),new_formed_source_orientation_or_area_failures=count))
  report=dict(candidate_amplitude=weight,actual_new_local_nonadjacent_pairs=bad,actual_changed_formed_triangle_orientation_or_area_failure_count=badnormal,all_original_local_pair_checks=tests,actual_source_max_one_half_step_local_delta_change_m=maxjump,actual_source_max_world_scaled_delta_m=maxworld,actual_sampled_failure_rows=badrows)
  trials.append(report)
  if bad==0 and badnormal==0:
   ok=(D,rr);break
 o=dict(scope='Actual old source held single-ring candidate and original native supported ring/transform archive. Distinct tiny same-topology advancing cap offset on old reserved tail only, exact old root/owner/clock/key material outside original pre-leaf source interval. Local sampled actual quarter dates and both native topology fans only. No native save/render, whole-scene contact or birth optics claim.',species_slug='silk',source_master_sha256=p['M'],source_author_sha256=p['A'],source_exact_original_native_ring_archive_sha256=p['R'],source_exact_original_native_owner_archive_sha256=p['T'],exact_actual_stock_supported_emergence_sha256=p['S'],exact_held_old_single_ring_failure_sha256=sha(f),actual_selected_existing_original_axis=ax,actual_source_first_existing_leaf_date=65,actual_candidate_zero_outside_source_dates=[36,64],actual_all_sampled_true_quarter_dates=testH.tolist(),actual_source_candidate_local_trials=trials,actual_candidate_local_gate_pass=ok is not None,actual_native_no_save_or_launch=True)
 if ok:
  D,rr=ok;o['actual_candidate_source_half_date_key_values']=H.tolist();o['actual_candidate_source_offset_field_sha256']=hd(D);o['actual_candidate_source_offset_xyz_float32_m']=D.tolist();o['actual_candidate_source_living_front_rows']=rr
 return o
if __name__=='__main__':
 assert len(sys.argv)==2
 print(json.dumps(main(Path(sys.argv[1])),ensure_ascii=False,separators=(',',':')))
