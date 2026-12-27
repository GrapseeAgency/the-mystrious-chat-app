"""Representative f105/f115/f129 source geometry proof, no Blender/cache rebind.
Strict raw wood noncoplanar crossings on both quad diagonals; actual upper
petiole insertion rays at original owner locations. Retains all negative evidence.
Not native/subdivision, blade-shell contacts, continuous lifecycle or acceptance.
"""
import collections,json,hashlib,sys
from pathlib import Path
import numpy as np
from ap3_collar_inset_feasibility import E,TARGETS,mean,lerp,zipper,boundary_params,bridge_metrics
from plant_graph import graph,source_mounted_tracks,individual_leaf_radial,add,sub,norm,dot,cross,living_mount_site
from vascular_skin_final import Skin
from animation_plan import upper_individual_leaf_rows,scale_rows,evaluated_scalar_rows,visibility_rows
A=Path(__file__).parent;PIN=A/'ap3-collar-inset-f115-feasibility.json';PINS=json.loads(PIN.read_text())
DATES=(105,115,129)
def cross_seg(p,q,T):
 d=q-p;e1=T[:,1]-T[:,0];e2=T[:,2]-T[:,0];h=np.cross(d,e2);den=np.einsum('ij,ij->i',e1,h);ok=np.abs(den)>1e-13;safe=np.where(ok,den,1.);s=p-T[:,0];u=np.einsum('ij,ij->i',s,h)/safe;qq=np.cross(s,e1);v=np.einsum('ij,ij->i',d,qq)/safe;t=np.einsum('ij,ij->i',e2,qq)/safe
 return ok&(u>1e-5)&(v>1e-5)&(u+v<1-1e-5)&(t>1e-5)&(t<1-1e-5)
def triangle_ids(faces,diag):
 rr=[];owner=[]
 for i,f in enumerate(faces):
  tt=[(f[0],f[1],f[3]),(f[1],f[2],f[3])]if len(f)==4 and diag else [(f[0],f[k],f[k+1])for k in range(1,len(f)-1)]
  rr.extend(tt);owner.extend([i]*len(tt))
 return np.asarray(rr,dtype=np.int32),np.asarray(owner,dtype=np.int32)
def contacts(T,U,owners=None,self_test=False):
 if not len(T) or not len(U):return {}
 lo,hi=T.min(1),T.max(1);L,H=U.min(1),U.max(1)
 sel=np.all(H>=lo.min(0),axis=1)&np.all(L<=hi.max(0),axis=1);ii=np.flatnonzero(sel);L,H=L[ii],H[ii]
 if not len(ii):return {}
 x,y=np.where(np.all(hi[:,None,:]>=L[None,:,:],axis=2)&np.all(H[None,:,:]>=lo[:,None,:],axis=2));y=ii[y]
 if self_test:
  m=x<y;x,y=x[m],y[m]
 aa,bb=T[x],U[y];hit=np.zeros(len(x),dtype=bool)
 for k in range(3):hit|=cross_seg(aa[:,k],aa[:,(k+1)%3],bb)|cross_seg(bb[:,k],bb[:,(k+1)%3],aa)
 counts=collections.Counter((int(owners[j]) if owners is not None else -1)for j in y[hit])
 return {str(k):v for k,v in sorted(counts.items())}
def ray(tv,origin,d):
 if not len(tv):return None
 v0=tv[:,0];e1=tv[:,1]-v0;e2=tv[:,2]-v0;h=np.cross(np.broadcast_to(d,e2.shape),e2);den=np.einsum('ij,ij->i',e1,h)
 good=np.abs(den)>1e-14;safe=np.where(good,den,1.);s=origin-v0;u=np.einsum('ij,ij->i',s,h)/safe;q=np.cross(s,e1);v=np.einsum('ij,j->i',q,d)/safe;t=np.einsum('ij,ij->i',e2,q)/safe
 ts=t[good&(u>=-1e-8)&(v>=-1e-8)&((u+v)<=1+1e-8)&(np.abs(t)<.020)]
 return None if not len(ts) else float(ts[np.argmin(np.abs(ts))])
