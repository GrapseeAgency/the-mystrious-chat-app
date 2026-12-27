"""Pure numeric orthographic Z-buffer geometry diagnostic of actual old/new
Silk source root and exact original mature terrain, same actual native macro
camera matrix. Neutral topology lighting only; deliberately no old/new native
materials, branches, grass or full optics. Not native/art acceptance."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
from PIL import Image,ImageDraw
from verify_actual_silk_integrated_root_crown_all_halfdate_seating_v1 import triangulate
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main(out):
 assert not out.exists();out.mkdir();p=D/'actual-silk-root-grade-contact-refinement-source-v7/actual-silk-root-grade-contact-refinement-source-v7.json';assert sha(p)=='75cb48739d271c75b00e2ad54f4b379e79fd5bb2a0c33b252289049b6f6bc19c';P=json.loads(p.read_bytes());n=p.parent/'actual-silk-root-grade-contact-refinement-all-age-v7.npz';o=D/'actual-silk-integrated-root-crown-all-age-source-v5/actual-silk-integrated-root-crown-all-age-arrays-v5.npz';assert sha(n)==P['actual_new_source_numeric_sha256']and sha(o)==P['actual_prior_numeric_sha256'];Z=np.load(n);O=np.load(o);i=int(np.flatnonzero(Z['dates']==738.)[0]);v=[O['vertices'][i].astype('f8'),Z['vertices'][i].astype('f8')];F=[Z['faces_flat'][Z['face_offsets'][j]:Z['face_offsets'][j+1]].tolist()for j in range(len(Z['face_offsets'])-1)];T=triangulate(F,0)
 gp=D.parent/'actual-welded-lateral-root-emergence-source-study/exact-original-ground-payload-attempt1/silk.json';assert sha(gp)=='20448fd302cd2aa0de44dceb1103298c34cbc2f42b66f2b8ee54135adeb516aa';G=json.loads(gp.read_bytes());g=np.asarray(G['actual_original_ground_relative_pressure_xyz'],dtype='f8');c=np.asarray(G['actual_original_ground_corner_vertices']);of=np.asarray(G['actual_original_ground_face_offsets']);GF=[c[of[j]:of[j+1]].tolist()for j in range(len(of)-1)];GT=triangulate(GF,0)
 cp=D.parent/'native-root-safe-trunk-cap-study/actual-root-crest-macro-plan-attempt1/silk-fixed-root-crest-macro-camera-plan.json';assert sha(cp)=='41d124ca8d379e390785a1af12c752af7b4e3ae5e4ed9cc26daedbdaeb6fb5f9';C=json.loads(cp.read_bytes())['fixed_camera'];A=np.linalg.inv(np.asarray(C['matrix_world'],'f8'));ortho=C['ortho_scale_m'];N=512;light=np.array([-.45,-.55,.86]);light/=np.linalg.norm(light)
 def render(w):
  depth=np.full((N,N),-np.inf);mask=np.zeros((N,N),dtype='u1');pic=np.zeros((N,N,3),dtype='f8');pic[:]=(.12,.12,.12)
  def mesh(x,t,role,color):
   cam=x@A[:3,:3].T+A[:3,3];s=cam.copy();s[:,0]=(cam[:,0]/ortho+.5)*N;s[:,1]=(.5-cam[:,1]/ortho)*N
   tri=s[t];lo=np.floor(tri[:,:,:2].min(1)).astype('i4');hi=np.ceil(tri[:,:,:2].max(1)).astype('i4');active=np.flatnonzero((hi>=0).all(1)&(lo<N).all(1));norm=np.cross(x[t[:,1]]-x[t[:,0]],x[t[:,2]]-x[t[:,0]]);norm/=np.maximum(np.linalg.norm(norm,axis=1)[:,None],1e-15);shade=.40+.60*np.maximum(0.,norm@light)
   for j in active:
    x0=max(0,lo[j,0]);x1=min(N-1,hi[j,0]);y0=max(0,lo[j,1]);y1=min(N-1,hi[j,1]);a,b,c=tri[j];u=b-a;v=c-a;den=u[0]*v[1]-u[1]*v[0]
    if abs(den)<1e-12:continue
    yy,xx=np.mgrid[y0:y1+1,x0:x1+1];dx=xx+.5-a[0];dy=yy+.5-a[1];s0=(dx*v[1]-dy*v[0])/den;s1=(u[0]*dy-u[1]*dx)/den;valid=(s0>=-1e-8)&(s1>=-1e-8)&(s0+s1<=1+1e-8);zz=a[2]+s0*u[2]+s1*v[2];d0=depth[y0:y1+1,x0:x1+1];hit=valid&(zz>d0);d0[hit]=zz[hit];mask[y0:y1+1,x0:x1+1][hit]=role;pic[y0:y1+1,x0:x1+1][hit]=np.asarray(color)*shade[j]
  mesh(g,GT,1,(.58,.53,.45));mesh(w,T,2,(.44,.32,.23));return mask,np.asarray(np.clip(pic,0,1)*255,dtype='u1')
 a,im0=render(v[0]);b,im1=render(v[1]);old=out/'old-root-geometry-source.png';new=out/'new-root-geometry-source.png';Image.fromarray(im0).save(old);Image.fromarray(im1).save(new);diff=np.zeros((N,N,3),dtype='u1');diff[(a==2)&(b==2)]=[95,95,82];diff[(a==2)&(b!=2)]=[196,69,49];diff[(a!=2)&(b==2)]=[53,144,101];diff[(a!=2)&(b!=2)]=[47,47,45];dp=out/'actual-root-projected-mask-difference.png';Image.fromarray(diff).save(dp);r=out/'actual-root-grade-geometry-source-diagnostic-v7.json';r.write_text(json.dumps(dict(scope='Pure source geometry Z-buffer only, actual old/new root f738 + exact mature old terrain shape and exact original native macro camera. Neutral Lambert topology, no native/grass/branches/cortex/art. Red mask old exposed root pixels now terrain; green pixels newly visible root.',actual_grade_source_sha256=sha(p),actual_old_root_source_sha256=sha(o),actual_mature_terrain_source_sha256=sha(gp),actual_native_camera_plan_sha256=sha(cp),actual_resolution=[N,N],actual_old_root_visible_pixels=int((a==2).sum()),actual_new_root_visible_pixels=int((b==2).sum()),actual_old_root_pixels_reburied_or_occluded=int(((a==2)&(b!=2)).sum()),actual_newly_visible_root_pixels=int(((a!=2)&(b==2)).sum()),actual_geometry_source_pngs=[dict(path=x.name,sha256=sha(x))for x in (old,new,dp)],actual_native_art_held=True),indent=2)+'\n');print(sha(r),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]).resolve())
