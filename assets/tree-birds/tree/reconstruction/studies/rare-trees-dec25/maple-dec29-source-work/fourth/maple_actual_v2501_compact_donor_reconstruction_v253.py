"""Exact compact original V2501 larger source donor bank. Literal actual
V17 source donor arrays and original juvenile identities; reconstruct original
paired thin lamina, exact top/petiole, faces/vein metadata all byte-for-byte.
No new donor scaling, native or physical requalification claim."""
import argparse,collections,hashlib,json
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(x):return x/max(1e-14,np.linalg.norm(x))
def load(juv,stage):
 j=juv.read_bytes();assert H(j)=='9909eaa576afb2798c16544081fa0758e9f8829f59af89db7c5922b42a3719a9';J={x['id']:x for x in json.loads(j)};p=(stage/'source-proof.json').read_bytes();assert H(p)=='e8a09acf712e407bb6074bc2711521eeb5c3a5e7e628f77170bad2da90ff4d54';P=json.loads(p);r=(stage/'leaf-actor-records.json').read_bytes();assert H(r)==P['actual_records_sha256'];R=json.loads(r);buf={}
 for n,t in [('leaf-vertices.f32','<f4'),('leaf-faces.u32','<u4'),('leaf-face-roles.u8','u1'),('leaf-vein-mask.f32','<f4')]:
  b=(stage/n).read_bytes();assert H(b)==P['actual_'+n+'_sha256'];buf[n]=np.frombuffer(b,t)
 return J,R,buf

def make(id,J,R,buf):
 x=J[id];q=R[id];vo=q['actual_vertex_offset'];fo=q['actual_face_offset'];V=buf['leaf-vertices.f32'].reshape(-1,3);F=buf['leaf-faces.u32'].reshape(-1,3);roles=buf['leaf-face-roles.u8'];mask=buf['leaf-vein-mask.f32'];v=V[vo:vo+q['actual_vertex_count']].astype('f8');f=F[fo:fo+q['actual_face_count']].astype('i4');ifx=roles[fo:fo+len(f)];pt=v[:24];pf=f[ifx==1];tf=f[ifx==0]-24;top=v[24:];assert tf.min()==0 and tf.max()==len(top)-1;n=unit(np.sum(np.cross(top[tf[:,1]]-top[tf[:,0]],top[tf[:,2]]-top[tf[:,0]]),axis=0));B0=q['actual_physical_rim_vertex_count'];u=np.r_[0.,np.repeat([.34,.68,1.],B0)];assert len(u)==len(top);th=.00006+.000035*(1-u);bottom=top-n*th[:,None];edges=collections.defaultdict(list)
 for a,b,c in tf:
  for k,z in ((a,b),(b,c),(c,a)):edges[tuple(sorted((int(k),int(z))))].append((int(k),int(z)))
 rim=[x[0]for x in edges.values()if len(x)==1];N=len(top);blade=[tuple(z)for z in tf]+[(int(c+N),int(b+N),int(a+N))for a,b,c in tf]+[k for a,b in rim for k in ((b,a,a+N),(b,a+N,b+N))];W=np.concatenate((pt,top,bottom));assert np.array_equal(W[:len(v)],v);FF=[tuple(map(int,k))for k in pf]+[tuple(int(k)+24 for k in z)for z in blade];src=mask[vo:vo+len(v)];field=np.r_[src,src[24:]];r0=np.asarray(x['original_persistent_source_seat']);base=np.asarray(x['petiole_tip']);axis=unit(base-r0);return dict(id=id,actual_original_host_axis=x['host_axis'],actual_original_host_vertex=x['host_mesh_index'],actual_original_blade_length_m=x['blade_length_m'],actual_original_petiole_length_m=x['petiole_length_m'],actual_source_direction=axis.tolist(),actual_source_blade_normal=n.tolist(),actual_source_top_petiole_exact=True,actual_vertices=W.tolist(),actual_faces=FF,actual_roles=[1]*len(pf)+[0]*len(blade),actual_vein_mask=field.tolist(),actual_source_geometry_sha256=H(W.astype('<f8').tobytes()+raw(FF)))

def main(mode,juv,stage,data,out,proof):
 J,R,B=load(juv,stage);d=data.read_bytes();A=json.loads(d);rows=[];params=[]
 if mode=='compact':assert H(d)=='be72dfeb4ae43d3adf802b4a00b0349386ec460742ddfaae4fcbc075ecd5427e';c=[dict(id=x['id'],row_sha256=H(raw(x)))for x in A]
 else:c=A['actors']
 for p in c:
  r=make(p['id'],J,R,B);assert H(raw(r))==p['row_sha256'];rows.append(r)
 z=raw(rows);assert H(z)=='be72dfeb4ae43d3adf802b4a00b0349386ec460742ddfaae4fcbc075ecd5427e'and len(rows)==42
 if mode=='compact':
  assert z==d;b=raw(dict(scope='Exact V2501 original42 donor source identities and row hashes',actual_original_source_sha256=H(d),actual_original_source_bytes=len(d),actors=c));out.write_bytes(b);proof.write_bytes(raw(dict(scope='Exact V2501 compact donor source, all42 full physical source JSON rows and geometry reconstructed byte-exact from original actual V17 source/juvenile data.',actual_original_source_sha256=H(d),actual_original_source_bytes=len(d),actual_compact_source_sha256=H(b),actual_compact_source_bytes=len(b),actual_exact_source_actors=42,actual_reconstructed_source_sha256=H(z))))
 else:out.write_bytes(z);proof.write_bytes(raw(dict(actual_reconstructed_source_sha256=H(z),actual_reconstructed_source_bytes=len(z),actual_exact_source_actors=42)))
 print(H(z))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=('compact','reconstruct'));[p.add_argument(x,type=Path)for x in ('juv','stage','data','out','proof')];a=p.parse_args();main(a.mode,a.juv,a.stage,a.data,a.out,a.proof)
