"""A raw field correspondence survey for the original flowering and dormant banks."""
import bpy,numpy as np,json,sys,hashlib
from pathlib import Path
D=bpy.data
out=Path(sys.argv[sys.argv.index('--')+1])
def arr(d,key='value',n=1,dt='f'):
 x=np.empty(n*len(d),dt);d.foreach_get(key,x);return x.reshape(-1,n)if n>1 else x
pairs=[('03 • Axillary clusters','02 • Imbricate buds'),('Fan | clustered flowers','Fan | dormant buds')]
L=[]
for fl,bu in pairs:
 A=D.objects[fl].data;B=D.objects[bu].data
 assert len(A.vertices)==len(B.vertices)
 u=arr(A.vertices,'co',3);v=arr(B.vertices,'co',3)
 m=dict(flower=fl,bud=bu,count=len(u),original_local_xyz_max_difference_m=float(np.max(np.abs(u-v))),
        bounds=np.stack((u.min(0),u.max(0))).tolist(),fields={})
 for f,typ in [('first_frame','f'),('last_frame','f'),('salt','f'),('size_m','f'),('microclimate','f'),('organ_index','i'),('parent_index','i'),('fan_axis','i')]:
  if f in A.attributes and f in B.attributes:
   a,b=[arr(p.attributes[f].data,dt=typ)for p in [A,B]]
   m['fields'][f]=dict(equal=bool(np.array_equal(a,b)),different=int(np.sum(a!=b)),delta_max=float(np.max(np.abs(a-b))),ranges=[[float(q.min()),float(q.max())]for q in (a,b)])
 if 'flight_socket'in A.attributes:
  a=arr(A.attributes['flight_socket'].data,dt='i')
  m['flight_socket_groups']={str(t):[int(i)for i in np.flatnonzero(a==t)] if int(np.count_nonzero(a==t))<50 else int(np.count_nonzero(a==t)) for t in sorted(set(a))}
 L.append(m)
 print(m,flush=True)
out.write_text(json.dumps(L,ensure_ascii=False,indent=2)+'\n')
