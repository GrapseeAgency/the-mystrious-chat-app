"""Retain the same piece of tissue beneath each of the first paired leaves."""
import numpy as np
from first_green_utils import *
from growth import between_rings,state as eased
NS='The Living Tip | '
def rawkeys(o):
    d=o.data.shape_keys.key_blocks
    ret={}
    for j,n in enumerate(d):
        time=1 if j==0 else int(n.name.strip().split()[-1])
        a=np.empty(3*len(n.data),'f');n.data.foreach_get('co',a)
        ret[time]=(n,a.reshape(-1,3).astype('d'))
    return ret
def put(k,p):k.data.foreach_set('co',np.asarray(p,dtype='f').ravel())
def take(table,f):
    a=max(t for t in table if t<=f);b=min(t for t in table if t>=f)
    if a==b:return table[a]
    x=(f-a)/(b-a);return table[a]*(1-x)+table[b]*x
def arc_at_z(C,z):
    for j,(a,b)in enumerate(zip(C,C[1:])):
        dz=b[2]-a[2]
        if dz>1.e-10 and a[2]<=z<=b[2]:
            return (j+(z-a[2])/dz)/(len(C)-1)
    if z>C[:,2].max():return min(.93,C[:,2].argmax()/(len(C)-1))
    return .25
def anchor(C,fraction):
    x=fraction*(len(C)-1);j=min(len(C)-2,int(x));return C[j]+(x-j)*(C[j+1]-C[j])
def build(s,prior,main):
    fil=D.objects[main['origin']]
    rootkeys=rawkeys(fil);first={};now={}
    settings=[(29,.0014),(38,.0082),(43,.0146),(49,.0194),(54,.0216),(59,.0238),(64,.0252),(69,.0265),(75,.0274),(82,.0287),(89,.0296),(96,.03001)]
    u_fix=.25;report=[]
    for f,(k,a)in rootkeys.items():
        width=16
        C=a.reshape((-1,width,3)).mean(1)
        first[f]=C.copy()
        if 29<=f<96:
            shift=arc_at_z(C,C[0,2]+eased(f,settings))
            C0=[]
            for u in np.linspace(0.,1.,len(C)):
                v=shift*u/u_fix if u<=u_fix else shift+(1.-shift)*(u-u_fix)/(1.-u_fix)
                C0.append(between_rings(C,v))
            Cn=np.asarray(C0)
            out=(a.reshape((-1,width,3))+(Cn-C)[:,None,:]).reshape((-1,3))
            put(k,out)
        else:Cn=C.copy()
        now[f]=Cn
        report.append(dict(frame=f,old_ring_z=float(anchor(C,u_fix)[2]),new_ring_z=float(anchor(Cn,u_fix)[2]),
                           unchanged_endpoints_mm=float(1000.*max(np.linalg.norm(C[0]-Cn[0]),np.linalg.norm(C[-1]-Cn[-1])))))
    rows=[]
    for e in prior['cotyledons']:
        o=D.objects[e['name']]
        for t,(k,a)in rawkeys(o).items():
            old=a[:9].mean(0);p=anchor(take(now,t),u_fix)
            put(k,a+(p-old))
            if e['birth']<=t<=e['last']:rows.append(dict(actor=o.name,frame=t,ring=2,old_seed_seat_z_mm=float(old[2]*1000),new_seed_seat_z_mm=float(p[2]*1000)))
        o['living_tip_seat']='Primary rootward axis ring 2 stays the same tissue'
    for e in prior['triangular_first_leaves']:
        mesh=D.objects[e['name']];stalk=D.objects[e['stalk']]
        basis=rawkeys(stalk);skin=rawkeys(mesh)
        assert set(basis)==set(skin)
        for t,(k,a)in basis.items():
            old=a[:6].mean(0);p=anchor(take(now,t),.625);delta=p-old
            put(k,a+delta)
            leafk,shape=skin[t];put(leafk,shape+delta)
            if e['first']<=t<=e['last']:rows.append(dict(actor=mesh.name,frame=t,ring=5,old_seed_seat_z_mm=float(old[2]*1000),new_seed_seat_z_mm=float(p[2]*1000)))
        for o in (mesh,stalk):o['living_tip_seat']='Primary rootward axis ring 5 stays the same tissue'
    return dict(main=fil.name,shaft_vertices=main['vertices'],seed_ring=2,true_ring=5,axis_pose=report,leaf_seats=rows,unchanged_basis_after=96)
