"""Print the original mean radii and root station of the scoped bearing chain."""
import bpy,numpy as np
S=next(s for s in bpy.data.scenes if s.name.startswith('01'))
axes={o['V67 ID']:o for o in S.objects if o.get('V67 ID')}
def cage(o):
 d=o.data.shape_keys.key_blocks[-1].data
 a=np.empty(len(d)*3,'f');d.foreach_get('co',a)
 return a.reshape(-1,3)
def item(o):
 n=(28,16,11,8,6)[o['branch order']]
 r=cage(o).reshape(-1,n,3);c=r.mean(1)
 return c,np.linalg.norm(r-c[:,None,:],axis=2).mean(1)
def contact(o,p):
 h=item(o)[0][0];s,r=item(p);a,b=s[:-1],s[1:];d=b-a
 u=(np.sum((h-a)*d,axis=1)/np.maximum(np.sum(d*d,axis=1),1e-10)).clip(0.,1.)
 q=a+d*u[:,None];dist=np.linalg.norm(q-h,axis=1);j=dist.argmin()
 return int(j),float(u[j]),float(1000*dist[j]),float(1000*(r[j]*(1.-u[j])+r[j+1]*u[j]))
o=axes['trunk-1-late1-3-2']
while True:
 print(o.name,o['branch order'],len(o.data.vertices),list(np.round(1000*item(o)[1],4)),flush=True)
 if o.get('support') not in axes:break
 p=axes[o['support']];print('LOWER SUPPORT',p.name,contact(o,p),flush=True)
 o=p
