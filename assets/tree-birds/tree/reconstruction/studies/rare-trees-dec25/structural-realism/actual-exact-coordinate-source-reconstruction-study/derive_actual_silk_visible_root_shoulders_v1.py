"""Distinct artistic physical source after actual f738 baseline root macro
showed broad conical stump and almost no visible lateral root flare. Reduce
only basal inter-root shoulder width and modestly lift genuine dorsal root
skin near the existing radial toes; all distal toes and undersides unchanged.
No saved-native or collision/optical acceptance; real source checks next."""
from pathlib import Path
import hashlib,json,sys
import numpy as np
import verify_recovered_root_upper_continuous_world_merge_v1 as orig
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def smooth(x):x=np.clip(x,0.,1.);return x*x*(3.-2.*x)
def main(base,out):
 assert not out.exists();out.mkdir()
 optic=D/'actual-silk-physical-diagnostic-baseline-rootmacro-v1/actual-native-optic-receipt.json';assert sha(optic)=='28607e05f14d1b585e96d311588eb3320fd1001d30f0b430ac80ba56113c8b8d'
 rs=D/'actual-silk-root-upper-diagnostic-native-stock-v4/actual-root-upper-diagnostic-native-stock-receipt.json';assert sha(rs)=='57375fc3b5254c006a4105d821c152f6dd9e3206d060af33f52eff36b4f90283'
 E=orig.binding(base,'silk');S={i:(E['original'][i][0],E['combined'].get(i,E['original'][i][1]))for i in range(7)};A={};rows=[]
 for i,(dates,v)in S.items():
  x=v.copy();before=v.astype('f8')
  for j,t in enumerate(dates):
   g=float(smooth((float(t)-170.)/185.));a=before[j];ct=a.mean(1)
   if i==0 and g>0:
    # The basal circumference is widest only in directions of actual
    # long radial support axes; no arbitrary decorative toe.
    root=[]
    for rid in range(1,7):
     d,rr=S[rid];z=E['sample'](d,rr,float(t));p=z[7].mean(0)[:2]-ct[0,:2];n=np.linalg.norm(p)
     if n>1e-6:root.append(p/n)
    assert root
    for u,k in ((0,.23),(1,.09)):
     p=a[u,:,:2]-ct[u,:2];r=np.linalg.norm(p,axis=1);q=p/np.maximum(r[:,None],1e-12)
     z=np.clip(q@np.asarray(root).T,-1.,1.);ang=np.min(np.arccos(z),axis=1);ridge=np.exp(-.5*(ang/.20)**2);sc=1.-g*k*(1.-.68*ridge)
     x[j,u,:,:2]=(ct[u,:2]+p*sc[:,None]).astype('f4')
   if i>0 and g>0:
    for u,w in ((3,.16),(4,.54),(5,.88),(6,1.),(7,.83),(8,.47),(9,.12)):
     z=a[u,:,2]-ct[u,2];rad=float(np.linalg.norm(a[u]-ct[u],axis=1).mean());top=np.maximum(0.,z)/max(float(np.max(z)),1e-12)
     # Genuine upper root skin only. Smooth dorsal height fades before the
     # buried terminal cap; no movement of lower half or lateral footprint.
     dz=g*w*(.007+.45*rad)*top**1.6
     x[j,u,:,2]=(a[u,:,2]+dz).astype('f4')
  if i==0:
   assert np.array_equal(x[:,:, :,2],v[:,:,:,2])and np.array_equal(x[:,2:],v[:,2:])
  else:
   c=v.astype('f8').mean(2);below=v[:,:,:,2]<=c[:,:,None,2]
   assert np.array_equal(x[:,:,:,:2],v[:,:,:,:2])and np.array_equal(x[:,:3],v[:,:3])and np.array_equal(x[:,10:],v[:,10:])and np.array_equal(x[:,:,:,2][below],v[:,:,:,2][below])
  early=dates<=170;assert np.array_equal(x[early],v[early])
  A[f'axis_{i:04d}_dates']=dates;A[f'axis_{i:04d}_rings']=x
  q=E['sample'](dates,v,738);r=E['sample'](dates,x,738);rows.append(dict(axis=i,actual_native_keys=len(dates),actual_original_physical_geometry_sha256=hd(v),actual_candidate_geometry_sha256=hd(x),actual_native_changed_key_count=int(np.count_nonzero(np.any(x!=v,axis=(1,2,3)))),actual_max_change_m=float(np.max(np.linalg.norm(x.astype('f8')-v,axis=3))),actual_f738_max_change_m=float(np.max(np.linalg.norm(r.astype('f8')-q,axis=2)))))
 p=out/'actual-silk-visible-root-shoulders-targets-v1.npz';np.savez_compressed(p,**A);j=out/'actual-silk-visible-root-shoulders-source-receipt.json';j.write_text(json.dumps(dict(scope='Unverified stronger physical Silk root visible shoulder source, motivated by actual baseline conical stump macro. Actual native earlier repaired physical source, no new separate decorative root toe. Distal/underside/root xy unchanged; original lower trunk z and upper rings stable; strict real contact and optics held.',actual_baseline_optic_receipt_sha256=sha(optic),actual_physical_stock_sha256=sha(rs),actual_new_source_numeric_sha256=sha(p),actual_new_source_numeric_bytes=p.stat().st_size,actual_native_and_full_contacts_held=True,rows=rows),indent=2)+'\n');print(sha(j))
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
