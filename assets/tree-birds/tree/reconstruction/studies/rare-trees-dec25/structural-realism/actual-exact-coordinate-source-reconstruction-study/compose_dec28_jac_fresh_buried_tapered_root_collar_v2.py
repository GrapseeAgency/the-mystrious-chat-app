"""Distinct fresh biological Jac seedling correction after observed bulb.
Rebuild underground collar from measured exact six-root proximal envelope.
Keep all actual root axes, upper stem/cotyledons/protophylls and soil exact;
real collar narrowing occurs below grade rather than exposed sphere.
Source geometry only, no historical/native/full lifecycle claim.
"""
from pathlib import Path
import json,sys
import numpy as np
from compose_dec28_jac_fresh_opposite_cotyledon_protophyll_stage_v1 import D,need,sha,hd,faces,faces2tris,pairs,hits,unit,K,smooth,rotate,terrain,stem,closest_triangle_pair
from compose_dec28_silk_fresh_epigeal_to_alternate_juvenile_stages_v2 import clip_host
def main(out):
 p=need(D/'dec28-jac-fresh-opposite-cotyledon-protophyll-stage-v1/fresh-jac-cotyledon-protophyll-stage-source.npz','c87730e037cb440aa64a38714d6e42d95673fc314388a90f523db7e99b080e65')
 j=need(p.parent/'fresh-jac-cotyledon-protophyll-stage-source-receipt.json','be27efef34a6369cb58e07f62c85e9307351c9efb4d8f991f7a202c7715d42c0')
 base=need(D/'dec28-jac-f15-four-juvenile-fresh-rooted-source-v2/fresh-jac-four-juvenile-rooted-f15-source.npz','f17be1ac18a3af19eb3b663999b3897597ec5738955c068522e739e8797c5d23')
 ap=need(D/'dec28-jac-f15-four-juvenile-apex-source-v1/fresh-jac-f15-four-juvenile-apex-source-receipt.json','cba3b28d0177be0a2ef864e0ed4050ee8809ecb3160f1b0cb915afc32adff13b')
 native=need(D/'dec28-jac-fresh-cotyledon-native-source-input-v1/fresh-jac-cotyledon-native-source-input-receipt.json','289e1a45df69b8e07e65a57d38c9a4339ba35b6b79558465f64b9c94cd08a462')
 prior=need(D/'dec28-jac-fresh-buried-tapered-root-collar-source-v1/fresh-jac-buried-tapered-root-collar-source-receipt.json','bf8d2584679f19a1463054d69e2a5e441a8438a414b12acfa63be69a629a20d2');assert not json.loads(prior.read_bytes())['actual_new_source_pass'];J=json.loads(j.read_bytes());A=json.loads(ap.read_bytes());N=json.loads(native.read_bytes());assert J['actual_new_static_biological_source_pass'];Z=dict(np.load(p,allow_pickle=False));old=np.load(base,allow_pickle=False);V=old['root_host_world'].astype('f8');F=faces(old['root_host_faces_flat'],old['root_host_face_offsets']);plane=N['source_fixed_initial_ground_plane'];H=J['actual_source_both_fans'][0]['actual_new_tube_top_height_m'];priorR=A['actual_fan_rows'][0]['actual_historical_bud_radius_bound_m'];aspect=A['actual_prior_jac_bud_physical_axis_aspect'];grow=N['source_true_ground_pressure'];B=Z['original_ground_basis'].astype('f8')+grow*(Z['original_ground_pressure'].astype('f8')-Z['original_ground_basis'].astype('f8'));gt=[faces2tris(faces(Z['original_ground_corners'],Z['original_ground_offsets']),f)for f in(0,1)]
 roots=Z['six_actual_roots_world'].astype('f8');Q={};exec(compile(K.read_bytes(),K.name,'exec'),Q);rt=[Q['indices'](3,11,k)for k in(0,1)]
 cp=[];maxnear=0.
 for fan,t in enumerate(rt):
  for i in range(6):
   for k in range(i+1,6):
    X=roots[i][t];Y=roots[k][t];_,h=pairs(X,Y,Q)
    for a,b in h:
     w=Q['contact_points'](X[a],Y[b])
     if not len(w):
      w=closest_triangle_pair(X[a],Y[b]);dist=float(np.linalg.norm(w[0]-w[1]));assert dist<=Q['TOL'];maxnear=max(maxnear,dist)
     cp.extend(w.tolist())
 cp=np.asarray(cp);assert len(cp)>0
 # Actual all proximal root ring vertices and pair intersection witnesses
 # must be preserved inside freshly narrowed central collar.
 proximal=roots[:,:11].reshape(-1,3);pts=np.concatenate((cp,proximal));rprox=float(np.max(np.linalg.norm(roots[:,:11]-roots[:,:11].mean(1)[:,None],axis=2)));c0=V[:11].mean(0);c1=V[11:22].mean(0);bottom=float(V[154:165,2].min());bottomC=V[154:165].mean(0)
 supportLow=float(pts[:,2].min()-rprox*.5);supportHigh=float(pts[:,2].max()+rprox*.5);assert bottom<supportLow<supportHigh<plane,(bottom,supportLow,supportHigh,plane)
 hosts=[];rows=[];held=[]
 for fan in(0,1):
  oldX,oldT,cent,tan,cotZ,topZ,stat=stem(V,F,fan,plane,H,priorR,aspect)
  if fan==0:assert np.array_equal(oldX,Z['fresh_rooted_stem_world'])and np.array_equal(oldT,Z['fresh_rooted_stem_triangles'])
  # Keep upper existing fresh stage physically exact. All existing leaves
  # and actual plumule are well above this source cut at 10mm above grade.
  cut=plane+.010;v=oldX.astype('f8').copy();v[:,2]*=-1;P,F0,ring=clip_host(v,oldT,-cut);P=np.asarray(P,dtype='f8');P[:,2]*=-1;P=P.tolist();seam=np.asarray(P)[ring];cc=seam.mean(0);nb=len(F0);assert abs(cc[2]-cut)<1e-10
  orig_seamz=float(stat['actual_original_basal_seam_height_above_true_plane_m']+plane)
  def center(z):
   if z>=orig_seamz:return cent(z)
   if z>=c0[2]:
    return np.r_[c0[:2]+(z-c0[2])/(c1[2]-c0[2])*(c1[:2]-c0[:2]),z]
   return np.r_[c0[:2]+(z-c0[2])/(bottom-c0[2])*(bottomC[:2]-c0[:2]),z]
  rpts=np.asarray([np.linalg.norm(x[:2]-center(x[2])[:2])for x in pts]);supportR=float(rpts.max()+rprox*.65);rs=stat['actual_new_juvenile_hypocotyl_radius_m'];gradeR=rs*1.08;assert supportR>gradeR
  # Truly narrow living stem at grade; original radial root envelope
  # remains wide enough deeper underground, not an exposed root bulb.
  def radius(z):
   if z>=plane:return rs+(gradeR-rs)*np.exp(-(z-plane)/max(.00015,rs*.75))
   if z>=supportHigh:return gradeR+(supportR-gradeR)*smooth((plane-z)/(plane-supportHigh))
   if z>=supportLow:return supportR
   return .22*rs+(supportR-.22*rs)*smooth((z-bottom)/(supportLow-bottom))
  # Measured source seam ring orientation. Preserve exact upper cut and
  # fade old angular irregularities smoothly to physical collar tube.
  Nring=len(ring);off=seam-cc;ax=unit(tan(cut));rad=off-(off@ax)[:,None]*ax;U=unit(rad[0]);W=unit(np.cross(ax,U));theta=np.unwrap(np.arctan2(rad@W,rad@U));orient=1
  if np.median(np.diff(theta))<0:W=-W;theta=np.unwrap(np.arctan2(rad@W,rad@U));orient=-1
  assert np.min(np.diff(theta))>0 and theta[-1]-theta[0]<2*np.pi
  target=theta[0]+np.arange(Nring)*2*np.pi/Nring;rr=float(np.mean(np.linalg.norm(rad,axis=1)))
  # Dense physical depth rows through actual measured root envelope, not
  # only at old decorative points.
  heights=sorted(set(np.linspace(bottom,cut,36)[:-1].tolist()+[plane,supportHigh,supportLow]+[float(x)for x in np.linspace(supportLow,supportHigh,7)]),reverse=True)
  prev=ring;new=[]
  for z in heights:
   # Original V1 strict self witnesses clustered ~-14.5mm at
   # source deep/upper centerline tangent discontinuity: closely spaced
   # tilted cross-sections overlapped. Keep the exact cut axis, then
   # transition to horizontal material sections before grade. The actual
   # underground contact envelope uses horizontal rays; source center
   # path and every radius/support depth remain unchanged. Vertical
   # order now physical, not a tolerance or contact-rule relaxation.
   blend=smooth((cut-z)/.002);a=unit((1-blend)*ax+blend*np.array([0.,0.,1.]));u=rotate(U,ax,a);w=orient*unit(np.cross(a,u));ang=(1-blend)*theta+blend*target;R0=radius(z);r0=(1-blend)*np.linalg.norm(rad,axis=1)*(R0/rr)+blend*R0
   X=center(z)+(np.cos(ang)[:,None]*u+np.sin(ang)[:,None]*w)*r0[:,None]+(1-blend)*(off@ax)[:,None]*a
   nxt=list(range(len(P),len(P)+Nring));P.extend(X.tolist())
   for i in range(Nring):
    k=(i+1)%Nring;new.extend(((prev[k],prev[i],nxt[i]),(prev[k],nxt[i],nxt[k])))
   prev=nxt
  tip=len(P);P.append(center(bottom).tolist());new.extend((prev[(i+1)%Nring],prev[i],tip)for i in range(Nring))
  T=np.asarray(F0+new,dtype='i4');X=np.asarray(P,dtype='f4');used=np.unique(T);mp=np.full(len(X),-1,dtype='i4');mp[used]=np.arange(len(used),dtype='i4');X=X[used];T=mp[T];E=np.sort(np.concatenate((T[:,[0,1]],T[:,[1,2]],T[:,[2,0]])),axis=1);_,cnt=np.unique(E,axis=0,return_counts=True);assert np.all(cnt==2)
  tri=X.astype('f8')[T];n,h=pairs(tri[nb:],tri,Q);aa=h[:,0]+nb;bb=h[:,1];ok=(aa!=bb)&~np.any(T[aa,:,None]==T[bb,None,:],axis=(1,2));bad=np.unique(np.sort(np.column_stack((aa[ok],bb[ok])),axis=1),axis=0)
  if len(bad):held.append([fan,'new collar self',len(bad)])
  # Real all 4332+ contact points/proximal ring vertices inside the
  # actual new mesh, exact horizontal material plane ray (no bounding
  # box proxy or radius-only claim).
  lo=tri[:,:,2].min(1);hi=tri[:,:,2].max(1);margins=[]
  for p0 in pts:
   c=center(p0[2]);d=p0-c;d[2]=0.;rad0=float(np.linalg.norm(d));d=unit(d)if rad0>1e-12 else np.array([1.,0.,0.]);tt=tri[(lo<=p0[2])&(hi>=p0[2])];hh=hits(tt,c,d)
   if len(hh)%2==0:held.append([fan,'root material envelope parity',p0.tolist()]);continue
   margin=float(hh[0]-rad0);margins.append(margin)
   if margin<=Q['TOL']:held.append([fan,'root envelope not contained',margin])
  rr0=[]
  for i,r in enumerate(roots,1):
   t=rt[fan];rr=r[t];nn,k=pairs(tri,rr,Q);w=[];dist=[]
   for a,b in k:
    cp0=Q['contact_points'](tri[a],rr[b])
    if not len(cp0):cp0=closest_triangle_pair(tri[a],rr[b]);dist.append(float(np.linalg.norm(cp0[0]-cp0[1])))
    w.extend(cp0.tolist())
   w=np.asarray(w).reshape(-1,3);assert len(w)>0
   burial=float(np.min(np.minimum(*[terrain(w[:,:2],B,t)for t in gt])-w[:,2]));distal=int(np.count_nonzero(k[:,1]>=22))
   if burial<=0 or distal or max(dist,default=0)>Q['TOL']:held.append([fan,i,'root collar attachment',burial,distal,max(dist,default=0)])
   rr0.append(dict(axis=i,actual_new_root_host_narrow_pairs=nn,actual_physical_proximal_contacts=len(k),actual_distal_contacts=distal,actual_min_true_contact_burial_m=burial))
  for i in range(4):
   V0=Z[f'fresh_organ_{i}_world'].astype('f8');T0=Z[f'fresh_organ_{i}_triangles'];_,h0=pairs(V0[T0],tri[nb:],Q)
   if len(h0):held.append([fan,i,'new collar fresh organ'])
  rows.append(dict(fan=fan,actual_old_upper_exact_triangles=nb,actual_new_collar_self_narrow_pairs=n,actual_new_collar_nonadjacent_self_pairs=len(bad),actual_new_self_witness=bad[:8].tolist(),actual_buried_horizontal_material_sections=True,actual_root_pair_plus_proximal_vertices_inside_count=len(margins),actual_all_root_material_minimum_containment_margin_m=min(margins),actual_measured_root_envelope_radius_with_support_m=supportR,actual_existing_living_stem_radius_m=rs,actual_new_true_grade_collar_radius_m=gradeR,actual_new_support_low_m=supportLow,actual_new_support_high_m=supportHigh,actual_measured_root_support_bound_margin_m=rprox*.65,actual_new_root_support_material_contact_witnesses=rr0,actual_candidate_world_sha256=hd(X),actual_candidate_triangles_sha256=hd(T),actual_new_vertices=len(X),actual_new_triangles=len(T)))
  hosts.append((X,T))
 result=dict(scope='Fresh reference-stage Jac lower bulb correction. Exact six existing root source axes and actual root-root proximal intersection envelope support entirely preserved. New narrow cylindrical abovegrade collar; all larger radius physically under true grade. Exact prior upper stem, four new biological organs and old source clock custody unchanged. Source geometry both fans only, not historical/full lifecycle/native visual acceptance.',source_hashes={str(x.relative_to(D)):sha(x)for x in(p,j,base,ap,native,prior)},actual_root_pair_exact_witness_points=len(cp),actual_root_proximal_ring_witness_points=len(proximal),actual_root_pair_SAT_only_max_nearest_gap_m=maxnear,actual_new_source_pass=not held,actual_held=held,actual_both_source_fans=rows)
 assert not out.exists();out.mkdir()
 if not held:
  X,T=hosts[0];Z['fresh_rooted_stem_world']=X;Z['fresh_rooted_stem_triangles']=T;ar=out/'fresh-jac-buried-tapered-root-collar-source.npz';np.savez_compressed(ar,**Z);result.update(actual_source_archive_sha256=sha(ar),actual_source_archive_bytes=ar.stat().st_size,actual_source_array_hashes={k:hd(v)for k,v in Z.items()})
 rec=out/'fresh-jac-buried-tapered-root-collar-source-receipt.json';rec.write_text(json.dumps(result,indent=2)+'\n');print(sha(rec),len(held),held[:5],flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
