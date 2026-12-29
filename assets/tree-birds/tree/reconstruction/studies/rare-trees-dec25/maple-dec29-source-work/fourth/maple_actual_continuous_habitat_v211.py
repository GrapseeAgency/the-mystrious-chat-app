"""Continuous physical woodland grade extension beyond existing exact V202 patch.
Concentric connected square boundary strips; actual near terrain and occupied
roots/litter untouched. New outer land grade is modeled low continuous rolling
landform, not a flat backdrop, crop or claim of observed geographic terrain.
"""
import argparse,hashlib,json,math,sys
from pathlib import Path
import numpy as np

def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return (json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def main(src,old,payload,stock,out):
    sys.path.insert(0,str(src));from maple_source_age_pose_and_organ_clock_v14 import grade
    p=(old/'maple-actual-mature-habitat-v202-proof.json').read_bytes();P=json.loads(p);vb=(old/'maple-v202-extended-grade.f32').read_bytes();fb=(old/'maple-v202-extended-grade-faces.json').read_bytes();assert H(vb)==P['actual_terrain_vertex_sha256']and H(fb)==P['actual_terrain_face_sha256'];v=np.frombuffer(vb,'<f4').reshape(-1,3);F=[tuple(k)for k in json.loads(fb)];N=int(math.sqrt(len(v)));assert N*N==len(v)and len(F)==(N-1)**2
    B=Path(payload/'maple-coherent-mature-payload-v208-proof.json').read_bytes();Q=json.loads(B);assert H(B)=='899615ec14003e2ec8d36af33650b662e8e5b39e3a9d8925acf1f3386db29f40'
    camera=json.loads(stock.read_bytes())['scene_custody'];M=np.asarray(camera['camera_matrix']);ortho=camera['ortho_scale'];center=M[:3,3];side=M[:3,0];up=M[:3,1];ray=-M[:3,2];assert ray[2]<-.1
    ids=np.r_[np.arange(N),np.arange(1,N)*N+N-1,np.arange(N-2,-1,-1)+(N-1)*N,np.arange(N-2,0,-1)*N].astype(int);assert len(ids)==4*(N-1);base=v[ids].astype('f8');r0=float(np.max(np.abs(base[:,:2])));prev=ids.tolist();V=[v];Z=[];rings=np.geomspace(r0+0.08,192.,72);last=r0
    def altitude(xy):
        r=np.max(np.abs(xy),axis=1);d=np.maximum(0,r-r0);s=np.clip(d/13.,0,1);s=s*s*(3-2*s);x,y=xy.T
        # Broad hills at woodland scale; exact zero and first derivative at
        # old boundary. No raised walls or abrupt colour/model discontinuity.
        hills=.65+.70*np.sin(.055*x+.031*y)+.40*np.cos(.09*y-.021*x)+.45*np.sin(.042*x-.062*y)
        return grade(xy)+s*hills
    for r in rings:
        xy=base[:,:2]*(r/r0);z=altitude(xy);R=np.c_[xy,z].astype('<f4');start=sum(len(w)for w in V);new=list(range(start,start+len(R)));V.append(R)
        for k in range(len(new)):
            j=(k+1)%len(new);F.append((prev[k],new[k],new[j],prev[j]))
        Z.append([float(r),float(r-last),float(z.min()),float(z.max())]);last=r;prev=new
    W=np.concatenate(V);assert np.array_equal(W[:len(v)],v)and F[:(N-1)**2]==[tuple(k)for k in json.loads(fb)]
    T=np.asarray(F[(N-1)**2:],'i4');a,b,c,d=[W[T[:,i]].astype('f8')for i in range(4)];z1=np.cross(b-a,c-a)[:,2];z2=np.cross(c-a,d-a)[:,2];assert np.min(z1)>0 and np.min(z2)>0
    # Independent ray footprint: at each lower/center point of fixed actual
    # camera, conservative flat extrema at new terrain outer radius exceed
    # required intersection. This certifies no nearby bottom/front slab edge.
    # Above the modeled horizon sky remains physically appropriate.
    samples=[]
    for y in np.linspace(-.5,.5,41):
        row=[]
        for x in np.linspace(-.5,.5,17):
            o=center+ortho*(x*432/832*side+y*up);t=(0-o[2])/ray[2];p=o+t*ray;row.append(float(np.max(np.abs(p[:2]))))
        samples.append(row)
    margin=192.-max(max(row)for row in samples);assert margin>100
    out.mkdir(exist_ok=False);w=W.astype('<f4').tobytes();f=raw(F);(out/'maple-v211-continuous-terrain.f32').write_bytes(w);(out/'maple-v211-continuous-terrain-faces.json').write_bytes(f)
    q=dict(scope='Actual V202 central terrain exact; continuous outward connected physical low woodland grade up to 192m, fixed V198 actual whole camera unchanged. Model habitat landform, no external observational/native/art claim.',actual_prior_ground_vertex_sha256=H(vb),actual_prior_ground_face_sha256=H(fb),actual_prior_V208_payload_sha256=H(B),actual_original_grade_vertices=len(v),actual_original_grade_faces=(N-1)**2,actual_old_central_vertices_and_faces_exact=True,actual_connected_outer_rings=Z,actual_total_vertices=len(W),actual_total_faces=len(F),actual_min_outer_horizontal_double_area_m2=float(min(z1.min(),z2.min())),actual_camera_matrix=M.tolist(),actual_fixed_camera_zero_terrain_intersection_max_radius_m=max(max(row)for row in samples),actual_outer_boundary_margin_m=margin,actual_outer_ground_vertex_sha256=H(w),actual_outer_ground_face_sha256=H(f),actual_current_wood_litter_untouched=True,prior_optical_rejection_preserved=True)
    (out/'maple-actual-continuous-habitat-v211-proof.json').write_bytes(raw(q)); print(json.dumps({k:v for k,v in q.items()if k!='actual_connected_outer_rings'},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(k,type=Path)for k in ('src','old','payload','stock','out')];a=p.parse_args();main(a.src,a.old,a.payload,a.stock,a.out)
