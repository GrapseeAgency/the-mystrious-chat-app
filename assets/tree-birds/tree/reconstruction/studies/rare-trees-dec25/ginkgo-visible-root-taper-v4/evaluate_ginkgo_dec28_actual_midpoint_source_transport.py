"""Root-authorized exact original Ginkgo evaluator at actual ages .263
and .3175, then the immutable .236 correction field. No interpolation,
native, external network, altered original source, or hidden substitutes.
The original evaluator and stock hashes, topology and regenerated
.236 exact mother bytes are independently required before midpoint data.
"""
import argparse,hashlib,json,os,resource,sys,time
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;R=D.parent;SRC=R/'paired-native-source-reconstruction-basal-roots-v3-ginkgo';STOCK=R/'autumn-gold-ginkgo-v51-cambial-crown'
CACHE='def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a'
TRANSPORT='a574b1cc42ba7009e581083eb62273d433969e933e7fe284d942ed39416c6385'
ANCHOR='0e9bfb6030ec4e283d5c54b03c2485c66700fd9365781bed650c19ad7697ac12'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(q,m):
 if not q:raise RuntimeError(m)
def dig(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def main():
 p=argparse.ArgumentParser()
 for n in ('workspace','cache','anchor','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();w=a.workspace.resolve(strict=True);need(a.cache==w/'ginkgo-dec28-v3-cache-cold' and a.anchor==w/'Ginkgo-Dec28-Actual-Young236-Established-Leader-Dormant29-Corrected.f32le' and a.out==w/'ginkgo-dec28-exact-source-midpoint-transport' and a.out.is_dir() and not a.out.is_symlink() and not (a.out/'receipt.json').exists(),'exact root-created isolated output state')
 os.sched_setaffinity(0,[min(os.sched_getaffinity(0))]);resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_AS,(4*1024**3,4*1024**3));resource.setrlimit(resource.RLIMIT_FSIZE,(80_000_000,80_000_000));resource.setrlimit(resource.RLIMIT_CPU,(240,240))
 need(sha(SRC/'reconstructed_cambial_geometry.py')=='6584e881c827799b022c0c0979e124aa83c1a7f3e9eff954f19aaf89eaa6e1ce' and sha(D/'derive_ginkgo_dec28_actual_continuous_young_correction_field.py')=='0bf8e68176a2e8927e2f14cc47f080057515f3e684ef562048fa5b5e862aa1bb' and sha(D/'Ginkgo-Dec28-Actual-0236-0290-0345-Continuous-Material-Transport-Source.json')==TRANSPORT and sha(a.anchor)==ANCHOR and sha(a.cache/'Reconstructed-Cambial-Source-Cache.json')==CACHE,'exact original evaluator/corrected source pins')
 for n,h in {'botanical_geometry.py':'28a00283b473f557006f3e994c641035f9fd81fb9d8f79e711765611333d0dc4','botanical_nodes.py':'c96dc43a3639a5c87a79cb49212adb1eec776b8288ca36c549ee0d2e80e9d937','botanical_presets.py':'5e93cdef93fb6f8a27ba070d703ded6cf38a36e5465bd84d9999993d8fef4d74','cambial_geometry.py':'c60c94e35358a8b8d5da2cf6ee58672907bb214e302c9bd2efac711069f3ec67','author_rare_tree.py':'a1919ab9d2f48249529746ce8b5f12adf7529f24d86956ee02a7913756dbc23e'}.items():need(sha(STOCK/n)==h,'exact source stock member '+n)
 j=json.loads((a.cache/'Reconstructed-Cambial-Source-Cache.json').read_bytes());need(j['expected_source_counts']==[529990,572844,19092,82374,754],'actual source count roster')
 for n in ('Source-Geometry-Metadata.json','Dense-Vertex-Map.i32le','Face-Offsets.i32le','Face-Indices.i32le','Face-Material-Roles.i32le','Wood-Age-0p236.f32le','Wood-Age-0p290.f32le','Wood-Age-0p345.f32le'):
  need(sha(a.cache/n)==j['members'][n]['sha256'],'exact prior mother/topology '+n)
 sys.path.insert(0,str(SRC));sys.path.insert(0,str(STOCK));from botanical_presets import SPEC;from reconstructed_cambial_geometry import CambialPlant
 from derive_ginkgo_dec28_actual_continuous_young_correction_field import apply_transport
 t=time.monotonic();plant=CambialPlant(SPEC['ginkgo']);need((plant.n_verts,len(plant.faces),len(plant.axes))==(529990,572844,19092),'actual evaluator topology')
 counts=np.asarray([len(f)for f in plant.faces],np.int32);offs=np.r_[0,np.cumsum(counts,dtype=np.int64)].astype('<i4');flat=np.fromiter((v for f in plant.faces for v in f),'<i4',count=int(offs[-1]))
 for n,A in (('Dense-Vertex-Map.i32le',np.asarray(plant._dense,dtype='<i4')),('Face-Offsets.i32le',offs),('Face-Indices.i32le',flat),('Face-Material-Roles.i32le',np.asarray(plant.face_role,dtype='<i4'))):need(dig(A)==j['members'][n]['sha256'],'exact regenerated source topology '+n)
 del offs,flat,counts
 A=plant.wood(.236);need(A.dtype==np.float32 and A.shape==(529990,3) and dig(A)==j['members']['Wood-Age-0p236.f32le']['sha256'],'actual independently regenerated exact anchor old geometry')
 C=np.fromfile(a.anchor,'<f4').reshape(-1,3);need(np.array_equal(apply_transport(A,A,C,.236),C),'actual corrected .236 anchor exact')
 rows=[]
 for a0 in (.263,.3175):
  V=plant.wood(a0);need(V.dtype==np.float32 and V.shape==A.shape and np.isfinite(V).all(),'actual un-interpolated age source evaluation');W=apply_transport(V,A,C,a0);tag=str(a0).replace('.','p');p0=a.out/f'Actual-Original-Age-{tag}.f32le';p1=a.out/f'Actual-Transported-Age-{tag}.f32le'
  for p0x,X in ((p0,V),(p1,W)):
   with p0x.open('xb')as f:f.write(np.ascontiguousarray(X,dtype='<f4').tobytes())
   need(sha(p0x)==dig(X),'actual midpoint readback')
  # Directly compare actual source dormant shaft extents and real parent
  # source birth conditions. A full physical contact screen is separate.
  d=np.asarray(plant._dense,np.int32);bad=[];dormant=0;living=0
  for q in plant.axes:
   i=q.id;k=plant.offset[i];rr=d[k:k+q.rings*q.sides];rr=rr[rr>=0]
   if q.start>a0:
    dormant+=1;e0=float(np.linalg.norm(np.ptp(V[rr],axis=0)));e1=float(np.linalg.norm(np.ptp(W[rr],axis=0)))
    if e1-e0>2e-6:bad.append(i)
   else:living+=1
  err=float(np.max(np.abs((W.astype(float)-C)-(V.astype(float)-A))))
  need(err<2e-6,'actual original midpoint displacement increments retained')
  rows.append({'age':a0,'actual_original_key':p0.name,'actual_original_key_sha256':sha(p0),'actual_corrected_key':p1.name,'actual_corrected_key_sha256':sha(p1),'actual_original_height_m':float(V[:,2].max()),'actual_corrected_height_m':float(W[:,2].max()),'actual_orthogonal_correction_error_m':err,'actual_dormant_source_axes':dormant,'actual_living_or_root_source_axes':living,'actual_excess_dormant_source_axis_ids':bad})
  print(a0,rows[-1]['actual_corrected_key_sha256'],len(bad),flush=True)
 out={'schema':'anuxeve.ginkgo.dec28.actual_direct_midpoint_evaluation_and_transport','actual_source_cache_sha256':CACHE,'actual_source_transport_sha256':TRANSPORT,'actual_corrected_anchor_sha256':ANCHOR,'actual_regenerated_exact_original_anchor_sha256':dig(A),'actual_exact_regenerated_topology':True,'actual_midpoint_rows':rows,'actual_dormant_structure_held':any(r['actual_excess_dormant_source_axis_ids']for r in rows),'actual_midpoint_contact_not_run':True,'actual_wall_s':round(time.monotonic()-t,3),'scope':'Actual source evaluator positions at .263/.3175, not interpolation. Exact .236 old source and topology replay proven; transported source and actual dormant/velocity scope only. No midpoint physical root/wood/leaf contact, native or optical acceptance.'}
 with (a.out/'receipt.json').open('x')as f:json.dump(out,f,indent=2,sort_keys=True);f.write('\n')
 print(sha(a.out/'receipt.json'),flush=True)
if __name__=='__main__':main()
