"""Exact compact measured ray/occlusion source for current V296 4800-actor
actual mature canopy. Preserve measured first surface identity/distance
as typed numeric arrays, reconstruct geometry center/normal and deterministic
source physiology/clock fields from exact V295 payload. Original full JSON
source reconstructed byte-for-byte; no new ray run/art claim."""
import argparse,base64,hashlib,json,math,zlib
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(v):return v/max(1e-14,np.linalg.norm(v))
def load(data,physical,original):
 p=(data/'maple-coherent-mature-payload-v295-proof.json').read_bytes();assert H(p)=='f66278b70b990482f51a8af8d36b5372a1cfb709c0b5a157816f1120f86e64dc';P=json.loads(p);b=(physical/'leaf-actor-records.json').read_bytes();assert H(b)=='8ac42f21b66d52a2445bf7e26d2585a1254953a02550c4972dfa619d700db66b';R=json.loads(b);z=(original/'source-geometry-plan.json').read_bytes();assert H(z)=='0276669d57928cf05ebc0fc6b4f698134f93b3a51d3a5d4ef78de6390a31d48b';D=json.loads(z);buf={}
 for n,t in [('leaf-vertices.f32','<f4'),('leaf-loops.i32','<i4'),('leaf-polygon-start.i32','<i4'),('leaf-polygon-total.i32','<i4'),('leaf-face-actor.i32','<i4'),('leaf-role.u8','u1')]:
  b=(data/n).read_bytes();assert H(b)==P['source_files'][n]['sha256'];buf[n]=np.frombuffer(b,t)
 b=(data/'leaf-actor-records.json').read_bytes();assert H(b)==P['source_files']['leaf-actor-records.json']['sha256'];rec=json.loads(b);assert len(rec)==4800;return P,R,D,buf,rec,H(p)
def encode(a):return base64.b64encode(zlib.compress(a.tobytes(),9)).decode('ascii')
def decode(s,d,shape):return np.frombuffer(zlib.decompress(base64.b64decode(s)),d).reshape(shape)
def make(k,o,dist,loaded):
 P,R,D,buf,rec,_=loaded;p=buf['leaf-vertices.f32'].reshape(-1,3);i=buf['leaf-loops.i32'];s=buf['leaf-polygon-start.i32'];t=buf['leaf-polygon-total.i32'];lf=buf['leaf-face-actor.i32'];roles=buf['leaf-role.u8'];offset=0;rows=[];kinds=('open','leaf','wood');solar=[unit([math.cos(math.radians(a))*math.cos(math.radians(e)),math.sin(math.radians(a))*math.cos(math.radians(e)),math.sin(math.radians(e))])for a,e in ((13,25),(61,42),(107,61),(151,77),(197,61),(243,42),(289,25))];weights=np.asarray([.65,.9,1.,1.1,1.,.9,.65]);weights/=weights.sum();old=D['source_leaf_actors']
 for j,r in enumerate(rec):
  n=r['faces'];assert r['id']==j and np.all(lf[offset:offset+n]==j) and np.all(roles[offset:offset+44]==0);up=R[r.get('actual_original_juvenile_donor_id',r['actual_original_donor_id'])]['actual_face_count']-44;sl=s[offset+44:offset+44+up];tl=t[offset+44:offset+44+up];assert np.all(tl==3);U=np.stack((p[i[sl]],p[i[sl+1]],p[i[sl+2]]),1).astype('f8');cross=np.cross(U[:,1]-U[:,0],U[:,2]-U[:,0]);area=np.linalg.norm(cross,axis=1);assert np.all(area>0);center=(U.mean(1)*area[:,None]).sum(0)/sum(area);normal=unit(cross.sum(0));direct=0.;rays=[]
  for m,(direction,wgt)in enumerate(zip(solar,weights)):
   kind=kinds[int(k[j,m])];owner=None if kind=='open'else int(o[j,m]);distance=None if kind=='open'else float(dist[j,m]);
   if kind=='open':direct+=float(wgt*abs(normal@direction))
   rays.append(dict(direction=m,first_physical_surface=kind,owner=owner,distance_m=distance))
  e=float(np.clip(direct/.85,0,1));f=[.96+.08*(1-e),.72+.28*e,.98-.10*e,.98+.06*(1-e)];oid=r['actual_original_donor_id'];oldq=old[oid]
  if j<1920:assert j==oid and r['source_birth_age']==oldq['source_birth_age'] and r['source_day_offset']==oldq['day_offset']
  phase_donor=r.get('actual_original_juvenile_donor_id',oid);phase=295.+5.*math.sin(phase_donor*.713);rows.append(dict(id=j,host_vertex=r['actual_host_vertex'],source_birth_age=r['source_birth_age'],local_day_offset=r['source_day_offset'],fall_start_local_day=phase,actual_original_donor_id=oid,actual_original_juvenile_donor_id=r.get('actual_original_juvenile_donor_id'),center=center.tolist(),normal=normal.tolist(),rays=rays,model_exposure=e,source_material_factors=f,original_geometry_sha256=r['source_vertex_sha256']));offset+=n
 assert offset==len(s);return raw(rows)
