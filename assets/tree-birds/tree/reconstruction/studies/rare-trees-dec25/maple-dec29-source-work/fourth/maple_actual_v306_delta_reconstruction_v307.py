"""Exact compact measured ray/occlusion source for current V306 4854-actor
actual mature canopy. Preserve measured first surface identity/distance
as typed numeric arrays, reconstruct geometry center/normal and deterministic
source physiology/clock fields from exact V305 payload. Original full JSON
source reconstructed byte-for-byte; no new ray run/art claim."""
import argparse,base64,hashlib,json,math,zlib
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(v):return v/max(1e-14,np.linalg.norm(v))
def load(data,physical,original):
 p=(data/'maple-coherent-mature-payload-v305-proof.json').read_bytes();assert H(p)=='146d0bce04c20d15b0ebca5fa693a02d0ec0d0c4ebf43a697e7c7fb27f9e7421';P=json.loads(p);b=(physical/'leaf-actor-records.json').read_bytes();assert H(b)=='8ac42f21b66d52a2445bf7e26d2585a1254953a02550c4972dfa619d700db66b';R=json.loads(b);z=(original/'source-geometry-plan.json').read_bytes();assert H(z)=='0276669d57928cf05ebc0fc6b4f698134f93b3a51d3a5d4ef78de6390a31d48b';D=json.loads(z);buf={}
 for n,t in [('leaf-vertices.f32','<f4'),('leaf-loops.i32','<i4'),('leaf-polygon-start.i32','<i4'),('leaf-polygon-total.i32','<i4'),('leaf-face-actor.i32','<i4'),('leaf-role.u8','u1')]:
  b=(data/n).read_bytes();assert H(b)==P['source_files'][n]['sha256'];buf[n]=np.frombuffer(b,t)
 b=(data/'leaf-actor-records.json').read_bytes();assert H(b)==P['source_files']['leaf-actor-records.json']['sha256'];rec=json.loads(b);assert len(rec)==4854;return P,R,D,buf,rec,H(p)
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
 loaded=load(data,physical,original);here=Path(__file__).parent;p0=(here/'v296-proof/maple-actual-deeper-crown-exposure-v296-source.json').read_bytes();assert H(p0)=='4146ac5bae101393fd77572eb111bed5021243f5dcf99b84b85cd6d7567579f9';prior=json.loads(p0);k=np.zeros((4854,7),'u1');o=np.full((4854,7),-1,'<i4');d=np.zeros((4854,7),'<f8');m={'open':0,'leaf':1,'wood':2}
 def install(j,x):
  a=x['direction'];k[j,a]=m[x['first_physical_surface']];o[j,a]=-1 if x['owner']is None else x['owner'];d[j,a]=0. if x['distance_m']is None else x['distance_m']
 for r in prior:
  for x in r['rays']:install(r['id'],x)
 b=source.read_bytes();q=json.loads(b)
 if mode=='compact':
  assert H(b)=='6a57d7e91ef36ec622bd5534ab13bc73cc5bdc063aa180224bca0d635ad4ed46'and len(q)==4854;delta=[]
  for r in q:
   j=r['id']
   for x in r['rays']:
    a=x['direction']
    if j<4800 and x==prior[j]['rays'][a]:continue
    install(j,x);delta.append([j,x])
  assert len(delta)==189+378;z=make(k,o,d,loaded);assert z==b;compact=raw(dict(scope='Exact measured source changed first physical ray surfaces 189 old +378 new, old source identity exact; all 4854 rows reconstructed',actual_old_source_sha256=H(p0),actual_original_source_sha256=H(b),actual_original_source_bytes=len(b),actual_current_payload_sha256=loaded[-1],actual_delta=delta,actual_changed_old_rays=189,actual_new_rays=378));out.write_bytes(compact);proof.write_bytes(raw(dict(actual_original_source_sha256=H(b),actual_original_source_bytes=len(b),actual_compact_sha256=H(compact),actual_compact_bytes=len(compact),actual_exact_reconstructed_sha256=H(z))));print(H(z),len(compact))
 else:
  assert q['actual_old_source_sha256']==H(p0) and q['actual_current_payload_sha256']==loaded[-1];assert len(q['actual_delta'])==567
  for j,x in q['actual_delta']:install(j,x)
  z=make(k,o,d,loaded);assert H(z)==q['actual_original_source_sha256'] and len(z)==q['actual_original_source_bytes'];out.write_bytes(z);proof.write_bytes(raw(dict(actual_independent_full_source_sha256=H(z),actual_bytes=len(z),actual_rows=4854,actual_rays=33978)));print(H(z))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=('compact','reconstruct'));[p.add_argument(x,type=Path)for x in ('data','physical','original','source','out','proof')];a=p.parse_args();main(a.mode,a.data,a.physical,a.original,a.source,a.out,a.proof)
