"""Prospective established Albizia living subordinate branch and full adult
compound organ source at genuine existing mature source unoccupied material rings.
No arbitrary leaf scaling or pasted mature twig. Prospective dormant bud, not historical source node. Original mature scaffold/
2850 leaf actors and sixteen previously qualified small shoots intact.
New larger shaft physically seats into measured original parent; two
actual material alternate leaves from existing adult donors, complete
external and peer source checks. Discrete new morphology, no historic clock."""
import json,sys,math
from pathlib import Path
import numpy as np
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd,unit,hits
from compose_dec28_jac_fresh_mature_static_canopy_seasonal_v3 import wire
from compose_dec29_jac_fresh_lower_mature_crown_opposite_compounds_v2 import fastpairs,CK
from compose_dec28_silk_fresh_mature_whole_canopy_common_subset_v4 import scalar
def main(out):
 C=need(D/'dec29-silk-fresh-adult-nonterminal-canopy-recovery-v1/fresh-silk-adult-nonterminal-canopy-recovery.npz','ad700a65fc7444913b0e5d035188068df70ca4a44bd9be68d4bbc6639e122e7d');P=need(D/'dec28-silk-fresh-mature-leaf-instancing-partition-v1/fresh-silk-mature-leaf-instancing-partition-source.npz','0cf2581967b60fd42c3dcbe01844de931ae2411f63897e6aed592a231093b83a');P0=need(D/'dec28-silk-fresh-mature-bipinnate-leaf-donors-v5/fresh-silk-mature-bipinnate-leaf-donors-receipt.json','aedc3f1b96f3d290b3d577efc7a2ad41c37408ca33d3745a17f73acdbfe86aab');T=need(D/'dec29-silk-mature-bole-source-coherent-radial-growth-v5/silk-mature-bole-source-coherent-radial-growth.npz','12dbd325e953540f8977e8214ae75978c5cecb004f94306399a428b698ffb3e5');A=need(D/'dec29-silk-sixteen-complete-new-shoot-growth-assembly-v1/silk-sixteen-complete-new-shoot-growth-assembly.npz','63fe61e2eb2280c79d977a83ed38badcb9c65ef4678cce3221317e28cf40c8af');AR=need(A.parent/'silk-sixteen-complete-new-shoot-growth-assembly-receipt.json','5dd601419254686c90a640f28ae96de425f34c451fb029c99a248c2645a9dc02')
 Z=np.load(C);Q=np.load(P);B=np.load(T);X=np.load(A);J=json.loads(AR.read_bytes());DG=json.loads(P0.read_bytes());K={};exec(compile(CK.read_bytes(),CK.name,'exec'),K);tol=K['TOL'];W=Z['actual_wood_ring_world'][0];off=Z['actual_wood_ring_offsets'];sh=Z['actual_wood_ring_shapes'];wood=[W[off[i]:off[i+1]].astype('f8')for i in range(len(sh))];wb=np.array([[v.min(0),v.max(0)]for v in wood]);cortex=B['actual_new_physical_cortex_vertices'].astype('f8')[B['actual_physical_cortex_triangles']];loc=Z['source_actor_world_locations'][0];basis=Z['source_actor_world_basis'][0];rad=Z['source_actor_parent_radius_and_petiole_base'][0];ids=Z['source_actor_ids'];axis=Z['source_actor_axis'];station=Z['source_actor_stations'];var=Z['source_actor_donor_variants'];cache={};corn={};nom={r['variant']:r['actual_base_petiolar_radius_m']for r in DG['rows']}
 def corners(v):
  lo=v.min(0);hi=v.max(0);return np.array([[x,y,z]for x in(lo[0],hi[0])for y in(lo[1],hi[1])for z in(lo[2],hi[2])])
 for k in range(2,7):
  t=f'donor_{k}';d={n:Q[t+'_'+n]for n in('root_vertices','root_triangles','root_adaptive_vertex_indices','root_center_vertex_index','distal_vertices','distal_triangles')};cache[k]=d;corn[k]=corners(np.concatenate((d['root_vertices'],d['distal_vertices'])))
 lb=np.asarray([[q.min(0),q.max(0)]for i,k in enumerate(var)for q in[corn[int(k)]@basis[i].T+loc[i]]])
 def overlaps(box,lo,hi):return np.flatnonzero(np.all((box[:,0]<=hi+tol)&(box[:,1]>=lo-tol),axis=1))
 def donor(k,ratio,point,M):
  d=cache[k];v=d['root_vertices'].astype('f8').copy();ix=d['root_adaptive_vertex_indices'];c=v[int(d['root_center_vertex_index'])];v[ix]=c+(v[ix]-c)*ratio;return (v@M.T+point).astype('f4'),d['root_triangles'],(d['distal_vertices'].astype('f8')@M.T+point).astype('f4'),d['distal_triangles']
 prior_branch=D/'dec29-silk-actual-mature-subordinate-branch-full-compounds-v2';pbr=need(prior_branch/'silk-actual-mature-subordinate-branch-full-compounds-receipt.json','e47eaf11ae12d23362fee2336af06e58eaddb71f214bf96cdc812741a1d8cf8b');pba=prior_branch/'silk-actual-mature-subordinate-branch-full-compounds.npz';pbrj=json.loads(pbr.read_bytes());assert pbrj['actual_qualified_complete_new_mature_subordinate_branches']==1;need(pba,pbrj['actual_archive_sha256']);pbrz=np.load(pba);previous=[];used=set()
 
 for r in J['actual_rows']:
  aid=r['prospective_new_shoot_at_original_source_leaf_actor'];used.add(r['actual_old_source_parent_axis']);pref=f'actor_{aid:04d}';previous.append(X[pref+'_new_branch_vertices'].astype('f8')[X[pref+'_new_branch_triangles']]);previous.append(X[pref+'_new_compound_world_shapes'][-1].astype('f8')[X[pref+'_new_compound_triangles']])
 for row in pbrj['actual_rows']:
  actor=row['existing_actual_source_old_leaf_actor'];used.add(row['existing_actual_parent_axis']);pref=f'actor_{actor:04d}';previous.append(pbrz[pref+'_new_branch_vertices'].astype('f8')[pbrz[pref+'_new_branch_triangles']])
  for l in row['actual_mature_adult_compounds']:
   k=l['actual_adult_donor_variant'];rv,rf,dv,df=donor(k,l['actual_adaptive_root_ratio'],np.asarray(l['actual_source_location_f64']),np.asarray(l['actual_source_basis_f64']));assert hd(rv)==l['actual_root_world_sha256']and hd(dv)==l['actual_distal_world_sha256'];previous.append(np.concatenate((rv.astype('f8')[rf],dv.astype('f8')[df])))
 pb=np.asarray([[v.min((0,1)),v.max((0,1))]for v in previous]);up=np.array([0.,0.,1.]);eligible=[]
 M=need(R/'persian-silk-tree/v4-structural-clean-native-source/persian-silk-tree-native-v4-living-junctions.author.json','0a3e26294e3e515e4f386295730d66b7a4dd160e7cdacc31755472db6c856dbe');meta=json.loads(M.read_bytes());deps=(C,P,P0,T,A,AR,pbr,pba,M,CK);children={};oldstations={}
 for x in meta['stable_axis_history']:
  if x['parent'] is not None:children.setdefault(int(x['parent']),[]).append(float(x['parent_station']))
 for x,y in zip(axis,station):oldstations.setdefault(int(x),[]).append(float(y))
 for ax in range(7,len(sh)):
  if ax in used or ax in(451,459):continue
  n,m=sh[ax];v=wood[ax].reshape(n,m,3);cc=v.mean(1);rr=np.linalg.norm(v-cc[:,None],axis=2).min(1)
  for j in range(2,n-2):
   u=j/(n-1);node=cc[j]
   if rr[j]<.007 or not (2.8<node[2]<5.1)or np.linalg.norm(node[:2])<.75:continue
   if any(abs(u-s)<.059 for s in oldstations.get(ax,[])+children.get(ax,[])):continue
   T0=unit(cc[j+1]-cc[j-1]);outward=unit(np.r_[node[:2],0.]);r=up-T0*(up@T0)
   if np.linalg.norm(r)<.1:r=outward-T0*(outward@T0)
   if np.linalg.norm(r)<.1:continue
   r=unit(r);side=unit(np.cross(T0,r))
   for az in(-1.0,0.,1.0):
    r0=unit(r*np.cos(az)+side*np.sin(az));d=unit(.62*T0+.63*r0+.30*outward+.25*up)
    if d@T0<.20 or d@r0<.25 or d@outward<.15:continue
    q=node+.47*d;cost=len(overlaps(lb,q-.15,q+.15))+len(overlaps(wb,q-.07,q+.07));eligible.append((cost,-float(np.linalg.norm(node[:2])),ax,j,T0,r0,d,az))
 eligible.sort(key=lambda x:(x[0],x[1],x[2],x[3],x[-1]));rows=[];held=[];arr={};new=[]
 def stem(seat,d,L,r):
  t=np.linspace(0,1,21);cl=seat+L*(t[:,None]*d+.13*t[:,None]**2*up);v=[]
  for j,x in enumerate(t):
   t0=unit(d+.26*x*up);u=unit(np.cross(t0,up));b=unit(np.cross(t0,u));r0=r*(1-.58*x);angle=np.arange(11)*2*np.pi/11;v.extend((cl[j]+r0*(np.cos(angle)[:,None]*u+np.sin(angle)[:,None]*b)).tolist())
  return np.asarray(v,'f4'),wire(21,11,0),cl
 def contacts(T,skip=None):
  lo=T.min((0,1));hi=T.max((0,1));rows=[]
  for a0 in overlaps(wb,lo,hi):
   if int(a0)==skip:continue
   for fan in(0,1):
    n,h=fastpairs(T,wood[a0][wire(*sh[a0],fan)],K);rows.append(['wood',int(a0),fan,n,len(h)])
    if len(h):return False,rows
  n,h=fastpairs(T,cortex,K);rows.append(['physical_cortex',n,len(h)])
  if len(h):return False,rows
  for i0 in overlaps(lb,lo,hi):
   r,rf,d,df=donor(int(var[i0]),float(rad[i0,2]),loc[i0],basis[i0]);n,h=fastpairs(T,np.concatenate((r.astype('f8')[rf],d.astype('f8')[df])),K);rows.append(['old_leaf',int(ids[i0]),n,len(h)])
   if len(h):return False,rows
  for a0 in overlaps(pb,lo,hi):
   n,h=fastpairs(T,previous[a0],K);rows.append(['prior_new_crown',int(a0),n,len(h)])
   if len(h):return False,rows
  for a0,B0 in enumerate(new):
   n,h=fastpairs(T,B0,K);rows.append(['new_crown_peer',a0,n,len(h)])
   if len(h):return False,rows
  return True,rows
 for _,_,ax,j,T0,r,d,az in eligible[:72]:
  actor=ax*100+j;u=j/(sh[ax][0]-1)
  if ax in used:continue
  n,m=sh[ax];v=wood[ax].reshape(n,m,3);cc=v.mean(1);node=cc[j];host=[wood[ax][wire(n,m,fan)]for fan in(0,1)];E=[hits(t,node,d)for t in host]
  if not all(len(x)%2 and x[0]>.004 for x in E):held.append([actor,'actual large parent material ray unavailable']);continue
  rr=min(float(x[0])for x in E);base=min(.0042,.34*rr);seat=node+d*(rr-.40*base);L=.48+.18*scalar(str(actor)+'|established new branch');V,F,cl=stem(seat,d,L,base);tri=V.astype('f8')[F];own=[];bad=False
  for fan,t in enumerate(host):
   nn,hit=fastpairs(tri,t,K);q=F[hit[:,0]]if len(hit)else np.empty((0,3),'i4');ok=bool(len(hit)>0 and np.max(q)<22);own.append([fan,nn,len(hit),ok]);bad|=not ok
  if bad:held.append([actor,'actual proximal parent contact',own]);continue
  ok,external=contacts(tri,ax)
  if not ok:held.append([actor,'new established wood external',external]);continue
  leaves=[];bl=[]
  for index,stu in enumerate((.42,.72)):
   s=stu*20;j=min(19,int(s));u=s-j;node=cl[j]*(1-u)+cl[j+1]*u;t0=unit(cl[j+1]-cl[j]);outward=unit(np.r_[node[:2],0.]);r0=unit(outward-t0*(outward@t0));theta=(.18 if index==0 else 2.27);r0=unit(r0*np.cos(theta)+np.cross(t0,r0)*np.sin(theta));host0=[V.astype('f8')[wire(21,11,f)]for f in(0,1)];E0=[hits(q,node,r0)for q in host0]
   if not all(len(e)%2 and e[0]>.0008 for e in E0):bad=True;held.append([actor,index,'actual adult leaf material ray']);break
   rootradius=min(float(e[0])for e in E0);k=2+int(scalar(str(actor)+str(index)+'|adult compound size')*2);p0=min(float(nom[k]),.32*rootradius);point=node+r0*(rootradius-.65*p0);Y=unit(r0+.10*up);x=unit(np.cross(Y,up));z=unit(np.cross(x,Y));M=np.column_stack((x,Y,z));rv,rf,dv,df=donor(k,p0/nom[k],point,M);rt=rv.astype('f8')[rf];dt=dv.astype('f8')[df];TT=np.concatenate((rt,dt));seatproof=[]
   for fan,h0 in enumerate(host0):
    nn,hh=fastpairs(rt,h0,K);mm,kk=fastpairs(dt,h0,K);seatproof.append([fan,nn,len(hh),mm,len(kk)])
    if not len(hh)or len(kk):bad=True
   if bad:held.append([actor,index,'actual adult leaf own finite support',seatproof]);break
   good,er=contacts(TT)
   if not good:bad=True;held.append([actor,index,'adult leaf exterior source',er]);break
   if any(len(fastpairs(TT,p,K)[1])for p in bl):bad=True;held.append([actor,index,'new adult compound peers']);break
   leaves.append(dict(index=index,actual_new_material_station=stu,actual_adult_donor_variant=k,actual_leaf_parent_radius_m=rootradius,actual_adaptive_root_ratio=p0/nom[k],actual_source_location_f64=point.tolist(),actual_source_basis_f64=M.tolist(),actual_root_world_sha256=hd(rv),actual_distal_world_sha256=hd(dv),actual_root_faces_sha256=hd(rf),actual_distal_faces_sha256=hd(df),actual_host_both_fans=seatproof,actual_external_rows=er));bl.append(TT)
  if bad:continue
  assert len(leaves)==2;pref=f'actor_{actor:04d}';arr[pref+'_new_branch_vertices']=V;arr[pref+'_new_branch_triangles']=F;arr[pref+'_new_branch_centerline']=cl.astype('f4');new.extend([tri]+bl);used.add(ax);rows.append(dict(prospective_new_dormant_source_bud_id=actor,existing_actual_parent_axis=ax,existing_actual_material_station=float((actor%100)/(sh[ax][0]-1)),existing_actual_material_ring=int(actor%100),actual_prospective_azimuth_radians=az,actual_new_mature_shaft_base_radius_m=base,actual_new_mature_shaft_length_m=L,actual_branch_finite_parent_contacts=own,actual_branch_external_rows=external,actual_mature_adult_compounds=leaves));print('qualified established new branch',actor,ax,base,L,flush=True)
  if len(rows)>=8:break
 assert not out.exists();out.mkdir();rec=out/'silk-actual-mature-subordinate-branch-full-compounds-receipt.json';res=dict(scope='Prospective established Albizia true additional subordinate branch source and two full real adult compound organs at exact unoccupied original material ring. Exact original material source identities remain, no historical clock claim. Physically measured larger source parent and finite proximal new shaft contact, true new axillary node leaf support, actual old crown/wood and prior new shoot/leaf full triangle clear, compact adult donor transform and expected exact world source hashes; continuous/native/art held.',source_hashes={str(p.relative_to(R)):sha(p)for p in deps},actual_source_pass=bool(rows),actual_eligible_parent_node_count=len(eligible),actual_qualified_complete_new_mature_subordinate_branches=len(rows),actual_qualified_full_new_adult_compounds=2*len(rows),actual_old_2850_actors_preserved=True,actual_existing_16_new_shoots_preserved=True,actual_prior_qualified_mature_branch_and_two_adult_leaves_exact_preserved=True,actual_node_status='Prospective botanical dormant bud on exact unoccupied physical parent material ring, not historical actor',actual_rows=rows,actual_holds=held)
 if rows:
  p=out/'silk-actual-mature-subordinate-branch-full-compounds.npz';np.savez_compressed(p,**arr);res.update(actual_archive_sha256=sha(p),actual_archive_bytes=p.stat().st_size,actual_array_hashes={k:hd(v)for k,v in arr.items()})
 rec.write_text(json.dumps(res,indent=2)+'\n');print(sha(rec),len(rows),len(held),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
