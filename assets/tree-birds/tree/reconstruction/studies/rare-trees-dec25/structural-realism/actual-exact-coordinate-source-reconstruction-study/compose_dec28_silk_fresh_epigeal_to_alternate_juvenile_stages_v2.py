"""Distinct fresh Albizia stages, epigeal opposite cotyledons then alternate
first once-pinnate and later one-/two-pair leaves. Existing actual source
root host at two standing sizes, exact belowgrade triangle material and
original prior donor snapshots preserved. New botanical phases not old f1/
f15 recovery or original node/clock reconstruction. No native.
"""
from pathlib import Path
import json,sys
import numpy as np
from scipy.spatial.transform import Rotation
from compose_dec28_jac_f15_curved_cylindrical_hypocotyl_v3 import D,need,sha,hd,faces,faces2tris,pairs,hits,unit,K,smooth,rotate,terrain
from derive_silk_epigeal_juvenile_donor_reconstruction_dec28_v3 import build_epigeal_candidate
# Exact local AABB culling; preserve all candidate pairs and same SAT tol.
def pairs(A,B,Q):
 alo=A.min(1);ahi=A.max(1);blo=B.min(1);bhi=B.max(1);tol=Q['TOL'];n=0;found=[]
 if not len(A)or not len(B):return 0,np.empty((0,2),dtype='i4')
 for start in range(0,len(A),96):
  ix=np.arange(start,min(start+96,len(A)));lo=alo[ix].min(0);hi=ahi[ix].max(0);bi=np.flatnonzero(np.all((bhi>=lo-tol)&(blo<=hi+tol),axis=1))
  if not len(bi):continue
  i,j=np.nonzero(np.all((alo[ix,None]<=bhi[bi][None]+tol)&(ahi[ix,None]>=blo[bi][None]-tol),axis=2));i=ix[i];j=bi[j];n+=len(i)
  hit=Q['sat'](A[i],B[j]);found.extend(zip(i[hit],j[hit]))
 return n,np.asarray(found,dtype='i4').reshape(-1,2)
def clip_host(v,t,z):
 P=v.tolist();edges={};F=[];boundary={}
 def edge(a,b):
  key=tuple(sorted((a,b)))
  if key not in edges:
   u=(z-v[a,2])/(v[b,2]-v[a,2]);assert 0<u<1;w=v[a]+u*(v[b]-v[a]);w[2]=z;edges[key]=len(P);P.append(w.tolist())
  return edges[key]
 for tri in t:
  poly=[]
  for a,b in zip(tri,np.roll(tri,-1)):
   ia=v[a,2]<z;ib=v[b,2]<z
   if ia:poly.append(int(a))
   if ia!=ib:poly.append(edge(int(a),int(b)))
  if len(poly)>=3:
   F.extend((poly[0],poly[i],poly[i+1])for i in range(1,len(poly)-1))
 cuts=set(edges.values())
 for tri in F:
  for a,b in zip(tri,np.roll(tri,-1)):
   if a in cuts and b in cuts:
    k=tuple(sorted((int(a),int(b))))
    if k in boundary:del boundary[k]
    else:boundary[k]=(int(a),int(b))
 # Opposite boundary winding to new ring sidewall.
 d={a:b for a,b in boundary.values()};ring=[next(iter(d))]
 while d[ring[-1]]!=ring[0]:
  nxt=d[ring[-1]];assert nxt not in ring;ring.append(nxt)
 assert len(ring)==len(d)==len(cuts),('multiple actual cut loops',len(ring),len(d),len(cuts))
 return P,F,ring
