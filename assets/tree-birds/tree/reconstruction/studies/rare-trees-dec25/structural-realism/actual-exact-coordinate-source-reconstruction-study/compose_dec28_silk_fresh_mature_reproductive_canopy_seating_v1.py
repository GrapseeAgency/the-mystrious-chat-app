"""Fresh adult Albizia reproductive source on exactly same mature
whole canopy scaffold and dates. Flower material seats and a single
persistent physical fruit from a witnessed fertile head, not old duplicate
green/dry shell. Historical actor lists/clock preserved separately."""
import json,sys,hashlib,math
from pathlib import Path
import numpy as np
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd,unit,hits
from compose_dec28_silk_fresh_mature_whole_canopy_common_subset_v4 import wire,scalar
def smooth(v):x=np.clip(v,0,1);return x*x*(3-2*x)
def main(out):
 A=need(R/'persian-silk-tree/v4-structural-clean-native-source/persian-silk-tree-native-v4-living-junctions.author.json','0a3e26294e3e515e4f386295730d66b7a4dd160e7cdacc31755472db6c856dbe')
 B=D/'dec28-silk-fresh-mature-whole-canopy-common-subset-v4';b=need(B/'fresh-silk-mature-whole-canopy-common-subset-source.npz','f2d0528b4d8a043c7b444ec685b51db640dbe19988fef5e5bc54d1d13c15a90a');br=need(B/'fresh-silk-mature-whole-canopy-common-subset-source-receipt.json','d12a11b7bd570bd9f8d64f70e6c7928e7ad8147eaf1c74a89df52702b9429f8b')
 H=D/'dec28-silk-fresh-mature-reproductive-donors-v2';h=need(H/'fresh-silk-mature-reproductive-donors.npz','6163926b6f61d9a3f27aa5529999ff0f833f60af09cf6ee5d7131e9a8f9aaa52');hr=need(H/'fresh-silk-mature-reproductive-donors-receipt.json','4abc4324d2971da5b17cc02c821e47f3fca9062d68b41e3a973063d57df93ead')
 J=json.loads(A.read_bytes());Q=json.loads(br.read_bytes());K=json.loads(hr.read_bytes());assert Q['actual_qualified_common_source_subset_pass']and K['actual_physical_source_pass'];Z=np.load(b,allow_pickle=False);W=np.load(h,allow_pickle=False);F=J['flower_anchor_witnesses'];assert len(F)==1290;frames=Z['source_frames'];wood=Z['actual_wood_ring_world'];off=Z['actual_wood_ring_offsets'];sh=Z['actual_wood_ring_shapes'];nfr=len(frames);fall=np.zeros((nfr,len(F)),dtype=bool);loc=np.zeros((nfr,len(F),3),dtype='f4');basis=np.zeros((nfr,len(F),3,3),dtype='f4');radius=np.zeros((nfr,len(F),2),dtype='f4');variant=np.asarray([int(scalar(x['name']+'|fresh head donor')*6)for x in F],dtype='i1')
 leaf_ax=Z['source_actor_axis'];leaf_st=Z['source_actor_stations'];leafloc=Z['source_actor_world_locations'];leafbasis=Z['source_actor_world_basis'];leafrad=Z['source_actor_parent_radius_and_petiole_base'];held=[]
 tris={};leaf_byaxis={};flower_byaxis={}
 for i,(N,M)in enumerate(sh):tris[i]=(wire(int(N),int(M),0),wire(int(N),int(M),1))
 for k,a in enumerate(leaf_ax):leaf_byaxis.setdefault(int(a),[]).append(k)
 for k,row in enumerate(F):flower_byaxis.setdefault(row['axis'],[]).append(k)
 for fi,t in enumerate(frames):
  for k,row in enumerate(F):
   ax=row['axis'];u=float(row['station']);N,M=sh[ax];V=wood[fi,off[ax]:off[ax+1]].astype('f8').reshape(N,M,3);C=V.mean(1);x=u*(N-1);j=min(N-2,int(x));f=x-j;v=C[j+1]-C[j]
   if np.linalg.norm(v)<1e-8:held.append([float(t),k,ax,u,'collapsed original flower station']);continue
   tangent=unit(v);c=C[j]*(1-f)+C[j+1]*f
   # Source flower borne in current year twig axil. Upward radial
   # sector away from the nearest real seated leaf if same node.
   up=np.array([0.,0.,1.]);proj=up-tangent*(tangent@up);rings=tris[ax];T0=V.reshape(-1,3)[rings[0]];T1=V.reshape(-1,3)[rings[1]]
   if np.linalg.norm(proj)<.12:proj=V[j,0]-C[j];proj-=tangent*(proj@tangent)
   radial=unit(proj)
   lk=leaf_byaxis.get(ax,[])
   if lk:
    i=min(lk,key=lambda q:abs(float(leaf_st[q])-u))
    if abs(float(leaf_st[i])-u)<.055:
     d=leafloc[fi,i].astype('f8')-c;d-=tangent*(d@tangent)
     if np.linalg.norm(d)>1e-8:
      d=unit(d);proj=radial-.65*d;proj-=tangent*(proj@tangent);radial=unit(proj)
   # Small angular separation follows exact sibling head order; stable
   # physical donor anchor only, not old historical transform.
   siblings=flower_byaxis[ax];order=siblings.index(k);a=(order-(len(siblings)-1)*.5)*.25+(scalar(row['name']+'|head radial')-.5)*.16;radial=unit(radial*np.cos(a)+np.cross(tangent,radial)*np.sin(a))
   e=[hits(T,c,radial)for T in(T0,T1)];back=[hits(T,c,-radial)for T in(T0,T1)]
   if not all(len(z)%2 for z in(e+back)) or min(z[0]for z in e)<.00025:
    if u>=.98:
     rr=float(np.mean(np.linalg.norm(V[-1]-C[-1],axis=1)));c=c-tangent*min(rr*1.6,np.linalg.norm(v)*.25);e=[hits(T,c,radial)for T in(T0,T1)];back=[hits(T,c,-radial)for T in(T0,T1)]
   if not all(len(z)%2 for z in(e+back))or min(z[0]for z in e)<.00025:held.append([float(t),k,ax,u,'terminal/collapsed material radius']);continue
   r=float(min(z[0]for z in e));p=min(.0005,.32*r);seat=c+radial*(r-.65*p);ok=all(len(hits(T,seat,radial))%2 and len(hits(T,seat+radial*2*p,radial))%2==0 for T in(T0,T1))
   if not ok:held.append([float(t),k,ax,u,'two-fan finite peduncle']);continue
   d=unit(.75*up+.65*radial);x=unit(np.cross([0.,1.,0.],d))if abs(d[1])<.9 else unit(np.cross([1.,0.,0.],d));y=unit(np.cross(d,x));loc[fi,k]=seat;basis[fi,k]=np.column_stack((x,y,d));radius[fi,k]=[r,p];fall[fi,k]=True
 common=fall.all(0);ids=np.flatnonzero(common);assert len(ids)>800
 # Stable summer head bloom and subsequent second-year floral bud/anthesis.
 # All original source artist envelopes retained; no mid-season flicker.
 head=np.zeros((nfr,len(ids)),dtype='i1');flower_open=np.zeros((nfr,len(ids)),dtype='f4');events=[]
 for ii,k in enumerate(ids):
  row=F[k];d=(scalar(row['name']+'|stable reproductive timing')-.5)*24;ev=[486+d,521+d,552+d*.53,592+d,805+d,835+d];events.append(ev)
  for fi,t in enumerate(frames):
   rise=smooth((t-ev[0])/(ev[1]-ev[0]));fall0=1-smooth((t-ev[2])/(ev[3]-ev[2]));rise2=smooth((t-ev[4])/(ev[5]-ev[4]));q=max(rise*fall0,rise2);flower_open[fi,ii]=q
   # 0 absent,1 visible bud,2 full staged anthesis. Internal actual
   # filament unsheathing and petal senescence geometry still unverified.
   head[fi,ii]=2 if q>.20 else 1 if q>0 else 0
 # Actual source paired fruit list: new biological fruit must derive from
 # one witnessed fertile floret on a qualified real head. Old source
 # fruit anchors have no exact same-station flower; preserve old IDs in
 # custody, map nearest same-axis head within .12, otherwise explicit hold.
 fruit={}
 for row in J['fruit_anchor_witnesses']:fruit.setdefault((row['axis'],row['station']),{})[str(bool(row['dry']))]=row
 assert len(fruit)==118;lengths=sorted({v['False']['length_m']for v in fruit.values()});fruitrows=[];pf=[];fruitheld=[]
 for key,v in sorted(fruit.items()):
  ax,u=key;assert set(v)=={'False','True'};candidates=[k for k in flower_byaxis.get(ax,[])if common[k]and abs(F[k]['station']-u)<.12]
  if not candidates:fruitheld.append([ax,u,v['False']['name'],'no qualified same-axis reproductive head within actual source station .12']);continue
  k=min(candidates,key=lambda k:abs(F[k]['station']-u));v0=int(variant[k]);N=20+v0;stem=.024+.005*v0;n=1+int(scalar(v['False']['name']+'|actual fertile floret')*(N-1));frac=(n+.5)/N;a0=n*2.3999632297+v0*.3;rad=.0044*math.sqrt(frac);c=np.array([rad*math.cos(a0),rad*math.sin(a0),stem+.0045*math.sqrt(1-frac)]);d=unit(np.array([math.cos(a0)*(.10+.10*frac),math.sin(a0)*(.10+.10*frac),.98-.08*frac]));c+=d*.001 # actual superior ovary basal region; new seat, not old exact fruit location
  # Retained physical support uses exact flower V2 peduncle/receptacle
  # and exact chosen fertile floret support group from the visible bud.
  tag=f'flower_{v0}_bud';source_vertices=W[tag+'_vertices'];source_faces=W[tag+'_triangles'];assert len(source_vertices)==55+N*46 and len(source_faces)==102+N*80
  start=55+n*46;ix=np.r_[np.arange(55),np.arange(start,start+12)];support=source_vertices[ix];map0=np.full(len(source_vertices),-1,dtype='i4');map0[ix]=np.arange(len(ix));face0=np.concatenate((source_faces[:102],source_faces[102+n*80:102+n*80+20]));assert np.all(map0[face0]>=0);supportface=map0[face0]
  kk=int(lengths.index(v['False']['length_m']));r=(scalar(v['False']['name']+'|fruit same persistent clock')-.5)*12;ev=[551+r,585+r,637+r,666+r,757+r,794+r]
  # Single fruit shell growth then material dries. No overlapping green/
  # dry shells. Retain mature length through winter until actual release
  # event; valve split/seed release physically still separate source.
  pose=[];states=[]
  for fi,t in enumerate(frames):
   H0=basis[fi,k].astype('f8');base=loc[fi,k].astype('f8')+H0@c;direction=np.array([0.,0.,-1.]);dx=unit(np.cross(direction,H0[:,0]));dz=np.cross(dx,direction);M=np.column_stack((dx,direction,dz));q=smooth((t-ev[0])/(ev[1]-ev[0]));dry=smooth((t-ev[2])/(ev[3]-ev[2]));rel=smooth((t-ev[4])/(ev[5]-ev[4]));active=0 if t<ev[0] or t>=ev[5] else 1;pose.append([*(base+direction*.002),*M.reshape(-1)]);states.append([active,q,dry,rel])
  fruitrows.append(dict(actual_old_green_name=v['False']['name'],actual_old_dry_name=v['True']['name'],actual_old_source_axis=ax,actual_old_source_station=u,new_fertile_floret_source_head_index=k,new_fertile_floret_head_station=float(F[k]['station']),actual_new_site_delta_material_fraction=float(abs(F[k]['station']-u)),actual_fertile_floret_index=n,actual_persistent_single_shell_donor=kk,actual_fresh_ovary_local_position_m=c.tolist(),actual_retained_head_support_vertex_sha256=hd(support),actual_retained_head_support_face_sha256=hd(supportface),new_artist_event_envelope=ev))
  pf.append((pose,states,support,supportface))
 # One common whole crown source assembly across dates. Original all
 # actor identities remain in source custody; no claim all floral sites
 # are viable or mature anatomy/art fully resolved.
 assert len(fruitrows)>65
 Z0=dict(source_frames=frames,source_all_flower_actor_indices=np.arange(len(F),dtype='i4'),source_qualified_flower_indices=ids.astype('i4'),source_flower_axis=np.asarray([F[k]['axis']for k in ids],dtype='i4'),source_flower_station=np.asarray([F[k]['station']for k in ids],dtype='f8'),source_flower_variants=variant[ids],source_flower_location=loc[:,ids],source_flower_basis=basis[:,ids],source_true_flower_parent_radius_and_peduncle_base=radius[:,ids],source_flower_selected_stage=head,source_flower_open_envelope=flower_open,source_flower_events=np.asarray(events,dtype='f8'),source_single_fruit_world_pose=np.asarray([x[0]for x in pf],dtype='f4').transpose(1,0,2),source_single_fruit_states=np.asarray([x[1]for x in pf],dtype='f4').transpose(1,0,2),source_persistent_fruit_support_local=np.asarray([x[2]for x in pf],dtype='f4'),source_persistent_fruit_support_triangles=np.asarray([x[3]for x in pf],dtype='i4'))
 report=[]
 for fi,t in enumerate(frames):report.append(dict(source_frame=float(t),actual_visible_buds=int(np.sum(head[fi]==1)),actual_visible_anthesis_heads=int(np.sum(head[fi]==2)),actual_visible_single_fruit_count=int(np.sum(Z0['source_single_fruit_states'][fi,:,0])),actual_dry_shell_count=int(np.sum((Z0['source_single_fruit_states'][fi,:,0]>0)&(Z0['source_single_fruit_states'][fi,:,2]>.5)))))
 assert not out.exists();out.mkdir();a0=out/'fresh-silk-mature-reproductive-canopy-source.npz';np.savez_compressed(a0,**Z0);r=out/'fresh-silk-mature-reproductive-canopy-source-receipt.json';r.write_text(json.dumps(dict(scope='Fresh whole adult reproductive material-seat SUBSET on same source old mature wood canopy and selected dates. True fertile head→one persistent fruit shell position rather than old mismatched independent green/dry axes; old original actor IDs, sites, and artist clock maintained separately. Full distal canopy/head contacts, bud-opening physical dynamics, fruit stalk support/collar, valve release and native optics held. No pruning or actual historical reauthor claim.',source_hashes={str(p.relative_to(R)):sha(p)for p in(A,b,br,h,hr)},actual_common_reproductive_source_subset_pass=True,actual_original_flower_actor_count=len(F),actual_common_qualified_flower_actor_count=len(ids),actual_flower_material_hold=held,actual_original_green_dry_pairs=len(fruit),actual_fertile_mapped_fruit_count=len(fruitrows),actual_fruit_hold=fruitheld,actual_original_no_exact_same_site_flower_fruit=True,actual_fruit_rows=fruitrows,actual_source_frame_selected_stage_counts=report,actual_archive_sha256=sha(a0),actual_archive_bytes=a0.stat().st_size,actual_array_hashes={k:hd(v)for k,v in Z0.items()}),indent=2)+'\n');print(sha(r),len(ids),len(fruitrows),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
