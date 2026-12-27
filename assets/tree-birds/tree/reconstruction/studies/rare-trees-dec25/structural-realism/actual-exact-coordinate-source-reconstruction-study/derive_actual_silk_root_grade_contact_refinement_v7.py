"""Actual physical Silk root grade-contact refinement after real rejected
paired ecology optic. Keep immutable original integrated crown XY footprint,
old upper and buried skirt, six true root dorsal centerline/radius arches.
Reduce only unnatural circumferential inter-root shoulder and its inflated
merge radius, increasingly after actual cambial development. No native art
or full temporal/contact acceptance from this source candidate."""
from pathlib import Path
import sys,json,hashlib,ast
import numpy as np
import actual_silk_integrated_root_crown_age_geometry_v5 as old
from derive_actual_silk_integrated_root_crown_all_age_v5 import soil,verify_topology
import verify_recovered_root_upper_continuous_world_merge_v1 as orig
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def main(base,out):
 assert not out.exists();out.mkdir();op=D/'actual-silk-root-artist-paired-scout6-ecology-v1/actual-silk-root-artist-scout6-receipt.json';assert sha(op)=='4be1dd5f5728b193d6e535328ab7889f511c70c94a4fb08a268e23a53deaa5bb';p=D/'actual-silk-integrated-root-crown-all-age-source-v5/actual-silk-integrated-root-crown-all-age-source-v5.json';P=json.loads(p.read_bytes());n=p.parent/'actual-silk-integrated-root-crown-all-age-arrays-v5.npz';assert sha(n)==P['actual_source_numeric_archive_sha256']=='9fe76871b10e261839c0bcd5a2178e01e88bed0674906506da89b7d8be37179a';q=np.load(n);dates=q['dates'];oldarr=q['vertices'];flat=q['faces_flat'];off=q['face_offsets'];F=[flat[off[j]:off[j+1]].tolist()for j in range(len(off)-1)];E=orig.binding(base,'silk');S={i:(E['original'][i][0],E['combined'].get(i,E['original'][i][1]))for i in range(7)};G=soil();src=Path(old.__file__);assert sha(src)==P['actual_source_age_geometry_kernel_sha256'];tree=ast.parse(src.read_bytes());func=next(x for x in tree.body if isinstance(x,ast.FunctionDef)and x.name=='roof_geometry');original=ast.unparse(func);a="shoulder=-.030*g+(h0+.030*g)*np.exp(-(d/(.045*g))**1.55)";b="k=.012*g;blend=np.maximum(0.,k-np.abs(shoulder-ridge));height=np.maximum(shoulder,ridge)+blend**2/(4*k)";text=src.read_text();assert text.count(a)==text.count(b)==1
 # Actual physical root ridge confidence derives directly from each measured
 # old root centerline/radius field, not from radial art pattern or randomness.
 # Inter-root collar decays sooner; genuine root dorsal ridges remain exact.
 text=text.replace(a,"refine=float(smooth((f-221.)/230.));confidence=smooth((ridge+.030*g)/(.040*g));oldshoulder=-.030*g+(h0+.030*g)*np.exp(-(d/(.045*g))**1.55);width=.045*g*(1.-.50*refine*(1.-confidence));shoulder=-.030*g+(h0+.030*g)*np.exp(-(d/width)**1.55)")
 text=text.replace(b,"k=.012*g*(1.-.46*refine*(1.-confidence));blend=np.maximum(0.,k-np.abs(shoulder-ridge));proposal=np.maximum(shoulder,ridge)+blend**2/(4*k);oldk=.012*g;oldblend=np.maximum(0.,oldk-np.abs(oldshoulder-ridge));oldheight=np.maximum(oldshoulder,ridge)+oldblend**2/(4*oldk);bound=.040*g;height=oldheight-bound*np.tanh(np.maximum(0.,oldheight-proposal)/bound)")
 newtree=ast.parse(text);newfunc=next(x for x in newtree.body if isinstance(x,ast.FunctionDef)and x.name=='roof_geometry');node=ast.Module(body=[newfunc],type_ignores=[]);ast.fix_missing_locations(node);env=old.__dict__.copy();exec(compile(node,str(src),'exec'),env);model=env['roof_geometry'];arrays=[];rows=[];N=old.N;M=old.M;idx=np.arange(132,132+N*M);rootfirst=idx[:N];rootouter=idx[-N:]
 for i,f0 in enumerate(dates):
  f=float(f0);ground,w=G(f);prev,faces,stats=old.roof_geometry(E,S,ground,f);assert faces==F and np.array_equal(prev,oldarr[i]);v,faces,st=model(E,S,ground,f);assert faces==F and np.array_equal(v[:132],prev[:132])and np.array_equal(v[132+N*M:],prev[132+N*M:])and np.array_equal(v[:,:2],prev[:,:2])and np.array_equal(v[rootfirst],prev[rootfirst])and np.array_equal(v[rootouter],prev[rootouter]);delta=v.astype('f8')-prev.astype('f8');assert delta[:,2].max()<=1e-8 and delta[:,2].min()>=-.045,(f,float(delta[:,2].min()),float(delta[:,2].max()))
  if f<=221:assert np.array_equal(v,prev)
  top=verify_topology(v,F);assert all(x['actual_new_triangle_min_area']>1e-14 and x['actual_new_roof_xy_min_double_area']>0 and x['actual_signed_closed_source_volume']>0 for x in top)
  rel0=prev[idx,2].astype('f8')-ground(prev[idx,:2]);rel1=v[idx,2].astype('f8')-ground(v[idx,:2]);visible=[int((rel0>.002).sum()),int((rel1>.002).sum())];assert visible[1]<=visible[0];lost=int(((rel0>.002)&(rel1<=.002)).sum());assert all(x['actual_visible_dorsal_roof_points']>0 for x in st['actual_actual_root_regions']) if f>=451 else True
  # None of the six true original outer arch regions lose their mature max
  # dorsal height by more than the local previous smooth max blend; no toe
  # arch removed, old exact radius/terminal/XY and buried endpoints fixed.
  if f>=451:
   for a,b in zip(stats['actual_actual_root_regions'],st['actual_actual_root_regions']):assert a['root_axis']==b['root_axis']and b['actual_visible_dorsal_max_height_m']>=a['actual_visible_dorsal_max_height_m']-.001 and b['actual_visible_root_max_radius_m']>=a['actual_visible_root_max_radius_m']-.025
  rows.append(dict(frame=f,actual_changed_source_roof_vertices=int(np.count_nonzero(delta[:,2])),actual_maximum_local_interroot_lowering_m=float(-delta[:,2].min()),actual_old_new_visible_roof_vertices=visible,actual_visible_interroot_collar_points_reburied=lost,actual_old_new_dorsal_roots=[dict(axis=a['root_axis'],old_height_m=a['actual_visible_dorsal_max_height_m'],new_height_m=b['actual_visible_dorsal_max_height_m'],old_outer_visible_radius_m=a['actual_visible_root_max_radius_m'],new_outer_visible_radius_m=b['actual_visible_root_max_radius_m'])for a,b in zip(stats['actual_actual_root_regions'],st['actual_actual_root_regions'])],actual_topology=top,actual_new_geometry_sha256=hd(v)));arrays.append(v)
  if f in (1.,221.,338.,451.,738.,840.):print(f,visible,lost,float(-delta[:,2].min()),flush=True)
 a=out/'actual-silk-root-grade-contact-refinement-all-age-v7.npz';np.savez_compressed(a,dates=dates,vertices=np.asarray(arrays,dtype='f4'),faces_flat=flat,face_offsets=off);j=out/'actual-silk-root-grade-contact-refinement-source-v7.json';j.write_text(json.dumps(dict(scope='Distinct actual all-age root smoothly bounded physical inter-root collar depression driven by true physical old root dorsal field, preserve old exact mature toe arch ridge and terminal geometry, unchanged XY/upper/buried first and outer roof, no positive displacement. Actual source old full mesh byte-exact replay and new both fans local source topology each key. Full interstage/soil/wood/grass/pruning/native optic held.',actual_rejected_paired_artist_receipt_sha256=sha(op),actual_prior_root_source_sha256=sha(p),actual_prior_numeric_sha256=sha(n),actual_original_root_source_kernel_sha256=sha(src),actual_source_old_geometry_exact_all_58_dates=True,actual_new_source_numeric_sha256=sha(a),actual_source_date_count=len(dates),actual_root_only_nonpositive_z=True,actual_smooth_physical_local_maximum_depression_m=.040,actual_all_six_mature_dorsal_root_regions_retained=True,actual_native_and_full_physical_source_held=True,rows=rows),indent=2)+'\n');print(sha(j),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