def main(mode,data,physical,original,source,out,proof):
 loaded=load(data,physical,original);b=source.read_bytes();q=json.loads(b)
 if mode=='compact':
  p0=json.loads((source.parent/'maple-actual-deeper-crown-exposure-v296-proof.json').read_bytes());assert H(b)=='4146ac5bae101393fd77572eb111bed5021243f5dcf99b84b85cd6d7567579f9' and H(b)==p0['actual_source_sha256'] and p0['actual_v295_payload_sha256']==loaded[-1] and p0['actual_rays']==33600 and len(q)==4800;k=np.zeros((4800,7),'u1');o=np.full((4800,7),-1,'<i4');d=np.zeros((4800,7),'<f8');m={'open':0,'leaf':1,'wood':2}
  for r in q:
   j=r['id'];assert len(r['rays'])==7
   for x in r['rays']:
    a=x['direction'];k[j,a]=m[x['first_physical_surface']];o[j,a]=-1 if x['owner']is None else x['owner'];d[j,a]=0. if x['distance_m']is None else x['distance_m']
  z=make(k,o,d,loaded);assert z==b;compact=raw(dict(scope='Exact actual V296 measured ray identity and distance compact fields; original source geometry supplies derived fields.',actual_input_payload_sha256=loaded[-1],actual_original_source_sha256=H(b),actual_original_source_bytes=len(b),actual_actor_count=4800,actual_ray_count=33600,kinds='open,leaf,wood',numeric_fields={'kind_u8_zlib_base64':encode(k),'owner_i32_zlib_base64':encode(o),'distance_f64_zlib_base64':encode(d)},actual_numeric_hashes=[H(k.tobytes()),H(o.tobytes()),H(d.tobytes())]));out.write_bytes(compact);proof.write_bytes(raw(dict(scope='Exact compact actual V296 ray source. All4800 original current actor source rows including exact measured first surface distances and derived physical geometry/physiology reconstructed byte-for-byte. Original source remains local, no new ray or native/artist claim.',actual_original_source_sha256=H(b),actual_original_source_bytes=len(b),actual_compact_source_sha256=H(compact),actual_compact_source_bytes=len(compact),actual_reconstructed_source_sha256=H(z),actual_exact_actor_rows=4800,actual_exact_measured_rays=33600)));print(H(z),len(compact))
 else:
  n=(4800,7);f=q['numeric_fields'];k=decode(f['kind_u8_zlib_base64'],'u1',n);o=decode(f['owner_i32_zlib_base64'],'<i4',n);d=decode(f['distance_f64_zlib_base64'],'<f8',n);assert [H(x.tobytes())for x in(k,o,d)]==q['actual_numeric_hashes'];z=make(k,o,d,loaded);assert H(z)==q['actual_original_source_sha256']and len(z)==q['actual_original_source_bytes'];out.write_bytes(z);proof.write_bytes(raw(dict(actual_exact_actor_rows=4800,actual_exact_measured_rays=33600,actual_reconstructed_source_sha256=H(z),actual_reconstructed_source_bytes=len(z))));print(H(z))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=('compact','reconstruct'));[p.add_argument(x,type=Path)for x in ('data','physical','original','source','out','proof')];a=p.parse_args();main(a.mode,a.data,a.physical,a.original,a.source,a.out,a.proof)
