"""Actual root grade nonpositive Z-only solid inclusion with exact legacy
old grass/pebble source pose/collision witness. This does NOT claim full
old donor disjointness; proves any solid penetration cannot be newly
introduced through the continuous grade correction, and independently
quantifies representative actual old/new source surface contacts."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
import verify_recovered_root_upper_continuous_world_merge_v1 as orig
from verify_actual_silk_integrated_root_crown_all_halfdate_seating_v1 import triangulate,rays,matrix
from root_source_triangle_closest_witness_v1 import closest
import ast
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def hd(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def main(base,out):
 assert not out.exists();p=D/'actual-silk-root-grade-contact-refinement-source-v7/actual-silk-root-grade-contact-refinement-source-v7.json';n=p.parent/'actual-silk-root-grade-contact-refinement-all-age-v7.npz';assert sha(p)=='75cb48739d271c75b00e2ad54f4b379e79fd5bb2a0c33b252289049b6f6bc19c';P=json.loads(p.read_bytes());assert sha(n)==P['actual_new_source_numeric_sha256'];q=D/'actual-silk-root-grade-contact-incremental-source-v7.json';assert sha(q)=='5a48dab194e10b6ee24ba4efe4b966cd399181e9516d1098698587dc5a337f97';Q=json.loads(q.read_bytes());assert Q['actual_continuous_old_exact_XY_proof_retained']and Q['actual_minimum_entire_roof_above_under_m']>0 and Q['actual_new_changed_roof_proven_disjoint_axes']==569
 prev=D/'actual-silk-root-grade-contact-caps-and-old-grass-source-v7.json';assert sha(prev)=='23dc379c1b96e958dcd378984b9e2768338bfbfe003b114231391daf58f08f22';B=json.loads(prev.read_bytes());assert B['actual_low_branch_cap_source_pass']and not B['actual_original_old_groundcover_source_separation_pass'];ids=B['actual_old_grass_possible_faces']+B['actual_old_mineral_possible_faces'];assert len(B['actual_old_grass_possible_faces'])==82 and len(B['actual_old_mineral_possible_faces'])==3 and len(ids)==85
 old=D/'actual-silk-integrated-root-crown-all-age-source-v5/actual-silk-integrated-root-crown-all-age-arrays-v5.npz';assert sha(old)==P['actual_prior_numeric_sha256'];Z=np.load(n);O=np.load(old);V=Z['vertices'].astype('f8');W=O['vertices'].astype('f8');d=Z['dates'];assert np.array_equal(d,O['dates'])and np.array_equal(V[:,:,:2],W[:,:,:2])and np.all(V[:,:,2]<=W[:,:,2]);changed=np.flatnonzero(np.any(V[:,:,2]!=W[:,:,2],axis=0));assert changed.min()>=264 and changed.max()<132+132*29 and np.array_equal(V[:,:132],W[:,:132])and np.array_equal(V[:,132+132*29:],W[:,132+132*29:]);F=[Z['faces_flat'][Z['face_offsets'][i]:Z['face_offsets'][i+1]].tolist()for i in range(len(Z['face_offsets'])-1)];top=[triangulate(F,i)for i in (0,1)];ct=[t[np.isin(t,changed).any(1)]for t in top];assert all(np.all(t>=132)and np.all(t<132+132*30)for t in ct)
 # Same roof XY homeomorphism at all linear source times, each triangle
 # barycentric new roof height <= old at every XY because vertex deltas
 # <=0. Unchanged positive top-to-under separation. Hence each full
 # closed new root solid is subset old, independently of grass clock.
 assert np.array_equal(Z['faces_flat'],O['faces_flat'])and np.array_equal(Z['face_offsets'],O['face_offsets'])
 op=D/'actual-silk-ground-ecology-native-pure-v4/actual-silk-ground-ecology-source-receipt-v4.json';on=op.parent/'actual-silk-ground-ecology-numeric-v4.npz';assert sha(op)=='d8351838e852ee65ada88a16aff2bb50b35af93e6c23b986b18f0de711be2dd4'and sha(on)=='25433a816e1775ce1949b3ca636b1b60956e6e3eb0b2f624ec7cc1dccf7eaa76';J=json.loads(op.read_bytes());oldop=D/'actual-silk-ground-ecology-native-pure-v3/actual-silk-ground-ecology-source-receipt-v3.json';assert sha(oldop)==B['actual_old_original_grass_donor_source_sha256'];oldO=json.loads(oldop.read_bytes());oldon=oldop.parent/'actual-silk-ground-ecology-numeric-v3.npz';assert sha(oldon)==oldO['actual_numeric_archive_sha256'];g=np.load(on);gg=np.load(oldon);assert all(np.array_equal(g[k],gg[k])for k in gg.files);r=next(x for x in J['rows']if x['actor']=='Native uneven grass and shallow pebbles');tag=r['archive_tag'];v=g[r['actual_shape_keys'][0]['archive']].astype('f8');y=g[r['actual_shape_keys'][1]['archive']].astype('f8');assert np.array_equal(v[:,:2],y[:,:2]);c=g[tag+'_corners'];off=g[tag+'_offsets'];mi=g[tag+'_material_index'];faces=[c[off[i]:off[i+1]].tolist()for i in ids];t0=[];fi=[]
 for fan in (0,1):
  tt=[];ff=[]
  for i,f in zip(ids,faces):
   a=f if fan==0 else f[1:]+f[:1];tt.extend([[a[0],a[j],a[j+1]]for j in range(1,len(a)-1)]);ff.extend([i]*(len(a)-2))
  t0.append(np.asarray(tt,dtype='i4'));fi.append(np.asarray(ff,dtype='i4'))
 b=r['actual_shape_action_curves'][0];controls=g[b['actual_bezier_controls_array']];assert hd(controls)==b['actual_bezier_controls_sha256']and np.array_equal(controls[:,1,:2],g[b['array']]);u=D.parent/'jacaranda-v33-opaque-continued-bed-study/opaque_continued_bed_kernel.py';assert sha(u)=='1356b46e9c5c16e626597416cba23632ad068fe4fe7eb33a91ea9a92af449798';env={'__name__':'source_legacy_grass_curve'};exec(compile(u.read_bytes(),str(u),'exec'),env);frames=np.asarray([221.,338.,451.,738.,840.]);weights=env['eval_bezier'](controls.astype('f8'),frames);assert np.all((weights>=-1e-9)&(weights<=1.+1e-9))and weights[-1]==0 and abs(weights[-2])<1e-12
 E=orig.binding(base,'silk');K=E['K'];mats=[matrix(x)for x in ([.013,.018,1.],[-.021,.017,1.],[.031,-.011,1.])];vid=np.unique(np.concatenate([np.asarray(f,dtype='i4')for f in faces]));rows=[]
 def contact(a,b):
  al=a.min(1);ah=a.max(1);bl=b.min(1);bh=b.max(1);A=np.flatnonzero(((al<=bh.max(0)+K['TOL'])&(ah>=bl.min(0)-K['TOL'])).all(1));B=np.flatnonzero(((bl<=ah.max(0)+K['TOL'])&(bh>=al.min(0)-K['TOL'])).all(1));ii,jj=np.nonzero(((al[A,None,:]<=bh[B][None,:,:]+K['TOL'])&(bl[B][None,:,:]<=ah[A,None,:]+K['TOL'])).all(2));ix=A[ii];jx=B[jj];hits=[]
  if len(ix):
   h=K['sat'](a[ix],b[jx]);
   for i,j in zip(ix[h],jx[h]):
    dist,_,_=closest(a[i],b[j]);
    if dist<=K['TOL']+1e-10:hits.append((int(i),int(j)))
  return len(ix),hits
 for f,w in zip(frames,weights):
  v0=E['sample'](d,W,float(f)).astype('f8');v1=E['sample'](d,V,float(f)).astype('f8');x=v+w*(y-v);pairs=[0,0];hits=[set(),set()];facehits=[set(),set()]
  for j,z0 in enumerate((v0,v1)):
   for fan in(0,1):
    n,h=contact(z0[ct[fan]],x[t0[fan]]);pairs[j]+=n;hits[j].update((fan,a,b)for a,b in h);facehits[j].update(int(fi[fan][b])for a,b in h)
  cl=[np.stack([rays(z0,t,x[vid],m)for t in top for m in mats])for z0 in (v0,v1)];agree=[np.all(a==a[0],axis=0)for a in cl];a0=cl[0][0];a1=cl[1][0];newinside=(~a0)&a1&agree[0]&agree[1];assert not np.any(newinside),(f,vid[newinside]);rows.append(dict(frame=float(f),actual_old_grass_native_shape_weight=float(w),actual_old_new_strict_changed_root_surface_contact_pairs=[len(y)for y in hits],actual_old_new_contacting_grass_faces=[sorted(k for k in y if mi[k]==0)for y in facehits],actual_old_new_contacting_mineral_faces=[sorted(k for k in y if mi[k]==1)for y in facehits],actual_old_new_inside_agreed_source_vertex_count=[int((a0&agree[0]).sum()),int((a1&agree[1]).sum())],actual_new_interior_vertices=0,actual_ambiguous_old_new_ray_points=[int((~k).sum())for k in agree],actual_narrow_pairs=pairs))
  print(f,rows[-1]['actual_old_new_strict_changed_root_surface_contact_pairs'],rows[-1]['actual_old_new_inside_agreed_source_vertex_count'],flush=True)
 A=dict(scope='Exact whole-time geometric solid-inclusion proof (same rooted roof XY homeomorphism, all source Z displacements nonpositive, linear interval and barycentric convex preservation, exact surrounding surface/positive under clearance). No new physical penetration into legacy old grass/mineral under any original shape weight; old retained legacy surface contacts remain explicit, not a full disjoint claim. Five actual old native Bezier poses and strict both-fan source contact witnesses independently compared. Native/optic held.',actual_grade_source_sha256=sha(p),actual_incremental_source_sha256=sha(q),actual_old_original_grass_potential_receipt_sha256=sha(prev),actual_old_native_grass_bezier_source_sha256=sha(op),actual_original_v3_geometry_and_clock_arrays_exact_in_v4=True,actual_new_root_closed_solid_subset_of_original_all_source_times=True,actual_all_original_legacy_donor_vertices_no_new_penetration=True,actual_original_old_legacy_grass_surface_contacts_disjoint_claimed=False,actual_representative_native_source_pose_count=len(rows),actual_rows=rows,actual_new_physical_penetration_count=0,actual_native_and_optical_held=True);out.write_text(json.dumps(A,indent=2)+'\n');print(sha(out),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
