"""R577 actual D6 mature linked spruce needle donor closure, two exact originals.
No native or wider contact claims. All woody stock and original actor order kept.
Own-host root candidates use literal current triangulated tube, no synthetic proxy.
"""
import argparse,collections,hashlib,json,math,sys
from pathlib import Path
import numpy as np
D6=Path('/workspace/shared/rare-trees-dec25/colorado-blue-spruce/revision-d6/Source')
def H(b):return hashlib.sha256(b).hexdigest()
def raw(v):return (json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(x):
 x=np.asarray(x,dtype=float);n=np.linalg.norm(x);assert n>1e-12;return x/n

def capture(C,var):
 s=[];a=[];x,y=C.Template.stem,C.Template.needle
 def stem(self,p,r0,r1):
  i,j=len(self.vertices),len(self.faces);x(self,p,r0,r1);s.append(dict(id=len(s),path=p,r0=r0,r1=r1,vertex=[i,len(self.vertices)],face=[j,len(self.faces)]))
 def needle(self,p,u,L,r,turn):
  i,j=len(self.vertices),len(self.faces);y(self,p,u,L,r,turn);a.append(dict(id=len(a),start=p,axis=u,length=L,radius=r,turn=turn,vertex=[i,len(self.vertices)],face=[j,len(self.faces)]))
 C.Template.stem=stem;C.Template.needle=needle
 try:m=C.spruce_module(var)
 finally:C.Template.stem=x;C.Template.needle=y
 assert len(s)==m.shoot_count==12 and len(a)==m.leaf_count
 i=0
 for h in s:
  n=max(5,int(C.path_length(h['path'])/.0027))
  for j in range(n):
   t=.065+.898*(j+.5)/n;a[i]['host']=h['id'];a[i]['station']=t
   assert C.norm(C.sub(a[i]['start'],C.path_at(h['path'],t)))<h['r0']*1.01;i+=1
 assert i==len(a)
 return m,s,a

def triangles(F,variant=0):
 ans=[];ids=[]
 for i,f in enumerate(F):
  if len(f)==4:
   a,b,c,d=f;ans.extend(((a,b,c),(a,c,d)) if variant==0 else ((a,b,d),(b,c,d)));ids.extend((i,i))
  else:
   for j in range(1,len(f)-1):ans.append((f[0],f[j],f[j+1]));ids.append(i)
 return np.array(ans,'i4'),np.array(ids,'i4')

def ray_tri(center,direction,T):
 a,b,c=T;e=b-a;f=c-a;z=np.cross(direction,f);det=e@z
 if abs(det)<1e-15:return None
 q=center-a;u=(q@z)/det
 if not -1e-10<=u<=1+1e-10:return None
 p=np.cross(q,e);v=(direction@p)/det;t=(f@p)/det
 if v< -1e-10 or u+v>1+1e-10 or t<=0:return None
 return t

def geom(V,F):
 ed=collections.Counter(tuple(sorted((a,b)))for f in F for a,b in zip(f,f[1:]+f[:1]));assert set(ed.values())=={2} and len(V)-len(ed)+len(F)==2
 tt,ii=triangles(F);p=V[tt];delta=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);amin=np.linalg.norm(delta,axis=1).min();assert amin>1e-12
 p=p-V.mean(0);vol=np.einsum('ij,ij->i',p[:,0],np.cross(p[:,1],p[:,2])).sum()/6;assert vol>0
 return float(amin),float(vol)

def tri_hits(A,B):
 # conservative SAT, with normal-cross-edge axes to retain proper coplanar screen.
 # Return any potential exact triangle intersection: no false clear by root exemption.
 if not len(A):return np.zeros(0,bool)
 E=np.roll(A,-1,axis=1)-A;F=np.roll(B,-1,axis=1)-B;n=np.cross(E[:,0],E[:,1]);m=np.cross(F[:,0],F[:,1]);ax=[n[:,None,:],m[:,None,:],np.cross(E[:,:,None,:],F[:,None,:,:]).reshape(len(A),9,3),np.cross(n[:,None,:],E),np.cross(m[:,None,:],F)]
 X=np.concatenate(ax,axis=1);norm=np.linalg.norm(X,axis=2);valid=norm>1e-17;X=X/np.where(valid,norm,1.)[:,:,None]
 u=np.einsum('nac,nvc->nav',X,A);v=np.einsum('nac,nvc->nav',X,B);sep=(u.max(2)<v.min(2)-1e-10)|(v.max(2)<u.min(2)-1e-10)
 return ~np.any(sep&valid,axis=1)

def clashes(A,B):
 # geometry actual finite broad pairs then conservative narrow SAT
 x=np.flatnonzero(np.ones(len(A),bool));i,j=np.where(np.all(A.max(1)[:,None,:]>=B.min(1)[None,:,:]-1e-10,axis=2)&np.all(B.max(1)[None,:,:]>=A.min(1)[:,None,:]-1e-10,axis=2));k=tri_hits(A[i],B[j]);return i[k],j[k],len(i)

