"""Distinct actual early root origin and hypocotyl: real corrected raw ring0
is BELOW actual source grade, not the previous raised artificial roof. Carry
the original .070 inserted material fan down to this true real section and
keep original six root sources and distal outer/under closure. Roof follows
true original root-origin polar rays (verified ordered at all13 dates), NOT
the displaced grade center that failed V1–V5. No new root or leaf clock.
"""
from pathlib import Path
import json,sys,hashlib
import numpy as np
from derive_dec28_silk_actual_070_cambial_fan_reseat_v1 import load_inputs,sample,faces2tris,need,sha,hd,K
from measure_dec28_silk_early_root_grade_and_living_cortex_v1 import terrain,D
S=D/'dec28-silk-early-green-one-pair-source-input-v1'
def ray_section(poly,center,ray):
 x=poly[:,:2]-center[:2];y=np.roll(x,-1,axis=0)-x
 den=ray[:,None,0]*y[None,:,1]-ray[:,None,1]*y[None,:,0]
 rd=np.divide(x[:,0]*y[:,1]-x[:,1]*y[:,0],den,out=np.full_like(den,np.inf),where=abs(den)>1e-13)
 w=np.divide(x[None,:,0]*ray[:,None,1]-x[None,:,1]*ray[:,None,0],den,out=np.full_like(den,np.inf),where=abs(den)>1e-13)
 ok=(rd>0)&(w>=-1e-9)&(w<=1+1e-9);assert np.all(ok.any(1))
 j=np.argmin(np.where(ok,rd,np.inf),axis=1);t=w[np.arange(len(ray)),j];return poly[j]*(1-t[:,None])+poly[(j+1)%11]*t[:,None]
def candidate(E,f,v,ground,gt):
 raw=sample(E.dr,E.raw,f).astype('f8');g=next(x for x in E.field['rows']if x['frame']==f)['actual_aboveground_vertical_growth_scale'];plane=E.field['actual_fixed_initial_original_ground_plane_m'];raw[:,2]=plane+np.minimum(raw[:,2]-plane,0.)+g*np.maximum(raw[:,2]-plane,0.)
 c=raw.mean(0);old=v[132:4092].reshape(30,132,3);outer=old[-1];delta=outer[:,:2]-c[:2];rou=np.linalg.norm(delta,axis=1);ray=delta/rou[:,None];ang=np.unwrap(np.arctan2(ray[:,1],ray[:,0]));assert np.diff(ang).min()>0 and ang[-1]-ang[0]<2*np.pi
 r=np.einsum('kij,ij->ki',old[:,:,:2]-c[:2],ray);assert np.diff(r,axis=0).min()>0
 ring=ray_section(raw,c,ray);ri=np.linalg.norm(ring[:,:2]-c[:2],axis=1);assert np.all(ri<rou)
 w=(r-r[0])/(r[-1]-r[0]);radius=(1-w)*ri+w*rou;xy=c[:2]+ray[None]*radius[:,:,None]
 # Exact actual boundary coordinates; not a synthetic circle or invented
 # radial root toes. Each original radial material row remains ordered.
 xy[0]=ring[:,:2];xy[-1]=outer[:,:2]
 def soil(q):return np.minimum(*[terrain(q,ground,t)for t in gt])
 h=soil(xy.reshape(-1,2)).reshape(30,132);buried0=h[0]-ring[:,2];buried1=h[-1]-outer[:,2];assert np.min(buried0)>0 and np.min(buried1)>0,(f,float(np.min(buried0)),float(np.min(buried1)))
 depth=(1-w)*buried0+w*buried1;z=h-depth
 z[0]=ring[:,2];z[-1]=outer[:,2]
 n=v.copy();n[132:4092]=np.concatenate((xy,z[:,:,None]),axis=2).reshape(-1,3);assert np.array_equal(n[:132],v[:132])and np.array_equal(n[3960:4290],v[3960:4290])
 return n,dict(actual_root0_section_ray_radius_m=[float(ri.min()),float(ri.max())],actual_min_ordered_root_origin_angular_step_rad=float(np.diff(ang).min()),actual_min_roof_radial_step_m=float(np.diff(radius,axis=0).min()),actual_min_true_roof_burial_m=float(depth.min()),actual_exact_outer_and_under_and_new_material_fan=True)
