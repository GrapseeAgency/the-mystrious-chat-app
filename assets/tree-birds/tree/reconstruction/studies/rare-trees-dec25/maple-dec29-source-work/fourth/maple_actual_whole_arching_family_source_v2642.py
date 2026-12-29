"""Distinct actual Japanese Maple whole mature architecture candidate:
irregular spreading layered primary axis deflection with natural curved
secondary branch fields; exact trunk/root/primary shared aperture retained.
All actual leaf bodies rigidly reoriented about their literal transported
host seat via local polar rotation; no lamina scaling/camera crop.
Previous actual source unchanged; physical whole contact validation separate."""
import argparse,hashlib,json,math
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def smooth_der(t):
 u=np.clip(t,0,1);return u*u*(3-2*u),np.where((t>0)&(t<1),6*u*(1-u),0.)
def main(source,wood,branch00,branch0,branch1,branch2,old1,old2,old3,payload,out):
 p=(payload/'maple-coherent-mature-payload-v260-proof.json').read_bytes();assert H(p)=='2a2e8f9acdd39327196e4007f3d924dd267d58e77a87cad8fcc307016052deaa';P=json.loads(p)
 def ar(k,t):b=(payload/k).read_bytes();assert H(b)==P['source_files'][k]['sha256'];return np.frombuffer(b,t)
 b=(source/'source-geometry-plan.json').read_bytes();assert H(b)=='0276669d57928cf05ebc0fc6b4f698134f93b3a51d3a5d4ef78de6390a31d48b';D=json.loads(b);AX=D['axis_records'];V0=wood.read_bytes();assert H(V0)=='a94aff463dd6deccfc6bc7d934d48d59915ba62aa227e189606fbea0ec3e5ca8';V=np.frombuffer(V0,'<f8').reshape(-1,3);assert np.array_equal(V.astype('<f4'),ar('wood-vertices.f32','<f4').reshape(-1,3));owner=ar('wood-owner.i32','<i4');L=ar('wood-loops.i32','<i4');S=ar('wood-polygon-start.i32','<i4');T=ar('wood-polygon-total.i32','<i4');F=[tuple(int(k)for k in L[j:j+n])for j,n in zip(S,T)]
 # Literal ancestry for original axes and all previously authored new axes.
 parent={r['id']:r['parent']for r in AX};order={r['id']:r['order']for r in AX}
 h=[]
 for path,key in ((branch00,'actual_branchlets'),(branch0,'actual_admitted_rows'),(branch1,'actual_fine_branchlets'),(branch2,'actual_fine_branchlets')):
  q=path.read_bytes();h.append(H(q));z=json.loads(q)
  if isinstance(z,list):rs=z
  elif key in z:rs=z[key]
  else:
   rs=next(v for k,v in z.items()if isinstance(v,list)and v and isinstance(v[0],dict)and 'id'in v[0]and 'host'in v[0])
  for r in rs:parent[r['id']]=r['host'];order[r['id']]=order[r['host']]+1
 assert h[:2]==['206e7684389f052491d27937a6f58d2888e517b0290d87aab389f3db42dbb075','704be0187e72b70765a6ddec4aab7007fb744519d9e0fdfb7e5d5afe2150b9d9'] and h[2]=='d5992f9914ecf24e0201808e4ed0f16787d48123b13da9b9f6c692b4e0a8b14b' and h[3]=='fcbc9eb63c38c6043a7feb801c15817f00ec55d4bae58ba65819423e6080f644'
 # Original root bodies only are fixed; 1000..1003 actual V203 host ancestry preserved.
 fixed={0,1,2,3,4};assert set(owner)<=set(parent)|fixed
 def families(o):
  if o in fixed:return (None,None)
  c=[]
  while o is not None and o!=0:
   c.append(o);o=parent[o]
  c=c[::-1];return (c[0],c[1]if len(c)>1 and c[1]<315 and order[c[1]]==2 else None)
 fam={int(o):families(int(o))for o in set(owner)}
 # Distinct irregular primary family amplitudes in metres. Broad lower
 # branches gently decelerate upward growth; distal end recovers slight lift.
 primary={5:(.16,.28,.055,.06),6:(.12,.20,-.045,.07),7:(.18,.44,.065,.09),8:(.14,.38,-.060,.10),9:(.11,.36,.045,.07),10:(.12,.32,-.047,.06),11:(.08,.29,.038,.05),12:(.10,.24,-.035,.05),13:(.06,.16,.027,.04),14:(.05,.14,-.021,.04)}
 def axis_data(i,coeff):
  r=AX[i];C=np.asarray([V[list(ids)].mean(0)for ids in r['mesh_rings']]);d=C[-1]-C[0];d[2]=0.;length=float(np.linalg.norm(d));
  if length<=.02:return None
  u=d/length;s=np.asarray([-u[1],u[0],0.]);
  if r["order"]==2:
   base=np.asarray([V[k]for k in r["collar_rows"][0]]);edge=float(np.max((base-C[0])@u));remaining=length-max(edge,0.);
   if remaining<.05:return None
   # Set zero derivative at literal old shared attachment and cap gradient by local available physical extent.
   origin=C[0]+max(edge,0.)*u;length=remaining;gain=min(1.,.24*length/max(sum(abs(x)for x in coeff),1e-9));coeff=tuple(gain*x for x in coeff);return (origin,u,s,length,coeff)
  return (C[0],u,s,length,coeff)
 fields={i:axis_data(i,co)for i,co in primary.items()}
 vertical=[]
 for r in AX:
  if r['order']!=2:continue
  i=r['id'];co=(.035+.035*(.5+.5*math.sin(i*1.31)),.055+.065*(.5+.5*math.cos(i*.77)),.025*math.sin(i*2.1),.02+.018*(.5+.5*math.sin(i*.41)))
  q=axis_data(i,co)
  if q is None:vertical.append(i)
  else:fields[i]=q
 def displacement(P0,i):
  origin,u,side,length,(spread,drop,sway,lift)=fields[i];t=((P0-origin)@u/length-.10)/.90;s,ds=smooth_der(t);r,dr=smooth_der((t-.66)/.34);dv=s[:,None]*(spread*u-np.array([0.,0.,drop]))+np.sin(np.pi*s)[:,None]*sway*side+r[:,None]*np.array([0.,0.,lift]);der=ds[:,None]*(spread*u-np.array([0.,0.,drop]))+(np.pi*np.cos(np.pi*s)*ds)[:,None]*sway*side+(dr/.34)[:,None]*np.array([0.,0.,lift]);J=der[:,:,None]*u[None,None,:]/(.90*length);return dv,J
 def transform(P0,group):
  d=np.zeros_like(P0);J=np.repeat(np.eye(3)[None],len(P0),axis=0)
  for i in group:
   if i in fields:
    a,j=displacement(P0,i);d+=a;J+=j
  return P0+d,J
 W=V.copy();jacmin=1.;jacmax=1.;gstats=[]
 for group in sorted(set(fam.values()),key=str):
  ids=np.flatnonzero(np.isin(owner,[o for o,f in fam.items()if f==group]));assert len(ids)
  w,j=transform(V[ids],group);W[ids]=w;det=np.linalg.det(j);jacmin=min(jacmin,float(det.min()));jacmax=max(jacmax,float(det.max()));gstats.append(dict(group=group,vertices=len(ids),max_displacement_m=float(np.max(np.linalg.norm(w-V[ids],axis=1)))))
 assert np.array_equal(W[np.isin(owner,list(fixed))],V[np.isin(owner,list(fixed))]) and jacmin>0
 # Literal original primary shared trunk apertures must stay exact, not merely close.
 shared=sorted(set(k for r in AX if r['order']==1 for k in r['collar_rows'][0]));assert np.array_equal(W[shared],V[shared])
 # Evaluate actual all old/new triangle orientations and physical edge strain,
 # both fans. Source candidate may be held by later strict geometry contacts.
 mn=99.;mx=0.;dotmin=1.;areas=99.
 for diag in (0,1):
  tri=[]
  for f in F:
   if len(f)==4:
    a,b,c,d=f;tri.extend(((a,b,c),(a,c,d))if diag==0 else((a,b,d),(b,c,d)))
   else:tri.extend((f[0],f[j],f[j+1])for j in range(1,len(f)-1))
  I=np.asarray(tri,'i4');A=V[I];B=W[I];e=np.linalg.norm(np.roll(A,-1,axis=1)-A,axis=2);f=np.linalg.norm(np.roll(B,-1,axis=1)-B,axis=2);q=f/e;mn=min(mn,float(q.min()));mx=max(mx,float(q.max()));a=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]);b=np.cross(B[:,1]-B[:,0],B[:,2]-B[:,0]);aa=np.linalg.norm(a,axis=1);bb=np.linalg.norm(b,axis=1);areas=min(areas,float(bb.min()));dotmin=min(dotmin,float(np.min(np.sum(a*b,axis=1)/(aa*bb))))
 print("PHYSICAL",mn,mx,areas,dotmin,flush=True);assert mn>0.40 and mx<1.75 and areas>1e-13 and dotmin>0
 rec=json.loads((payload/'leaf-actor-records.json').read_bytes());LP=ar('leaf-vertices.f32','<f4').reshape(-1,3);old_exact={}
 for path,hash0 in ((old1,'22def8096dde7e0d8c654b72cffbf63edf25a2904f51b94612c68276394606ff'),(old2,'661efa932960de75e0c7cb503a5f1be0c694507ca8280a505c88a7eb07751281'),(old3,'2113061a3beb65669829b5ab5bd15cdbdca709c38992336817669610140ea47a')):
  d=path.read_bytes();assert H(d)==hash0
  for r in map(json.loads,d.splitlines()):old_exact[r['id']]=r
 leaf=[];records=[];maxerr=0.;rotmax=0.;rooterr=0
 for r in rec:
  id=r['id'];i,n=r['first_vertex'],r['vertices'];A=LP[i:i+n].astype('f8');host=r['actual_host_axis'];group=families(host);j=r['actual_host_vertex'];seat=V[j];dest=W[j]
  if id in old_exact:
   q=old_exact[id];A=np.asarray(q['vertices'],'f8');assert H(A.astype('<f4').tobytes())==q['actual_source_world_f32_sha256'] and np.array_equal(A.astype('<f4'),LP[i:i+n]) and np.array_equal(seat,np.asarray(q['actual_source_root']))
  _,J=transform(seat[None],group);U,s,Z=np.linalg.svd(J[0]);R=U@Z;assert np.linalg.det(R)>.999999;B=dest+(A-seat)@R.T;err=float(np.max(np.abs(np.linalg.norm(B-dest,axis=1)-np.linalg.norm(A-seat,axis=1))));maxerr=max(maxerr,err);rooterr=max(rooterr,float(np.linalg.norm(B[:6].mean(0)-dest)));rotmax=max(rotmax,float(np.arccos(np.clip((np.trace(R)-1)/2,-1,1))));leaf.append(B);rec0=dict(r);rec0['prior_source_vertex_sha256']=r['source_vertex_sha256'];rec0['source_vertex_sha256']=H(B.astype('<f4').tobytes());rec0['actual_arch_family']=group;rec0['actual_arch_rigid_rotation']=R.tolist();rec0['actual_transported_root']=dest.tolist();records.append(rec0)
 assert len(leaf)==4446 and maxerr<1e-12 and rooterr<1e-6
 out.mkdir(exist_ok=False);w=W.astype('<f8').tobytes();l=np.concatenate(leaf).astype('<f8').tobytes();(out/'maple-v2642-wood.f64').write_bytes(w);(out/'maple-v2642-leaf.f64').write_bytes(l);(out/'maple-v2642-leaf-actor-records.json').write_bytes(raw(records))
 source_recipe=dict(primary_coefficients=primary,actual_secondary_formula='spread=.035+.035*(.5+.5*sin(i*1.31));drop=.055+.065*(.5+.5*cos(i*.77));sway=.025*sin(i*2.1);uplift=.02+.018*(.5+.5*sin(i*.41))',actual_vertical_secondary_fields_unchanged=vertical,actual_fields={str(i):[v.tolist()if isinstance(v,np.ndarray)else v for v in q]for i,q in fields.items()},actual_original_owner_family_mapping={str(k):v for k,v in fam.items()})
 (out/'maple-v2642-architecture-source-parameters.json').write_bytes(raw(source_recipe));q=dict(scope='Distinct actual mature whole source irregular primary and secondary arching field, true old source tree transformed smoothly with exact trunk/root/shared aperture and all leaf shapes rigidly preserved. Actual triangle orientation/strain checked; strict current whole wood/leaf contacts and native/artist acceptance still pending.',actual_prior_V260_payload_sha256=H(p),actual_prior_wood_sha256=H(V0),actual_prior_source_branch_files=h,actual_total_leaf_actors=len(records),actual_new_wood_sha256=H(w),actual_new_leaf_f64_sha256=H(l),actual_new_leaf_records_sha256=H(raw(records)),actual_source_parameter_sha256=H(raw(source_recipe)),actual_vertical_secondary_fields_unchanged=vertical,actual_all_trunk_root_vertices_exact=True,actual_all_primary_trunk_shared_apertures_exact=True,actual_jacobian_determinant_minmax=[jacmin,jacmax],actual_wood_edge_ratio_minmax=[mn,mx],actual_wood_min_triangle_orientation_dot=dotmin,actual_wood_min_triangle_double_area_m2=areas,actual_leaf_rigid_distance_error_m=maxerr,actual_leaf_exact_root_mean_error_m=rooterr,actual_leaf_max_rotation_deg=math.degrees(rotmax),actual_previous_wood_bounds=[V.min(0).tolist(),V.max(0).tolist()],actual_new_wood_bounds=[W.min(0).tolist(),W.max(0).tolist()],actual_previous_leaf_bounds=[LP.min(0).tolist(),LP.max(0).tolist()],actual_new_leaf_bounds=[np.concatenate(leaf).min(0).tolist(),np.concatenate(leaf).max(0).tolist()],actual_group_statistics=gstats,prior_global_hold_preserved=True);(out/'maple-actual-whole-arching-family-v2642-proof.json').write_bytes(raw(q));print(json.dumps({k:v for k,v in q.items()if k!='actual_group_statistics'},indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();[p.add_argument(x,type=Path)for x in ('source','wood','branch00','branch0','branch1','branch2','old1','old2','old3','payload','out')];a=p.parse_args();main(a.source,a.wood,a.branch00,a.branch0,a.branch1,a.branch2,a.old1,a.old2,a.old3,a.payload,a.out)
