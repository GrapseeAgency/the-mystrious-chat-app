"""Actual original juvenile source Acer leaves as naturally full-sized renewal renewal
foliage donors. Literal unscaled V17 top serrated geometry and petiole,
physically paired closed thin underside based on original actual V176. No
artificial adult-shrink or claim of native/current fine branch placement."""
import argparse,collections,hashlib,json,sys
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(x):return x/max(1e-14,np.linalg.norm(x))
def main(original,juv,stage,out):
 root=Path(__file__).resolve().parent.parent;sys.path[:0]=[str(root/'third'),str(root)];from maple_actual_decusssate_nodes_v196 import mesh,query;from spruce_actual_linked_needle_surface_r577 import tri_hits
 B=(original/'source-geometry-plan.json').read_bytes();assert H(B)=='0276669d57928cf05ebc0fc6b4f698134f93b3a51d3a5d4ef78de6390a31d48b';D=json.loads(B);A=D['axis_records'];j=(juv/'juvenile-opposed-leaf-source.json').read_bytes();assert H(j)=='9909eaa576afb2798c16544081fa0758e9f8829f59af89db7c5922b42a3719a9';J=json.loads(j);p=(stage/'source-proof.json').read_bytes();P=json.loads(p);r=(stage/'leaf-actor-records.json').read_bytes();assert H(r)==P['actual_records_sha256'];R=json.loads(r);buf={}
 for n,t in [('leaf-vertices.f32','<f4'),('leaf-faces.u32','<u4'),('leaf-face-roles.u8','u1'),('leaf-vein-mask.f32','<f4')]:
  b=(stage/n).read_bytes();assert H(b)==P['actual_'+n+'_sha256'];buf[n]=np.frombuffer(b,t)
 V=buf['leaf-vertices.f32'].reshape(-1,3);F=buf['leaf-faces.u32'].reshape(-1,3);roles=buf['leaf-face-roles.u8'];mask=buf['leaf-vein-mask.f32'];pairs=[];by={(x['host_axis'],x['host_station'],x['host_source_side']):x for x in J}
 for x in J:
  if x['host_source_side'] not in (1,3):continue
  y=by.get((x['host_axis'],x['host_station'],x['host_source_side']+4));
  if y is None:continue
  a,b=x['blade_length_m'],y['blade_length_m'];
  if min(a,b)>=.050 and max(a,b)<=.057:pairs.append((max(a,b),x,y))
 pairs.sort(key=lambda x:(x[0],x[1]['id']));assert len(pairs)>=16;choice=pairs[-24:];rows=[];held=[];tests=0
 for _,*pair in choice:
  for x in pair:
   id=x['id'];q=R[id];vo=q['actual_vertex_offset'];fo=q['actual_face_offset'];v=V[vo:vo+q['actual_vertex_count']].astype('f8');f=(F[fo:fo+q['actual_face_count']]).astype('i4');ifx=roles[fo:fo+len(f)];assert np.max(f)<len(v);pt=v[:24];pf=f[ifx==1];tf=f[ifx==0]-24;top=v[24:];assert tf.min()==0 and tf.max()==len(top)-1;n=unit(np.sum(np.cross(top[tf[:,1]]-top[tf[:,0]],top[tf[:,2]]-top[tf[:,0]]),axis=0));B0=q['actual_physical_rim_vertex_count'];u=np.r_[0.,np.repeat([.34,.68,1.],B0)];assert len(u)==len(top);th=.00006+.000035*(1-u);bottom=top-n*th[:,None];edges=collections.defaultdict(list)
   for a,b,c in tf:
    for k,z in ((a,b),(b,c),(c,a)):edges[tuple(sorted((int(k),int(z))))].append((int(k),int(z)))
   rim=[x[0]for x in edges.values()if len(x)==1];N=len(top);blade=[tuple(z)for z in tf]+[(int(c+N),int(b+N),int(a+N))for a,b,c in tf]+[k for a,b in rim for k in ((b,a,a+N),(b,a+N,b+N))];E=collections.Counter(tuple(sorted((a,b)))for f in blade for a,b in zip(f,f[1:]+f[:1]));assert set(E.values())=={2}and 2*N-len(E)+len(blade)==2;W=np.concatenate((pt,top,bottom));assert np.array_equal(W[:len(v)],v);FF=[tuple(map(int,k))for k in pf]+[tuple(int(k)+24 for k in z)for z in blade];M=mesh(W,FF);bad=[]
   for d in (0,1):
    G=M['Q'][d];i,k=query(G,G);z=i<k;i=i[z];k=k[z];T=G['T'];z=~np.any(np.all(T[i,:,None,:]==T[k,None,:,:],axis=-1),axis=(1,2));i=i[z];k=k[z];ok=(G['face'][i]<len(pf))!=(G['face'][k]<len(pf));i=i[~ok];k=k[~ok];tests+=len(i)
    if len(i):a=tri_hits(T[i],T[k]);
    else:a=np.zeros(0,bool)
    if a.any():bad.append([d,int(a.sum())])
   if bad:held.append([id,bad]);continue
   src=mask[vo:vo+len(v)];field=np.r_[src,src[24:]];r0=np.asarray(x['original_persistent_source_seat']);base=np.asarray(x['petiole_tip']);axis=unit(base-r0);# donor stalk direction exact local; donor up from actual blade normal
   rows.append(dict(id=id,actual_original_host_axis=x['host_axis'],actual_original_host_vertex=x['host_mesh_index'],actual_original_blade_length_m=x['blade_length_m'],actual_original_petiole_length_m=x['petiole_length_m'],actual_source_direction=axis.tolist(),actual_source_blade_normal=n.tolist(),actual_source_top_petiole_exact=True,actual_vertices=W.tolist(),actual_faces=FF,actual_roles=[1]*len(pf)+[0]*len(blade),actual_vein_mask=field.tolist(),actual_source_geometry_sha256=H(W.astype('<f8').tobytes()+raw(FF))))
 out.mkdir(exist_ok=False);b=raw(rows);(out/'maple-actual-larger-juvenile-leaf-donor-bank-v2501-source.json').write_bytes(b);q=dict(scope='Actual unscaled larger original juvenile source leaves (same V17 physical serrated top/24 petiole vertices preserved), new closed physically thin lamina underside and original vein field. Local paired-shell nonincident check; original petiole-to-lamina intended join not audited here. New fine branch host placement/native/artist hold.',actual_original_source_proof_sha256=H(p),actual_candidate_donors=len(choice)*2,actual_valid_donors=len(rows),actual_held_donors=held,actual_narrow_candidates=tests,actual_original_source_length_range_m=[min(z['actual_original_blade_length_m']for z in rows),max(z['actual_original_blade_length_m']for z in rows)],actual_source_sha256=H(b),actual_source_bytes=len(b));(out/'maple-actual-larger-juvenile-leaf-donor-bank-v2501-proof.json').write_bytes(raw(q));print(json.dumps(q,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();[p.add_argument(k,type=Path)for k in ('original','juv','stage','out')];a=p.parse_args();main(a.original,a.juv,a.stage,a.out)