def main(src,out):
 sys.path.insert(0,str(src));sys.dont_write_bytecode=True
 import crown_modules as C,architecture as A
 plan=A.build('spruce');site_count=sum(len(C.stations('spruce',b))for b in plan.axes);assert site_count==5488
 all_data=[];summ=[]
 for var in (0,1):
  m,s,a=capture(C,var);V=np.asarray(m.vertices,'<f8');F=[tuple(x)for x in m.faces];wood=[]
  for h in s:
   i,j=h['vertex'];k,l=h['face'];v=V[i:j];f=[tuple(x-i for x in t)for t in F[k:l]];wood.append((v,f,[v[triangles(f,d)[0]]for d in (0,1)]))
  donors=[];selfarea=math.inf;max_move=0.;min_dot=1.;root_error=0.
  for leaf in a:
   host=s[leaf['host']];v,f,tt=wood[host['id']];t=leaf['station'];q=t*3;j=min(2,int(q));f0=q-j;centers=v.reshape(4,6,3).mean(1);c=centers[j]*(1-f0)+centers[j+1]*f0;tan=unit(centers[j+1]-centers[j]);side=unit(np.asarray(leaf['start'])-C.path_at(host['path'],t));side=unit(side-tan*(side@tan));r=[]
   for d in (0,1):
    vals=[x for tri in tt[d] if (x:=ray_tri(c,side,tri)) is not None];assert vals;r.append(min(vals))
   dist=min(r);seat=c+side*(dist-min(.000035,.06*dist));move=seat-np.asarray(leaf['start']);max_move=max(max_move,float(np.linalg.norm(move)));dot=side@unit(leaf['axis']);min_dot=min(min_dot,float(dot));assert dot>.60
   i,j=leaf['vertex'];k,l=leaf['face'];p=V[i:j]+move;f=[tuple(x-i for x in q)for q in F[k:l]];assert len(p)==16 and len(f)==13
   f.append((3,2,1,0));amin,volume=geom(p,f);selfarea=min(selfarea,amin);root_error=max(root_error,float(np.linalg.norm(p[:4].mean(0)-seat)))
   donors.append(dict(id=leaf['id'],host=host['id'],station=t,old_start=leaf['start'],new_seat=seat.tolist(),length=leaf['length'],radius=leaf['radius'],turn=leaf['turn'],original_axis=leaf['axis'],vertices=p,faces=f,bounds=(p.min(0),p.max(0)),t=[p[triangles(f,d)[0]]for d in (0,1)],face_ids=[triangles(f,d)[1]for d in (0,1)]))
  # Actual scaled geometry on the two original donor templates; no crown realized.
  woodbounds=[(x[0].min(0),x[0].max(0))for x in wood];lo=np.stack([x['bounds'][0]for x in donors]);hi=np.stack([x['bounds'][1]for x in donors]);held=[];peerheld=[];count=0;root_contacts=0
  for i,row in enumerate(donors):
   for k,(wl,wh)in enumerate(woodbounds):
    if np.any(hi[i]<wl)or np.any(lo[i]>wh):continue
    result=[]
    for d in (0,1):
     u,v,n=clashes(row['t'][d],wood[k][2][d]);count+=n;faces=row['face_ids'][d][u]
     if k==row['host']:
      # Root cap and immediate 4 first inter-ring side faces may contact.
      root_contacts+=int(np.isin(faces,[0,1,2,3,13]).sum());faces=faces[~np.isin(faces,[0,1,2,3,13])]
     if len(faces):result.append((d,int(len(faces))))
    if result:held.append([i,k,result])
   js=np.flatnonzero(np.all(hi>=lo[i],axis=1)&np.all(lo<=hi[i],axis=1)&(np.arange(len(lo))>i))
   for j in js:
    other=donors[int(j)];result=[]
    for d in (0,1):
     u,v,n=clashes(row['t'][d],other['t'][d]);count+=n
     if len(u):result.append([d,int(len(u))])
    if result:peerheld.append([i,int(j),result])
  # Exact current source, closure geometry all donors, report every genuine
  # contact row without excluding held needles or reducing their widths.
  clean=[{k:(v.tolist() if isinstance(v,np.ndarray)else v)for k,v in x.items()if k not in ('bounds','t','face_ids')}for x in donors]
  verts=np.concatenate([x[0]for x in wood]+[x['vertices']for x in donors]);fs=[];roles=[];orig=0
  for v,f,t in wood:
   fs.extend(tuple(orig+i for i in q)for q in f);roles.extend([0]*len(f));orig+=len(v)
  for x in donors:
   fs.extend(tuple(orig+i for i in q)for q in x['faces']);roles.extend([1]*len(x['faces']));orig+=len(x['vertices'])
  assert orig==len(verts)
  all_data.append(dict(variant=var,vertices=verts.tolist(),faces=fs,roles=roles,donors=clean))
  summ.append(dict(variant=var,original_wood_sources=len(wood),actual_needle_sources=len(donors),min_double_area_m2=selfarea,max_actual_root_translation_m=max_move,min_root_outward_direction_dot=min_dot,root_center_error_m=root_error,closed_donor_mesh_vertices=len(verts),closed_donor_mesh_faces=len(fs),root_contacts=root_contacts,narrow_triangle_pairs=count,wood_hold_rows=held,peer_hold_rows=peerheld,geometry_sha256=H(verts.astype('<f8').tobytes())))
  print('variant',var,'needles',len(donors),'wood holds',len(held),'peer holds',len(peerheld),flush=True)
 result=dict(scope='actual original mature linked spruce donor closure; local physical seat and topology only, no native or full-crown contact',source_pins={p:H((src/p).read_bytes())for p in ('architecture.py','crown_modules.py')},original_full_linked_stations=site_count,templates=all_data)
 out.mkdir(exist_ok=False);b=raw(result);(out/'spruce-actual-linked-needle-surface-r577-source.json').write_bytes(b);proof=dict(scope=result['scope'],source_sha256=H(b),source_bytes=len(b),source_pins=result['source_pins'],actual_full_linked_stations=site_count,templates=summ,old_R5734_direct_juvenile_scope_unchanged=True,full_native_or_art=False)
 (out/'spruce-actual-linked-needle-surface-r577-proof.json').write_bytes(raw(proof));print(json.dumps({k:v for k,v in proof.items()if k!='templates'},indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--source',type=Path,default=D6);p.add_argument('out',type=Path);a=p.parse_args();main(a.source,a.out)
