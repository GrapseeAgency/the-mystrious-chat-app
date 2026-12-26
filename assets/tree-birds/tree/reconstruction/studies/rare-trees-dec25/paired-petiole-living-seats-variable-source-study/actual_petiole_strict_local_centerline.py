"""Strict original native local-owner-mesh contact screen for both true
existing single-petiole source pose candidates. Actual native source f32
vertices/face topology, genuine curved donor tube centres, source wind/age.
No Blender, no externally rendered pixels, no geometry or original edit.
Only local axis and welded neighboring faces, not a whole crown foreign gate.
"""
import sys,math,json,hashlib
from collections import defaultdict
from pathlib import Path
import numpy as np
from actual_petiole_lifetime_frame_source import original_rows,actual_keys,rot,vector,sm,AGES,write,info,PINS
P=Path(__file__).resolve().parent
def wind(x,age,t,H):
 x=x.astype(np.float64);X,Y,Z=x.T
 by=np.clip(Z/H,0,1)**1.72;tender=.046*sm((Z-.08)/(1.65-.08))*(1-sm((age-.23)/(.53-.23)))
 w=.28*by+tender;p=.63*np.sin(t*1.31-Z*.27+X*.40);s2=.25*np.sin(t*2.13+Y*.73-Z*.15);s3=.12*np.sin(t*3.12+X*.71+Y*.55)
 ans=x.copy();ans[:,0]+=w*(p+s2+s3);ans[:,1]+=w*.42*np.sin(t*1.53-X*.70+Z*.24);return ans
def triangulate(off,flat,face):
 m=[]
 for j in face:
  q=flat[off[j]:off[j+1]];m.extend((int(q[0]),int(q[n]),int(q[n+1])) for n in range(1,len(q)-1))
 return np.asarray(m,np.int32).reshape(-1,3)
def local_axes(meta,dense,off,flat,axes):
 # Exact owner axis and all actual source faces incident to its original
 # ring vertices, including the actual neighboring shared welded sockets.
 ff=np.repeat(np.arange(len(off)-1,dtype=np.int32),np.diff(off));order=np.argsort(flat,kind="stable");f=ff[order];starts=np.r_[0,np.cumsum(np.bincount(flat,minlength=int(dense.max())+1))]
 ret={}
 for i in axes:
  a=meta["axes"][i];x=dense[meta["offset"][i]:meta["offset"][i]+a["rings"]*a["sides"]];x=x[x>=0]
  ids=np.unique(np.concatenate([f[starts[v]:starts[v+1]]for v in x]));ret[i]=triangulate(off,flat,ids)
 assert all(len(q)>3 for q in ret.values())
 return ret
def hits(start,delta,tri,valid,exclude_touch=True):
 # Segments vs actual source triangles, including edge hits. Discard only
 # intentional start-socket contact within 25um of the true native origin.
 e1=tri[:,:,1]-tri[:,:,0];e2=tri[:,:,2]-tri[:,:,0];d=delta[:,None,:];h=np.cross(d,e2);det=np.einsum("nmi,nmi->nm",e1,h);ok=valid&(np.abs(det)>1e-14)
 inv=np.divide(1.,det,out=np.zeros_like(det),where=ok);s=start[:,None,:]-tri[:,:,0];u=inv*np.einsum("nmi,nmi->nm",s,h);q=np.cross(s,e1);v=inv*np.einsum("nmi,nmi->nm",d,q);t=inv*np.einsum("nmi,nmi->nm",e2,q)
 tol=25e-6/np.maximum(np.linalg.norm(delta,axis=1),1e-12) if exclude_touch else np.full(len(delta),1e-6)
 b=ok&(u>=-1e-7)&(v>=-1e-7)&(u+v<=1+1e-7)&(t>tol[:,None])&(t<=1+1e-7)
 return np.any(b,axis=1)
def lines(k,src,idx,ang,x,age,t):
 ph=np.asarray([q["phase"]for q in src]);born=np.asarray([q["age"]for q in src]);sz=np.asarray([q["scale"]for q in src]);v=np.asarray([q["variant"]for q in src],np.int32);a=ang.astype(np.float64).copy()
 # Original native attached organic angular motion and same untouched growth.
 if t is not None:
  theta=t*(5.75 if k=="ginkgo"else 4.25)+ph*12.;aw=.26 if k=="ginkgo"else .20;a[:,0]+=aw*np.sin(theta);a[:,1]+=aw*.66*np.sin(theta+.87)
 p=x[idx];fac=sz*sm((age-born)/.071)*sm((p[:,2]-.055)/.120)
 pet=(.050 if k=="ginkgo"else .066)*np.asarray([.92,1.,1.11,.88])[v]
 f=np.asarray([0.,.46,.82,1.]);q=np.zeros((len(src),4,3));q[:,:,1]=pet[:,None]*f[None,:];q[:,:,2]=-.006*np.sin(math.pi*f)[None,:]
 pos=q@rot(a).transpose(0,2,1)*fac[:,None,None]+p[:,None,:]
 return pos,fac>.018