def screen_chunked(old,new,t,changed,K):
 a=new[t];o=old[t];m=np.any(changed[t],axis=1);aa=np.flatnonzero(m);lo=a.min(1);hi=a.max(1);count=0;newp=[];existing=0
 for s in range(0,len(aa),96):
  ix=aa[s:s+96];u,w=np.nonzero(np.all((lo[ix,None]<=hi[None]+K['TOL'])&(hi[ix,None]>=lo[None]-K['TOL']),2));i=ix[u];j=w;ok=(i!=j)&(~m[j]|(i<j))&~np.any(t[i,:,None]==t[j,None,:],axis=(1,2));i=i[ok];j=j[ok];count+=len(i)
  h=K['sat'](a[i],a[j]);i=i[h];j=j[h];oldh=K['sat'](o[i],o[j]);existing+=int(oldh.sum());newp.extend(zip(i[~oldh].tolist(),j[~oldh].tolist()))
 return dict(actual_narrow_pairs=count,actual_new_pairs=len(newp),actual_existing_pairs=existing,witness=newp[:10])
def main(out):
 assert not out.exists();E=load_inputs();p=need(S/'early-specimen-green-one-pair-source-input.npz','94d32be475493a7f8841ba9da00185bd8b504ce5ba7a1992f7dbcea505585d8a');Z=np.load(p,allow_pickle=False)
 F=[Z['root_faces_flat'][x:y].tolist()for x,y in zip(Z['root_face_offsets'][:-1],Z['root_face_offsets'][1:])];tf=[faces2tris(F,k)for k in (0,1)]
 G=[Z['ground_faces_flat'][x:y].tolist()for x,y in zip(Z['ground_face_offsets'][:-1],Z['ground_face_offsets'][1:])];gt=[faces2tris(G,k)for k in (0,1)];q={};exec(compile(K.read_bytes(),K.name,'exec'),q);rows=[]
 for f in (1.,2.,15.,22.):
  i=list(Z['sample_frames']).index(f);v=Z['root_world_positions'][i].astype('f8');ground=Z['ground_basis'].astype('f8')+(Z['ground_pressure'].astype('f8')-Z['ground_basis'].astype('f8'))*float(Z['ground_pressure_samples'][i]);n,metrics=candidate(E,f,v,ground,gt);changed=np.any(n!=v,1);checks=[]
  for t in tf:
   x=n[t];cr=np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]);area=np.linalg.norm(cr,axis=1)*.5;roof=np.all((t>=132)&(t<4092),axis=1)
   c=screen_chunked(v,n,t,changed,q);c.update(actual_min_changed_area_m2=float(area[np.any(changed[t],1)].min()),actual_min_roof_xy_signed_double_area_m2=float(cr[roof,2].min()));checks.append(c)
  rows.append(dict(frame=f,actual_changed_vertex_count=int(changed.sum()),old_sha=hd(v),candidate_sha=hd(n),**metrics,actual_strict_screens=checks,held=any(x['actual_new_pairs']or x['actual_min_roof_xy_signed_double_area_m2']<=0 for x in checks)));print(f,rows[-1]['held'],checks,flush=True)
 out.write_text(json.dumps(dict(scope='Distinct true original belowgrade root-origin section and narrow continuous hypocotyl to fixed .070 fan. Actual original six roots remain; artificial roof dermal skin below genuine grade, same outer/under. Selected only, no organ support/native acceptance.',source_archive_sha256=sha(p),actual_selected_source_pass=not any(x['held']for x in rows),rows=rows),indent=2)+'\n');print(sha(out))
if __name__=='__main__':main(Path(sys.argv[1]))