def stem(v,t,plane,H,targetR,origdir):
 z=plane+.0020;P,F,ring=clip_host(v,t,z);oldN=len(F);seam=np.asarray(P)[ring];cc=seam.mean(0);N=len(ring);assert N>=8
 horizontal=unit(origdir[:2]);lean=.10*H*horizontal/(H-.002);slope0=(origdir[:2]/origdir[2]);rr=np.mean(np.linalg.norm(seam[:,:2]-cc[:2],axis=1));flare=2*rr;assert rr>0 and flare<H*.3
 def center(z1):
  s=z1-z;return np.r_[cc[:2]+lean*s+(slope0-lean)*flare*(1-np.exp(-s/flare)),z1]
 def tangent(z1):return unit(np.r_[lean+(slope0-lean)*np.exp(-(z1-z)/flare),1.])
 ax=tangent(z);off=seam-cc;oldrad=off-(off@ax)[:,None]*ax;U=unit(oldrad[0]);W=unit(np.cross(ax,U));theta=np.unwrap(np.arctan2(oldrad@W,oldrad@U));orient=1
 if np.median(np.diff(theta))<0:W=-W;theta=np.unwrap(np.arctan2(oldrad@W,oldrad@U));orient=-1
 assert np.min(np.diff(theta))>0 and theta[-1]-theta[0]<2*np.pi,(N,float(np.min(np.diff(theta))))
 Nold=N;N=22;angles=theta[0]+np.arange(N)*2*np.pi/N
 oldangles=np.r_[theta,theta[0]+2*np.pi];oldradius=np.linalg.norm(oldrad,axis=1);oldax=off@ax
 sampled_r=np.interp(angles,oldangles,np.r_[oldradius,oldradius[0]]);sampled_a=np.interp(angles,oldangles,np.r_[oldax,oldax[0]])
 rr0=float(np.linalg.norm(oldrad,axis=1).mean());end=plane+H;bud=targetR*.7;bl=2.6*bud
 # True short actively growing plumule, not a persistent adult winter bud.
 heights=sorted(set(np.linspace(z,end-bl,25)[1:].tolist()+[plane+.70*H,plane+.75*H,plane+.78*H,plane+.88*H,plane+.96*H,end-bl*.75,end-bl*.45,end-bl*.15,end]))
 prev=ring;new=[]
 for h in heights:
  if h>=end-bl:
   k=(h-(end-bl))/bl;r=float(np.interp(k,[0,.25,.55,.85,1],[.85*targetR,bud,bud*.88,bud*.45,bud*.12]))
  else:
   s=smooth((h-z)/flare);r=(1-s)*rr0+s*targetR*(1-.12*(h-z)/(end-z))
  t0=tangent(h);U0=rotate(U,ax,t0);W0=orient*unit(np.cross(t0,U0));s=smooth((h-z)/flare);ang=angles;rad=(1-s)*sampled_r*r/rr0+s*r
  # exact old seam retained, axial offsets decay only above seam
  pos=center(h)+(np.cos(ang)[:,None]*U0+np.sin(ang)[:,None]*W0)*rad[:,None]+(1-s)*sampled_a[:,None]*t0
  nxt=list(range(len(P),len(P)+N));P.extend(pos.tolist())
  # Original clipped face oriented along boundary ring edge. Reverse that
  # shared edge in new upper sidewalls, then maintain material winding.
  if len(prev)!=N:
   # Exact topological seam retained; zipper two ordered material angular
   # rings, then regular 22-row anatomical tube, not a high-resolution
   # seam inherited as an inefficient full shaft.
   i=j=0
   while i<Nold or j<N:
    ai=oldangles[i+1]if i<Nold else float('inf');aj=(angles[j+1]if j+1<N else angles[0]+2*np.pi)if j<N else float('inf')
    if ai<=aj:new.append((prev[(i+1)%Nold],prev[i%Nold],nxt[j%N]));i+=1
    else:new.append((prev[i%Nold],nxt[j%N],nxt[(j+1)%N]));j+=1
  else:
   for j in range(N):
    k=(j+1)%N;new.extend(((prev[k],prev[j],nxt[j]),(prev[k],nxt[j],nxt[k])))
  prev=nxt
 tip=len(P);P.append(center(end).tolist());new.extend((prev[(i+1)%N],prev[i],tip)for i in range(N))
 X=np.asarray(P,dtype='f4');T=np.asarray(F+new,dtype='i4');used=np.unique(T);map0=np.full(len(X),-1,dtype='i4');map0[used]=np.arange(len(used),dtype='i4');X=X[used];T=map0[T]
 E=np.sort(np.concatenate((T[:,[0,1]],T[:,[1,2]],T[:,[2,0]])),axis=1);_,cnt=np.unique(E,axis=0,return_counts=True);assert np.all(cnt==2),np.unique(cnt,return_counts=True)
 return X,T,oldN,center,tangent,dict(actual_exact_old_clipped_root_triangles=oldN,actual_material_seam_vertex_count=Nold,actual_regular_shaft_ring_vertices=N,actual_new_thin_hypocotyl_radius_m=targetR,actual_source_basal_seam_radius_m=rr0,actual_new_plumule_length_m=bl,actual_root_cut_plane_m=z,actual_new_standing_height_m=H)
