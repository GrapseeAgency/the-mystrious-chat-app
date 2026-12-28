# Japanese maple actual seasonal leaf release and root-aware settlement
V188 source eight corrected paired leaves IDs0..7 from V1873. Original mature attached geometry at exact day=295+5*sin(i*.713)-day_offset; same original4.5 local-day release duration. Modeled gravity and air coefficients are illustrative, not measured. Source receipt863885e9e245e078b8c8b443f99900ace4ffa385c5730f900805a87baa2b30fd. Seven sampled whole bodies clear actual wood both fans, one leaf1 actual root contact held1ef71b4a3005487d12fc2f59d3f89cd76d85add8adedbb0cbd5d3966f68f84f5. V1882 clamps settling q to physically measured q_safe=.4596256331490051, tilted rest44.269° retains grade zero, actual final leaf1 SHA6441b5ec5fecb21bba03689ec61aa80a308cbb547a81791a6b9674579810a75c, receipt9000289a044c1e38f1c8ecb3b81dbed64f0185e06a981abb10ef0cbc046792b5.
```python
day=295+5*sin(i*.713)-day_offset
Q,F,seat,org=geometry(i,V,27.5,day,-1)
# T = top triangles roles0 from same V185 compact donor
nn=cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);area=.5*norm(nn);A0=sum(area)
C=sum(T.mean(1)*area[:,None])/A0;n=unit(sum(nn))
u=unit(Q[18:24].mean(0)-Q[:6].mean(0));u=unit(u-n*(u@n));w=unit(cross(n,u));local=Q-C
mass=.045*A0;rho=1.225;Cd=1.15;wind=np.array([.18*sin(i*1.37),.14*cos(i*.91),0])
def orient(t):
 q=sm(t/.24)
 return Rmat(w,.17*q*sin(tau*(3.2+.07*(i%4))*t+.62))@Rmat(u,.30*q*sin(tau*(2.1+.05*(i%3))*t))
# start p=C,v=0,g=[0,0,-9.81], dt=.01
d=v-wind;speed=norm(d);projected=A0*(.15+.85*abs((orient(t)@n)@unit(d))) if speed>1e-10 else .35*A0
a=g-.5*rho*Cd*projected*speed*d/mass;p1=p+v*dt+.5*a*dt*dt;v1=v+a*dt;pose=p+local@orient(t).T
```
Grade actual life.grade; first min(P.z−grade(P.xy))<=0 then36 bisections over actual dt with same a; physical first contact vertex, terrain normal finite diff eps1e−4; settle30×.01s q=1/30..1 smoothstep, rotate about literal first-contact vertex and subtract current min grade gap from all z. For actor1 clamp q_safe after actual root hit at q=.4596257331 (~.957033505s). Map total physical seconds onto original4.5 local-day release clock, no disappearing. Original source body/clock exact, native/peer/wind/continuous contact held.
