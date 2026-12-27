"""Exact local position-only re-seat for actual structural Leaf0004 when
latent microtip delta fades between f15 and f15.5. Same original material
station, donor, scales, rotation, gates and owner/material clocks; original
local action archived by future native stage. True material point follows
actual corrected ring3 centroid at every source subframe."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def hd(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def main(out):
 assert not out.exists()
 p=D/'actual-jac-early-apical-latent-microtip-source-v3/actual-jac-early-apical-latent-microtip-source-v3.json';assert sha(p)=='15edf84572b2671037501455cccf5bcbd9683300daa485942c7d0ac93fcfca6a';P=json.loads(p.read_bytes());n=p.parent/'actual-jac-early-apical-latent-microtip-delta-v3.npz';assert sha(n)==P['actual_source_delta_archive_sha256'];z=np.load(n);dates=z['dates'];delta=z['deltas'];assert np.array_equal(dates,[1.,15.,15.5])
 a=D/'actual-jac-early-structural-leaf-source-actions-v1/actual-jac-early-structural-leaf-source-actions-receipt-v1.json';assert sha(a)=='ff392ebbcf7dc9941d40f16e0cb1f1a4cf92506b16411f004b801094aa580359';A=json.loads(a.read_bytes());q=a.parent/'actual-jac-early-structural-leaf-source-actions-v1.npz';assert sha(q)==A['actual_numeric_archive_sha256'];r=next(x for x in A['rows']if x['actor']=='Leaf 0004 • 000 axis actual station');assert r['axis']==0 and r['actual_source_station']==.192
 # actual original ring2/3 interpolation (integrated upper source index
 # starts original ring1; original old ring0 is unchanged physical source).
 u=r['actual_source_station']*12;j=int(u);t=u-j;assert j==2
 c=delta[:,:132].astype('f8').reshape(len(dates),12,11,3).mean(2);shift=(1.-t)*c[:,j-1]+t*c[:,j];assert not shift[-1].any()
 curves=[];oldcurves=[];maxerr=0.
 with np.load(q,allow_pickle=False)as z:
  for k in range(3):
   C=r['actual_native_source_curves']['location:'+str(k)];v=z[C['array']];assert hd(v)==C['sha256'];d=np.unique(np.r_[v[:,0],dates]).astype('f4');old=np.interp(d,v[:,0],v[:,1]);s=np.interp(d,dates,shift[:,k]);w=np.column_stack((d,old+s)).astype('f4');oldcurves.append(v.tolist());curves.append(w.tolist())
   assert np.array_equal(w[w[:,0]>15.5],v[v[:,0]>15.5])
   times=np.arange(1.,15.5001,.125);actual=np.interp(times,w[:,0],w[:,1])-np.interp(times,v[:,0],v[:,1]);want=np.interp(times,dates,shift[:,k]);maxerr=max(maxerr,float(np.max(np.abs(actual-want))))
 assert maxerr<1.e-7
 out.write_text(json.dumps(dict(scope='Actual structural original Leaf0004 material-station local translation correction for microtip fade subframe. Same old source leaf scale, rotation, constant gates, donor and owner/material clocks unchanged. Root0 ring2/3 centroid delta material station exact; three original location curves archived and amended only until15.5; float32 interpolation independently verified. Native/optical and strict subframe source held.',actual_microtip_source_sha256=sha(p),actual_structural_leaf_source_sha256=sha(a),actor=r['actor'],actual_original_material_station=r['actual_source_station'],actual_source_correction_dates=dates.tolist(),actual_source_material_station_shift_xyz_m=shift.tolist(),actual_old_structural_local_action_fingerprints=r['actual_structural_source_local_action_fingerprint'],actual_original_location_xyz_curves=oldcurves,actual_new_location_xyz_curves=curves,actual_original_visibility_gate_sha256=r['actual_expected_supported_gate_sha256'],actual_max_float32_material_station_correction_error_m=maxerr,actual_identity_from_frame=15.5),indent=2)+'\n');print(sha(out))
if __name__=='__main__':main(Path(sys.argv[1]).resolve())
