"""Distinct prospective healthy compact actual Albizia f22 internodes.
Exact original five material leaf identities and actual rounded apex,
below-grade/root unchanged. Monotone smooth vertical growth field only
between actual leaf support bands; every complete old leaf rigidly
translated on its full source band, no smaller leaflet or fake clock.
Strict exact old/new finite actual source contacts both host triangulations."""
from pathlib import Path
import json,sys
import numpy as np
from derive_dec28_silk_f22_apex_preserved_192_material_split_v2 import D,need,sha,hd,build,faces,K
from compose_dec29_jac_fresh_lower_mature_crown_opposite_compounds_v2 import fastpairs
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def main(out):
 H=D/'dec28-silk-f22-apex-five-juvenile-native-source-v2';p=need(H/'silk-f22-apex-five-juvenile-native-source.npz','e03460dfc73cb02cad58c1626b194eb8070cc14e8c40f2b0612c809fec88934e');pr=need(H/'silk-f22-apex-five-juvenile-native-source-receipt.json','1ef3219d3e72602682e858f6be53f498bf12cd61d27e3a36f0c9f479ad356fdc');A=need(D/'DEC28-SILK-f22-APEX-PRESERVED-192-MATERIAL-SPLIT-v2.json','5dd2f09cb3d470546ea80cd312502eb35d1cc02e59b0b2a7fd0752c94384b3a4');J=need(D/'dec28-silk-joint-all13-native-input-v1/joint-all13-native-source-input.npz','aedfb6702b7539fee6c2d83dc662d2946224ca56c1f2f09ac92b70cffcf46be8');Z=np.load(p);B=np.load(J);a=json.loads(A.read_bytes());assert json.loads(pr.read_bytes())['actual_new_source_pass'];i=int(np.flatnonzero(B['sample_frames']==22.)[0]);v=B['root_world_positions'][i].astype('f8');f=faces(B['root_faces_flat'],B['root_face_offsets']);names=('first','second','third','fourth','fifth');leaf={n:Z[n+'_world_positions'].astype('f8')for n in names};lf={n:Z[n+'_triangles']for n in names};bands=[(n,float(q[:,2].min())-.0015,float(q[:,2].max())+.0015)for n,q in leaf.items()];assert all(bands[i][2]<bands[i+1][1]for i in range(4));plane=float(json.loads(pr.read_bytes())['actual_fixed_ground_plane_m']);base=.015;end=float(Z['compact_apex_root_world'][:,2].max());gaps=[];prev=base
 for n,lo,hi in bands:gaps.append((prev,lo));prev=hi
 gaps.append((prev,end));assert all(a<b for a,b in gaps)
 def field(X,frac):
  out=X.copy();h=X[:,2];delta=np.zeros(len(X));jac=np.ones(len(X))
  for lo,hi in gaps:
   u=(h-lo)/(hi-lo);delta-=frac*(hi-lo)*smooth(u);mask=(u>0)&(u<1);jac[mask]-=frac*6*u[mask]*(1-u[mask])
  assert np.min(jac)>.70;out[:,2]+=delta;out[h<=base]=X[h<=base];return out
 Q={};exec(compile(K.read_bytes(),K.name,'exec'),Q);oldhosts=[]
 for fan,r in enumerate(a['actual_fan_rows']):
  n,t,changed,_=build(v,f,fan,a['actual_derived_cut_material_fraction'],r['actual_historical_bud_radius_bound_m']);assert hd(n)==r['actual_candidate_vertex_sha256']and hd(t)==r['actual_candidate_triangle_sha256'];used=np.unique(t);mp=np.full(len(n),-1,'i4');mp[used]=np.arange(len(used));vv=n.astype('f4')[used];ff=mp[t]
  if fan==0:assert np.array_equal(vv,Z['compact_apex_root_world'])and np.array_equal(ff,Z['compact_apex_root_triangles'])
  oldhosts.append((vv,ff))
 # Measure complete exact original supporting host triangle envelopes,
 # not guessed leaf geometry. A triangle spanning a leaf node is one
 # indivisible source face; overlapping support bands must translate as
 # one actual material band. Only genuinely untouched axial gaps deform.
 support=[]
 for n in names:
  lo=float(leaf[n][:,2].min());hi=float(leaf[n][:,2].max());counts=[]
  for fan,(V,F)in enumerate(oldhosts):
   nn,h=fastpairs(leaf[n][lf[n]],V.astype('f8')[F],Q);assert len(h)>0
   q=V[F[np.unique(h[:,1])]][:,:,2];lo=min(lo,float(q.min()));hi=max(hi,float(q.max()));counts.append(dict(fan=fan,actual_host_source_triangles=np.unique(h[:,1]).tolist(),actual_original_contacts=len(h),actual_original_narrow=nn))
  support.append(dict(actor=n,actual_complete_support_min_m=lo,actual_complete_support_max_m=hi,actual_original_both_host_fans=counts))
 bands0=[(r['actor'],r['actual_complete_support_min_m']-.00035,r['actual_complete_support_max_m']+.00035)for r in support];bands=[]
 for n,lo,hi in bands0:
  if bands and lo<=bands[-1][2]:prev=bands.pop();bands.append((prev[0]+'+'+n,prev[1],max(hi,prev[2])))
  else:bands.append((n,lo,hi))
 assert bands and bands[0][1]>base and bands[-1][2]<end
 gaps=[];prev=base
 for n,lo,hi in bands:
  assert lo>prev;gaps.append((prev,lo));prev=hi
 gaps.append((prev,end));print('actual support bands',bands,'gaps',gaps,flush=True)
 def proof(frac):
  ar={};rows=[];held=[];new={};deltas={}
  for n,V in leaf.items():
   x=field(V,frac);dz=x[:,2]-V[:,2];assert np.ptp(dz)<2e-15;new[n]=x.astype('f4');deltas[n]=float(dz[0]);ar[n+'_old_world']=V.astype('f4');ar[n+'_new_world']=new[n];ar[n+'_triangles']=lf[n]
  for fan,(V,F)in enumerate(oldhosts):
   X=field(V.astype('f8'),frac).astype('f4');assert np.array_equal(X[V[:,2]<=base],V[V[:,2]<=base]);A=V.astype('f8')[F];B=X.astype('f8')[F];a=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]);b=np.cross(B[:,1]-B[:,0],B[:,2]-B[:,0]);la=np.linalg.norm(a,axis=1);lb=np.linalg.norm(b,axis=1);dp=np.sum(a*b,axis=1)/(la*lb);bad=np.flatnonzero((lb*.5<=1e-12)|(dp<=.70))
   if len(bad):held.append([fan,'host orientation',len(bad)])
   changed=np.flatnonzero(np.any(A!=B,axis=(1,2)));nn,hit=fastpairs(B[changed],B,Q);ii=changed[hit[:,0]];jj=hit[:,1];mask=(ii!=jj)&~np.any(F[ii,:,None]==F[jj,None,:],axis=(1,2));selfhit=np.unique(np.sort(np.column_stack((ii[mask],jj[mask])),axis=1),axis=0)
   if len(selfhit):held.append([fan,'nonincident self',len(selfhit)])
   rr=[]
   for n in names:
    old=leaf[n][lf[n]];cur=new[n].astype('f8')[lf[n]];counts=[];hits=[]
    for x,y in((old,A),(cur,B)):
     k,h=fastpairs(x,y,Q);counts.append(k);hits.append(set(map(tuple,h.tolist())))
    introduced=hits[1]-hits[0];lost=hits[0]-hits[1];rr.append(dict(actor=n,actual_old_contacts=len(hits[0]),actual_new_contacts=len(hits[1]),actual_introduced=len(introduced),actual_lost=len(lost),actual_narrow=counts,actual_first_introduced=sorted(introduced)[:10],actual_first_lost=sorted(lost)[:10]))
    if introduced or lost:held.append([fan,n,len(introduced),len(lost)])
   rows.append(dict(fan=fan,actual_changed_host_triangles=len(changed),actual_host_orientation_min_dot=float(np.min(dp)),actual_host_self_narrow=nn,actual_host_nonincident_self=len(selfhit),actual_leaf_contact_rows=rr));ar[f'host_fan_{fan}_old_world']=V;ar[f'host_fan_{fan}_new_world']=X;ar[f'host_fan_{fan}_triangles']=F
  peer=[]
  for i,n in enumerate(names):
   for m in names[i+1:]:
    nn,h=fastpairs(new[n].astype('f8')[lf[n]],new[m].astype('f8')[lf[m]],Q);peer.append([n,m,nn,len(h)])
    if len(h):held.append(['peer',n,m,len(h)])
  return ar,rows,peer,held,deltas
 # One bounded primary candidate only, no amplitude fishing against strict contact.
 frac=.18;arr,rows,peer,held,deltas=proof(frac);print('actual proof before durable receipt',held,deltas,flush=True);assert not out.exists();out.mkdir();rec=out/'silk-f22-actual-compact-internode-receipt.json';result=dict(scope='Prospective healthy compact f22 static morphology, no historical clock claim. Exact source old five complete leaf donors individually rigid translated by plateau at real material height. Actual belowground and lower collar fixed, monotone C1 z contraction only between exact full original both-fan support triangle bands, merged when original material overlaps. Both actual host source fan contact, ordered shape and all peer checks; original geometry retained. No native/art claim.',source_hashes={str(x.relative_to(D.parent.parent)):sha(x)for x in(p,pr,A,J,K)},actual_candidate_fraction=frac,actual_old_ground_plane_m=plane,actual_fixed_collar_top_m=base,actual_original_complete_support_rows=support,actual_support_bands=bands,actual_interband_gaps=gaps,actual_rigid_leaf_z_deltas_m=deltas,actual_source_rows=rows,actual_peer_rows=peer,actual_holds=held,actual_source_pass=not held)
 if not held:
  arc=out/'silk-f22-actual-compact-internode.npz';np.savez_compressed(arc,**arr);result.update(actual_archive_sha256=sha(arc),actual_archive_bytes=arc.stat().st_size,actual_array_hashes={k:hd(v)for k,v in arr.items()})
 rec.write_text(json.dumps(result,indent=2)+'\n');print(sha(rec),held,deltas,flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
