"""Exact source V2 safe early bud expressed as root geometry node local
temporal delta; no basal body changes and no native source launch."""
from pathlib import Path
import sys,json,hashlib,numpy as np
import verify_recovered_root_upper_continuous_world_merge_v1 as O
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def main(base,out):
 bp=D/'actual-silk-integrated-root-crown-all-age-source-v5/actual-silk-integrated-root-crown-all-age-arrays-v5.npz';cp=D/'actual-silk-early-apical-bud-seat-safe-source-v2/actual-silk-early-apical-bud-seat-safe-arrays-v2.npz';cr=D/'actual-silk-early-apical-bud-seat-safe-halfdate-contacts-v2.json';r=json.load(cr.open());assert sha(cr)=='dfd04ee6a4b76d952a30d59aab9e300ff21f4a863e2f4c6df8f4c02200fa380a'and r['actual_new_apical_bud_source_pass']
 E=O.binding(base,'silk')
 with np.load(bp)as b,np.load(cp)as c:
  d=b['dates'];V=b['vertices'];q=c['dates'];W=c['vertices'];dates=q[(q>=1)&(q<=22)];delta=[]
  for f in dates:
   i=np.flatnonzero(q==f)[0];v=E['sample'](d,V,float(f)).astype('f4');x=(W[i].astype('f8')-v).astype('f4');assert not np.any(x[132:]);delta.append(x)
  delta=np.asarray(delta,dtype='f4');assert np.any(delta[:-1])and not np.any(delta[-1]);rows=[]
  for f in np.arange(1.,22.01,.5):
   v=E['sample'](d,V,float(f)).astype('f4');want=E['sample'](q,W,float(f)).astype('f4');i=min(np.searchsorted(dates,f,side='right')-1,len(dates)-2);t=(f-float(dates[i]))/float(dates[i+1]-dates[i]);a=(delta[i].astype('f8')*(1.-t)+delta[i+1].astype('f8')*t).astype('f4');got=(v+a).astype('f4');err=float(np.max(np.abs(got.astype('f8')-want)))
   assert err<2.e-7 and np.array_equal(got[132:],v[132:]);rows.append(dict(frame=f,actual_source_geometry_node_equivalent_max_coordinate_residual=err))
  # Existing prior source archive was formed before failed receipt helper
  # NameError. Do NOT overwrite it; reconstruct exact arrays and byte-check
  # equivalent payload, add only the missing ordinary receipt.
  out.mkdir(exist_ok=True);p=out/'actual-silk-early-apical-bud-local-delta-v2.npz'
  if p.exists():
   with np.load(p)as existing:assert np.array_equal(existing['dates'],dates)and np.array_equal(existing['deltas'],delta)
  else:np.savez_compressed(p,dates=dates,deltas=delta)
  j=out/'actual-silk-early-apical-bud-local-delta-v2-receipt.json';assert not j.exists();j.write_text(json.dumps(dict(scope='Actual source V2 safe apical bud expressed as additive temporal source vectors on unchanged exact integrated V5 absolute vertex mesh. Zero displacement on all basal roof/arch/underside vertices and all ages after f22; independent all source halfdate numerical replay, no native GN or art assertion.',actual_v5_source_numeric_sha256=sha(bp),actual_v2_safe_apex_source_numeric_sha256=sha(cp),actual_v2_safe_apex_contact_sha256=sha(cr),actual_source_delta_date_count=len(dates),actual_source_delta_dates=dates.tolist(),actual_source_delta_archive_sha256=sha(p),actual_source_delta_archive_bytes=p.stat().st_size,actual_source_deltas_sha256=hd(delta),actual_original_basal_root_geometry_exact=True,actual_source_delta_replay_halfdates=len(rows),actual_max_delta_replay_geometry_residual=max(x['actual_source_geometry_node_equivalent_max_coordinate_residual']for x in rows),rows=rows),indent=2)+'\n');print(sha(j))
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
