"""Add biologically distinct actual source terminal flower and paired samara
actors. Native source fields read eight actual terminal vertex IDs each."""
import math
import numpy as np
from native_maple_v14_leaf_fields import *
def organ_mesh(bpy,S,clock,raw,rows,wood,material,mode):
    V=[];F=[];props={k:[]for k in ('id','birth','mode','offset','local')+tuple('host'+str(i)for i in range(8))}
    for r in rows:
        hosts=r['terminal_host_vertex_ids'];assert len(hosts)==8
        seat=np.mean(np.asarray(wood)[hosts],axis=0);ov=np.asarray(r['source_ovary']);base=len(V)
        if mode=='flower':
            tips=np.asarray(r['source_flower_small_petal_tips']);verts=[seat,ov];faces=[]
            # A slender pedicel and five small irregular petal laminae.
            delta=ov-seat;side=np.cross(delta,[0.,0.,1.]);side=side/max(np.linalg.norm(side),1e-9)*.0004
            verts.extend((seat+side,ov+side));faces.append((0,2,3,1))
            for t in tips:
                d=t-ov;s=np.cross(d,[0,0,1.]);s=s/max(np.linalg.norm(s),1e-9)*.0007;j=len(verts);verts.extend((ov+d*.55+s,t,ov+d*.55-s));faces.append((1,j,j+1,j+2))
        else:
            verts=[seat,ov];d=ov-seat;s=np.cross(d,[0.,0.,1.]);s=s/max(np.linalg.norm(s),1e-9)*.0005;verts.extend((seat+s,ov+s));faces=[(0,2,3,1)]
            for w in r['source_samara_wings']:
                j=len(verts);verts.extend(np.asarray(w));faces.extend((j,j+k,j+k+1)for k in range(1,len(w)-1))
        V.extend(tuple(v-seat)for v in verts);F.extend(tuple(base+j for j in f)for f in faces)
        attrs=dict(id=r['id'],birth=r['source_birth_year'],mode=int(mode!='flower'),offset=4.5*math.sin(r['id']*.53));attrs.update({'host'+str(i):h for i,h in enumerate(hosts)})
        for k,x in attrs.items():props[k].extend([x]*len(verts))
        props['local'].extend(range(len(verts)))
    o=geometry(bpy,S,'Actual terminal tiny maple flowers'if mode=='flower'else'Actual paired Acer winged samaras',V,F,material);me=o.data
    for k,x in props.items():attr(me,'repro_'+k,'FLOAT'if k in ('birth','offset')else'INT','POINT',x)
    g,geom,out,age,day=graph(bpy,o,clock);get=lambda k,t='FLOAT':field(g,'repro_'+k,t)
    seat=get_pos(g,raw,get('host0','INT'))
    for i in range(1,8):seat=vector(g,'ADD',seat,get_pos(g,raw,get('host'+str(i),'INT')))
    seat=vector(g,'SCALE',seat,.125);d=mathnode(g,'ADD',day,get('offset'));years=window(g,age,get('birth'),.26)
    if mode=='flower':
        opening=multiply(g,years,window(g,d,85,12));remaining=subtract(g,1,window(g,d,115,10));visible=multiply(g,opening,remaining);shift=seat
    else:
        opening=multiply(g,years,window(g,d,115,95));release=window(g,d,225,55);visible=multiply(g,opening,subtract(g,1,window(g,release,.80,.20)))
        # Detached winged fruits have a shallow downward glide; final
        # terrain collision/landing still requires independent proof.
        drift=(.24,-.09,-1.20);shift=vector(g,'ADD',seat,vector(g,'SCALE',drift,release))
    p=g.nodes.new('GeometryNodeInputPosition').outputs[0];position=vector(g,'ADD',shift,vector(g,'SCALE',p,opening));n=g.nodes.new('GeometryNodeSetPosition');link(g,geom,n.inputs['Geometry']);link(g,position,n.inputs['Position']);link(g,delete(g,n.outputs[0],mathnode(g,'LESS_THAN',visible,.015),'POINT'),out);return o