def patch(skin,ids,rings,old,i,c,mixed):
 par,h,P,Q,U,V=boundary_params(skin,ids,i);p=skin.plans[par];n=p['n'];r0,r1,j0,w=h['r0'],h['r1'],h['j0'],h['w']
 phase=next(k for k in range(len(Q))if zipper(P,Q,k)==mixed);center=c['center'];fz=c['fz'];fa=c['fa']
 cen=[mean([old[j]for j in rings[par,r]])for r in (r0,r1)]
 def surface(u,v):
  z=j0+w*v;j=int(z//1);s=z-j
  return lerp(*[lerp(old[ids[par,r,j%n]],old[ids[par,r,(j+1)%n]],s)for r in (r0,r1)],u)
 new=[surface(center+(u-center)*fz,.5+(v-.5)*fa)for u,v in zip(U,V)];I=list(range(len(old),len(old)+len(P)));xyz=old+new
 annulus=[(P[j],P[(j+1)%len(P)],I[(j+1)%len(P)],I[j])for j in range(len(P))];bridge=zipper(I,Q,phase)
 minout=1.;axis=sub(*cen[::-1]);den=dot(axis,axis)
 for face in annulus:
  a,b,c,d=[xyz[j]for j in face]
  for x,y,z in ((a,b,c),(a,c,d)):
   m=mean([x,y,z]);t=max(0.,min(1.,dot(sub(m,cen[0]),axis)/max(1e-15,den)));rad=sub(m,lerp(*cen,t));normal=cross(sub(y,x),sub(z,x));minout=min(minout,dot(normal,rad)/max(1e-15,norm(normal)*norm(rad)))
 return new,annulus+bridge,minout,bridge_metrics(mixed,old,set(Q)),bridge_metrics(bridge,xyz,set(Q))
def run(slug):
 cfg,axes,sites=graph(slug);skin=Skin(cfg,axes,slug);ids={d:j for j,d in enumerate(skin.descriptors)};rings=collections.defaultdict(list)
 for j,(i,k,l) in enumerate(skin.descriptors):rings[i,k].append(j)
 choices={x['axis']:x['candidate']for sp in PINS['species']if sp['species']==slug for x in sp['candidates']if x['candidate']}
 mixed=collections.defaultdict(list);positions=collections.defaultdict(list)
 for fi,(face,i) in enumerate(zip(skin.faces,skin.face_axis)):
  if i in choices and len({skin.descriptors[j][0]for j in face})==2:mixed[i].append(face);positions[i].append(fi)
 tracks=source_mounted_tracks(skin,axes,sites,slug,DATES)
 active=[]
 for j,s in enumerate(sites):
  if not s.get('individual_upper'):continue
  rows=scale_rows(upper_individual_leaf_rows(s))
  active.append((j,s,rows,np.asarray(individual_leaf_radial(s))))
 original=[triangle_ids(skin.faces,d)for d in (0,1)];owner=np.asarray(skin.face_axis)
 report=[]
 for f in DATES:
  old=skin.positions(f);raw=np.asarray(old);tri_old=[raw[x[0]]for x in original]
  site_rays=[]
  for j,s,rows,d in active:
   if evaluated_scalar_rows(rows,f)<.18 or next(v for date,v in reversed(visibility_rows(rows))if date<=f):continue
   o=np.asarray(add(s['point'],dict(tracks[j])[f]));site_rays.append((j,o,d))
  newblocks={}
  for i,c in choices.items():
   new,faces,minout,before,after=patch(skin,ids,rings,old,i,c,mixed[i]);xyz=np.asarray(old+new)
   assert np.array_equal(xyz[:len(old)],raw)
   if f==115:assert float(np.max(np.abs(np.asarray(new)-np.asarray(c['new_coordinates']))))<1e-12
   checks=[];reasons=[];newblocks[i]=[]
   if minout<.03 or after['minimum_face_area_m2']<=1e-12:reasons.append('annular normal or degenerate bridge')
   if after['actual_bridge_area_m2']>=before['actual_bridge_area_m2']:reasons.append('no smaller bridge area')
   for diag in (0,1):
    tri,fi=original[diag];allwood=tri_old[diag];mask=np.isin(fi,positions[i]);oldpatch=allwood[mask];elsewood=allwood[~mask];other_axis=owner[fi[~mask]]
    newpatch=xyz[triangle_ids(faces,diag)[0]];newblocks[i].append(newpatch)
    oldc=contacts(oldpatch,elsewood,other_axis);newc=contacts(newpatch,elsewood,other_axis)
    oldself=sum(contacts(oldpatch,oldpatch,self_test=True).values());newself=sum(contacts(newpatch,newpatch,self_test=True).values())
    if any(v>oldc.get(k,0)for k,v in newc.items())or newself>oldself:reasons.append('increased strict raw wood contacts diagonal '+str(diag))
    rays=[]
    for j,o,d in site_rays:
     lo=np.minimum(oldpatch.min((0,1)),newpatch.min((0,1)));hi=np.maximum(oldpatch.max((0,1)),newpatch.max((0,1)))
     if np.any(o+.021<lo)or np.any(o-.021>hi):continue
     other=elsewood[np.all(o+.021>=elsewood.min(1),axis=1)&np.all(o-.021<=elsewood.max(1),axis=1)]
     b=ray(np.concatenate([other,oldpatch]),o,d);a=ray(np.concatenate([other,newpatch]),o,d)
     affected=(b is None)!=(a is None)or (a is not None and b is not None and abs(a-b)>1e-7)
     if affected:
      rays.append(dict(site=j,old_depth_m=b,new_depth_m=a))
      # Original f115 raw seat gate, no new loss/deeper excessive insertion.
      if a is None or a<-.0004 or a>.002 or(b is not None and b>=0 and a<0):reasons.append('changed petiole support diagonal '+str(diag)+' site '+str(j))
    checks.append(dict(diagonal=diag,old_contacts=oldc,new_contacts=newc,old_self=oldself,new_self=newself,nearby_actual_upper_petiole_rays=sum(1 for j,o,d in site_rays if not(np.any(o+.021<lo)or np.any(o-.021>hi))) if site_rays else 0,changed_rays=rays))
   report.append(dict(frame=f,axis=i,annulus_outward_min_cosine=minout,before=before,after=after,checks=checks,holds=sorted(set(reasons))))
  # Coexistence check for the proposed patches, against original same axes.
  for a,i in enumerate(choices):
   for j in list(choices)[a+1:]:
    for diag in (0,1):
     ni,nj=newblocks[i][diag],newblocks[j][diag];base=tri_old[diag];fi=original[diag][1]
     old_count=sum(contacts(base[np.isin(fi,positions[i])],base[np.isin(fi,positions[j])]).values());new_count=sum(contacts(ni,nj).values())
     if new_count>old_count:
      for row in report:
       if row['frame']==f and row['axis']in(i,j):row['holds'].append('candidate patch coexistence '+str((i,j,diag,old_count,new_count)))
  print(slug,f,'hold',sum(bool(x['holds'])for x in report if x['frame']==f),file=sys.stderr,flush=True)
 return dict(species=slug,original_wood_vertex_count=len(skin.descriptors),all_existing_xyz_and_owner_bracket_indices_unchanged=True,rows=report,sampled_pass_axes=[i for i in choices if not any(r['holds']for r in report if r['axis']==i)])
if __name__=='__main__':
 print(json.dumps(dict(scope='Three actual source dates, both raw quad diagonals; strict noncoplanar raw wood contact and exact original upper owner petiole insertion rays. Source only, no subdivision, coplanar crossing, blades or temporal/full life clearance.',f115_candidate_sha256=hashlib.sha256(PIN.read_bytes()).hexdigest(),species=[run(s)for s in TARGETS]),indent=2,sort_keys=True))
