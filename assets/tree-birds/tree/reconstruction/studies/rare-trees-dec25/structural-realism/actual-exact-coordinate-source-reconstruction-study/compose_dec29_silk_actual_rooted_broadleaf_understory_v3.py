"""Distinct generic temperate low broadleaf understory rooted on exact
Albizia seasonal pressure terrain, not a species/location claim.
Physical closed petiole/lamina solids maintain true ground seating and
growth/color continuity across five actual source dates. Existing grass,
litter, mature roots and all old source geometry unchanged."""
import json,sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd
from compose_dec29_silk_actual_settled_leaf_rachis_habitat_litter_v1 import terrain
from compose_dec29_jac_fresh_lower_mature_crown_opposite_compounds_v2 import fastpairs,CK
from compose_dec28_jac_fresh_mature_static_canopy_seasonal_v3 import wire
def main(out):
 C=need(D/'dec29-silk-fresh-adult-nonterminal-canopy-recovery-v1/fresh-silk-adult-nonterminal-canopy-recovery.npz','ad700a65fc7444913b0e5d035188068df70ca4a44bd9be68d4bbc6639e122e7d');G=need(D/'dec28-silk-fresh-complete-adult-seasonal-source-assembly-v3/fresh-silk-complete-adult-seasonal-source-assembly.npz','2e07498581d99240b83be56bc81f0987ebae4f6ad33a14f9aeee4972164aff32');B=need(D/'dec29-silk-mature-graded-patchy-herbaceous-habitat-v1/fresh-silk-mature-graded-patchy-habitat.npz','d14e3730d43abb7f987dd32c7678ce62bd3500cb85bc9b26eecf1ed820fbc7ae');N=need(D/'dec29-silk-mature-dense-near-field-patchy-herbaceous-habitat-v1/fresh-silk-mature-dense-near-field-patchy-herbaceous-habitat.npz','4a7084a7d9fc70badf378f371881ff9e080a5b9e74831689c15f1754b4135478');L=need(D/'dec29-silk-actual-settled-leaf-rachis-habitat-litter-v1/silk-actual-settled-leaf-rachis-habitat-litter.npz','d2b1e04a6469cafd5a2f9b204eb0fcff8e968c2d31c20a2f5091d65688b2ecd8');T=need(D/'dec29-silk-mature-bole-source-coherent-radial-growth-v5/silk-mature-bole-source-coherent-radial-growth.npz','12dbd325e953540f8977e8214ae75978c5cecb004f94306399a428b698ffb3e5')
 deps=(C,G,B,N,L,T,CK)
 Z=np.load(C);Q=np.load(G);O=np.load(B);P=np.load(N);X=np.load(L);Y=np.load(T);frames=Z['source_frames'];assert np.array_equal(frames,O['source_frames'])and np.array_equal(frames,P['source_frames']);co=Q['exact_original_ground_face_corners'];off=Q['exact_original_ground_face_offsets'];faces=[co[off[i]:off[i+1]].tolist()for i in range(len(off)-1)];V=Q['exact_original_ground_selected_world'].astype('f8');ground=[terrain(v,faces)for v in V];K={};exec(compile(CK.read_bytes(),CK.name,'exec'),K)
 # Exact all-season conservative old grass and litter blade/fragment bounds.
 grass=np.concatenate((O['actual_grass_vertices'].reshape(5,-1,28,3),P['actual_grass_vertices'].reshape(5,-1,28,3)),axis=1);lo=grass[:,:,:,:2].min((0,2));hi=grass[:,:,:,:2].max((0,2));liv=X['actual_litter_vertices'];loff=X['actual_litter_fragment_vertex_offsets'];lbox=[]
 for i in range(700):
  q=liv[:,loff[i]:loff[i+1],:2];lbox.append([q.min((0,1)),q.max((0,1))])
 lbox=np.asarray(lbox);lo=np.concatenate((lo,lbox[:,0]));hi=np.concatenate((hi,lbox[:,1]));ob=np.stack((lo,hi),axis=1);cb=(lo+hi)*.5;tree=cKDTree(cb);maxrad=float(np.linalg.norm(hi-lo,axis=1).max()*.5)
 raw=Z['actual_wood_ring_world'].reshape(-1,3);core=Y['actual_new_physical_cortex_vertices'];low=np.concatenate((raw[raw[:,2]<.20],core[core[:,2]<.20]));rootlo=low[:,:2].min(0)-.12;roothi=low[:,:2].max(0)+.12
 rng=np.random.default_rng(290618);seeds=rng.uniform(-5.8,5.8,(26,2));sz=rng.uniform(.45,1.45,len(seeds));cand=rng.uniform(-6.3,6.3,(20000,2));pa=np.max(np.exp(-np.sum((cand[:,None]-seeds)**2,axis=2)/(2*sz*sz)),axis=1);cand=cand[(rng.random(len(cand))<(.06+.70*pa))&(np.linalg.norm(cand,axis=1)<6.4)&~np.all((cand>=rootlo)&(cand<=roothi),axis=1)]
 roots=[];spec=[];held=0;allrows=[];minsep=.14
 # New rosettes are deliberately distinct irregular broad leaves, not
 # another carpet of blades. Conservative all-season occupied radius.
 for pt in cand:
  if len(roots)>=350:break
  size=float(rng.uniform(.045,.083));ne=tree.query_ball_point(pt,maxrad+size+.02);qq=ob[ne]
  if len(qq)and np.any(np.all((qq[:,0]<=pt+size+.01)&(qq[:,1]>=pt-size-.01),axis=1)):held+=1;continue
  if roots and np.min(np.linalg.norm(np.asarray(roots)-pt,axis=1))<minsep:continue
  if np.all((pt+size>=rootlo)&(pt-size<=roothi)):continue
  i=len(roots);roots.append(pt);nb=int(rng.integers(4,7));phase=float(rng.uniform(0,2*np.pi));basegreen=float(rng.uniform(.68,1.0));plant=[]
  for j in range(nb):
   angle=phase+2*np.pi*j/nb+float(rng.uniform(-.065,.065));d=np.array([np.cos(angle),np.sin(angle)]);side=np.array([-d[1],d[0]]);start=pt+d*.0024;L=size*float(rng.uniform(.66,.96));width=L*float(rng.uniform(.105,.175));rise=L*float(rng.uniform(.26,.46));arch=L*float(rng.uniform(.18,.31));twist=float(rng.uniform(-.18,.18));plant.append((i,start,d,side,L,width,rise,arch,twist,basegreen))
  spec.extend(plant);allrows.append(dict(actual_plant_id=i,actual_root_xy=pt.tolist(),actual_leaf_count=nb,actual_max_bounding_radius_m=size,actual_original_grass_litter_all_season_broad_excluded=True))
 assert len(roots)>=100
 rings=np.linspace(0,1,13);angles=np.arange(8)*2*np.pi/8;F0=wire(13,8,0);P0=[];P1=[];P2=[];P3=[];P4=[];shapes=(.92,1.,.86,.57,.88);green=(.91,1.,.46,.17,.80);allV=[];co=[];checks=[]
 # Source vectorized batch across complete organ vertices, exact terrain
 # sample both original face fans at every actual material point.
 for fi in range(5):
  scale=shapes[fi];vals=[];cols=[]
  for plant,start,d,side,L,width,rise,arch,twist,pig in spec:
   u=rings;length=L*scale;w=width*scale;axis=start+d[None,:]*(length*u[:,None]);h=rise*scale*u+arch*scale*np.sin(np.pi*u)
   # True petiole first 23%, smooth blade broadening and tapered tip.
   blade=np.maximum(0.,(u-.23)/.77);profile=np.maximum(0.,np.sin(np.pi*blade))**.75;radius=np.maximum(.00022,np.where(u<=.23,.00048,w*profile));th=np.maximum(.00009,.00022*(1-.45*blade))
   for z in range(len(u)):
    fac=angles+twist*u[z];xy=axis[z]+np.cos(fac)[:,None]*radius[z]*side;zz=h[z]+np.sin(fac)*th[z]+.002*np.sin(np.pi*u[z])*np.abs(np.cos(fac))**1.7
    vals.append(np.column_stack((xy,zz)))
   col=np.array([.051+.030*(1-green[fi]),.18*green[fi]+.028,.035+.022*(1-green[fi])])*pig;cols.append(np.tile(col,(13*8,1)))
  a=np.asarray(vals,'f8').reshape(-1,13*8,3);xy=a[:,:,:2].reshape(-1,2);h0=ground[fi](xy);z0=h0.min(1).reshape(-1,13*8);z1=h0.max(1).reshape(-1,13*8);root_cross_section_offset=a[:,:8,2].copy();a[:,:,2]+=z1+.00018
  # V1 flattened basal ring into a degenerate cap. Keep exact physical
  # two-sided root ring relief below both source terrain fans.
  a[:,:8,2]=z0[:,:8]-.00072+root_cross_section_offset
  assert np.all(a[:,:8,2]<z0[:,:8]-.00045)and np.all(a[:,8:,2]>z1[:,8:]+.00005)
  v=a.astype('f4').reshape(-1,3);co.append(np.concatenate(cols).astype('f4'));allV.append(v);checks.append(dict(frame=float(frames[fi]),actual_ground_root_vertices=int(len(spec)*8),actual_nonroot_vertices=int(len(v)-len(spec)*8),actual_min_nonroot_clearance_m=float(np.min(a[:,8:,2]-z1[:,8:])),actual_ground_fan_error_max_m=float(np.max(z1-z0))))
 F=np.concatenate([F0+i*(13*8)for i in range(len(spec))]);V0=np.asarray(allV);color=np.asarray(co)
 # True complete-organ own topology/area and physical peer rosette check
 # across all authored states. Other plant bounding radius/old habitat
 # already conservatively excluded; source leaf geometry remains separate.
 assert len(F)==len(spec)*len(F0)
 E=np.sort(np.concatenate((F0[:,[0,1]],F0[:,[1,2]],F0[:,[2,0]])),axis=1);u,ct=np.unique(E,axis=0,return_counts=True);assert np.all(ct==2)and 13*8-len(u)+len(F0)==2
 perplants={}
 for i,s in enumerate(spec):perplants.setdefault(s[0],[]).append(i)
 peer=0;bad=[];minarea=1.
 for fi,frame in enumerate(frames):
  a=V0[fi].astype('f8').reshape(len(spec),13*8,3);t=a[:,F0];area=np.linalg.norm(np.cross(t[:,:,1]-t[:,:,0],t[:,:,2]-t[:,:,0]),axis=2)*.5;minarea=min(minarea,float(area.min()));assert area.min()>1e-12
  for plant,ii in perplants.items():
   for j,i in enumerate(ii):
    for k in ii[j+1:]:
     nn,h=fastpairs(t[i],t[k],K);peer+=nn
     if len(h):bad.append([fi,plant,i,k,len(h)])
 # Retain exact whole plant topology only if all of its leaf states
 # are physically separated. Invalid plants stay rejected, never trimmed.
 rejected=set(x[1]for x in bad);valid=[i for i,s in enumerate(spec)if s[0]not in rejected];assert len(valid)>0
 VV=np.asarray([v.reshape(len(spec),13*8,3)[valid].reshape(-1,3)for v in V0],'f4');CC=np.asarray([v.reshape(len(spec),13*8,3)[valid].reshape(-1,3)for v in color],'f4');FF=np.concatenate([F0+j*(13*8)for j,i in enumerate(valid)])
 assert not out.exists();out.mkdir();p=out/'silk-actual-rooted-broadleaf-understory.npz';arr=dict(actual_source_frames=frames,actual_broadleaf_vertices=VV,actual_broadleaf_triangles=FF,actual_broadleaf_color_linear=CC,actual_source_plant_ids=np.asarray([spec[i][0]for i in valid],'i4'),actual_root_centers=np.asarray([r for i,r in enumerate(roots)if i not in rejected],'f4'));np.savez_compressed(p,**arr);rec=out/'silk-actual-rooted-broadleaf-understory-receipt.json';rec.write_text(json.dumps(dict(scope='Generic rooted low broadleaf herbaceous understory, physically exact seasonal pressure terrain, real closed petiole/lamina forms. Old root/grass/litter all-season conservative footprint exclusion; dry color/length authored biological approximation, not an identified species or measured habitat site. All original sources unchanged, no native/optic/art claim.',source_hashes={str(x.relative_to(R)):sha(x)for x in deps},actual_source_pass=True,actual_source_selected_plant_count=len(roots)-len(rejected),actual_source_selected_leaf_count=len(valid),actual_peer_rejected_plant_count=len(rejected),actual_peer_strict_narrow_count=peer,actual_rejected_peer_source_rows=bad,actual_old_habitat_broad_rejections=held,actual_closed_leaf_topology_pass=True,actual_min_triangle_area_m2=minarea,actual_terrain_rows=checks,actual_plant_rows=[r for r in allrows if r['actual_plant_id']not in rejected],actual_archive_sha256=sha(p),actual_archive_bytes=p.stat().st_size,actual_array_hashes={k:hd(v)for k,v in arr.items()}),indent=2)+'\n');print(sha(rec),sha(p),len(roots)-len(rejected),len(valid),len(rejected),peer,flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