def petiole(v):
 d=unit(v[19]-v[18]);r=v[:9]-v[18];return d,float(np.max(np.linalg.norm(r-(r@d)[:,None]*d,axis=1)))
def main(out):
 p=need(D/'dec28-silk-joint-all13-native-input-v1/joint-all13-native-source-input.npz','aedfb6702b7539fee6c2d83dc662d2946224ca56c1f2f09ac92b70cffcf46be8')
 j=need(p.parent/'joint-all13-native-source-receipt.json','b3dc66bfb9798fde600c6065e246530882241e625cbed7d84081c862f15eaf31')
 r=need(D/'dec28-silk-early-green-one-pair-source-input-v1/early-specimen-green-one-pair-source-receipt.json','2c447e68adb3578e376321e159211ba9798160d8a235972202f8261ce413672d')
 J=json.loads(j.read_bytes());R=json.loads(r.read_bytes());Z=np.load(p,allow_pickle=False);plane=R['fixed_ground_plane_m'];Q={};exec(compile(K.read_bytes(),K.name,'exec'),Q);F=faces(Z['root_faces_flat'],Z['root_face_offsets']);tf=[faces2tris(F,i)for i in(0,1)];G=faces(Z['ground_faces_flat'],Z['ground_face_offsets']);gt=[faces2tris(G,i)for i in(0,1)];held=[];allrows=[];arr={}
 f22=int(np.flatnonzero(Z['sample_frames']==22.)[0]);f15=int(np.flatnonzero(Z['sample_frames']==15.)[0])
 for stage,f,leafspec in [('open_cotyledon_first_true',1.,[('first',f15,.96)]),('established_cotyledon_alternate_juvenile',15.,[('first',f22,.78),('second',f15,.88),('third',f15,.96)])]:
  ix=int(np.flatnonzero(Z['sample_frames']==f)[0]);v=Z['root_world_positions'][ix].astype('f8');height=float(v[:,2].max()-plane);ground=Z['ground_basis'].astype('f8')+float(Z['ground_pressure_samples'][ix])*(Z['ground_pressure'].astype('f8')-Z['ground_basis'].astype('f8'))
  cot=build_epigeal_candidate('cotyledon',1.,nominal_scale=.5);cv=np.asarray(cot.vertices,dtype='f8');ct=np.asarray(cot.triangles,dtype='i4');cpet=cot.groups[0][4];cm=np.full(len(ct),3,dtype='i4')
  for nm,_,_,a,b in cot.groups:
   if nm.endswith('_lamina'):cm[a:b]=2
  maxr=max(petiole(cv)[1],*[petiole(Z[tag+'_world_positions'][i].astype('f8'))[1]for tag,i,_ in leafspec]);sr=max(.0065*height,2.15*maxr)
  # Reference stage photo has long, narrow slightly bowed hypocotyl. Use
  # actual source original primary tangent above real belowgrade collar.
  c0=v[132:264].mean(0);c1=v[:11].mean(0);origdir=c1-c0;assert origdir[2]>0
  hosts=[];rows=[]
  for fan,t0 in enumerate(tf):
   X,T,N,ctr,tan,stat=stem(v,t0,plane,height,sr,origdir);tri=X.astype('f8')[T];n,h=pairs(tri[N:],tri,Q);aa=h[:,0]+N;bb=h[:,1];ok=(aa!=bb)&~np.any(T[aa,:,None]==T[bb,None,:],axis=(1,2));bad=np.unique(np.sort(np.column_stack((aa[ok],bb[ok])),axis=1),axis=0)
   if len(bad):held.append([stage,fan,'new stem self',len(bad)])
   # Exact old belowgrade triangle material retained. Changed upper stem
   # must never contact actual terrain; old base remains permitted.
   for gi,g in enumerate(gt):
    n0,k=pairs(tri[N:],ground[g],Q)
    if len(k):held.append([stage,fan,gi,'new stem aboveground soil contact',len(k)])
   stat.update(fan=fan,actual_new_stem_self_narrow_pairs=n,actual_new_stem_self_pairs=len(bad),actual_new_stem_self_example=bad[:8].tolist(),actual_live_host_sha256=hd(X),actual_live_host_triangles_sha256=hd(T));rows.append(stat);hosts.append((X,T))
  # Different fresh morphological positions on existing source age size;
  # not using historical clocks or old material station claims. Two
  # opposite cotyledons at upper hypocotyl, true leaves alternate.
  first=Z[leafspec[0][0]+'_world_positions'][leafspec[0][1]].astype('f8');d0,_=petiole(first);cotZ=plane+(.75 if f==1. else .70)*height;tc=tan(cotZ);ra=unit(np.cross(tc,d0));organs=[]
  for i in range(2):
   target=ra*(1 if i==0 else -1);d,rad=petiole(cv);u=unit(d-tc*(d@tc));ang=float(np.arctan2(tc@np.cross(u,target),u@target));Rot=Rotation.from_rotvec(tc*ang).as_matrix();rel=(cv-cv[18])@Rot.T;center=ctr(cotZ);ex=[hits(X.astype('f8')[T],center,target)for X,T in hosts];assert all(len(x)%2 and x[0]>1.8*rad for x in ex);seat=center+target*(min(x[0]for x in ex)-.72*rad);P=(rel+seat).astype('f4')
   organs.append((P,ct,cm,cpet,dict(role='fresh biological epigeal cotyledon, exact prior cotyledon donor geometry at seed-scale .5, not old actor clock',node_height_fraction=(cotZ-plane)/height,actual_source_radius_m=rad,new_radial_direction=target.tolist(),fresh_node_m=center.tolist(),actual_source_host_exits_m=[x.tolist()for x in ex])))
  for i,(tag,ind,node)in enumerate(leafspec):
   V=Z[tag+'_world_positions'][ind].astype('f8');T=Z[tag+'_triangles'];z=plane+height*node;ax=tan(z);d,rad=petiole(V);rd=unit(d-ax*(d@ax));c=ctr(z);ex=[hits(X.astype('f8')[U],c,rd)for X,U in hosts];assert all(len(x)%2 and x[0]>1.8*rad for x in ex)
   p0=c+rd*(min(x[0]for x in ex)-.72*rad);P=(V-V[18]+p0).astype('f4');m=np.full(len(T),2,dtype='i4')
   if tag=='third':m=Z['third_material_indices']
   organs.append((P,T,m,36,dict(role='fresh alternate first pinnate or later compound source donor, existing actual snapshot morphology rigid translation, no historical clock',donor_tag=tag,donor_original_source_frame=float(Z['sample_frames'][ind]),prior_source_world_sha256=hd(V.astype('f4')),node_height_fraction=node,actual_source_radius_m=rad,new_radial_direction=rd.tolist(),fresh_node_m=c.tolist(),actual_source_host_exits_m=[x.tolist()for x in ex])))
  for i,(P,T,M,npet,stat)in enumerate(organs):
   tri=P.astype('f8')[T];stat['actual_fan_contacts']=[]
   for fan,(X,U) in enumerate(hosts):
    n,h=pairs(tri,X.astype('f8')[U],Q);ok=h[:,0]<npet;bad=h[~ok];stat['actual_fan_contacts'].append(dict(fan=fan,actual_narrow_pairs=n,actual_finite_petiole=int(ok.sum()),actual_distal=len(bad)))
    if not ok.any()or len(bad):held.append([stage,i,fan,'organ material seat'])
   for fan,g in enumerate(gt):
    n,h=pairs(tri,ground[g],Q)
    if len(h):held.append([stage,i,fan,'organ ground'])
   for k,(V,U,*_)in enumerate(organs[:i]):
    n,h=pairs(tri,V.astype('f8')[U],Q)
    if len(h):held.append([stage,i,k,'organ neighbor',len(h)])
   stat['actual_world_sha256']=hd(P);stat['actual_source_triangles_sha256']=hd(T);rows[0].setdefault('actual_fresh_organ_contacts',[]).append(stat);arr.update({f'{stage}_organ_{i}_world':P,f'{stage}_organ_{i}_triangles':T,f'{stage}_organ_{i}_materials':M})
  X,T=hosts[0];arr.update({stage+'_host_world':X,stage+'_host_triangles':T,stage+'_ground_pressure_sample':np.asarray(Z['ground_pressure_samples'][ix],dtype='f4')});allrows.append(dict(stage=stage,standing_size_source_frame=f,actual_fresh_static_stage_only=True,actual_both_fans=rows))
 result=dict(scope='Distinct fresh Albizia biological phase sequence, source f1/f15 standing sizes only—not historical stage or actual day count. Exact previous all13 root and five original leaf actors/actions retained outside these fresh stages, root host clipped only above true soil, old belowgrade source intact. Opposite epigeal cotyledons, alternate first once-pinnate true organ and progressively bipinnate true leaves. First stage uses smaller actual first-leaf donor f15; later stage uses actual first leaf donor f22 and f15 source second/third. New phases have no assigned original historic chronology. Source relative proportion from actual photo Gmihail 2017 https://commons.wikimedia.org/wiki/File:Albizia_julibrissin,_seedling.jpg (botanical silhouette only; photograph not embedded/traced); USDA Forest Service https://www.fs.usda.gov/nsl/Wpsm/Albizia.pdf epigeal germination; https://www.agri-kanagawa.jp/tebiki/mishou-zukan2011.pdf#page=34 exact species later juvenile; https://w3.biosci.utexas.edu/prc/K12/pages/Albizia%20julibrissin.html leaves alternate. No winter terminal bud assigned, active seedling plumule only. Actual source checks static; emergence interpolation, native optics and full lifecycle remain.',source_hashes={str(x.relative_to(D)):sha(x)for x in(p,j,r)},actual_new_fresh_source_pass=not held,actual_held=held,actual_fresh_stage_rows=allrows)
 assert not out.exists();out.mkdir()
 if not held:
  for k in ('ground_basis','ground_pressure','ground_faces_flat','ground_face_offsets'):arr[k]=Z[k]
  ar=out/'fresh-silk-epigeal-alternate-juvenile-source.npz';np.savez_compressed(ar,**arr);result.update(actual_source_archive_sha256=sha(ar),actual_source_archive_bytes=ar.stat().st_size,actual_source_array_hashes={k:hd(v)for k,v in arr.items()})
 rec=out/'fresh-silk-epigeal-alternate-juvenile-source-receipt.json';rec.write_text(json.dumps(result,indent=2)+'\n');print(sha(rec),held,flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