def screen(k,src,idx,angles,x,age,t,local,only=None):
 pos,active=lines(k,src,idx,angles,x,age,t)
 ids=np.flatnonzero(active if only is None else (active&only));result=np.zeros(len(idx),bool)
 for s0 in range(0,len(ids),256):
  ii=ids[s0:s0+256];ts=[local[src[j]["branch"]]for j in ii];n=max(map(len,ts));tex=np.zeros((len(ii),n,3),np.int32);ok=np.zeros((len(ii),n),bool)
  for j,z in enumerate(ts):tex[j,:len(z)]=z;ok[j,:len(z)]=True
  tri=x[tex].astype(float);hit=np.zeros(len(ii),bool);q=pos[ii]
  for g in range(3):hit|=hits(q[:,g],q[:,g+1]-q[:,g],tri,ok,g==0)
  result[ii]=hit
 return result,active
def run(k):
 src,idx,ring,pr,nx,meta,dense,off,flat,roles,spec,allby,oldrow=original_rows(k);keys,keyproof=actual_keys(k)
 candidate={};rowfiles={}
 for v in range(4):
  p=P/f"{k}-candidate-native-leaf-cohort-{v}-rest-angle-records.json";rowfiles[p.name]=info(p)
  for q in json.loads(p.read_bytes()):candidate[q[0]]=q
 sel=np.asarray([i for i,q in enumerate(src)if q["index"]in candidate],np.int32);src=[src[i]for i in sel];idx=idx[sel]
 old=np.asarray([candidate[q["index"]][1]for q in src],np.float32);new=np.asarray([candidate[q["index"]][2]for q in src],np.float32)
 assert np.array_equal(old,np.asarray([[q["tilt"],q["roll"],q["spin"]]for q in src],np.float32)) and len(candidate)==len(src)
 local=local_axes(meta,dense,off,flat,set(q["branch"]for q in src))
 reject=np.zeros(len(src),bool);oldbad=np.zeros(len(src),bool);reports=[]
 # Every source saved key and linear midpoint, actual original age weight;
 # no old wind for this first gate. All newly proposed rows included.
 for j in range(39):
  if j%2==0:age=AGES[j//2];x=keys[j//2]
  else:age=.5*(AGES[j//2]+AGES[j//2+1]);x=(keys[j//2]+keys[j//2+1])*.5
  a,act=screen(k,src,idx,old,x,age,None,local);b,act2=screen(k,src,idx,new,x,age,None,local)
  assert np.array_equal(act,act2);oldbad|=a;reject|=b;reports.append({"age":age,"mode":"actual source no wood/leaf wind","active":int(act.sum()),"old_strict_local_crossing_rows":int(a.sum()),"candidate_strict_local_crossing_rows":int(b.sum())})
 # Actual source full coherent wood and leaf wave at actual mature peak
 # time + 16 distributed source seconds; not only a phase toward camera.
 frames=([572]if k=="ginkgo"else[566])+[1+19*i for i in range(16)]
 for f in frames:
  t=f/24.;x=wind(keys[19],1.,t,spec["height"]);a,act=screen(k,src,idx,old,x,1.,t,local);b,act2=screen(k,src,idx,new,x,1.,t,local)
  assert np.array_equal(act,act2);oldbad|=a;reject|=b;reports.append({"age":1.,"source_frame_time_seconds":t,"mode":"original coherent wood and leaf wind at mature shape","active":int(act.sum()),"old_strict_local_crossing_rows":int(a.sum()),"candidate_strict_local_crossing_rows":int(b.sum())})
 accept=~reject;assert int(accept.sum())>1000
 # No accepted source row has a strict local intersection from any checked
 # actual source age/time. Preserve every rejected and original other row.
 fixed=dict()
 for v in range(4):
  n=P/f"{k}-Native-Cohort-{v}-Physically-Seated-Rest-Angles.json";rows=[candidate[q["index"]]for i,q in enumerate(src)if accept[i] and q["variant"]==v]
  write(n,rows);fixed[n.name]=info(n)
 j={"schema":"anuxeve.rare-tree.original-petiole-native-local-centerline-gate.v1","species":k,"master_sha256":PINS[k]["encoded_sha"],"actual_stock_sha256":PINS[k]["readback_sha"],"actual_native_key_witness":keyproof,"candidate_old_source_donor_and_angles":rowfiles,"accepted_exact_actor_records":fixed,"actual_original_source_organ_rows":oldrow,"candidate_source_rows":len(src),"accepted_physically_seated_rows":int(accept.sum()),"accepted_old_strict_intersected_rows_now_clear_at_all_checked_dates":int(np.sum(accept&oldbad)),"held_candidate_rows_with_new_strict_local_intersection":int(np.sum(reject)),"all_checked_source_ages_and_wind_times":reports,"all_accepted_strict_local_crossing_rows":0,"exact_local_scope":"Actual native owner-axis original incident triangle union including actual welded shared source faces. Curved original donor petiole centreline segments exclude <=25um contact at first native surface insertion only. Original donor size, all source anchors, original clocks and existing branch identities retained. Not arbitrary whole-crown foreign contacts, leaf lamina tube volume, native render or uninterrupted continuous time."}
 p=P/f"{k}-Actual-Petiole-Strict-Local-Centerline-Proof.json";write(p,j);print(k,{n:j[n]for n in ("candidate_source_rows","accepted_physically_seated_rows","accepted_old_strict_intersected_rows_now_clear_at_all_checked_dates","held_candidate_rows_with_new_strict_local_intersection")},info(p),flush=True)
if __name__=="__main__":run(sys.argv[1])
